"""Tonspuren zu den Antipp-Filmen, Schlag auf Schlag zu den Bewegungskurven in stern.py, schneemann.py und wuschel.py.
Alles ist berechnet (keine Aufnahmen): Stimmen aus Stimmlippen-Impulsen, Hauch und wandernden Formanten.
Aufruf: python toene.py  →  ../public/figuren3d/<figur>.mp3"""
import os
import subprocess
import numpy as np
from scipy.signal import butter, fftconvolve, lfilter, sosfilt

SR = 48000
rng = np.random.default_rng(11)
HERE = os.path.dirname(os.path.abspath(__file__))


def ts(d):
    return np.arange(int(d * SR)) / SR


def env(d, pts):
    """Hüllkurve durch Stützpunkte (Zeit, Wert), weich verbunden"""
    x, y = zip(*pts)
    t = ts(d)
    i = np.clip(np.searchsorted(x, t, "right") - 1, 0, len(x) - 2)
    x, y = np.array(x, float), np.array(y, float)
    k = np.clip((t - x[i]) / np.maximum(x[i + 1] - x[i], 1e-6), 0, 1)
    k = k * k * (3 - 2 * k)
    return y[i] + (y[i + 1] - y[i]) * k


def filt(x, kind, f, order=2):
    return sosfilt(butter(order, np.array(f) / (SR / 2), kind, output="sos"), x)


def noise(d):
    return rng.standard_normal(int(d * SR))


class Track:
    def __init__(self, d):
        self.L, self.R = np.zeros(int(d * SR)), np.zeros(int(d * SR))

    def add(self, x, at, vol=1.0, pan=0.0):
        """pan: -1 links … 1 rechts, Zahl oder Kurve"""
        i = int(at * SR)
        x = x[: len(self.L) - i]
        a = (np.broadcast_to(pan, (len(x),)) if np.ndim(pan) == 0 else np.asarray(pan)[: len(x)]) * 0.7
        self.L[i:i + len(x)] += x * vol * np.cos((a + 1) * np.pi / 4)
        self.R[i:i + len(x)] += x * vol * np.sin((a + 1) * np.pi / 4)

    def save(self, name, wet=0.22):
        n = int(0.7 * SR)
        out = []
        for ch in (self.L, self.R):
            ir = rng.standard_normal(n) * np.exp(-np.arange(n) / SR / 0.13)
            ir = filt(ir, "bandpass", (350, 6500))
            ir[: int(0.008 * SR)] = 0
            ir /= np.sqrt((ir ** 2).sum())
            out.append(ch + wet * fftconvolve(ch, ir)[: len(ch)])
        y = filt(filt(np.stack(out), "highpass", 130), "lowpass", 5200, 1)
        # sanft verdichten: Leises kommt auf dem Handy an, Lautes springt nicht heraus
        lev = np.sqrt(np.maximum(lfilter([1 - 0.9992], [1, -0.9992], (y ** 2).mean(0)), 1e-9))
        ref = np.percentile(lev, 92)
        y = y / np.maximum(lev / ref, 0.25) ** 0.25
        y = np.tanh(y / np.abs(y).max() * 1.2)
        # alle Figuren gleich laut: die lautesten 1,2 Sekunden liegen bei -12 dB, Spitzen werden weich begrenzt
        w = np.sort((y[:, : y.shape[1] // 4800 * 4800].reshape(2, -1, 4800) ** 2).mean((0, 2)))[::-1][:12].mean()
        y *= 10 ** (-12 / 20) / np.sqrt(w)
        y = np.where(np.abs(y) > 0.7, np.sign(y) * (0.7 + 0.22 * np.tanh((np.abs(y) - 0.7) / 0.22)), y)
        k = int(0.5 * SR)
        y[:, -k:] *= np.linspace(1, 0, k) ** 2
        os.makedirs("/tmp/toene", exist_ok=True)
        wav = f"/tmp/toene/{name}.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", wav], input=y.T.astype("<f4").tobytes(), check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-c:a", "libmp3lame", "-b:a", "112k", f"{HERE}/../public/figuren3d/{name}.mp3"], check=True)
        print(name, "Dauer", round(y.shape[1] / SR, 2), "Pegel", round(20 * np.log10(np.sqrt((y ** 2).mean())), 1), "dB")


# ---------------------------------------------------------------- Stimme
FORM = {  # Kinderstimme: Formanten höher als bei Erwachsenen
    "a": (980, 1600, 3300, 4500), "e": (600, 2500, 3500, 4700), "i": (400, 3000, 3800, 4900),
    "o": (620, 1080, 3200, 4300), "u": (430, 1000, 3000, 4200), "m": (300, 1150, 2700, 4000), "y": (400, 2300, 3200, 4500),
}
BW, GAIN = (110, 150, 230, 320), (1.0, 0.75, 0.38, 0.2)


def voice(d, f0, vowels, amp, breath=0.08, size=1.0, vib=0.012, rough=0.0):
    """f0/amp: Kurven [(t, Wert)…], vowels: [(t, Laut)…] mit weichem Übergang; size > 1 = größere Figur, tiefer im Klang"""
    n = int(d * SR)
    t = ts(d)
    f = env(d, f0) * (1 + vib * np.sin(2 * np.pi * 5.8 * t) * np.clip(t * 5, 0, 1))
    wob = filt(rng.standard_normal(n + SR), "lowpass", 22)[SR:]
    f = f * (1 + 0.010 * wob / (wob.std() + 1e-9))
    if rough:
        f = f * (1 + rough * np.sin(2 * np.pi * 31 * t))
    ph = np.cumsum(f) / SR
    # Obertöne mit fallender Stärke, nie über der halben Abtastrate (kein Klirren)
    src = np.zeros(n)
    for h in range(1, 40):
        ok = np.clip((15000 - h * f) / 3000, 0, 1)
        if not ok.any():
            break
        src += ok * np.sin(2 * np.pi * h * ph + 0.35 * h) / h ** 1.15
    a = env(d, amp)
    x = src * a
    br = filt(noise(d), "highpass", 900)
    x = x + breath * br * (a + 0.0)
    return formants(x, vowels, size)


def formants(x, vowels, size=1.0):
    n, B = len(x), 96
    tv = np.array([v[0] for v in vowels], float)
    fv = np.array([FORM[v[1]] for v in vowels], float) / size
    y = np.zeros(n)
    for k in range(4):
        z = np.zeros(2)
        for i in range(0, n, B):
            fc = np.interp(i / SR, tv, fv[:, k])
            r = np.exp(-np.pi * BW[k] / SR)
            w = 2 * np.pi * fc / SR
            seg, z = lfilter([(1 - r) * 2 * np.sin(w) ** 0.5, 0, -(1 - r) * 2 * np.sin(w) ** 0.5], [1, -2 * r * np.cos(w), r * r], x[i:i + B], zi=z)
            y[i:i + B] += seg * GAIN[k]
    return y / (np.sqrt((y ** 2).mean()) * 5 + 1e-9)


MOTIV = ((0, 7, 4, 7, 2, 4, 0), (0, 4, 7, 4, 9, 7, 4), (7, 4, 2, 4, 0, 2, 0), (4, 7, 9, 7, 4, 2, 0))


def spieluhr(tr, times, lage=72, motiv=0, vol=0.24):
    """leise Spieluhr-Töne statt eines Lachens; ruhig genug fürs Bett"""
    for i, at in enumerate(times):
        n = lage + MOTIV[motiv % 4][i % 7]
        tr.add(marimba(NOTE(n), 0.7), at, vol * 0.8, 0.25 * (-1) ** i)
        tr.add(bell(NOTE(n), 1.0, 0.4), at + 0.006, vol * 0.55, 0.25 * (-1) ** i)


# ---------------------------------------------------------------- Klänge
def bell(f, d=0.9, bright=1.0):
    f = f / 2 if f > 1500 else f          # nichts Schrilles
    bright = bright * 0.5
    t = ts(d)
    y = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t / (d * q)) for r, a, q in
            ((1, 1, .30), (1.003, .5, .28), (2.0, .25, .18), (2.76, .35 * bright, .12), (5.40, .22 * bright, .05), (8.9, .08 * bright, .025)) if f * r < 17000)
    return y * np.clip(t / 0.006, 0, 1) * 0.5 * np.clip((d - t) / 0.03, 0, 1)


