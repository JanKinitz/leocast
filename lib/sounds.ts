"use client";

// Kleine Geräusche für die Figuren – direkt im Browser erzeugt (keine Audiodateien, kein Download).
// Leise und kurz. Läuft gerade eine Folge oder ein Lied, bleibt es still (nur die Bewegung).
import { isAppPlaying } from "./appState";

let ctx: AudioContext | null = null;
let input: AudioNode | null = null;
/** Eingang für fertig gemischte Tonspuren (Hall und Verdichtung sind schon drin): nur noch der Begrenzer */
let direct: AudioNode | null = null;
/** eigener Lautstärke-Regler je Antippen: ein neuer Ton blendet den vorigen schnell aus (kein Durcheinander) */
let bus: GainNode | null = null;
/** leichte Tonhöhen-Abweichung je Antippen, damit es nicht jedes Mal exakt gleich klingt */
let P = 1;

// Kette: Hochpass (Handylautsprecher können kein Tiefes) → trocken + etwas Raumhall → Kompressor → laut
function audio(): AudioContext | null {
  if (typeof window === "undefined") return null;
  const AC = window.AudioContext || (window as unknown as { webkitAudioContext?: typeof AudioContext }).webkitAudioContext;
  if (!AC) return null;
  if (!ctx) {
    ctx = new AC();
    const comp = ctx.createDynamicsCompressor();
    comp.threshold.value = -18;
    comp.ratio.value = 4;
    const master = ctx.createGain();
    master.gain.value = 1.6;
    // Begrenzer am Ende: nichts übersteuert, auch wenn mehrere Töne zusammenkommen
    const limit = ctx.createDynamicsCompressor();
    limit.threshold.value = -3;
    limit.knee.value = 0;
    limit.ratio.value = 20;
    limit.attack.value = 0.002;
    limit.release.value = 0.1;
    direct = limit;
    comp.connect(master).connect(limit).connect(ctx.destination);
    const hp = ctx.createBiquadFilter();
    hp.type = "highpass";
    hp.frequency.value = 110;
    hp.connect(comp);
    try {
      const verb = ctx.createConvolver();
      verb.buffer = roomImpulse(ctx, 1.1);
      const wet = ctx.createGain();
      wet.gain.value = 0.22;
      hp.connect(verb).connect(wet).connect(comp);
    } catch {
      /* ohne Hall */
    }
    input = hp;
  }
  return ctx;
}

/** künstlicher kleiner Raum: rauschender Nachklang, der schnell abklingt */
function roomImpulse(ac: AudioContext, sec: number) {
  const len = Math.floor(ac.sampleRate * sec);
  const buf = ac.createBuffer(2, len, ac.sampleRate);
  for (let ch = 0; ch < 2; ch++) {
    const d = buf.getChannelData(ch);
    for (let i = 0; i < len; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / len, 3.5);
  }
  return buf;
}

const dest = () => bus || input || ctx!.destination;

// Vokal-Klangfarben (zwei Formanten), damit „Ho“, „Buh“, „Quaak“ mehr nach Stimme klingen
const VOWELS = { a: [800, 1200], e: [500, 1900], i: [320, 2400], o: [480, 850], u: [330, 750] } as const;

type Tone = {
  type?: OscillatorType;
  from: number;
  to?: number;
  at?: number;
  dur: number;
  vol?: number;
  vibrato?: number;
  /** Einschwingzeit in Sekunden (Standard 0,02) */
  attack?: number;
  /** Klangfarbe: Bandpass/Tiefpass, z. B. für Vokale („Ho“, „Quaak“) */
  filter?: { type: BiquadFilterType; freq: number; q?: number };
  /** Stimme: Vokal-Formanten statt einfachem Filter */
  vowel?: keyof typeof VOWELS;
  /** schnelles Lauter/Leiser (Schnurren, Brummen), Schläge pro Sekunde */
  tremolo?: number;
  /** links (-1) … rechts (1); als Paar: wandert von … nach */
  pan?: number | [number, number];
  /** pendelt links-rechts, Schwingungen pro Sekunde */
  panLfo?: number;
};

