// Stilles Audio, solange Leocast nach einem Abbruch auf das Internet wartet.
// So bleibt die Wiedergabe für Android „aktiv“: Der Player auf dem Sperrbildschirm verschwindet nicht,
// und Chrome friert die App im Hintergrund nicht ein (sonst kann sie nicht von selbst weiterspielen).

let el: HTMLAudioElement | null = null;
let url: string | null = null;

function silentWav(seconds = 10, rate = 8000): Blob {
  const n = seconds * rate;
  const buf = new ArrayBuffer(44 + n);
  const v = new DataView(buf);
  const str = (o: number, s: string) => [...s].forEach((c, i) => v.setUint8(o + i, c.charCodeAt(0)));
  str(0, "RIFF");
  v.setUint32(4, 36 + n, true);
  str(8, "WAVE");
  str(12, "fmt ");
  v.setUint32(16, 16, true);
  v.setUint16(20, 1, true); // PCM
  v.setUint16(22, 1, true); // mono
  v.setUint32(24, rate, true);
  v.setUint32(28, rate, true);
  v.setUint16(32, 1, true);
  v.setUint16(34, 8, true); // 8 Bit
  str(36, "data");
  v.setUint32(40, n, true);
  new Uint8Array(buf, 44).fill(128); // 128 = Stille bei 8 Bit
  return new Blob([buf], { type: "audio/wav" });
}

export function startKeepAlive() {
  if (typeof window === "undefined") return;
  if (!el) {
    url = URL.createObjectURL(silentWav());
    el = new Audio(url);
    el.loop = true;
  }
  if (el.paused) el.play().catch(() => {});
}

export function stopKeepAlive() {
  if (el && !el.paused) el.pause();
}