def marimba(f, d=0.45):
    t = ts(d)
    y = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.13) + 0.35 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t / 0.035) + 0.1 * np.sin(2 * np.pi * f * 9.2 * t) * np.exp(-t / 0.012)
    y[: int(.012 * SR)] += 0.08 * filt(noise(.012), "bandpass", (800, 4000)) * np.linspace(1, 0, int(.012 * SR))
    return y * np.clip(t / 0.0015, 0, 1) * 0.6 * np.clip((d - t) / 0.03, 0, 1)


def thud(f=170, soft=1.0, d=0.28):
    """weiches Aufkommen: kurzer tiefer Ton, der fällt, plus Stoffgeräusch (auch auf Handylautsprechern hörbar)"""
    t = ts(d)
    p = 2 * np.pi * np.cumsum(f * (1 + 1.3 * np.exp(-t / 0.018))) / SR
    y = (np.sin(p) + 0.4 * np.sin(2 * p) + 0.18 * np.sin(3 * p)) * np.exp(-t / 0.06)
    return (y + 0.25 * soft * filt(noise(d), "bandpass", (250, 1800)) * np.exp(-t / 0.045)) * np.clip(t / 0.008, 0, 1) * 0.5


def whoosh(d, lo=350, hi=2200):
    """Luftzug: Rauschband, das hoch- und wieder herunterwandert"""
    x, y = noise(d), np.zeros(int(d * SR))
    z = np.zeros(2)
    for i in range(0, len(x), 128):
        k = np.sin(np.pi * i / len(x))
        w = 2 * np.pi * lo * (hi / lo) ** k / SR
        r = 0.965
        seg, z = lfilter([1 - r, 0, r - 1], [1, -2 * r * np.cos(w), r * r], x[i:i + 128], zi=z)
        y[i:i + 128] = seg
    return y * np.sin(np.pi * np.arange(len(x)) / len(x)) ** 1.6 * 1.1


def boing(d=0.55, f0=170, f1=520):
    """Sprungfeder: steigender Ton mit schneller werdendem Wackeln"""
    t = ts(d)
    f = f0 + (f1 - f0) * (t / d) ** 0.55
    f = f * (1 + 0.16 * np.exp(-t / 0.22) * np.sin(2 * np.pi * np.cumsum(15 + 16 * t / d) / SR))
    p = 2 * np.pi * np.cumsum(f) / SR
    y = np.sin(p) + 0.45 * np.sin(2 * p) + 0.3 * np.sin(3 * p) + 0.12 * np.sin(5 * p)
    return y * np.exp(-t / 0.2) * np.clip(t / 0.003, 0, 1) * np.clip((d - t) / 0.05, 0, 1) * 0.30


def plopp(f0=350, f1=1500, d=0.09):
    t = ts(d)
    p = 2 * np.pi * np.cumsum(f0 * (f1 / f0) ** (t / d) ** 1.4) / SR
    y = np.sin(p) * np.exp(-t / 0.045) * np.clip(t / 0.002, 0, 1) * np.clip((d - t) / 0.01, 0, 1)
    return y * 0.6


def whistle(d, pts):
    t = ts(d)
    f = 0.72 * env(d, pts) * (1 + 0.008 * np.sin(2 * np.pi * 7 * t))
    p = 2 * np.pi * np.cumsum(f) / SR
    air = filt(noise(d), "bandpass", (900, 4000)) * 0.12
    return (np.sin(p) + 0.05 * np.sin(2 * p) + air) * np.clip(t / 0.08, 0, 1) * np.clip((d - t) / 0.12, 0, 1) * 0.24


def crunch(d=0.22):
    """Schritt im Schnee: viele kleine Knirscher"""
    y = np.zeros(int(d * SR))
    for _ in range(46):
        i = int(abs(rng.normal(0, 0.35)) * d * SR)
        m = int(rng.uniform(0.002, 0.008) * SR)
        if i + m < len(y):
            y[i:i + m] += rng.standard_normal(m) * np.linspace(1, 0, m) * rng.uniform(0.3, 1)
    return filt(y, "bandpass", (500, 3200)) * 0.55


NOTE = lambda n: 440 * 2 ** ((n - 69) / 12)


# ---------------------------------------------------------------- Figuren
def stern():
    tr = Track(3.5)
    # Ducken, Absprung mit leisem „Huu“, Luftzug der Drehung
    tr.add(voice(0.17, [(0, 480), (0.17, 620)], [(0, "m")], [(0, 0), (0.05, 1), (0.17, 0)]), 0.04, 0.45)
    tr.add(whoosh(0.62), 0.24, 0.55, env(0.62, [(0, -0.8), (0.62, 0.8)]))
    tr.add(voice(0.60, [(0, 380), (0.3, 470), (0.60, 400)], [(0, "u"), (0.3, "o"), (0.6, "u")], [(0, 0), (0.05, 0.8), (0.3, 1), (0.6, 0)], breath=0.2, size=1.1), 0.27, 0.28)
    # Sternchen fliegen: Glitzer von innen nach außen
    for i, n in enumerate([84, 88, 91, 96, 93, 98, 100, 103, 100, 105, 108]):
        tr.add(bell(NOTE(n), 0.8), 0.36 + 0.068 * i, 0.34 * (1 - 0.045 * i), (-1) ** i * min(0.9, 0.2 + 0.08 * i))
    tr.add(thud(190), 0.86, 0.75)
    # Tänzchen: sechs Hüpfer im Takt, kleine Melodie
    beats = [1.2 + 0.23 * i for i in range(6)]
    for i, (b, m, h) in enumerate(zip(beats, (72, 76, 79, 76, 81, 84), (79, 79, 84, 84, 88, 88))):
        side = 0.45 * (-1) ** i
        tr.add(thud(215, 0.7, 0.16), b, 0.30, side)
        tr.add(marimba(NOTE(m)), b, 0.62, side)
        tr.add(marimba(NOTE(m - 12)), b, 0.36, side)
        tr.add(bell(NOTE(h), 0.5, 0.7), b + 0.115, 0.20, -side)
    for i, n in enumerate((84, 88, 91, 96)):
        tr.add(bell(NOTE(n), 0.95), 2.56 + 0.035 * i, 0.38, -0.4 + 0.27 * i)
    tr.save("stern")