function tones(list: Tone[]) {
  const ac = audio();
  if (!ac) return;
  const now = ac.currentTime + 0.02;
  for (const t of list) {
    const start = now + (t.at || 0);
    const end = start + t.dur;
    const type = t.type || "sine";
    // Säge und Rechteck klingen mit zwei leicht verstimmten Oszillatoren voller (wie ein kleiner Chor)
    const detunes = type === "sawtooth" || type === "square" ? [-9, 9] : [0];
    const gain = ac.createGain();
    const v = ((t.vol ?? 1) * 0.45) / Math.sqrt(detunes.length);
    const atk = t.attack ?? 0.02;
    gain.gain.setValueAtTime(0.0001, start);
    gain.gain.exponentialRampToValueAtTime(v, start + atk);
    gain.gain.exponentialRampToValueAtTime(0.0001, end);

    const mix = ac.createGain();
    for (const dt of detunes) {
      const osc = ac.createOscillator();
      osc.type = type;
      osc.detune.value = dt;
      osc.frequency.setValueAtTime(t.from * P, start);
      if (t.to) osc.frequency.exponentialRampToValueAtTime(t.to * P, end);
      if (t.vibrato) {
        const lfo = ac.createOscillator();
        const depth = ac.createGain();
        lfo.frequency.value = 6;
        depth.gain.value = t.vibrato * P;
        lfo.connect(depth).connect(osc.frequency);
        lfo.start(start);
        lfo.stop(end);
      }
      osc.connect(mix);
      osc.start(start);
      osc.stop(end + 0.05);
    }

    let node: AudioNode = mix;
    if (t.vowel) {
      const sum = ac.createGain();
      VOWELS[t.vowel].forEach((f, i) => {
        const bp = ac.createBiquadFilter();
        bp.type = "bandpass";
        bp.frequency.value = f * Math.sqrt(P);
        bp.Q.value = 5;
        const g = ac.createGain();
        g.gain.value = i ? 1.4 : 2.2;
        node.connect(bp).connect(g).connect(sum);
      });
      node = sum;
    } else if (t.filter) {
      const f = ac.createBiquadFilter();
      f.type = t.filter.type;
      f.frequency.value = t.filter.freq;
      f.Q.value = t.filter.q ?? 4;
      node.connect(f);
      node = f;
    }
    if (t.tremolo) {
      const trem = ac.createGain();
      const lfo = ac.createOscillator();
      const depth = ac.createGain();
      lfo.frequency.value = t.tremolo;
      depth.gain.value = 0.5;
      trem.gain.value = 0.5;
      lfo.connect(depth).connect(trem.gain);
      lfo.start(start);
      lfo.stop(end + 0.05);
      node.connect(trem);
      node = trem;
    }
    node.connect(gain);
    node = gain;
    if ((t.pan !== undefined || t.panLfo) && typeof ac.createStereoPanner === "function") {
      const pn = ac.createStereoPanner();
      if (Array.isArray(t.pan)) {
        pn.pan.setValueAtTime(t.pan[0], start);
        pn.pan.linearRampToValueAtTime(t.pan[1], end);
      } else if (t.pan !== undefined) pn.pan.value = t.pan;
      if (t.panLfo) {
        const lfo = ac.createOscillator();
        const depth = ac.createGain();
        lfo.frequency.value = t.panLfo;
        depth.gain.value = 0.8;
        lfo.connect(depth).connect(pn.pan);
        lfo.start(start);
        lfo.stop(end + 0.05);
      }
      node.connect(pn);
      node = pn;
    }
    node.connect(dest());
  }
}

/** Glöckchen/Glas: mehrere unharmonische Teiltöne, die unterschiedlich schnell verklingen */
function bell(freq: number, at = 0, vol = 1, dur = 0.9, pan = 0) {
  tones([
    { from: freq, at, dur, vol: 0.5 * vol, attack: 0.004, pan },
    { from: freq * 2.76, at, dur: dur * 0.55, vol: 0.22 * vol, attack: 0.003, pan },
    { from: freq * 5.4, at, dur: dur * 0.3, vol: 0.12 * vol, attack: 0.002, pan },
    { type: "triangle", from: freq * 2, at, dur: dur * 0.4, vol: 0.1 * vol, attack: 0.003, pan },
  ]);
}

