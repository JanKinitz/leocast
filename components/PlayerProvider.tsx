"use client";

// Ein gemeinsamer Player für Podcast-Folgen (eigener Audio-Player) und Spotify-Titel (Web Playback SDK).
import { createContext, useCallback, useContext, useEffect, useMemo, useRef, useState } from "react";
import type { MediaItem } from "@/lib/library";
import { isBuffered, playableSrc, prefetchEpisode } from "@/lib/offline";
import { startKeepAlive, stopKeepAlive } from "@/lib/keepAlive";
import { getProgress, saveProgress } from "@/lib/store";
import { hasSpotify, musicContinuous } from "@/lib/spotify";
import { log } from "@/lib/diagnostics";
import { setAppHold, setAppPlaying } from "@/lib/appState";
import { podcastById } from "@/lib/library";
import { getMarkers, getStartMode } from "@/lib/markers";
import { useSpotifyPlayer, type SdkState } from "./useSpotifyPlayer";

export type SleepMode = "end" | 15 | 30 | 45;

type PlayerCtx = {
  current: MediaItem | null;
  more: MediaItem[];
  playing: boolean;
  position: number;
  duration: number;
  expanded: boolean;
  open: () => void;
  close: () => void;
  play: (item: MediaItem, more?: MediaItem[]) => Promise<void>;
  toggle: () => void;
  seekBy: (sec: number) => void;
  /** Ganze Liste, aus der gerade abgespielt wird (Playlist, Album, Sendung) */
  list: MediaItem[];
  /** Musik: zum vorigen (-1) bzw. nächsten (+1) Lied der Liste */
  skipTrack: (dir: -1 | 1) => void;
  seekTo: (sec: number) => void;
  sleep: SleepMode;
  setSleep: (m: SleepMode) => void;
  sleepEndsAt: number | null;
  spotifyReady: boolean;
  spotifyError: string | null;
  error: string | null;
  /** Absolute Stelle, an der die eigentliche Geschichte beginnt (oder null) */
  storyAt: number | null;
  skipToStory: () => void;
  /** Absolute Stelle, an der die Entspannung beginnt (oder null) */
  relaxAt: number | null;
  skipToRelax: () => void;
  /** Nach einem Fehler: aktuelle Folge bzw. aktuelles Lied an derselben Stelle neu starten */
  retry: () => void;
};

const Ctx = createContext<PlayerCtx | null>(null);

export function usePlayer(): PlayerCtx {
  const c = useContext(Ctx);
  if (!c) throw new Error("usePlayer außerhalb des PlayerProvider");
  return c;
}

const TABLET_QUERY = "(min-width: 900px) and (orientation: landscape), (min-width: 700px) and (orientation: portrait)";

export function isTabletLayout() {
  return typeof window !== "undefined" && window.matchMedia(TABLET_QUERY).matches;
}

// Nach einem Abbruch: so lange still neu versuchen (Wartezeiten zwischen den Versuchen wachsen) …
const RETRY_BUDGET_MS = 5 * 60 * 1000;
const RETRY_DELAYS = [500, 2000, 5000, 10000, 15000, 20000];
// … und danach noch so lange von selbst weitermachen, sobald das Internet zurück ist
const RESUME_LATER_MS = 20 * 60 * 1000;