def schneemann():
    tr = Track(3.5)
    # Bibbern im Takt der Zitterkurve (alle 45 ms): „Brrrr“ und Zähneklappern
    d = 0.68
    t = ts(d)
    trem = 0.25 + 0.75 * np.clip(np.sin(2 * np.pi * 22.2 * t), 0, 1) ** 0.7
    tr.add(voice(d, [(0, 330), (0.3, 365), (d, 300)], [(0, "u"), (d, "y")], [(0, 0), (0.05, 1), (d - 0.1, 0.9), (d, 0)], breath=0.25, size=1.15, rough=0.01) * trem, 0.07, 0.5)
    for i in range(14):
        c = filt(noise(0.014), "bandpass", (1800, 4200)) * np.linspace(1, 0, int(0.014 * SR)) ** 2
        tr.add(c, 0.10 + 0.045 * i, 0.12, 0.25 * (-1) ** i)
    # Kopf ploppt hoch, Flöte steigt und fällt mit ihm, „Uuuh!“, Drehung
    tr.add(plopp(), 0.84, 1.0)
    tr.add(whistle(0.64, [(0, 620), (0.30, 1650), (0.64, 700)]), 0.86, 0.55)
    tr.add(whoosh(0.56, 400, 1700), 0.90, 0.35, env(0.56, [(0, 0.8), (0.28, -0.8), (0.56, 0.8)]))
    tr.add(voice(0.50, [(0, 400), (0.2, 560), (0.5, 430)], [(0, "u"), (0.2, "o"), (0.5, "u")], [(0, 0), (0.06, 1), (0.3, 0.9), (0.5, 0)], size=1.15), 0.92, 0.32)
    # Landung im Schnee
    tr.add(crunch(), 1.48, 0.9)
    tr.add(thud(160, 0.5), 1.49, 0.8)
    # Spieluhr und Schneeglitzern
    spieluhr(tr, [1.65, 1.805, 1.96, 2.115, 2.27], motiv=0)
    g = np.random.default_rng(4)
    for i in range(15):
        tr.add(bell(NOTE(g.choice([88, 91, 93, 96, 98, 100, 103])), 0.8, 0.8), 1.08 + 0.105 * i + g.uniform(-.02, .02), 0.15 + 0.05 * (i % 3 == 0), g.uniform(-0.9, 0.9))
    for i, n in enumerate((79, 84, 88)):
        tr.add(bell(NOTE(n), 0.9), 2.52 + 0.06 * i, 0.32, -0.3 + 0.3 * i)
    tr.save("schneemann")


def wuschel():
    tr = Track(3.4)
    # Ducken mit kleinem „Hmp“, Sprungfeder, leises „Huu“
    tr.add(voice(0.18, [(0, 330), (0.18, 440)], [(0, "m")], [(0, 0), (0.05, 1), (0.18, 0)], size=1.2, rough=0.02), 0.04, 0.6)
    tr.add(boing(), 0.23, 0.95)
    tr.add(whoosh(0.60, 300, 1600), 0.25, 0.5, env(0.60, [(0, 0.8), (0.60, -0.8)]))
    tr.add(voice(0.38, [(0, 370), (0.15, 430), (0.38, 360)], [(0, "u")], [(0, 0), (0.03, 1), (0.22, 0.9), (0.38, 0)], size=1.2), 0.42, 0.32)
    # Plumps, kleiner Nachfederer
    tr.add(thud(150, 1.2, 0.34), 0.84, 1.15)
    tr.add(boing(0.25, 260, 330), 0.93, 0.28)
    # zufriedenes Wiegen: Spieluhr
    spieluhr(tr, [1.14 + 0.22 * i for i in range(5)], motiv=1)
    # Winken: weiches Fell-Wischen zu den Armausschlägen
    for i in range(5):
        tr.add(whoosh(0.15, 900, 2400), 1.20 + 0.17 * i, 0.16, 0.6)
    # zufriedenes „Hmmm“
    tr.add(voice(0.42, [(0, 430), (0.14, 500), (0.42, 340)], [(0, "m"), (0.15, "u"), (0.42, "m")], [(0, 0), (0.08, 1), (0.25, 0.8), (0.42, 0)], size=1.2), 2.24, 0.6)
    tr.save("wuschel")


# ---------------------------------------------------------------- weitere Figuren
def juhu(tr, at, f=600, laute="uo", d=0.5, vol=0.95, size=1.0, pan=0.0):
    """leises, staunendes „Huu“: hebt sich nur wenig und haucht aus"""
    f = min(f, 520) * 0.82
    tr.add(voice(d, [(0, f * 0.92), (d * 0.4, f * 1.10), (d, f * 0.94)], [(0, "u"), (d * 0.5, "o" if "o" in laute else "u"), (d, "u")],
                 [(0, 0), (d * 0.3, 1), (d * 0.6, 0.7), (d, 0)], breath=0.22, size=size * 1.08, vib=0.008), at, vol * 0.38, pan)


def huepf(tr, at, f0=220, f1=480, vol=0.45, pan=0.0):
    tr.add(boing(0.32, f0, f1), at, vol, pan)


def surren(d, f0, f1=None, trem=0):
    """Insekten- oder Motorsummen mit Obertönen"""
    t = ts(d)
    f = np.linspace(f0, f1 or f0, len(t)) * (1 + 0.02 * np.sin(2 * np.pi * 5 * t))
    p = 2 * np.pi * np.cumsum(f) / SR
    y = sum(np.sin(h * p + h) / h ** 0.9 for h in range(1, 12))
    if trem:
        y = y * (0.65 + 0.35 * np.sin(2 * np.pi * trem * t))
    return filt(y, "bandpass", (180, 2600)) * 0.22


def piep(f, d=0.1, f2=None):
    """weicher Roboter-Piepser"""
    f, f2 = f * 0.6, (f2 or f) * 0.6
    t = ts(d)
    fr = np.linspace(f, f2 or f, len(t))
    p = 2 * np.pi * np.cumsum(fr) / SR
    y = np.sin(p + 0.35 * np.sin(2 * p))
    return y * np.clip(t / 0.012, 0, 1) * np.clip((d - t) / 0.04, 0, 1) * 0.30


def blubb(f=500, d=0.09):
    t = ts(d)
    p = 2 * np.pi * np.cumsum(f * (1 + 1.5 * (t / d) ** 2)) / SR
    return np.sin(p) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 0.7 * 0.7


def glitzer(tr, a, n, st, lage=84, vol=0.2):
    for i in range(n):
        tr.add(bell(NOTE(lage + (0, 4, 7, 12, 9, 16, 19, 14)[i % 8]), 0.7, 0.8), a + st * i, vol, 0.7 * (-1) ** i)


def gespenst():
    tr = Track(3.4)
    # leises Anschleichen, dann ein weiches „Huuu“
    tr.add(voice(0.30, [(0, 300), (0.30, 390)], [(0, "u")], [(0, 0), (0.2, 0.8), (0.30, 0)], breath=0.3, vib=0.03), 0.03, 0.45, env(0.30, [(0, -0.8), (0.3, 0)]))
    tr.add(thud(210, 0.6, 0.2), 0.36, 0.5)
    tr.add(voice(0.60, [(0, 350), (0.2, 420), (0.60, 330)], [(0, "u"), (0.6, "u")], [(0, 0), (0.15, 1), (0.35, 0.8), (0.60, 0)], breath=0.35, size=1.12, vib=0.02), 0.34, 0.6)
    tr.add(whoosh(0.75, 350, 1500), 0.32, 0.45, env(0.75, [(0, -0.7), (0.75, 0.7)]))
    # verschämte Drehung mit singender Säge
    tr.add(whistle(0.52, [(0, 700), (0.26, 1050), (0.52, 780)]), 1.04, 0.30, env(0.52, [(0, 0.8), (0.52, -0.8)]))
    tr.add(whoosh(0.5, 500, 1900), 1.05, 0.35, env(0.5, [(0, 0.8), (0.5, -0.8)]))
    spieluhr(tr, [1.62 + 0.208 * i for i in range(4)], motiv=2)
    tr.add(voice(0.35, [(0, 520), (0.35, 420)], [(0, "u")], [(0, 0), (0.08, 0.7), (0.35, 0)], breath=0.25, vib=0.03), 2.46, 0.35)
    tr.save("gespenst", wet=0.3)


