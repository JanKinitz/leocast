// Abgleich zwischen Geräten – gemeinsamer Teil für App und Server.
// Jeder Eintrag trägt den Zeitpunkt seiner letzten Änderung; beim Zusammenführen gewinnt der neuere
// (auch Löschungen: dann ist v = null). So kann jedes Gerät jederzeit seinen ganzen Stand schicken.

export type Stamped = { v: unknown; at: number };

export type DeviceInfo = {
  name: string;
  /** zuletzt gesehen */
  at: number;
  /** offline gespeicherte Folgen auf diesem Gerät */
  downloads: Record<string, { title: string; podcastId?: string; image?: string }>;
  /** Von Eltern aus der Liste entfernt (ein noch genutztes Gerät meldet sich beim nächsten Abgleich wieder an) */
  removed?: boolean;
  /** zuletzt beim Abgleich gemeldet (höchstens einmal am Tag aktualisiert, spart Schreibvorgänge) */
  seen?: number;
  /** Auf diesem Gerät mit Spotify angemeldet? (nur ja/nein – Zugangsdaten bleiben auf dem Gerät) */
  spotify?: boolean;
};

export type SyncState = {
  v: 1;
  /** Speicher-Schlüssel → Eintrag → Wert mit Zeitstempel */
  keys: Record<string, Record<string, Stamped>>;
  devices: Record<string, DeviceInfo>;
};

export const emptyState = (): SyncState => ({ v: 1, keys: {}, devices: {} });

export function mergeStates(a: SyncState, b: SyncState): SyncState {
  const out: SyncState = { v: 1, keys: {}, devices: { ...a.devices } };
  for (const key of new Set([...Object.keys(a.keys), ...Object.keys(b.keys)])) {
    const left = a.keys[key] || {};
    const right = b.keys[key] || {};
    const merged: Record<string, Stamped> = {};
    for (const id of new Set([...Object.keys(left), ...Object.keys(right)])) {
      const l = left[id];
      const r = right[id];
      merged[id] = !l ? r : !r ? l : r.at > l.at ? r : l;
    }
    out.keys[key] = merged;
  }
  for (const [id, d] of Object.entries(b.devices || {})) {
    const old = out.devices[id];
    const seen = Math.max(old?.seen || 0, d.seen || 0) || undefined;
    const next = !old || d.at > old.at ? d : old;
    out.devices[id] = seen ? { ...next, seen } : next;
  }
  return out;
}

const DAY = 24 * 3600 * 1000;

/**
 * Leerer Eintrag ohne eigenen Namen? Entsteht z. B., wenn ein Leocast-Link in WhatsApp, Gmail oder einem anderen
 * eingebauten Browser aufgeht: Der hat einen eigenen Speicher und meldet sich als neues „Handy“ an.
 * Ohne gespeicherte Folgen und ohne Spotify sagt so ein Eintrag nichts aus.
 */
export function isPlaceholderDevice(d: DeviceInfo): boolean {
  return ["", "Handy", "Tablet", "Computer"].includes((d.name || "").trim()) && !Object.keys(d.downloads || {}).length && !d.spotify;
}

/** Geräte, die sich lange nicht gemeldet haben, aus der gemeinsamen Liste werfen */
export function pruneDevices(state: SyncState, now = Date.now()): SyncState {
  const devices: Record<string, DeviceInfo> = {};
  for (const [id, d] of Object.entries(state.devices)) {
    const last = Math.max(d.seen || 0, d.at || 0);
    const keepFor = d.removed ? 90 * DAY : isPlaceholderDevice(d) ? 3 * DAY : 45 * DAY;
    if (last > now - keepFor) devices[id] = d;
  }
  return { ...state, devices };
}

/** In der Liste zeigen? Nur echte Geräte, die sich in den letzten 30 Tagen gemeldet haben */
export function isActiveDevice(d: DeviceInfo, now = Date.now()): boolean {
  return (
    !d.removed && Boolean(d.name) && !isPlaceholderDevice(d) && Boolean(d.seen) && (d.seen as number) > now - 30 * DAY
  );
}