export default function PlayerProvider({ children }: { children: React.ReactNode }) {
  const audioRef = useRef<HTMLAudioElement | null>(null);
  const engineRef = useRef<"audio" | "spotify" | null>(null);
  const currentRef = useRef<MediaItem | null>(null);
  const lastSaveRef = useRef(0);
  // Podcast-Folgen: soll gerade etwas laufen? Und Stand der automatischen Wiederholung nach Fehlern
  const wantPlayRef = useRef(false);
  const recoveringRef = useRef(false);
  const retryCountRef = useRef(0);
  const goodPosRef = useRef(0);
  const lastRetryPosRef = useRef(0);
  const streakStartRef = useRef(0);
  // Nach dem Aufgeben: diese Folge an dieser Stelle fortsetzen, sobald das Netz zurück ist
  const pendingResumeRef = useRef<{ id: string; at: number; until: number } | null>(null);
  const lastDurRef = useRef(0);
  // Läuft die aktuelle Quelle schon wirklich (erste Sekunde gehört)? Erst dann darf der Wachhund eingreifen.
  const startedRef = useRef(false);
  const swapRef = useRef<(item: MediaItem) => Promise<void>>(async () => {});
  const [current, setCurrent] = useState<MediaItem | null>(null);
  const [more, setMore] = useState<MediaItem[]>([]);
  // ganze Liste der aktuellen Playlist/Sendung (für „nächstes Lied“-Anzeige)
  const moreRef = useRef<MediaItem[]>([]);
  const [list, setList] = useState<MediaItem[]>([]);
  const [playing, setPlaying] = useState(false);
  useEffect(() => setAppPlaying(playing), [playing]);
  const [position, setPosition] = useState(0);
  const [duration, setDuration] = useState(0);
  const [expanded, setExpanded] = useState(false);
  const [sleep, setSleepState] = useState<SleepMode>("end");
  const [sleepEndsAt, setSleepEndsAt] = useState<number | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [spotifyEnabled, setSpotifyEnabled] = useState(false);
  const [storyAt, setStoryAt] = useState<number | null>(null);
  const [relaxAt, setRelaxAt] = useState<number | null>(null);

  useEffect(() => {
    setSpotifyEnabled(hasSpotify());
  }, []);

  const onSdkState = useCallback((s: SdkState) => {
    if (engineRef.current !== "spotify") return;
    // Nächstes Lied der Playlist läuft: Anzeige im Player mitziehen
    const cur = currentRef.current;
    if (s.uri && cur?.uri && s.uri !== cur.uri) {
      const next = moreRef.current.find((m) => m.uri === s.uri);
      if (next) {
        currentRef.current = next;
        setCurrent(next);
      }
    }
    setPlaying(!s.paused);
    setPosition(s.position);
    setDuration(s.duration);
  }, []);
  // Während eine Podcast-Folge läuft, Spotify im Hintergrund in Ruhe lassen (keine Neuverbindung, die stören könnte)
  const spotifyIdle = useCallback(() => engineRef.current !== "audio", []);
  const spotifyHook = useSpotifyPlayer(spotifyEnabled, onSdkState, spotifyIdle);
  const spotifyRef = useRef(spotifyHook);
  spotifyRef.current = spotifyHook;
  const positionRef = useRef(0);
  positionRef.current = position;
  const durationRef = useRef(0);
  durationRef.current = duration;

  // Audio-Element für Podcast-Folgen
  useEffect(() => {
    const a = new Audio();
    a.preload = "auto";
    audioRef.current = a;

    const session = (state: MediaSessionPlaybackState) => {
      if ("mediaSession" in navigator) navigator.mediaSession.playbackState = state;
    };
    const onTime = () => {
      if (engineRef.current !== "audio" || recoveringRef.current) return;
      if (!a.paused && a.readyState >= 3) startedRef.current = true;
      goodPosRef.current = a.currentTime;
      if (isFinite(a.duration) && a.duration > 0) lastDurRef.current = a.duration;
      // Läuft wieder eine Weile ohne Fehler: Zähler für Wiederholungen zurücksetzen
      if (retryCountRef.current && a.currentTime - lastRetryPosRef.current > 30) {
        retryCountRef.current = 0;
        streakStartRef.current = 0;
      }
      setPosition(a.currentTime);
      if (isFinite(a.duration)) setDuration(a.duration);
      const item = currentRef.current;
      if (item && Date.now() - lastSaveRef.current > 5000) {
        lastSaveRef.current = Date.now();
        saveProgress(item, a.currentTime, a.duration || 0);
      }
    };
    const onPlay = () => {
      if (engineRef.current !== "audio") return;
      setPlaying(true);
      session("playing");
    };
    const onPause = () => {
      if (engineRef.current !== "audio" || recoveringRef.current) return;
      setPlaying(false);
      session("paused");
      const item = currentRef.current;
      if (item) saveProgress(item, a.currentTime, a.duration || 0);
      // Android hat angehalten (nicht wir): z. B. Anruf, Wecker, andere App. Merken für das Protokoll.
      if (wantPlayRef.current && !a.ended && !a.error) log("info", `Vom System angehalten bei ${Math.round(a.currentTime)} s`);
    };
    const onEnded = () => {
      // Kein automatisches Weiterspielen: Folge zu Ende = Stille
      wantPlayRef.current = false;
      setPlaying(false);
      session("none");
      const item = currentRef.current;
      if (item) saveProgress(item, 0, a.duration || 0, true);
      log("info", "Folge zu Ende – Wiedergabe gestoppt");
    };
    // Kurz warten – aufwachen, sobald das Netz zurück ist oder die App wieder sichtbar wird
    const nap = (ms: number) =>
      new Promise<void>((resolve) => {
        const done = () => {
          window.removeEventListener("online", done);
          document.removeEventListener("visibilitychange", onVis);
          window.clearTimeout(t);
          resolve();
        };
        const onVis = () => document.visibilityState === "visible" && done();
        const t = window.setTimeout(done, ms);
        window.addEventListener("online", done);
        document.addEventListener("visibilitychange", onVis);
      });

    // Ist das Internet wirklich da? (navigator.onLine meldet bei schwachem WLAN oft „online“, obwohl nichts durchgeht)
    const reachable = async () => {
      if (!navigator.onLine) return false;
      const ctrl = new AbortController();
      const t = window.setTimeout(() => ctrl.abort(), 6000);
      try {
        const res = await fetch(`/api/version?ping=${Date.now()}`, { cache: "no-store", signal: ctrl.signal });
        return res.ok;
      } catch {
        return false;
      } finally {
        window.clearTimeout(t);
      }
    };

    const stillWanted = (item: MediaItem) =>
      currentRef.current?.id === item.id && engineRef.current === "audio" && wantPlayRef.current;

    const finishRecovery = () => {
      recoveringRef.current = false;
      stopKeepAlive();
      setAppHold(false);
    };

    /**
     * Neue Quelle laden und an der Stelle `at` weiterspielen. Hat die neue Datei eine andere Länge
     * (Werbung wird bei jedem Abruf neu eingefügt), wird die Stelle um den Unterschied verschoben.
     */
    const loadAt = async (src: string, at: number) => {
      const oldDur = lastDurRef.current;
      await new Promise<void>((resolve, reject) => {
        // Hängt das Laden ohne Fehler, nach 20 s abbrechen und neu versuchen
        const timer = window.setTimeout(() => {
          a.removeEventListener("loadedmetadata", ok);
          a.removeEventListener("error", bad);
          reject(new Error("Laden dauert zu lange"));
        }, 20000);
        const ok = () => {
          window.clearTimeout(timer);
          a.removeEventListener("error", bad);
          const d = a.duration;
          const diff = oldDur && isFinite(d) ? d - oldDur : 0;
          let target = at;
          if (Math.abs(diff) > 2 && Math.abs(diff) < 240) {
            target = Math.max(0, at + diff);
            setStoryAt((x) => (x == null ? x : x + diff));
            setRelaxAt((x) => (x == null ? x : x + diff));
            log("info", `Neue Datei ist ${Math.round(diff)} s ${diff > 0 ? "länger" : "kürzer"} (Werbung) – Stelle angepasst`);
          }
          a.currentTime = target;
          resolve();
        };
        const bad = () => {
          window.clearTimeout(timer);
          a.removeEventListener("loadedmetadata", ok);
          reject(new Error(a.error?.message || "Laden fehlgeschlagen"));
        };
        a.addEventListener("loadedmetadata", ok, { once: true });
        a.addEventListener("error", bad, { once: true });
        a.src = src;
        a.load();
      });
      await Promise.race([
        a.play(),
        new Promise((_, reject) => window.setTimeout(() => reject(new Error("Abspielen startet nicht")), 20000)),
      ]);
    };

    // Folge an derselben Stelle neu laden (z. B. Verbindung kurz weg, Adresse des Podcast-Servers abgelaufen)
    const recover = async (item: MediaItem, at: number, attempt: number) => {
      const buffered = await isBuffered(item.audioUrl!);
      // Ohne vorgeladene Datei erst warten, bis das Netz wirklich wieder geht – das verbraucht keinen Versuch
      if (!buffered) {
        let waited = false;
        while (!(await reachable())) {
          if (!stillWanted(item)) break;
          if (Date.now() - streakStartRef.current > RETRY_BUDGET_MS) return giveUp(item, at);
          if (!waited) log("info", "Warte auf Internet …");
          waited = true;
          await nap(5000);
          // Vielleicht ist das Vorladen inzwischen fertig geworden
          if (await isBuffered(item.audioUrl!)) break;
        }
      }
      if (!stillWanted(item)) {
        finishRecovery();
        return;
      }
      try {
        const { src, from } = await playableSrc(item.audioUrl!);
        const resumeAt = Math.max(0, at - 2);
        startedRef.current = false;
        await loadAt(src, resumeAt);
        lastRetryPosRef.current = resumeAt;
        pendingResumeRef.current = null;
        finishRecovery();
        setPlaying(true);
        setError(null);
        log("ok", `Folge läuft wieder ab ${Math.round(resumeAt)} s (Versuch ${attempt}, ${from})`);
      } catch (e) {
        log("error", `Neuer Versuch ${attempt}: ${(e as Error).message}`);
        if (!stillWanted(item)) return finishRecovery();
        if ((e as Error).name === "NotAllowedError") return giveUp(item, at);
        scheduleRetry(item, at);
      }
    };

    const scheduleRetry = (item: MediaItem, at: number) => {
      if (!wantPlayRef.current || Date.now() - streakStartRef.current > RETRY_BUDGET_MS) return giveUp(item, at);
      retryCountRef.current += 1;
      const attempt = retryCountRef.current;
      recoveringRef.current = true;
      setAppHold(true);
      // Android soll weiter „Wiedergabe läuft“ sehen, solange wir es noch versuchen
      startKeepAlive();
      session("playing");
      isBuffered(item.audioUrl!).then((buffered) => {
        const delay = buffered ? 300 : RETRY_DELAYS[Math.min(attempt - 1, RETRY_DELAYS.length - 1)];
        nap(delay).then(() => recover(item, at, attempt));
      });
    };

    const giveUp = (item: MediaItem, at: number) => {
      const wanted = wantPlayRef.current;
      finishRecovery();
      wantPlayRef.current = false;
      setPlaying(false);
      session("paused");
      saveProgress(item, at, durationRef.current || 0);
      setError("Diese Folge lässt sich gerade nicht abspielen.");
      // Kommt das Netz bald zurück, geht es trotzdem von selbst weiter (nicht, wenn jemand auf Pause gedrückt hat)
      if (!wanted) return;
      pendingResumeRef.current = { id: item.id, at, until: Date.now() + RESUME_LATER_MS };
      setAppHold(true);
      log("error", "Folge angehalten – geht von selbst weiter, sobald das Internet wieder da ist");
    };

    // Nach dem Aufgeben: Netz wieder da oder App wieder offen → noch einmal still fortsetzen
    const resumeLater = async () => {
      const p = pendingResumeRef.current;
      const item = currentRef.current;
      if (!p || recoveringRef.current || !item || item.id !== p.id || engineRef.current !== "audio") return;
      if (Date.now() > p.until) {
        pendingResumeRef.current = null;
        setAppHold(false);
        return;
      }
      if (!(await isBuffered(item.audioUrl!)) && !(await reachable())) return;
      if (pendingResumeRef.current !== p) return;
      pendingResumeRef.current = null;
      log("info", `Folge geht ab ${Math.round(p.at)} s weiter`);
      wantPlayRef.current = true;
      retryCountRef.current = 1;
      streakStartRef.current = Date.now();
      recoveringRef.current = true;
      setAppHold(true);
      setPlaying(true);
      recover(item, p.at, 1);
    };
    const onVisResume = () => document.visibilityState === "visible" && resumeLater();
    window.addEventListener("online", resumeLater);
    document.addEventListener("visibilitychange", onVisResume);

    // Wachhund: Spielt die Folge laut Player, kommt aber seit 30 s nicht voran (Verbindung hängt ohne Fehler)?
    let lastPos = -1;
    let stuckSince = 0;
    const watchdog = window.setInterval(() => {
      resumeLater();
      const item = currentRef.current;
      if (
        engineRef.current !== "audio" ||
        !item?.audioUrl ||
        !wantPlayRef.current ||
        !startedRef.current ||
        recoveringRef.current ||
        a.paused ||
        a.ended
      ) {
        stuckSince = 0;
        return;
      }
      if (a.currentTime !== lastPos) {
        lastPos = a.currentTime;
        stuckSince = 0;
        return;
      }
      if (!stuckSince) stuckSince = Date.now();
      else if (Date.now() - stuckSince > 30000) {
        stuckSince = 0;
        const at = goodPosRef.current;
        log("error", `Folge hängt seit 30 s bei ${Math.round(at)} s – lade neu`);
        if (!retryCountRef.current) streakStartRef.current = Date.now();
        scheduleRetry(item, at);
      }
    }, 5000);

    // Folge komplett vorgeladen: still auf die Datei im Gerät umschalten, dann stört ein Netz-Abbruch nicht mehr
    const swapToBuffered = async (item: MediaItem) => {
      if (currentRef.current?.id !== item.id || engineRef.current !== "audio" || recoveringRef.current) return;
      if (!a.src.startsWith("http")) return; // spielt schon aus dem Gerät
      const { src, from } = await playableSrc(item.audioUrl!);
      if (from === "Internet" || currentRef.current?.id !== item.id || recoveringRef.current) return;
      // Länge vergleichen: Nur umschalten, wenn es dieselbe Datei ist (gleiche Werbung)
      const probe = new Audio();
      probe.preload = "metadata";
      const dur = await new Promise<number>((resolve) => {
        probe.onloadedmetadata = () => resolve(probe.duration);
        probe.onerror = () => resolve(NaN);
        probe.src = src;
      });
      probe.removeAttribute("src");
      const cur = a.duration;
      if (!isFinite(dur) || !isFinite(cur) || Math.abs(dur - cur) > 0.5) {
        log("info", "Vorgeladene Datei ist anders geschnitten – bleibt Ersatz für Abbrüche");
        return;
      }
      if (currentRef.current?.id !== item.id || recoveringRef.current || !a.src.startsWith("http")) return;
      const wasPlaying = !a.paused;
      const at = a.currentTime;
      recoveringRef.current = true;
      try {
        a.src = src;
        await new Promise<void>((resolve, reject) => {
          a.addEventListener(
            "loadedmetadata",
            () => {
              a.currentTime = at;
              resolve();
            },
            { once: true },
          );
          a.addEventListener("error", () => reject(new Error("Umschalten fehlgeschlagen")), { once: true });
        });
        if (wasPlaying) await a.play();
        recoveringRef.current = false;
        log("ok", `Spielt jetzt aus dem Gerät weiter (ab ${Math.round(at)} s)`);
      } catch (e) {
        log("error", `Umschalten: ${(e as Error).message}`);
        recoveringRef.current = false;
        // Dann die normale Wiederherstellung (die nimmt ebenfalls die vorgeladene Datei)
        if (wasPlaying && stillWanted(item)) {
          if (!retryCountRef.current) streakStartRef.current = Date.now();
          scheduleRetry(item, at);
        }
      }
    };
    swapRef.current = swapToBuffered;

    const onError = () => {
      if (engineRef.current !== "audio" || recoveringRef.current) return;
      const item = currentRef.current;
      const err = a.error;
      // Stelle merken; nach einem Sprung (Spulen) ist das die neue Stelle, auch wenn dort noch nichts lief
      const at = a.currentTime > 0 ? a.currentTime : goodPosRef.current;
      log("error", `Folge-Fehler ${err?.code ?? "?"}${err?.message ? ` (${err.message})` : ""} bei ${Math.round(at)} s`);
      if (!item?.audioUrl) {
        setError("Diese Folge lässt sich gerade nicht abspielen.");
        return;
      }
      if (retryCountRef.current === 0) streakStartRef.current = Date.now();
      scheduleRetry(item, at);
    };
    a.addEventListener("timeupdate", onTime);
    a.addEventListener("play", onPlay);
    a.addEventListener("pause", onPause);
    a.addEventListener("ended", onEnded);
    a.addEventListener("error", onError);
    return () => {
      a.pause();
      a.removeEventListener("timeupdate", onTime);
      a.removeEventListener("play", onPlay);
      a.removeEventListener("pause", onPause);
      a.removeEventListener("ended", onEnded);
      a.removeEventListener("error", onError);
      window.removeEventListener("online", resumeLater);
      document.removeEventListener("visibilitychange", onVisResume);
      window.clearInterval(watchdog);
    };
  }, []);

  // Spotify: Position regelmäßig abfragen
  useEffect(() => {
    if (!playing || engineRef.current !== "spotify") return;
    const t = setInterval(async () => {
      const p = spotifyRef.current.sdk();
      const s = p && (await p.getCurrentState());
      if (s) {
        setPosition(s.position / 1000);
        setDuration(s.duration / 1000);
      }
    }, 1000);
    return () => clearInterval(t);
  }, [playing]);

  // Zurück-Taste von Android schließt den Vollbild-Player
  useEffect(() => {
    const onPop = () => setExpanded(false);
    window.addEventListener("popstate", onPop);
    return () => window.removeEventListener("popstate", onPop);
  }, []);

  const open = useCallback(() => {
    if (isTabletLayout()) return;
    setExpanded((was) => {
      if (!was) window.history.pushState({ leocastPlayer: true }, "");
      return true;
    });
  }, []);

  const close = useCallback(() => {
    if (window.history.state?.leocastPlayer) window.history.back();
    else setExpanded(false);
  }, []);

  // Wiederherstellung abbrechen (jemand hat Pause gedrückt, Schlaf-Timer, andere Folge)
  const stopRecovery = useCallback(() => {
    pendingResumeRef.current = null;
    if (recoveringRef.current) {
      recoveringRef.current = false;
      setPlaying(false);
    }
    stopKeepAlive();
    setAppHold(false);
  }, []);

  const pauseAll = useCallback(() => {
    wantPlayRef.current = false;
    stopRecovery();
    audioRef.current?.pause();
    if (engineRef.current === "spotify") spotifyRef.current.sdk()?.pause();
  }, [stopRecovery]);

  const play = useCallback(
    async (item: MediaItem, moreItems: MediaItem[] = []) => {
      setError(null);
      retryCountRef.current = 0;
      streakStartRef.current = 0;
      stopRecovery();
      recoveringRef.current = false;
      goodPosRef.current = 0;
      lastDurRef.current = 0;
      startedRef.current = false;
      wantPlayRef.current = item.kind === "episode";
      currentRef.current = item;
      setCurrent(item);
      setMore(moreItems.filter((m) => m.id !== item.id).slice(0, 12));
      moreRef.current = moreItems;
      setList(moreItems);
      setPosition(0);
      setDuration(item.durationSec || 0);
      open();
      try {
        if (item.kind === "episode" && item.audioUrl) {
          if (engineRef.current === "spotify") spotifyRef.current.sdk()?.pause();
          engineRef.current = "audio";
          const a = audioRef.current!;
          a.volume = 1;
          const { src, from } = await playableSrc(item.audioUrl);
          a.src = src;
          log("info", `Folge startet (${from})`);
          const saved = getProgress(item.id);
          const source = item.podcastId ? podcastById(item.podcastId) : undefined;
          setStoryAt(null);
          setRelaxAt(null);
          const markers = getMarkers(item);
          const resumed = Boolean(saved && !saved.finished && saved.pos > 5);
          a.addEventListener(
            "loadedmetadata",
            async () => {
              const dur = isFinite(a.duration) ? a.duration : 0;
              // Ersatz ohne KI: eingefügte Werbung = tatsächliche Länge minus Länge laut Feed
              const extra = item.durationSec && dur ? dur - item.durationSec : 0;
              const feedOffset = extra > 5 && extra < 240 ? extra : 0;
              if (resumed && saved) a.currentTime = Math.max(0, saved.pos - 3);

              const m = await markers;
              if (currentRef.current?.id !== item.id) return;
              let shift = 0;
              if (m?.absolute && m.totalSec && dur) {
                // Auf diesem Gerät kann die Werbung anders lang sein als bei der Analyse
                const d = dur - m.totalSec;
                shift = Math.abs(d) > 2 && Math.abs(d) < 240 ? d : 0;
              } else if (m && !m.absolute) {
                shift = feedOffset;
              }
              const adEnd = m?.source === "ki" ? m.content + shift : feedOffset;
              const story = m?.story != null ? m.story + shift : null;
              const relax = m?.relax != null && story != null ? m.relax + shift : null;
              setStoryAt(story);
              setRelaxAt(relax);
              if (story != null) log("info", `Entspannung ab ${relax == null ? "–" : Math.round(relax)} s, Geschichte ab ${Math.round(story)} s (${m?.source})`);
              if (resumed) return;
              const pos = a.currentTime;
              // Werbung immer überspringen; danach je nach Einstellung der Eltern weiter springen
              const mode = item.podcastId ? getStartMode(item.podcastId) : "anfang";
              const target =
                mode === "geschichte" && story != null
                  ? story
                  : mode !== "anfang" && relax != null
                    ? relax
                    : mode === "entspannung" && story != null
                      ? story
                      : adEnd > 3 && source?.skipAds !== false
                        ? adEnd
                        : 0;
              if (target > pos + 2) {
                a.currentTime = target;
                log("ok", `Start bei ${Math.round(target)} s (${target === adEnd ? "nach der Werbung" : mode})`);
              }
            },
            { once: true },
          );
          await a.play();
          saveProgress(item, saved && !saved.finished ? saved.pos : 0, item.durationSec || 0);
          // Ganze Folge im Hintergrund vorladen und dann aus dem Gerät spielen: übersteht Netz-Abbrüche
          if (from === "Internet") {
            const url = item.audioUrl;
            prefetchEpisode(url, (m) => log("info", m)).then((ok) => {
              if (ok) swapRef.current(item);
            });
          }
        } else if (item.kind === "track" && item.uri) {
          setStoryAt(null);
          setRelaxAt(null);
          audioRef.current?.pause();
          engineRef.current = "spotify";
          const queue = musicContinuous()
            ? moreItems.filter((m) => m.kind === "track" && m.uri).map((m) => m.uri as string)
            : undefined;
          await spotifyRef.current.play(item.uri, queue && queue.includes(item.uri) ? queue : undefined);
        }
      } catch (e) {
        const msg = (e as Error).message;
        // Abspielen wurde von einer neuen Quelle abgelöst (Wiederherstellung läuft) oder vom Nutzer: kein Fehler
        if ((e as Error).name === "AbortError" || recoveringRef.current) {
          log("info", `Start abgelöst: ${msg}`);
          return;
        }
        setError(msg.includes("bereit") ? "Musik startet gleich – bitte noch einmal tippen." : "Das hat nicht geklappt.");
        log("error", `Abspielen: ${msg}`);
      }
    },
    [open, stopRecovery],
  );

  const skipTrack = useCallback(
    (dir: -1 | 1) => {
      const all = moreRef.current;
      const cur = currentRef.current;
      const idx = cur ? all.findIndex((m) => m.id === cur.id) : -1;
      // Zurück am Liedanfang: vorheriges Lied; nach den ersten Sekunden: Lied von vorn
      if (dir === -1 && positionRef.current > 4) {
        if (engineRef.current === "spotify") spotifyRef.current.sdk()?.seek(0);
        return;
      }
      const target = all[idx + dir];
      if (target) play(target, all);
    },
    [play],
  );

  // Podcast: Pause bzw. Weiter – eindeutig, damit Sperrbildschirm-Tasten nie das Gegenteil bewirken
  const pauseEpisode = useCallback(() => {
    const a = audioRef.current!;
    wantPlayRef.current = false;
    stopRecovery();
    setPlaying(false);
    a.pause();
  }, [stopRecovery]);

  const resumeEpisode = useCallback(() => {
    const a = audioRef.current!;
    const cur = currentRef.current;
    if (!cur) return;
    if (a.error || !a.src || pendingResumeRef.current) {
      // Nach einem Fehler: Folge an der letzten Stelle neu starten
      play(cur, moreRef.current);
      return;
    }
    wantPlayRef.current = true;
    a.play().catch((e) => {
      log("error", `Weiterspielen: ${(e as Error).message}`);
      play(cur, moreRef.current);
    });
  }, [play]);

  const toggle = useCallback(() => {
    if (engineRef.current === "audio") {
      const a = audioRef.current!;
      if (!a.paused || recoveringRef.current) pauseEpisode();
      else resumeEpisode();
    } else if (engineRef.current === "spotify") {
      const p = spotifyRef.current.sdk();
      if (!p) return;
      // Nach einer Neuverbindung ist im Player nichts geladen: dann das aktuelle Lied neu starten
      Promise.resolve(p.getCurrentState())
        .catch(() => null)
        .then((s: unknown) => {
          const cur = currentRef.current;
          if (s) p.togglePlay();
          else if (cur) play(cur, moreRef.current);
        });
    }
  }, [play, pauseEpisode, resumeEpisode]);

  const seekTo = useCallback(
    (sec: number) => {
      const d = durationRef.current;
      const s = Math.max(0, d ? Math.min(sec, d - 1) : sec);
      if (engineRef.current === "audio") audioRef.current!.currentTime = s;
      else if (engineRef.current === "spotify") spotifyRef.current.sdk()?.seek(Math.round(s * 1000));
      setPosition(s);
    },
    [],
  );

  const seekBy = useCallback((sec: number) => seekTo(positionRef.current + sec), [seekTo]);

  const skipToStory = useCallback(() => {
    if (storyAt != null) {
      seekTo(storyAt);
      log("info", "Zur Geschichte gesprungen");
    }
  }, [storyAt, seekTo]);

  const skipToRelax = useCallback(() => {
    if (relaxAt != null) {
      seekTo(relaxAt);
      log("info", "Zur Entspannung gesprungen");
    }
  }, [relaxAt, seekTo]);

  // Schlaf-Timer: nach X Minuten langsam leiser werden und anhalten
  const setSleep = useCallback((m: SleepMode) => {
    setSleepState(m);
    setSleepEndsAt(m === "end" ? null : Date.now() + m * 60 * 1000);
  }, []);

  useEffect(() => {
    if (!sleepEndsAt) return;
    const t = setInterval(async () => {
      const left = sleepEndsAt - Date.now();
      if (left > 10000) return;
      const vol = Math.max(0, left / 10000);
      if (engineRef.current === "audio" && audioRef.current) audioRef.current.volume = vol;
      if (engineRef.current === "spotify") spotifyRef.current.sdk()?.setVolume(vol * 0.8);
      if (left <= 0) {
        pauseAll();
        if (audioRef.current) audioRef.current.volume = 1;
        spotifyRef.current.sdk()?.setVolume(0.8);
        setSleepEndsAt(null);
        setSleepState("end");
        log("info", "Schlaf-Timer: Wiedergabe angehalten");
      }
    }, 500);
    return () => clearInterval(t);
  }, [sleepEndsAt, pauseAll]);

  // Sperrbildschirm und Kopfhörertasten
  useEffect(() => {
    if (!("mediaSession" in navigator) || !current) return;
    navigator.mediaSession.metadata = new MediaMetadata({
      title: current.title,
      artist: current.subtitle || "Leocast",
      artwork: current.image ? [{ src: current.image, sizes: "512x512" }] : [],
    });
    // Eindeutige Befehle: „Pause“ hält immer an, „Abspielen“ spielt immer (auch nach einem Abbruch)
    navigator.mediaSession.setActionHandler("play", () => {
      if (engineRef.current === "audio") resumeEpisode();
      else toggle();
    });
    navigator.mediaSession.setActionHandler("pause", () => {
      if (engineRef.current === "audio") pauseEpisode();
      else toggle();
    });
    navigator.mediaSession.setActionHandler("seekbackward", () => seekBy(-10));
    navigator.mediaSession.setActionHandler("seekforward", () => seekBy(30));
  }, [current, toggle, seekBy, pauseEpisode, resumeEpisode]);

  const retry = useCallback(() => {
    const cur = currentRef.current;
    if (cur) play(cur, moreRef.current);
  }, [play]);

  const value = useMemo<PlayerCtx>(
    () => ({
      current,
      more,
      playing,
      position,
      duration,
      expanded,
      open,
      close,
      play,
      toggle,
      seekBy,
      seekTo,
      sleep,
      setSleep,
      sleepEndsAt,
      spotifyReady: spotifyHook.ready,
      spotifyError: spotifyHook.error,
      error,
      list,
      skipTrack,
      storyAt,
      skipToStory,
      relaxAt,
      skipToRelax,
      retry,
    }),
    [current, more, playing, position, duration, expanded, open, close, play, toggle, seekBy, seekTo, sleep, setSleep, sleepEndsAt, spotifyHook.ready, spotifyHook.error, error, storyAt, skipToStory, relaxAt, skipToRelax, list, skipTrack, retry],
  );

  return <Ctx.Provider value={value}>{children}</Ctx.Provider>;
}