function noise(dur: number, freq: number, at = 0, vol = 1, type: BiquadFilterType = "bandpass", toFreq?: number, pan = 0) {
  const ac = audio();
  if (!ac) return;
  const buffer = ac.createBuffer(1, Math.floor(ac.sampleRate * dur), ac.sampleRate);
  const data = buffer.getChannelData(0);
  for (let i = 0; i < data.length; i++) data[i] = Math.random() * 2 - 1;
  const src = ac.createBufferSource();
  src.buffer = buffer;
  const filter = ac.createBiquadFilter();
  filter.type = type;
  const start = ac.currentTime + 0.02 + at;
  filter.frequency.setValueAtTime(freq * P, start);
  if (toFreq) filter.frequency.exponentialRampToValueAtTime(toFreq * P, start + dur);
  const gain = ac.createGain();
  gain.gain.setValueAtTime(0.0001, start);
  gain.gain.exponentialRampToValueAtTime(0.5 * vol, start + 0.01);
  gain.gain.exponentialRampToValueAtTime(0.0001, start + dur);
  let node: AudioNode = src.connect(filter).connect(gain);
  if (pan && typeof ac.createStereoPanner === "function") {
    const pn = ac.createStereoPanner();
    pn.pan.value = pan;
    node = node.connect(pn);
  }
  node.connect(dest());
  src.start(start);
}

const seq = (n: number, step: number, f: (i: number, at: number) => void) => {
  for (let i = 0; i < n; i++) f(i, i * step);
};