/** Liste fürs Anzeigen: dieses Gerät zuerst, je Name nur der zuletzt gesehene Eintrag */
export function visibleDevices(all: Record<string, DeviceInfo>, ownId: string, now = Date.now()): [string, DeviceInfo][] {
  const last = (d: DeviceInfo) => Math.max(d.seen || 0, d.at || 0);
  const own = all[ownId];
  const byName = new Map<string, [string, DeviceInfo]>();
  for (const [id, d] of Object.entries(all)) {
    if (id === ownId || !isActiveDevice(d, now)) continue;
    const name = d.name.trim().toLowerCase();
    if (own && name === own.name.trim().toLowerCase()) continue;
    const prev = byName.get(name);
    if (!prev || last(d) > last(prev[1])) byName.set(name, [id, d]);
  }
  const others = [...byName.values()].sort((a, b) => last(b[1]) - last(a[1]));
  return own ? [[ownId, own], ...others] : others;
}

/** Gleicher Inhalt? (um unnötige Schreibvorgänge zu sparen) */
export function sameState(a: SyncState, b: SyncState): boolean {
  return JSON.stringify(sortDeep(a)) === JSON.stringify(sortDeep(b));
}

function sortDeep(x: unknown): unknown {
  if (Array.isArray(x)) return x.map(sortDeep);
  if (x && typeof x === "object")
    return Object.fromEntries(
      Object.keys(x as object)
        .sort()
        .map((k) => [k, sortDeep((x as Record<string, unknown>)[k])]),
    );
  return x;
}

/** Familien-Schlüssel: 16 Zeichen ohne verwechselbare Buchstaben, z. B. K7PM-Q2XD-9HTA-4WRB */
export const CODE_ALPHABET = "ABCDEFGHJKMNPQRSTUVWXYZ23456789";

export function normalizeCode(input: string): string | null {
  const raw = input.toUpperCase().replace(/[^A-Z0-9]/g, "");
  if (raw.length !== 16 || [...raw].some((c) => !CODE_ALPHABET.includes(c))) return null;
  return raw.match(/.{4}/g)!.join("-");
}

// ---- Liste für die Vorab-Analyse (GitHub): welche Podcasts sollen Sprungmarken per KI bekommen ----
export type AnalysePodcast = {
  id: string;
  name: string;
  feedUrl?: string;
  search?: string;
  category: string;
  hideTitle?: string;
  onlyKids?: boolean;
};

type DefaultPodcast = AnalysePodcast & { ai?: boolean };

/** Aus dem abgeglichenen Stand ableiten: feste Podcasts + eigene, jeweils nur mit eingeschalteter KI */
export function analyseList(state: SyncState, defaults: DefaultPodcast[]): AnalysePodcast[] {
  const flag = (id: string): boolean | null => {
    const v = state.keys[`leocast:ai:${id}`]?._?.v;
    return typeof v === "boolean" ? v : null;
  };
  const hidden = new Set((state.keys["leocast:hidden-podcasts"]?._?.v as string[] | undefined) || []);
  const out: AnalysePodcast[] = [];
  for (const p of defaults) {
    if (hidden.has(p.id)) continue;
    if (flag(p.id) ?? p.ai) out.push({ id: p.id, name: p.name, feedUrl: p.feedUrl, search: p.search, category: p.category, hideTitle: p.hideTitle, onlyKids: p.onlyKids });
  }
  for (const item of Object.values(state.keys["leocast:custom-podcasts"] || {})) {
    const c = item.v as { id: string; name: string; feedUrl: string; category: string } | null;
    if (c && flag(c.id)) out.push({ id: c.id, name: c.name, feedUrl: c.feedUrl, category: c.category });
  }
  return out;
}
