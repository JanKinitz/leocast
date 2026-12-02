// Offline-Speicher für Podcast-Folgen aus offenen Feeds (Cache Storage).

export const AUDIO_CACHE = "leocast-audio-v1";

export type DownloadResult = "cors" | "opaque" | "failed";

export async function requestPersistentStorage(): Promise<boolean> {
  try {
    if (navigator.storage?.persist) return await navigator.storage.persist();
  } catch {
    /* nicht unterstützt */
  }
  return false;
}

export async function storageEstimate(): Promise<{ usage: number; quota: number } | null> {
  try {
    const e = await navigator.storage.estimate();
    return { usage: e.usage || 0, quota: e.quota || 0 };
  } catch {
    return null;
  }
}

export async function downloadEpisode(url: string): Promise<{ result: DownloadResult; detail: string }> {
  const cache = await caches.open(AUDIO_CACHE);
  // 1. Versuch: normaler Download (CORS). Dann kann die App die Datei selbst lesen und spulen.
  try {
    const res = await fetch(url, { mode: "cors", redirect: "follow" });
    if (res.ok) {
      const blob = await res.blob();
      await cache.put(
        url,
        new Response(blob, {
          headers: {
            "Content-Type": res.headers.get("Content-Type") || "audio/mpeg",
            "Content-Length": String(blob.size),
            "X-Leocast-Mode": "cors",
          },
        }),
      );
      return { result: "cors", detail: `${(blob.size / 1024 / 1024).toFixed(1)} MB gespeichert` };
    }
  } catch {
    /* Server erlaubt kein CORS – weiter mit Plan B */
  }
  // 2. Versuch: "opaque" speichern. Inhalt ist für die App unlesbar, kann aber abgespielt werden.
  try {
    const res = await fetch(url, { mode: "no-cors", redirect: "follow" });
    await cache.put(url, res);
    return { result: "opaque", detail: "gespeichert (ohne CORS, Größe unbekannt)" };
  } catch (e) {
    return { result: "failed", detail: (e as Error).message };
  }
}

export async function cachedMode(url: string): Promise<DownloadResult | null> {
  const cache = await caches.open(AUDIO_CACHE);
  const res = await cache.match(url);
  if (!res) return null;
  if (res.type === "opaque") return "opaque";
  return "cors";
}

export async function removeEpisode(url: string) {
  const cache = await caches.open(AUDIO_CACHE);
  await cache.delete(url);
}

// Puffer für die gerade gehörte Folge: wird beim Abspielen einmal komplett geladen.
// Reißt danach die Verbindung ab, spielt Leocast ohne Netz an derselben Stelle weiter.
export const STREAM_CACHE = "leocast-stream-v1";
const KEEP_BUFFERED = 3;

let lastBlobUrl: string | null = null;
function blobSrc(blob: Blob) {
  // Alte Blob-Adresse freigeben, sonst bleibt jede Folge im Speicher
  if (lastBlobUrl) URL.revokeObjectURL(lastBlobUrl);
  lastBlobUrl = URL.createObjectURL(blob);
  return lastBlobUrl;
}

/** Quelle für das Audio-Element: gespeicherte oder vorgeladene Datei, sonst die Original-Adresse. */
export async function playableSrc(url: string): Promise<{ src: string; from: string }> {
  try {
    const res = await (await caches.open(AUDIO_CACHE)).match(url);
    if (res && res.type !== "opaque") return { src: blobSrc(await res.blob()), from: "Gerätespeicher" };
    // Ohne CORS gespeichert: nur der Service Worker kann die Datei ausliefern
    if (res) return { src: `/offline-audio?u=${encodeURIComponent(url)}`, from: "Gerätespeicher (über Service Worker)" };
    const buffered = await (await caches.open(STREAM_CACHE)).match(url);
    if (buffered) return { src: blobSrc(await buffered.blob()), from: "vorgeladen" };
  } catch {
    /* Speicher nicht verfügbar */
  }
  return { src: url, from: "Internet" };
}

export async function isBuffered(url: string): Promise<boolean> {
  try {
    return Boolean((await (await caches.open(STREAM_CACHE)).match(url)) || (await (await caches.open(AUDIO_CACHE)).match(url)));
  } catch {
    return false;
  }
}

const sleep = (ms: number) => new Promise((r) => setTimeout(r, ms));
const prefetching = new Map<string, Promise<boolean>>();

/**
 * Ganze Folge im Hintergrund laden (Puffer). Bricht die Verbindung ab, geht es mit „Range“ an derselben Stelle weiter.
 * Gibt true zurück, wenn die Datei komplett im Puffer liegt.
 */
export function prefetchEpisode(url: string, onInfo?: (msg: string) => void): Promise<boolean> {
  const running = prefetching.get(url);
  if (running) return running;
  const job = (async () => {
    if (await isBuffered(url)) return true;
    const conn = (navigator as unknown as { connection?: { saveData?: boolean } }).connection;
    if (conn?.saveData) return false;
    const started = Date.now();
    const parts: Uint8Array[] = [];
    let got = 0;
    let total = 0;
    let type = "audio/mpeg";
    let finalUrl = url;
    let failures = 0;
    while (Date.now() - started < 30 * 60 * 1000) {
      try {
        const headers: Record<string, string> = got ? { Range: `bytes=${got}-` } : {};
        const res = await fetch(got ? finalUrl : url, { mode: "cors", headers, cache: "no-store" });
        if (!got) {
          if (!res.ok) throw new Error(`HTTP ${res.status}`);
          finalUrl = res.url || url;
          type = res.headers.get("Content-Type") || type;
          total = Number(res.headers.get("Content-Length")) || 0;
        } else if (res.status !== 206) {
          // Server kann nicht an der Stelle weitermachen: von vorn
          parts.length = 0;
          got = 0;
          if (!res.ok) throw new Error(`HTTP ${res.status}`);
          total = Number(res.headers.get("Content-Length")) || 0;
          finalUrl = res.url || url;
        }
        const reader = res.body!.getReader();
        for (;;) {
          // Hängt die Verbindung ohne Fehler, nach 30 s neu ansetzen
          const chunk = await Promise.race([
            reader.read(),
            sleep(30000).then(() => {
              throw new Error("keine Daten mehr");
            }),
          ]);
          if (chunk.done) break;
          parts.push(chunk.value);
          got += chunk.value.byteLength;
        }
        if (total && got < total) throw new Error("unvollständig");
        const blob = new Blob(parts as BlobPart[], { type });
        const cache = await caches.open(STREAM_CACHE);
        await cache.put(url, new Response(blob, { headers: { "Content-Type": type, "Content-Length": String(blob.size) } }));
        // Nur die letzten Folgen behalten
        const keys = await cache.keys();
        for (const k of keys.slice(0, Math.max(0, keys.length - KEEP_BUFFERED))) await cache.delete(k);
        onInfo?.(`Folge komplett vorgeladen (${(blob.size / 1024 / 1024).toFixed(1)} MB${failures ? `, ${failures}× unterbrochen` : ""})`);
        return true;
      } catch (e) {
        failures++;
        // Server erlaubt kein Laden durch die App (CORS): dann eben nur streamen
        if (!got && failures >= 3 && navigator.onLine) {
          onInfo?.(`Vorladen nicht möglich: ${(e as Error).message}`);
          return false;
        }
        await sleep(Math.min(30000, 2000 * failures));
      }
    }
    return false;
  })().finally(() => prefetching.delete(url));
  prefetching.set(url, job);
  return job;
}