export const SOUNDS = {
  // Ersatz, solange die Tonspur einer Figur noch lädt: zwei leise, tiefe Glöckchen
  gentle: () => {
    bell(523, 0, 0.22, 0.9);
    bell(784, 0.18, 0.18, 0.9);
  },
  // Gespenst: „Huuuu-huu“, schaurig mit Zittern, wandert durch den Raum, am Ende „Buh!“
  ghost: () => {
    tones([
      { from: 520, to: 330, dur: 1.1, vibrato: 22, vol: 0.8, attack: 0.25, pan: [-0.6, 0.6] },
      { type: "triangle", from: 780, to: 495, dur: 1.1, vibrato: 30, vol: 0.15, attack: 0.25, pan: [-0.6, 0.6] },
      { from: 440, to: 280, at: 1.0, dur: 0.8, vibrato: 22, vol: 0.6, attack: 0.15, pan: [0.6, 0] },
      { type: "sawtooth", from: 240, to: 170, at: 1.7, dur: 0.4, vol: 1.1, vowel: "u", attack: 0.01 },
    ]);
    noise(0.12, 900, 1.68, 0.8, "bandpass");
  },
  // Kürbis: „He-he-he“-Kichern
  pumpkin: () =>
    seq(6, 0.21, (i, at) => {
      tones([{ type: "sawtooth", from: 520 - i * 25, to: 430 - i * 25, at, dur: 0.15, vol: 0.55, vowel: "e", attack: 0.008 }]);
      noise(0.04, 3500, at, 0.5, "highpass");
    }),
  // Nikolaus: „Ho! Ho! Ho!“ mit tiefer Stimme, dann Schlittenglöckchen
  santa: () => {
    seq(3, 0.42, (i, at) => {
      noise(0.06, 1200, at, 0.6, "bandpass");
      tones([{ type: "sawtooth", from: 200 - i * 8, to: 160 - i * 8, at, dur: 0.32, vol: 1.6, vowel: "o", attack: 0.03, vibrato: 3 }]);
    });
    seq(8, 0.09, (i, at) => bell([1568, 1760, 2093, 1760][i % 4], 1.35 + at, 0.6, 0.6, (i % 2 ? 0.4 : -0.4)));
  },
  // Stern: glitzernde Glöckchen-Tonleiter nach oben, Funken springen links und rechts
  sparkle: () => seq(10, 0.1, (i, at) => bell(880 * Math.pow(2, i / 5), at, 0.9, 0.7, ((i % 3) - 1) * 0.6)),
  // Rakete: drei Countdown-Piepser, Triebwerk, Pfeifen, Knall
  rocket: () => {
    seq(3, 0.25, (i, at) => tones([{ type: "square", from: i === 2 ? 1320 : 880, at, dur: 0.12, vol: 0.4, attack: 0.005 }]));
    noise(1.3, 300, 0.75, 1.6, "lowpass", 2500);
    noise(0.9, 120, 0.75, 1.0, "lowpass", 400);
    tones([{ from: 500, to: 2600, at: 0.9, dur: 0.9, vol: 0.45 }]);
    noise(0.5, 1500, 1.85, 2);
    seq(6, 0.07, (i, at) => bell(1200 + i * 180, 1.9 + at, 0.5, 0.35, ((i % 3) - 1) * 0.7));
  },
  // Schneemann: „Brrrr“ (zittert vor Kälte) und Eiszapfen-Klingeln
  snowman: () => {
    tones([{ type: "sawtooth", from: 300, to: 260, dur: 0.9, vol: 0.9, tremolo: 28, vowel: "u" }]);
    noise(0.9, 4000, 0, 0.25, "highpass");
    seq(5, 0.15, (i, at) => bell([1319, 1568, 1976, 2349, 2637][i], 1.0 + at, 0.8, 0.8, (i - 2) * 0.25));
  },
  // Clown: Hup-Hup, Flötenpfiff hoch und runter
  clown: () => {
    tones([
      { type: "square", from: 440, dur: 0.16, vol: 0.55, filter: { type: "bandpass", freq: 900, q: 2 }, attack: 0.005 },
      { type: "square", from: 440, at: 0.22, dur: 0.22, vol: 0.55, filter: { type: "bandpass", freq: 900, q: 2 }, attack: 0.005 },
      { from: 400, to: 1600, at: 0.6, dur: 0.6, vol: 0.5, vibrato: 10, pan: [-0.5, 0.5] },
      { from: 1600, to: 500, at: 1.25, dur: 0.6, vol: 0.5, vibrato: 10, pan: [0.5, -0.5] },
    ]);
  },
  // Hase: drei Hopser-„Boing“ von links nach rechts
  bunny: () =>
    seq(3, 0.5, (i, at) => {
      tones([{ type: "triangle", from: 330 + i * 60, to: 900 + i * 120, at, dur: 0.3, vibrato: 30, vol: 0.95, attack: 0.005, pan: (i - 1) * 0.5 }]);
      noise(0.05, 600, at + 0.28, 0.7, "lowpass", undefined, (i - 1) * 0.5);
    }),
  // Biene: Summen, das im Kreis fliegt (links–rechts) und näher kommt
  bee: () =>
    tones([
      { type: "sawtooth", from: 230, to: 290, dur: 2.3, vibrato: 18, vol: 2, tremolo: 6, filter: { type: "bandpass", freq: 700, q: 1.5 }, attack: 0.2, panLfo: 0.42 },
    ]),
  // Sonne: warmer Akkord, der aufgeht, mit Glitzer obendrauf
  sun: () => {
    seq(4, 0.18, (i, at) => tones([{ from: [523, 659, 784, 1047][i], at, dur: 1.4 - at, vol: 0.4, attack: 0.08 }, { type: "triangle", from: [523, 659, 784, 1047][i] * 2, at, dur: 0.6, vol: 0.15, attack: 0.08 }]));
    seq(4, 0.12, (i, at) => bell(2093 * Math.pow(2, i / 4), 0.8 + at, 0.4, 0.6, i % 2 ? 0.5 : -0.5));
  },
  // Eis: Schlürfen, „Mmmh“, Plopp
  icecream: () => {
    noise(0.6, 500, 0, 1.4, "bandpass", 3000);
    tones([{ type: "sawtooth", from: 240, to: 300, at: 0.7, dur: 0.8, vol: 0.8, vowel: "u", attack: 0.08 }]);
    tones([{ type: "triangle", from: 600, to: 1300, at: 1.6, dur: 0.1, attack: 0.003 }, { from: 900, to: 400, at: 1.72, dur: 0.14, attack: 0.003 }]);
  },
  // Igel: schnüffeln, rollen, quieken
  hedgehog: () => {
    seq(3, 0.2, (_i, at) => noise(0.12, 2400, at, 1.6));
    noise(1.1, 250, 0.65, 1.4, "lowpass");
    tones([{ type: "triangle", from: 1000, to: 1700, at: 1.9, dur: 0.15, vol: 0.6 }, { type: "triangle", from: 1100, to: 1800, at: 2.1, dur: 0.15, vol: 0.6 }]);
  },
  // Wuschel: „Bwoing“ und lautes „Hihihi“
  monster: () => {
    tones([{ type: "triangle", from: 200, to: 700, dur: 0.5, vibrato: 40, vol: 0.8, attack: 0.005 }]);
    seq(8, 0.12, (i, at) => {
      tones([{ type: "sawtooth", from: 620 + (i % 2) * 90, to: 520, at: 0.7 + at, dur: 0.09, vol: 0.8, vowel: "i", attack: 0.006 }]);
      noise(0.035, 4000, 0.7 + at, 0.4, "highpass");
    });
  },
  // Frosch: „Quaak – quaak“ und Zungen-Schnalzen
  frog: () => {
    seq(2, 0.45, (_i, at) => tones([{ type: "sawtooth", from: 260, to: 190, at, dur: 0.32, vol: 1.4, tremolo: 35, vowel: "a" }]));
    tones([{ type: "triangle", from: 300, to: 1500, at: 1.0, dur: 0.12, vol: 0.6 }]);
    noise(0.08, 3000, 1.15, 1.5);
  },
  // Eule: „Huu-hu-huuu“ mit Flügelschlagen
  owl: () => {
    tones([
      { from: 410, to: 380, dur: 0.45, vol: 0.9, vibrato: 4, filter: { type: "lowpass", freq: 1200 }, attack: 0.06 },
      { from: 400, to: 370, at: 0.6, dur: 0.18, vol: 0.8, filter: { type: "lowpass", freq: 1200 }, attack: 0.03 },
      { from: 420, to: 360, at: 0.85, dur: 0.7, vol: 0.9, vibrato: 5, filter: { type: "lowpass", freq: 1200 }, attack: 0.06 },
    ]);
    noise(1.3, 1500, 0, 0.12, "bandpass");
    seq(8, 0.12, (i, at) => noise(0.08, 700, 1.6 + at, 1.6, "bandpass", 300, i % 2 ? 0.3 : -0.3));
  },
  // Roboter: Piep-Melodie und Surren
  robot: () => {
    seq(6, 0.13, (i, at) => tones([{ type: "square", from: [880, 1320, 660, 990, 1760, 1175][i], at, dur: 0.1, vol: 0.4, attack: 0.004, pan: ((i % 3) - 1) * 0.4 }]));
    tones([{ type: "square", from: 300, to: 900, at: 0.9, dur: 0.6, vol: 0.25, filter: { type: "lowpass", freq: 1500 } }]);
    tones([{ type: "square", from: 900, to: 300, at: 1.55, dur: 0.5, vol: 0.25, filter: { type: "lowpass", freq: 1500 } }]);
  },
  // Dino: zwei Stampfer, dann Brüllen
  dino: () => {
    noise(0.3, 160, 0, 2.6, "lowpass", 60, -0.3);
    noise(0.3, 160, 0.6, 2.6, "lowpass", 60, 0.3);
    noise(1.1, 500, 1.2, 1.8, "bandpass", 300);
    tones([{ type: "sawtooth", from: 300, to: 160, at: 1.2, dur: 1.1, vol: 1.3, tremolo: 22, vowel: "a", attack: 0.08, vibrato: 8 }]);
  },
  // Krake: blubbernde Blasen von überall
  octopus: () =>
    seq(12, 0.15, (i, at) => tones([{ from: 500 + (i % 4) * 120, to: 1100 + (i % 3) * 200, at, dur: 0.1, vol: 0.7, attack: 0.005, pan: Math.sin(i * 2.1) * 0.7 }])),
};

