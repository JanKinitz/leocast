"use client";

// Figuren aus Blender: freigestellte Filme (VP9 mit durchsichtigem Hintergrund) statt Echtzeit-3D.
// Je Figur gibt es eine Ruhe-Schleife und eine Antipp-Bewegung; beide beginnen und enden in derselben Haltung.
// Quelle: Ordner blender/ (Python-Skripte), Ergebnis: public/figuren3d/
import type { FigureScene } from "@/lib/figures3d";
import { loadTrack } from "@/lib/sounds";

/** Figuren mit Blender-Film (seit 22.12.2026 alle); fehlt eine hier, läuft sie in three.js */
export const FILM_FIGURES = new Set([
  "gespenst", "kuerbis", "nikolaus", "stern", "rakete", "schneemann", "clown", "hase", "biene",
  "sonne", "eis", "igel", "wuschel", "frosch", "eule", "roboter", "dino", "krake",
  "mond", "faultier", "einhorn", "katze", "schnecke", "wolke", "lebkuchen", "pinguin", "kaefer", "buntstift", "laterne",
]);

const FADE = 90; // Millisekunden Überblendung zwischen Ruhe und Antippen
const blobs = new Map<string, Promise<string>>();
const tracks = new Map<string, AudioBuffer>();

/** Film ganz laden (klappt so auch offline aus dem Speicher des Service Workers) */
function load(src: string) {
  let p = blobs.get(src);
  if (!p) {
    p = fetch(src).then(async (r) => {
      if (!r.ok) throw new Error(`Figur ${src}: ${r.status}`);
      return URL.createObjectURL(await r.blob());
    });
    blobs.set(src, p);
    p.catch(() => blobs.delete(src));
  }
  return p;
}

function film(host: HTMLElement, url: string, loop: boolean) {
  const v = document.createElement("video");
  v.className = "figure-film";
  v.muted = true; // Filme haben keine Tonspur; stumm, damit sie Podcast und Musik nie stören
  v.defaultMuted = true;
  v.playsInline = true;
  v.loop = loop;
  v.preload = "auto";
  v.disableRemotePlayback = true;
  v.src = url;
  host.appendChild(v);
  return v;
}

function firstFrame(v: HTMLVideoElement) {
  return new Promise<void>((ok, fail) => {
    if (v.readyState >= 2) return ok();
    const timer = setTimeout(() => fail(new Error("Figur lädt nicht")), 30000);
    v.addEventListener("loadeddata", () => (clearTimeout(timer), ok()), { once: true });
    v.addEventListener("error", () => (clearTimeout(timer), fail(new Error("Figur nicht abspielbar"))), { once: true });
  });
}

export async function createFilmScene(host: HTMLElement, id: string): Promise<FigureScene> {
  // Durchsichtige VP9-Filme kann nur Chrome/Firefox; sonst übernimmt die three.js-Figur
  if (!document.createElement("video").canPlayType('video/webm; codecs="vp9"') || /^((?!chrome|android).)*safari/i.test(navigator.userAgent)) {
    throw new Error("kein VP9 mit Transparenz");
  }
  const [a, b] = await Promise.all([load(`/figuren3d/${id}-idle.webm`), load(`/figuren3d/${id}-tap.webm`)]);
  const idle = film(host, a, true);
  const tap = film(host, b, false);
  try {
    await Promise.all([firstFrame(idle), firstFrame(tap)]);
  } catch (e) {
    idle.remove();
    tap.remove();
    throw e;
  }
  let running = false;
  let tapping = false;
  const play = (v: HTMLVideoElement) => void v.play().catch(() => {}); // Autoplay gesperrt: Standbild bleibt

  const showIdle = () => {
    tapping = false;
    idle.currentTime = 0;
    if (running) play(idle);
    idle.style.opacity = "1";
    tap.style.opacity = "0";
  };
  tap.addEventListener("ended", showIdle);
  idle.style.transition = tap.style.transition = `opacity ${FADE}ms linear`;
  idle.style.opacity = "1";
  tap.style.opacity = "0";

  const scene: FigureScene = {
    track: tracks.get(id),
    tap() {
      // Nochmal tippen startet die Bewegung von vorn
      tapping = true;
      tap.currentTime = 0;
      play(tap);
      tap.style.opacity = "1";
      idle.style.opacity = "0";
      setTimeout(() => tapping && idle.pause(), FADE + 30); // unsichtbar: Akku schonen
    },
    start() {
      if (running) return;
      running = true;
      if (tapping) play(tap);
      else play(idle);
    },
    stop() {
      running = false;
      idle.pause();
      tap.pause();
    },
    dispose() {
      running = false;
      for (const v of [idle, tap]) {
        v.pause();
        v.removeAttribute("src");
        v.load();
        v.remove();
      }
    },
  };
  // Tonspur nachladen; bis sie da ist (oder falls sie fehlt), klingt das einfache Geräusch
  if (!scene.track) {
    loadTrack(`/figuren3d/${id}.mp3`)
      .then((t) => {
        tracks.set(id, t);
        scene.track = t;
      })
      .catch(() => {});
  }
  return scene;
}
