// Wochenplan der Figuren: jeden Montag kommen zwei neue, keine bleibt aus der Vorwoche stehen.
// Der Plan wird ab einer festen Startwoche Woche für Woche weitergerechnet. So zeigen alle Geräte dasselbe.

export type Season = {
  /** Zeitraum im Jahr als MMTT; darf über den Jahreswechsel gehen */
  range?: [number, number];
  /** Festtag als MMTT: In dieser Woche ist die Figur sicher dabei */
  day?: number;
  /** Zeitraum in Tagen vor und nach Ostersonntag (Fasching: Rosenmontag = -48) */
  easter?: { from: number; to: number; day: number };
};
export type Planned = {
  id: string;
  season?: Season;
  /** Neue Figur: Montag, ab dem sie mitspielt ("2027-01-11"). Sonst würde sich der schon gelaufene Plan ändern */
  since?: string;
};

const DAY = 86400000;
/** Montag, 21.12.2026 – mit diesen beiden begann der Plan */
const START = Date.UTC(2026, 11, 21) / DAY;
const START_PAIR = ["stern", "schneemann"];

/** Ostersonntag als Tageszahl (gregorianische Osterformel) */
export function easterDay(year: number) {
  const a = year % 19, b = Math.floor(year / 100), c = year % 100;
  const h = (19 * a + b - Math.floor(b / 4) - Math.floor((b - Math.floor((b + 8) / 25) + 1) / 3) + 15) % 30;
  const l = (32 + 2 * (b % 4) + 2 * Math.floor(c / 4) - h - (c % 4)) % 7;
  const m = Math.floor((a + 11 * h + 22 * l) / 451);
  const n = h + l - 7 * m + 114;
  return Date.UTC(year, Math.floor(n / 31) - 1, (n % 31) + 1) / DAY;
}

/** Montag der Woche als Tageszahl, nach der Uhr des Geräts */
export function mondayOf(date: Date) {
  const day = Date.UTC(date.getFullYear(), date.getMonth(), date.getDate()) / DAY;
  return day - ((((day + 3) % 7) + 7) % 7);
}

const yearOf = (day: number) => new Date(day * DAY).getUTCFullYear();
const mmdd = (day: number) => {
  const d = new Date(day * DAY);
  return (d.getUTCMonth() + 1) * 100 + d.getUTCDate();
};

function isDay(s: Season, day: number) {
  if (s.easter) return day === easterDay(yearOf(day)) + s.easter.day;
  return s.day === mmdd(day);
}

function inSeason(s: Season, day: number) {
  if (s.easter) {
    const e = easterDay(yearOf(day));
    return day >= e + s.easter.from && day <= e + s.easter.to;
  }
  if (!s.range) return isDay(s, day);
  const [from, to] = s.range, t = mmdd(day);
  return from <= to ? t >= from && t <= to : t >= from || t <= to;
}

const days = (monday: number) => [0, 1, 2, 3, 4, 5, 6].map((i) => monday + i);
const hasFeast = (f: Planned, monday: number) => !!f.season && days(monday).some((d) => isDay(f.season!, d));
/** Passt in die Woche: mindestens vier Tage in der Saison, oder das Fest liegt darin */
const fits = (f: Planned, monday: number) =>
  (!f.since || monday >= Date.parse(f.since) / DAY) &&
  (!f.season || hasFeast(f, monday) || days(monday).filter((d) => inSeason(f.season!, d)).length >= 4);

/** Saisonfiguren kommen frühestens nach drei Wochen wieder */
const SEASON_GAP = 3;

const known = new Map<number, [string, string]>();

export function pairForMonday(figures: Planned[], monday: number): [string, string] {
  let pair = known.get(monday);
  if (!pair) known.set(monday, (pair = plan(figures, monday)));
  return pair;
}

function plan(figures: Planned[], monday: number): [string, string] {
  const last = new Map<string, number>();
  let pair = START_PAIR.filter((id) => figures.some((f) => f.id === id));
  pair.forEach((id) => last.set(id, START));
  // höchstens 20 Jahre vorausrechnen (falsch gestellte Uhr)
  const end = Math.min(monday, START + 7 * 52 * 20);
  for (let m = START + 7; m <= end; m += 7) {
    const age = (f: Planned) => (last.has(f.id) ? (m - last.get(f.id)!) / 7 : (f.since ? 2000 : 1000) - figures.indexOf(f)); // neue Figuren zuerst
    const free = figures.filter((f) => !pair.includes(f.id) && fits(f, m));
    const next: Planned[] = free.filter((f) => hasFeast(f, m)).slice(0, 2);
    // Wer nächste Woche sein Fest hat, wartet bis dahin
    const rest = free.filter((f) => !next.includes(f) && !hasFeast(f, m + 7)).sort((a, b) => age(b) - age(a));
    if (!next.length) {
      const s = rest.find((f) => f.season && age(f) >= SEASON_GAP);
      if (s) next.push(s);
    }
    // Zweiter Platz: wer am längsten nicht da war, möglichst eine Figur fürs ganze Jahr
    for (const f of [...rest.filter((f) => !f.season), ...rest.filter((f) => f.season)]) {
      if (next.length < 2 && !next.includes(f)) next.push(f);
    }
    pair = next.map((f) => f.id);
    pair.forEach((id) => last.set(id, m));
  }
  return pair as [string, string];
}