def kuerbis():
    tr = Track(3.4)
    for i in range(4):            # wackeln: hohles Klopfen
        tr.add(marimba(NOTE((55, 57, 55, 59)[i]), 0.2), 0.08 + 0.10 * i, 0.55, 0.4 * (-1) ** i)
    tr.add(plopp(260, 1200, 0.11), 0.43, 1.0)
    tr.add(whistle(0.66, [(0, 560), (0.33, 1400), (0.66, 620)]), 0.46, 0.42)
    juhu(tr, 0.50, 430, "oa", 0.5, 0.7, 1.15)
    glitzer(tr, 0.52, 9, 0.075, 86, 0.26)
    tr.add(thud(170, 0.7), 0.98, 0.6)
    tr.add(marimba(NOTE(52), 0.3), 1.14, 1.0)
    tr.add(marimba(NOTE(64), 0.2), 1.27, 0.35)
    spieluhr(tr, [1.4 + 0.25 * i for i in range(4)], motiv=3)
    for i, n in enumerate((67, 71, 74)):
        tr.add(marimba(NOTE(n), 0.4), 2.5 + 0.07 * i, 0.4, -0.3 + 0.3 * i)
    tr.save("kuerbis")


def nikolaus():
    tr = Track(3.5)
    for i, h in enumerate((0.16, 0.56, 0.96)):      # „Ho! Ho! Ho!“
        x = formants(noise(0.09) * env(0.09, [(0, 0), (0.04, 1), (0.09, 0)]), [(0, "o")], 1.35)
        tr.add(x, h - 0.05, 0.4)
        tr.add(voice(0.32, [(0, 190 - 6 * i), (0.06, 215 - 6 * i), (0.32, 160 - 6 * i)], [(0, "o")], [(0, 0), (0.03, 1), (0.16, 0.85), (0.32, 0)], breath=0.2, size=1.45), h, (0.50, 0.42, 0.34)[i])
        tr.add(thud(150, 0.8, 0.2), h + 0.02, 0.3)
    huepf(tr, 1.35, 240, 520, 0.4)
    for i in range(6):            # Päckchen springen heraus
        tr.add(plopp(420 + 60 * i, 1300 + 120 * i, 0.07), 1.40 + 0.07 * i, 0.5, -0.6 + 0.24 * i)
    tr.add(thud(150, 0.9), 1.87, 0.75)
    g = np.random.default_rng(3)
    for i in range(16):           # Schlittenglöckchen
        for f in (2350, 2780, 3300):
            tr.add(bell(f * g.uniform(0.99, 1.01), 0.28, 0.5), 1.42 + 0.092 * i, 0.10 if i % 2 else 0.17, 0.5 * (-1) ** i)
    for i, n in enumerate((79, 79, 79, 84, 88)):
        tr.add(bell(NOTE(n), 0.7), 1.95 + (0, .16, .32, .52, .70)[i], 0.30, -0.4 + 0.2 * i)
    spieluhr(tr, [1.95, 2.13, 2.31], motiv=0)
    tr.save("nikolaus")


def rakete():
    tr = Track(3.7)
    for i, (at, f) in enumerate(((0.06, 660), (0.24, 660), (0.42, 660), (0.60, 1320))):
        tr.add(piep(f, 0.09 if i < 3 else 0.16), at, 0.5)
    d = 1.62                      # Triebwerk: Grollen, das anschwillt und beim Landen verklingt
    t = ts(d)
    roll = filt(noise(d), "bandpass", (140, 700)) * 1.4 + filt(noise(d), "bandpass", (700, 3500)) * 0.35
    roll *= 0.8 + 0.2 * filt(noise(d), "lowpass", 25) / 0.03 * 0.3
    tr.add(roll * env(d, [(0, 0), (0.5, 0.25), (0.62, 1), (0.95, 0.75), (1.35, 0.4), (d, 0)]), 0.06, 0.45)
    tr.add(whistle(0.92, [(0, 380), (0.45, 1500), (0.92, 520)]), 0.68, 0.40, env(0.92, [(0, -0.6), (0.45, 0.6), (0.92, 0)]))
    juhu(tr, 0.74, 560, "ui", 0.62, 0.85, 1.05)
    tr.add(thud(150, 1.2, 0.32), 1.62, 0.9)
    tr.add(filt(noise(0.35), "bandpass", (900, 5000)) * env(0.35, [(0, 1), (0.35, 0)]) * 0.5, 1.63, 0.35)
    spieluhr(tr, [1.88 + 0.193 * i for i in range(4)], motiv=1)
    for i, n in enumerate((72, 76, 79, 84)):
        tr.add(bell(NOTE(n), 0.8), 2.68 + 0.06 * i, 0.32, -0.4 + 0.27 * i)
    tr.save("rakete")


def dino():
    tr = Track(3.6)
    for at, p in ((0.32, -0.5), (0.64, 0.5)):       # Stampfer
        tr.add(thud(120, 1.4, 0.36), at, 1.2, p)
        tr.add(crunch(0.12), at, 0.25, p)
    # niedliches Brüllen: rau, aber klein
    d = 0.68
    r = voice(d, [(0, 220), (0.2, 300), (0.4, 280), (d, 200)], [(0, "o"), (0.12, "a"), (0.5, "a"), (d, "o")], [(0, 0), (0.07, 1), (0.45, 0.95), (d, 0)], breath=0.35, size=1.3, rough=0.02)
    tt = ts(d)
    tr.add(r * (0.72 + 0.28 * np.sin(2 * np.pi * 12 * tt)), 0.76, 0.5)
    tr.add(filt(noise(d), "bandpass", (400, 1800)) * env(d, [(0, 0), (0.1, 1), (0.5, 0.7), (d, 0)]) * 0.3, 0.76, 0.35)
    tr.add(voice(0.15, [(0, 620), (0.15, 820)], [(0, "u")], [(0, 0), (0.02, 1), (0.15, 0)]), 1.57, 0.2)       # „Uh?“
    spieluhr(tr, [1.9 + 0.155 * i for i in range(4)], motiv=2)
    for i, n in enumerate((60, 64, 67)):
        tr.add(marimba(NOTE(n), 0.4), 2.62 + 0.09 * i, 0.5)
    tr.save("dino")


def tuete(d=0.17, f=420):
    """Hupe: gequetschter Doppelton"""
    t = ts(d)
    fr = f * (1 - 0.10 * np.exp(-t / 0.02)) * (1 - 0.08 * t / d)
    p = 2 * np.pi * np.cumsum(fr) / SR
    y = sum(np.sin(h * p) * a for h, a in ((1, 1), (2, .45), (3, .28), (4, .08)))
    return y * np.clip(t / 0.025, 0, 1) * np.clip((d - t) / 0.06, 0, 1) * 0.20