export type SoundName = keyof typeof SOUNDS;

/** Tonspur zu einem Blender-Film laden; geht schon vor dem ersten Antippen */
export async function loadTrack(src: string): Promise<AudioBuffer> {
  const r = await fetch(src);
  if (!r.ok) throw new Error(`Ton ${src}: ${r.status}`);
  return new OfflineAudioContext(2, 1, 48000).decodeAudioData(await r.arrayBuffer());
}

/** Geräusch abspielen; mit track die passend zum Film gemischte Tonspur statt des erzeugten Tons */
export function playSound(name: SoundName, track?: AudioBuffer) {
  if (isAppPlaying()) return;
  const tapped = performance.now();
  const ac = audio();
  if (!ac) return;
  const go = () => {
    try {
      // vorigen Ton weich ausblenden, neuen eigenen Regler anlegen
      const t0 = ac.currentTime;
      if (bus) {
        bus.gain.setTargetAtTime(0, t0, 0.04);
        const old = bus;
        setTimeout(() => old.disconnect(), 400);
      }
      bus = ac.createGain();
      bus.connect((track ? direct : input) || ac.destination);
      if (track) {
        const src = ac.createBufferSource();
        src.buffer = track;
        bus.gain.value = 0.2; // bewusst leise: Kinderzimmer am Abend
        src.connect(bus);
        // Startet Android den Ton verspätet, springt er zur Stelle, an der der Film gerade ist
        const late = (performance.now() - tapped) / 1000;
        src.start(0, late > 0.06 ? late : 0);
        return;
      }
      P = 0.96 + Math.random() * 0.08;
      SOUNDS[name]();
    } catch {
      /* kein Ton – egal */
    }
  };
  // Erst spielen, wenn der Ton-Kanal wirklich läuft (Android startet ihn erst nach dem Antippen)
  if (ac.state === "running") go();
  else ac.resume().then(go).catch(() => {});
}
