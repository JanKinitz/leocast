// Kleiner gemeinsamer Zustand außerhalb von React: läuft gerade etwas?
// Wird genutzt, um Updates erst dann neu zu laden, wenn nichts abgespielt wird.
let playing = false;
const listeners = new Set<() => void>();

export function setAppPlaying(value: boolean) {
  playing = value;
  listeners.forEach((l) => l());
}

// Folge hängt gerade oder wartet auf das Internet: dann auch nicht neu laden (sonst wäre die Stelle weg)
let hold = false;
export function setAppHold(value: boolean) {
  if (hold === value) return;
  hold = value;
  listeners.forEach((l) => l());
}

export function isAppPlaying() {
  return playing || hold;
}

export function onAppPlayingChange(fn: () => void) {
  listeners.add(fn);
  return () => {
    listeners.delete(fn);
  };
}