def clown():
    tr = Track(3.6)
    tr.add(tuete(0.18, 400), 0.05, 1.2)
    tr.add(tuete(0.24, 400), 0.38, 1.2)
    # Zirkusmusik zum Jonglieren, je Wurf ein Ton
    mel = (79, 78, 79, 78, 79, 75, 77, 75, 74, 72, 71, 72)
    for i in range(12):
        at = 0.86 + 0.14 * i
        tr.add(marimba(NOTE(mel[i]), 0.3), at, 0.5, 0.3 * (-1) ** i)
        if i % 2 == 0:
            tr.add(tuete(0.07, NOTE((48, 55, 48, 55, 50, 48)[i // 2]) * 1.0), at, 0.42)
        tr.add(plopp(500, 900, 0.05), at, 0.22, 0.6 * (-1) ** i)
    juhu(tr, 0.82, 560, "oa", 0.34, 0.5)
    tr.add(whistle(0.34, [(0, 700), (0.34, 1700)]), 2.56, 0.45)
    tr.add(tuete(0.15, 520), 2.92, 0.85)
    tr.save("clown")


def hase():
    tr = Track(3.5)
    for i, (a, b, p, n) in enumerate(((0.16, 0.50, -0.5, 0), (0.62, 0.96, 0.5, 2), (1.08, 1.50, 0, 5))):
        huepf(tr, a, 300 * 2 ** (n / 12), 640 * 2 ** (n / 12), 0.7, p)
        tr.add(thud(200, 1.0, 0.18), b, 0.6, p)
    for i in range(3):            # Ohren flattern nach
        tr.add(whoosh(0.09, 700, 1900), 1.55 + 0.10 * i, 0.25, 0.4 * (-1) ** i)
    spieluhr(tr, [1.78 + 0.18 * i for i in range(4)], motiv=3)
    for i in range(3):            # Möhre knuspern
        tr.add(crunch(0.07), 2.58 + 0.11 * i, 0.45, 0.3)
    tr.save("hase")


def biene():
    tr = Track(3.4)
    d = 1.36                      # Flug: Summen wandert links-rechts, Tonhöhe folgt dem Achter
    t = ts(d)
    f = 235 * (1 + 0.24 * np.sin(4 * np.pi * t / d) + 0.10 * np.sin(2 * np.pi * t / d))
    p = 2 * np.pi * np.cumsum(f) / SR
    y = sum(np.sin(h * p + h) / h ** 0.85 for h in range(1, 13)) * (0.7 + 0.3 * np.sin(2 * np.pi * 34 * t))
    y = filt(y, "bandpass", (200, 3000)) * 0.24 * env(d, [(0, 0), (0.08, 1), (1.2, 0.9), (d, 0)])
    tr.add(y, 0.16, 0.45, 0.7 * np.sin(2 * np.pi * t / d))
    juhu(tr, 0.34, 680, "ui", 0.55, 0.75, 0.95)
    tr.add(plopp(500, 900, 0.07), 1.50, 0.5)
    tr.add(surren(1.35, 220, 205, 30) * env(1.35, [(0, 0), (0.1, 1), (1.0, 0.8), (1.35, 0)]), 1.52, 0.08)
    spieluhr(tr, [1.72 + 0.183 * i for i in range(4)], motiv=0)
    for i, n in enumerate((81, 85, 88)):
        tr.add(bell(NOTE(n), 0.7), 2.5 + 0.07 * i, 0.3, -0.4 + 0.4 * i)
    tr.save("biene")


def sonne():
    tr = Track(3.6)
    for i in range(12):           # Strahlen wirbeln: aufsteigendes Harfen-Glissando
        tr.add(bell(NOTE((60, 64, 67, 71, 72, 76, 79, 83, 84, 88, 91, 95)[i]), 0.9, 0.6), 0.24 + 0.055 * i, 0.32, 0.7 * np.sin(i))
    juhu(tr, 0.30, 540, "oa", 0.5, 0.8, 1.05)
    tr.add(whistle(0.38, [(0, 1700), (0.38, 600)]), 0.64, 0.35)
    tr.add(plopp(700, 380, 0.07), 1.01, 0.9)
    tr.add(bell(NOTE(96), 0.8), 1.06, 0.35, 0.3)
    # lässiger Schwung: Bass, Schnipser, kleine Melodie
    for i in range(6):
        b = 1.18 + 0.23 * i
        tr.add(marimba(NOTE((48, 55, 51, 55, 53, 55)[i]), 0.35), b, 0.8, -0.2)
        if i % 2:
            tr.add(filt(noise(0.03), "bandpass", (1500, 4500)) * np.linspace(1, 0, int(0.03 * SR)) ** 2, b, 0.8, 0.4)
        tr.add(marimba(NOTE((75, 72, 70, 72, 67, 72)[i])), b + (0.115 if i % 2 else 0), 0.42, 0.3)
    spieluhr(tr, [2.03, 2.25, 2.48], motiv=1)
    tr.add(whistle(0.28, [(0, 700), (0.28, 1700)]), 2.44, 0.25)
    for i, n in enumerate((79, 84, 88, 91)):
        tr.add(bell(NOTE(n), 0.8), 2.72 + 0.05 * i, 0.3, -0.4 + 0.27 * i)
    tr.save("sonne")


def eis():
    tr = Track(3.4)
    tr.add(plopp(300, 1100, 0.10), 0.29, 1.0)
    tr.add(whistle(0.70, [(0, 640), (0.34, 1350), (0.70, 700)]), 0.31, 0.40)
    tr.add(whoosh(0.6, 400, 1600), 0.34, 0.35, env(0.6, [(0, -0.8), (0.6, 0.8)]))
    juhu(tr, 0.38, 600, "ui", 0.5, 0.8)
    glitzer(tr, 0.40, 8, 0.07, 88, 0.2)
    # Kugel landet weich: Schmatz, Kirsche: Ping
    tr.add(filt(noise(0.12), "bandpass", (300, 1500)) * env(0.12, [(0, 0), (0.02, 1), (0.12, 0)]) * 0.7, 1.0, 0.8)
    tr.add(blubb(320, 0.12), 1.0, 0.9)
    tr.add(bell(NOTE(93), 0.8), 1.11, 0.5)
    spieluhr(tr, [1.35 + 0.25 * i for i in range(4)], motiv=2)
    for i in range(5):
        tr.add(marimba(NOTE((72, 76, 79, 76, 84)[i])), 1.35 + 0.2 * i, 0.38, 0.3 * (-1) ** i)
    # „Mmmh!“ – lecker
    tr.add(voice(0.42, [(0, 480), (0.16, 620), (0.42, 420)], [(0, "m")], [(0, 0), (0.08, 1), (0.25, 0.8), (0.42, 0)]), 2.44, 0.7)
    tr.save("eis")


def igel():
    tr = Track(3.4)
    for i in range(2):            # schnüffeln
        tr.add(filt(noise(0.07), "bandpass", (1200, 4200)) * env(0.07, [(0, 0), (0.04, 1), (0.07, 0)]) * 0.6, 0.02 + 0.10 * i, 0.8)
    huepf(tr, 0.27, 220, 520, 0.55)
    tr.add(whistle(0.96, [(0, 620), (0.46, 1500), (0.96, 640)]), 0.28, 0.26)            # Apfel fliegt
    d = 0.80                      # Rollen: Rascheln der Stacheln
    ra = filt(noise(d), "bandpass", (1500, 6500)) * (0.45 + 0.55 * np.abs(np.sin(2 * np.pi * 7 * ts(d)))) * env(d, [(0, 0), (0.1, 1), (0.65, 0.9), (d, 0)])
    tr.add(ra, 0.32, 0.16, env(d, [(0, -0.6), (d, 0.6)]))
    tr.add(thud(170, 0.9), 1.18, 0.8)
    tr.add(plopp(900, 420, 0.06), 1.25, 0.8)
    tr.add(filt(noise(0.14), "highpass", 3000) * env(0.14, [(0, 0), (0.02, 1), (0.14, 0)]) * 0.4, 1.30, 0.6)      # Stacheln sträuben sich
    spieluhr(tr, [1.45 + 0.237 * i for i in range(4)], motiv=3)
    for i, n in enumerate((76, 79, 84)):
        tr.add(marimba(NOTE(n)), 2.48 + 0.08 * i, 0.42)
    tr.save("igel")


def quak(d=0.26, f=230):
    x = voice(d, [(0, f * 0.8), (d * 0.4, f * 1.25), (d, f * 0.9)], [(0, "u"), (d * 0.25, "a"), (d * 0.7, "a"), (d, "e")], [(0, 0), (0.02, 1), (d * 0.7, 0.9), (d, 0)], breath=0.05, size=1.12, rough=0.05, vib=0)
    return x * (0.45 + 0.55 * np.clip(np.sin(2 * np.pi * 42 * ts(d)), 0, 1))


def frosch():
    tr = Track(3.6)
    tr.add(quak(0.27, 250), 0.16, 0.6)
    tr.add(quak(0.32, 225), 0.55, 0.5)
    huepf(tr, 1.00, 190, 620, 0.85)
    juhu(tr, 1.08, 480, "ui", 0.46, 0.7, 1.08)
    tr.add(whoosh(0.5, 350, 1500), 1.05, 0.35)
    # Platsch mit Tropfen
    tr.add(thud(150, 1.0), 1.60, 0.8)
    tr.add(filt(noise(0.32), "bandpass", (500, 4500)) * env(0.32, [(0, 1), (0.06, 0.6), (0.32, 0)]) * 0.6, 1.60, 0.55)
    for i in range(6):
        tr.add(blubb(620 + 130 * (i * 5 % 4), 0.06), 1.66 + 0.055 * i, 0.38, 0.7 * (-1) ** i)
    spieluhr(tr, [1.80 + 0.2 * i for i in range(4)], motiv=0)
    for i, n in enumerate((84, 88, 91)):      # Krönchen blinkt
        tr.add(bell(NOTE(n), 0.8), 2.62 + 0.06 * i, 0.3, -0.3 + 0.3 * i)
    tr.save("frosch")


def eule():
    tr = Track(3.8)
    hu = lambda d, f: voice(d, [(0, f * 0.92), (d * 0.3, f), (d, f * 0.9)], [(0, "u")], [(0, 0), (0.05, 1), (d * 0.6, 0.85), (d, 0)], breath=0.14, size=1.2, vib=0.01)
    tr.add(hu(0.20, 400), 0.08, 1.0)
    tr.add(hu(0.32, 440), 0.32, 1.1)
    # Kopf dreht sich wie eine Spieldose: Ratsche und Klingen, am Ende rastet er ein
    for i in range(12):
        tr.add(filt(noise(0.012), "bandpass", (1800, 5000)) * np.linspace(1, 0, int(0.012 * SR)), 0.72 + 0.038 * i, 0.55, 0.8 * np.sin(i / 11 * 2 * np.pi))
    tr.add(whistle(0.46, [(0, 600), (0.46, 1300)]), 0.72, 0.32, env(0.46, [(0, -0.7), (0.23, 0.7), (0.46, 0)]))
    tr.add(bell(NOTE(91), 0.6), 1.20, 0.5)
    tr.add(plopp(700, 500, 0.05), 1.36, 0.5)       # blinzeln
    for i in range(4):            # Flügelschläge
        tr.add(filt(noise(0.11), "bandpass", (250, 1500)) * env(0.11, [(0, 0), (0.04, 1), (0.11, 0)]) * 0.8, 1.54 + 0.11 * i, 0.75, 0.3 * (-1) ** i)
    juhu(tr, 1.56, 480, "uo", 0.44, 0.7, 1.15)
    tr.add(thud(180, 1.0), 2.06, 0.65)
    spieluhr(tr, [2.20, 2.40, 2.60], motiv=1)
    tr.add(hu(0.30, 390), 2.82, 0.55)
    tr.save("eule")


def roboter():
    tr = Track(3.6)
    # Tanz: jede Pose mit Servo-Surren, Bass und Piepser
    for i in range(9):
        b = 0.15 + 0.28 * i
        if i in (4, 5):
            continue
        tr.add(piep((660, 880, 740, 990, 0, 0, 880, 1175, 1320)[i], 0.09), b + 0.02, 0.62, 0.4 * (-1) ** i)
        tr.add(piep((990, 1320, 1110, 1480, 0, 0, 1320, 1760, 1760)[i], 0.06), b + 0.15, 0.36, -0.4 * (-1) ** i)
        tr.add(surren(0.10, 300, 520) * env(0.10, [(0, 0), (0.02, 1), (0.10, 0)]), b, 0.55, 0.4 * (-1) ** i)
        tr.add(thud(200, 0.3, 0.16), b, 0.55)
    # Kopf fährt aus und dreht sich
    tr.add(boing(0.5, 240, 700), 1.24, 0.65)
    tr.add(surren(0.66, 260, 620, 18) * env(0.66, [(0, 0), (0.08, 1), (0.55, 0.9), (0.66, 0)]), 1.30, 0.6, env(0.66, [(0, -0.8), (0.33, 0.8), (0.66, -0.2)]))
    for i in range(7):
        tr.add(piep(700 * 2 ** (i / 7), 0.05), 1.36 + 0.085 * i, 0.28, 0.8 * np.sin(i))
    tr.add(marimba(NOTE(60), 0.2), 2.02, 0.9)
    spieluhr(tr, [2.16, 2.38, 2.60], motiv=1)
    for i, n in enumerate((79, 84, 91)):
        tr.add(piep(NOTE(n), 0.11), 2.76 + 0.10 * i, 0.48, -0.3 + 0.3 * i)
    tr.save("roboter")


def krake():
    tr = Track(3.6)
    tr.add(blubb(260, 0.16), 0.08, 0.9)
    tr.add(whoosh(0.85, 250, 1100), 0.26, 0.6, env(0.85, [(0, -0.8), (0.85, 0.8)]))
    tr.add(boing(0.4, 200, 520), 0.25, 0.4)
    juhu(tr, 0.38, 580, "ui", 0.62, 0.8, 1.0)
    g = np.random.default_rng(9)
    for i in range(22):           # Blasen steigen auf und platzen
        tr.add(blubb(g.uniform(380, 1050), g.uniform(0.05, 0.11)), 0.36 + 0.088 * i + g.uniform(-.02, .02), g.uniform(0.25, 0.5), g.uniform(-0.9, 0.9))
    tr.add(filt(noise(0.18), "bandpass", (300, 1600)) * env(0.18, [(0, 0), (0.02, 1), (0.18, 0)]) * 0.7, 1.15, 0.6)
    tr.add(thud(170, 0.6), 1.15, 0.6)
    for i in range(8):            # acht Arme winken: Unterwasser-Marimba
        tr.add(marimba(NOTE((67, 71, 74, 79, 76, 74, 71, 79)[i])), 1.45 + 0.125 * i, 0.42, 0.8 * np.sin(i * 1.7))
    spieluhr(tr, [1.45 + 0.263 * i for i in range(4)], motiv=2)
    for i in range(4):
        tr.add(blubb(500 + 180 * i, 0.08), 2.62 + 0.09 * i, 0.55, -0.4 + 0.27 * i)
    tr.save("krake", wet=0.24)


# ---------------------------------------------------------------- Figuren vom 23.12.2026: von Anfang an ruhig, ohne Lachen
def gaehnen(tr, at, d=0.9, f=330, vol=0.45, size=1.15):
    tr.add(voice(d, [(0, f * 0.85), (d * 0.35, f * 1.25), (d, f * 0.7)], [(0, "u"), (d * 0.35, "a"), (d * 0.7, "o"), (d, "u")],
                 [(0, 0), (d * 0.3, 0.9), (d * 0.6, 0.7), (d, 0)], breath=0.4, size=size, vib=0.006), at, vol)


def summen(tr, at, d, f, vol=0.3, size=1.15):
    """zufriedenes „Mmmh“ """
    tr.add(voice(d, [(0, f), (d * 0.35, f * 1.15), (d, f * 0.88)], [(0, "m")], [(0, 0), (d * 0.3, 1), (d * 0.6, 0.8), (d, 0)], breath=0.15, size=size), at, vol)


def rauschen(d, lo, hi, pts):
    return filt(noise(d), "bandpass", (lo, hi)) * env(d, pts)


def mond():
    tr = Track(4.0)
    gaehnen(tr, 0.45, 0.95, 320, 0.55)
    tr.add(rauschen(0.7, 250, 1400, [(0, 0), (0.3, 1), (0.7, 0)]), 1.25, 0.16)            # einkuscheln
    for i, n in enumerate((79, 76, 72, 74, 71, 67, 72)):                                    # Sternchen gehen an: Schlaflied
        tr.add(bell(NOTE(n), 1.3, 0.4), 1.50 + 0.19 * i, 0.30, 0.6 * (-1) ** i)
        tr.add(marimba(NOTE(n - 12), 0.7), 1.50 + 0.19 * i, 0.20)
    summen(tr, 2.75, 0.6, 300, 0.22)
    tr.save("mond", wet=0.34)


def faultier():
    tr = Track(4.0)
    for at in (0.05, 1.20, 2.35):                                                           # Ast knarzt leise
        for i in range(5):
            tr.add(filt(noise(0.02), "bandpass", (300, 1100)) * np.linspace(1, 0, int(0.02 * SR)), at + 0.045 * i, 0.22)
    summen(tr, 0.55, 0.9, 235, 0.40, 1.35)
    for i, n in enumerate((60, 64, 67, 64, 62, 60)):                                        # sehr langsame Melodie, je Winken ein Ton
        tr.add(marimba(NOTE(n), 0.8), 0.75 + 0.36 * i, 0.42, 0.35 * (-1) ** i)
    for i in range(3):
        tr.add(whoosh(0.4, 300, 900), 0.80 + 0.70 * i, 0.22, 0.5)
    gaehnen(tr, 2.30, 0.8, 230, 0.32, 1.35)
    tr.save("faultier", wet=0.26)


def einhorn():
    tr = Track(4.0)
    for i in range(3):                                                                      # Mähne schütteln
        tr.add(whoosh(0.28, 400, 1700), 0.18 + 0.27 * i, 0.45, 0.6 * (-1) ** i)
    for i, n in enumerate((72, 76, 79)):                                                    # Horn leuchtet auf
        tr.add(bell(NOTE(n), 1.4, 0.4), 0.95 + 0.10 * i, 0.26)
    for i, n in enumerate((60, 62, 64, 67, 69, 72, 74, 76)):                                # Regenbogen: sanftes Harfen-Glissando
        tr.add(marimba(NOTE(n), 0.9), 1.18 + 0.10 * i, 0.32, -0.8 + 0.23 * i)
        tr.add(bell(NOTE(n + 12), 1.1, 0.3), 1.19 + 0.10 * i, 0.12, -0.8 + 0.23 * i)
    summen(tr, 1.95, 0.7, 340, 0.24)
    for i, n in enumerate((76, 72, 67)):
        tr.add(bell(NOTE(n), 1.2, 0.3), 2.55 + 0.17 * i, 0.20, 0.3 * i - 0.3)
    tr.save("einhorn", wet=0.32)


def katze():
    tr = Track(4.0)
    # leises, langgezogenes „Miau“ beim Strecken
    d = 0.70
    tr.add(voice(d, [(0, 420), (0.2, 560), (0.45, 520), (d, 380)], [(0, "m"), (0.10, "i"), (0.28, "a"), (0.5, "a"), (d, "u")], [(0, 0), (0.12, 0.8), (0.35, 1), (d, 0)], breath=0.14, size=1.05, vib=0.006), 0.38, 0.50)
    tr.add(rauschen(0.4, 300, 1500, [(0, 0), (0.15, 1), (0.4, 0)]), 1.25, 0.16)
    # Schnurren: weiches Pulsen, ein und aus
    d = 1.75
    t = ts(d)
    puls = 0.5 + 0.5 * np.sin(2 * np.pi * 25 * t)
    s = filt(noise(d), "bandpass", (140, 520)) * puls ** 2 * (0.65 + 0.35 * np.sin(2 * np.pi * 1.15 * t - 0.6))
    tr.add(s * env(d, [(0, 0), (0.3, 1), (1.35, 0.9), (d, 0)]), 1.50, 0.95)
    spieluhr(tr, [1.70, 2.05, 2.40, 2.75], motiv=2, vol=0.16)
    tr.save("katze", wet=0.2)


def schnecke():
    tr = Track(4.1)
    tr.add(whistle(0.6, [(0, 820), (0.6, 380)]), 0.22, 0.45)                                 # rein ins Haus
    tr.add(thud(190, 0.5, 0.2), 0.88, 0.40)
    tr.add(plopp(900, 700, 0.03), 1.05, 0.55)                                                # Lichtschalter
    tr.add(bell(NOTE(76), 1.2, 0.4), 1.12, 0.32)
    for i, n in enumerate((67, 71, 74, 71)):                                                 # gemütlich drinnen
        tr.add(marimba(NOTE(n), 0.8), 1.25 + 0.19 * i, 0.30, 0.25 * (-1) ** i)
    for i in range(3):                                                                       # Rauchwölkchen
        tr.add(rauschen(0.16, 300, 1200, [(0, 0), (0.05, 1), (0.16, 0)]), 1.30 + 0.28 * i, 0.16, 0.4)
    tr.add(whistle(0.5, [(0, 420), (0.5, 800)]), 2.02, 0.40)                                 # und wieder heraus
    summen(tr, 2.55, 0.5, 330, 0.26)
    for i, n in enumerate((72, 76, 79)):
        tr.add(bell(NOTE(n), 1.1, 0.4), 2.62 + 0.14 * i, 0.24, -0.3 + 0.3 * i)
    tr.save("schnecke", wet=0.26)


def wolke():
    tr = Track(4.0)
    summen(tr, 0.12, 0.42, 300, 0.26)
    d = 1.5                                                                                  # leiser Landregen
    tr.add(rauschen(d, 900, 4200, [(0, 0), (0.3, 1), (1.05, 0.9), (d, 0)]), 0.50, 0.12)
    g = np.random.default_rng(6)
    for i in range(20):
        tr.add(blubb(g.uniform(520, 980), 0.045), 0.62 + 0.058 * i + g.uniform(-.02, .02), g.uniform(0.10, 0.22), g.uniform(-0.8, 0.8))
    for i, n in enumerate((60, 64, 67, 72, 76)):                                             # Blume wächst
        tr.add(marimba(NOTE(n), 0.9), 1.10 + 0.17 * i, 0.38, -0.4 + 0.2 * i)
    tr.add(bell(NOTE(84), 1.3, 0.4), 1.96, 0.28)
    spieluhr(tr, [2.25, 2.55, 2.85], motiv=2, vol=0.20)
    tr.save("wolke", wet=0.28)


def lebkuchen():
    tr = Track(3.9)
    tr.add(whoosh(0.8, 300, 1100), 0.25, 0.40, env(0.8, [(0, -0.7), (0.8, 0.7)]))
    for i, n in enumerate((67, 72, 76, 72)):                                                 # Drehung: kleiner Walzer
        tr.add(marimba(NOTE(n), 0.6), 0.30 + 0.22 * i, 0.38, 0.4 * (-1) ** i)
    tr.add(thud(190, 0.6, 0.2), 1.20, 0.35)
    g = np.random.default_rng(12)
    for i in range(16):                                                                      # Puderzucker: feines, leises Glitzern
        tr.add(bell(NOTE(g.choice([79, 81, 84, 86, 88])), 0.8, 0.3), 0.90 + 0.105 * i, 0.09, g.uniform(-0.9, 0.9))
    summen(tr, 1.40, 0.55, 320, 0.26)
    spieluhr(tr, [2.0, 2.27, 2.54, 2.81], motiv=0, vol=0.22)
    tr.save("lebkuchen", wet=0.28)


def pinguin():
    tr = Track(4.2)
    for i, at in enumerate((0.18, 0.40, 0.62)):                                              # Watschelschritte
        tr.add(thud(230, 0.6, 0.12), at, 0.40, 0.4 * (-1) ** i)
        tr.add(crunch(0.09), at, 0.35, 0.4 * (-1) ** i)
    tr.add(thud(150, 0.8, 0.25), 1.08, 0.45)
    d = 1.0                                                                                  # Rutschen: Gleiten mit fallendem Ton
    tr.add(rauschen(d, 500, 2600, [(0, 0), (0.1, 1), (0.5, 0.6), (d, 0)]), 1.08, 0.20, env(d, [(0, -0.7), (d, 0.5)]))
    tr.add(whistle(0.9, [(0, 900), (0.9, 480)]), 1.10, 0.34, env(0.9, [(0, -0.7), (0.9, 0.5)]))
    tr.add(whistle(0.35, [(0, 480), (0.35, 760)]), 2.02, 0.28)
    for i in range(4):                                                                       # Schnee abschütteln
        tr.add(rauschen(0.09, 500, 2200, [(0, 0), (0.03, 1), (0.09, 0)]), 2.58 + 0.10 * i, 0.22, 0.4 * (-1) ** i)
    for i, n in enumerate((72, 76, 79, 76)):
        tr.add(bell(NOTE(n), 1.1, 0.4), 2.80 + 0.16 * i, 0.24, 0.3 * (-1) ** i)
    tr.save("pinguin", wet=0.26)


def kaefer():
    tr = Track(3.9)
    tr.add(plopp(420, 700, 0.06), 0.22, 0.45)                                                # Deckflügel klappen auf
    d = 1.62
    t = ts(d)
    f = 150 * (1 + 0.10 * np.sin(2 * np.pi * t / d))
    p = 2 * np.pi * np.cumsum(f) / SR
    y = sum(np.sin(h * p + h) / h ** 1.3 for h in range(1, 7)) * (0.75 + 0.25 * np.sin(2 * np.pi * 23 * t))
    tr.add(filt(y, "bandpass", (150, 1100)) * 0.3 * env(d, [(0, 0), (0.25, 1), (1.3, 0.8), (d, 0)]), 0.48, 0.55, 0.6 * np.sin(2 * np.pi * t / d))
    for i, n in enumerate((67, 69, 72, 76, 74, 72, 69)):                                     # Rundflug
        tr.add(marimba(NOTE(n), 0.6), 0.62 + 0.20 * i, 0.32, 0.6 * np.sin(i))
    tr.add(thud(210, 0.5, 0.16), 2.08, 0.35)
    tr.add(plopp(620, 400, 0.05), 2.42, 0.40)
    spieluhr(tr, [2.35, 2.62, 2.89], motiv=2, vol=0.22)
    tr.save("kaefer", wet=0.24)


def buntstift():
    tr = Track(4.0)
    # Malen: leises Kratzen auf Papier in zwei Bögen, dazu die Melodie des Herzens
    d = 1.42
    t = ts(d)
    tr.add(rauschen(d, 900, 3200, [(0, 0), (0.1, 1), (0.68, 0.5), (0.76, 1), (1.3, 0.8), (d, 0)]) * (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 5.5 * t))), 0.45, 0.10, env(d, [(0, 0.2), (0.35, 0.9), (0.7, 0.4), (1.05, 0.0), (d, 0.4)]))
    for i, n in enumerate((72, 76, 74, 71, 67, 69, 71, 72)):
        tr.add(marimba(NOTE(n), 0.7), 0.48 + 0.175 * i, 0.32, 0.4)
    for i, n in enumerate((72, 76, 79, 84)):                                                 # Herz ist fertig
        tr.add(bell(NOTE(n), 1.3, 0.4), 1.98 + 0.05 * i, 0.24, 0.1 + 0.15 * i)
    summen(tr, 2.15, 0.55, 340, 0.26)
    spieluhr(tr, [2.55, 2.85], motiv=2, vol=0.18)
    tr.save("buntstift", wet=0.26)


def laterne():
    tr = Track(4.2)
    tr.add(rauschen(0.5, 250, 1000, [(0, 0), (0.25, 1), (0.5, 0)]), 0.45, 0.20)               # Licht wächst an
    for i, (n, at) in enumerate(((60, .55), (64, .72), (67, .89))):                          # warmer, liegender Akkord
        d = 2.6
        t = ts(d)
        y = (np.sin(2 * np.pi * NOTE(n) * t) + 0.3 * np.sin(4 * np.pi * NOTE(n) * t)) * env(d, [(0, 0), (0.6, 1), (1.6, 0.7), (d, 0)])
        tr.add(y, at, 0.10, -0.4 + 0.4 * i)
    for i, n in enumerate((72, 74, 76, 72, 74, 76, 79)):                                     # eigene kleine Laternen-Melodie
        tr.add(bell(NOTE(n), 1.2, 0.3), 1.00 + 0.27 * i, 0.24, 0.5 * np.sin(1.2 * i))
    for i in range(3):
        tr.add(whoosh(0.5, 250, 700), 0.80 + 0.62 * i, 0.16, 0.5 * (-1) ** i)
    tr.save("laterne", wet=0.32)


if __name__ == "__main__":
    import sys
    alle = "stern schneemann wuschel gespenst kuerbis nikolaus rakete dino clown hase biene sonne eis igel frosch eule roboter krake mond faultier einhorn katze schnecke wolke lebkuchen pinguin kaefer buntstift laterne".split()
    for name in sys.argv[1:] or alle:
        globals()[name]()
