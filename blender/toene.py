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

    def save(self, name, wet=0.16):
        n = int(0.7 * SR)
        out = []
        for ch in (self.L, self.R):
            ir = rng.standard_normal(n) * np.exp(-np.arange(n) / SR / 0.13)
            ir = filt(ir, "bandpass", (350, 6500))
            ir[: int(0.008 * SR)] = 0
            ir /= np.sqrt((ir ** 2).sum())
            out.append(ch + wet * fftconvolve(ch, ir)[: len(ch)])
        y = filt(np.stack(out), "highpass", 130)
        # sanft verdichten: Leises kommt auf dem Handy an, Lautes springt nicht heraus
        lev = np.sqrt(np.maximum(lfilter([1 - 0.9992], [1, -0.9992], (y ** 2).mean(0)), 1e-9))
        ref = np.percentile(lev, 92)
        y = y / np.maximum(lev / ref, 0.25) ** 0.45
        y = np.tanh(y / np.abs(y).max() * 1.9)
        y *= 0.89 / np.abs(y).max()
        k = int(0.12 * SR)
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


def giggle(tr, times, f, vowel, vol, d=0.13, size=1.0, pan=0.0, strong=None):
    """Lachsilben „h“ + Vokal; jede leicht anders"""
    for i, at in enumerate(times):
        s = strong[i] if strong else 1.0
        fi = f(i) * (1 + rng.normal(0, 0.012))
        h = formants(noise(0.07) * env(0.07, [(0, 0), (0.03, 1), (0.07, 0)]), [(0, vowel)], size)
        tr.add(h, at - 0.035, vol * 0.30 * s, pan)
        v = voice(d, [(0, fi * 0.93), (0.03, fi * 1.06), (d, fi * 0.80)], [(0, vowel)], [(0, 0), (0.016, 1), (d * 0.45, 0.75), (d, 0)], breath=0.16, size=size, vib=0)
        tr.add(v, at, vol * s, pan)


# ---------------------------------------------------------------- Klänge
def bell(f, d=0.9, bright=1.0):
    t = ts(d)
    y = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t / (d * q)) for r, a, q in
            ((1, 1, .30), (1.003, .5, .28), (2.0, .25, .18), (2.76, .35 * bright, .12), (5.40, .22 * bright, .05), (8.9, .08 * bright, .025)) if f * r < 17000)
    return y * np.clip(t / 0.002, 0, 1) * 0.5 * np.clip((d - t) / 0.03, 0, 1)


def marimba(f, d=0.45):
    t = ts(d)
    y = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.13) + 0.35 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t / 0.035) + 0.1 * np.sin(2 * np.pi * f * 9.2 * t) * np.exp(-t / 0.012)
    y[: int(.012 * SR)] += 0.25 * filt(noise(.012), "bandpass", (800, 4000)) * np.linspace(1, 0, int(.012 * SR))
    return y * np.clip(t / 0.0015, 0, 1) * 0.6 * np.clip((d - t) / 0.03, 0, 1)


def thud(f=170, soft=1.0, d=0.28):
    """weiches Aufkommen: kurzer tiefer Ton, der fällt, plus Stoffgeräusch (auch auf Handylautsprechern hörbar)"""
    t = ts(d)
    p = 2 * np.pi * np.cumsum(f * (1 + 1.3 * np.exp(-t / 0.018))) / SR
    y = (np.sin(p) + 0.4 * np.sin(2 * p) + 0.18 * np.sin(3 * p)) * np.exp(-t / 0.06)
    return (y + 0.45 * soft * filt(noise(d), "bandpass", (250, 1800)) * np.exp(-t / 0.045)) * np.clip(t / 0.002, 0, 1) * 0.7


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
    return y * np.sin(np.pi * np.arange(len(x)) / len(x)) ** 1.6 * 2.2


def boing(d=0.55, f0=170, f1=520):
    """Sprungfeder: steigender Ton mit schneller werdendem Wackeln"""
    t = ts(d)
    f = f0 + (f1 - f0) * (t / d) ** 0.55
    f = f * (1 + 0.16 * np.exp(-t / 0.22) * np.sin(2 * np.pi * np.cumsum(15 + 16 * t / d) / SR))
    p = 2 * np.pi * np.cumsum(f) / SR
    y = np.sin(p) + 0.45 * np.sin(2 * p) + 0.3 * np.sin(3 * p) + 0.12 * np.sin(5 * p)
    return y * np.exp(-t / 0.2) * np.clip(t / 0.003, 0, 1) * np.clip((d - t) / 0.05, 0, 1) * 0.5


def plopp(f0=350, f1=1500, d=0.09):
    t = ts(d)
    p = 2 * np.pi * np.cumsum(f0 * (f1 / f0) ** (t / d) ** 1.4) / SR
    y = np.sin(p) * np.exp(-t / 0.045) * np.clip(t / 0.002, 0, 1) * np.clip((d - t) / 0.01, 0, 1)
    y[: int(.006 * SR)] += 0.5 * noise(.006) * np.linspace(1, 0, int(.006 * SR))
    return y


def whistle(d, pts):
    t = ts(d)
    f = env(d, pts) * (1 + 0.012 * np.sin(2 * np.pi * 7 * t))
    p = 2 * np.pi * np.cumsum(f) / SR
    air = filt(noise(d), "bandpass", (900, 4000)) * 0.12
    return (np.sin(p) + 0.12 * np.sin(2 * p) + air) * np.clip(t / 0.03, 0, 1) * np.clip((d - t) / 0.05, 0, 1) * 0.5


def crunch(d=0.22):
    """Schritt im Schnee: viele kleine Knirscher"""
    y = np.zeros(int(d * SR))
    for _ in range(46):
        i = int(abs(rng.normal(0, 0.35)) * d * SR)
        m = int(rng.uniform(0.002, 0.008) * SR)
        if i + m < len(y):
            y[i:i + m] += rng.standard_normal(m) * np.linspace(1, 0, m) * rng.uniform(0.3, 1)
    return filt(y, "bandpass", (700, 5200)) * 1.1


NOTE = lambda n: 440 * 2 ** ((n - 69) / 12)


# ---------------------------------------------------------------- Figuren
def stern():
    tr = Track(3.5)
    # Ducken, Absprung mit „Juhuii!“, Luftzug der Drehung
    tr.add(voice(0.17, [(0, 480), (0.17, 620)], [(0, "m")], [(0, 0), (0.05, 1), (0.17, 0)]), 0.04, 0.45)
    tr.add(whoosh(0.62), 0.24, 0.55, env(0.62, [(0, -0.8), (0.62, 0.8)]))
    tr.add(voice(0.60, [(0, 560), (0.16, 830), (0.32, 960), (0.60, 700)], [(0, "u"), (0.12, "u"), (0.24, "i"), (0.6, "i")], [(0, 0), (0.05, 0.8), (0.3, 1), (0.6, 0)], breath=0.1), 0.27, 1.0)
    # Sternchen fliegen: Glitzer von innen nach außen
    for i, n in enumerate([84, 88, 91, 96, 93, 98, 100, 103, 100, 105, 108]):
        tr.add(bell(NOTE(n), 0.8), 0.36 + 0.068 * i, 0.34 * (1 - 0.045 * i), (-1) ** i * min(0.9, 0.2 + 0.08 * i))
    tr.add(thud(190), 0.86, 0.75)
    # Tänzchen: sechs Hüpfer im Takt, kleine Melodie, Kichern bei jedem Mundöffnen
    beats = [1.2 + 0.23 * i for i in range(6)]
    for i, (b, m, h) in enumerate(zip(beats, (72, 76, 79, 76, 81, 84), (79, 79, 84, 84, 88, 88))):
        side = 0.45 * (-1) ** i
        tr.add(thud(215, 0.7, 0.16), b, 0.30, side)
        tr.add(marimba(NOTE(m)), b, 0.62, side)
        tr.add(marimba(NOTE(m - 12)), b, 0.36, side)
        tr.add(bell(NOTE(h), 0.5, 0.7), b + 0.115, 0.20, -side)
    giggle(tr, [b + 0.075 for b in beats[:5]], lambda i: (800, 860, 780, 840, 740)[i], "i", 0.72)
    for i, n in enumerate((84, 88, 91, 96)):
        tr.add(bell(NOTE(n), 0.95), 2.56 + 0.035 * i, 0.38, -0.4 + 0.27 * i)
    tr.save("stern")


def schneemann():
    tr = Track(3.5)
    # Bibbern im Takt der Zitterkurve (alle 45 ms): „Brrrr“ und Zähneklappern
    d = 0.68
    t = ts(d)
    trem = 0.25 + 0.75 * np.clip(np.sin(2 * np.pi * 22.2 * t), 0, 1) ** 0.7
    tr.add(voice(d, [(0, 330), (0.3, 365), (d, 300)], [(0, "u"), (d, "y")], [(0, 0), (0.05, 1), (d - 0.1, 0.9), (d, 0)], breath=0.25, size=1.15, rough=0.02) * trem, 0.07, 1.05)
    for i in range(14):
        c = filt(noise(0.014), "bandpass", (1800, 4200)) * np.linspace(1, 0, int(0.014 * SR)) ** 2
        tr.add(c, 0.10 + 0.045 * i, 0.55, 0.25 * (-1) ** i)
    # Kopf ploppt hoch, Flöte steigt und fällt mit ihm, „Uuuh!“, Drehung
    tr.add(plopp(), 0.84, 1.0)
    tr.add(whistle(0.64, [(0, 620), (0.30, 1650), (0.64, 700)]), 0.86, 0.55)
    tr.add(whoosh(0.56, 400, 1700), 0.90, 0.35, env(0.56, [(0, 0.8), (0.28, -0.8), (0.56, 0.8)]))
    tr.add(voice(0.50, [(0, 400), (0.2, 560), (0.5, 430)], [(0, "u"), (0.2, "o"), (0.5, "u")], [(0, 0), (0.06, 1), (0.3, 0.9), (0.5, 0)], size=1.12), 0.92, 0.75)
    # Landung im Schnee
    tr.add(crunch(), 1.48, 0.9)
    tr.add(thud(160, 0.5), 1.49, 0.8)
    # herzliches „Hahaha“ und Schneeglitzern
    giggle(tr, [1.65, 1.805, 1.96, 2.115, 2.27], lambda i: (455, 440, 460, 415, 385)[i], "a", 0.95, d=0.145, size=1.12, strong=(1, .8, 1, .8, .85))
    g = np.random.default_rng(4)
    for i in range(15):
        tr.add(bell(NOTE(g.choice([88, 91, 93, 96, 98, 100, 103])), 0.8, 0.8), 1.08 + 0.105 * i + g.uniform(-.02, .02), 0.15 + 0.05 * (i % 3 == 0), g.uniform(-0.9, 0.9))
    for i, n in enumerate((79, 84, 88)):
        tr.add(bell(NOTE(n), 0.9), 2.52 + 0.06 * i, 0.32, -0.3 + 0.3 * i)
    tr.save("schneemann")


def wuschel():
    tr = Track(3.4)
    # Ducken mit kleinem „Hmp“, Sprungfeder, „Jippii!“
    tr.add(voice(0.18, [(0, 330), (0.18, 440)], [(0, "m")], [(0, 0), (0.05, 1), (0.18, 0)], size=1.2, rough=0.02), 0.04, 0.6)
    tr.add(boing(), 0.23, 0.95)
    tr.add(whoosh(0.60, 300, 1600), 0.25, 0.5, env(0.60, [(0, 0.8), (0.60, -0.8)]))
    tr.add(voice(0.13, [(0, 470), (0.13, 560)], [(0, "i")], [(0, 0), (0.03, 1), (0.13, 0)], size=1.15, rough=0.02), 0.31, 0.9)
    tr.add(voice(0.38, [(0, 640), (0.12, 760), (0.38, 520)], [(0, "i")], [(0, 0), (0.03, 1), (0.22, 0.9), (0.38, 0)], size=1.15, rough=0.02), 0.46, 1.0)
    # Plumps, kleiner Nachfederer
    tr.add(thud(150, 1.2, 0.34), 0.84, 1.15)
    tr.add(boing(0.25, 260, 330), 0.93, 0.28)
    # Kichern: betont, wenn der Mund weit offen ist (alle 0,22 s), dazwischen leiser
    n = 9
    giggle(tr, [1.12 + 0.11 * i for i in range(n)], lambda i: (620, 560, 650, 575, 660, 560, 620, 530, 560)[i], "i", 0.95, d=0.098, size=1.15, strong=[1 if i % 2 == 0 else 0.6 for i in range(n)])
    # Winken: weiches Fell-Wischen zu den Armausschlägen
    for i in range(5):
        tr.add(whoosh(0.15, 900, 2400), 1.20 + 0.17 * i, 0.16, 0.6)
    # zufriedenes „Hmmm“
    tr.add(voice(0.42, [(0, 430), (0.14, 500), (0.42, 340)], [(0, "m"), (0.15, "u"), (0.42, "m")], [(0, 0), (0.08, 1), (0.25, 0.8), (0.42, 0)], size=1.2), 2.24, 0.6)
    tr.save("wuschel")


if __name__ == "__main__":
    stern()
    schneemann()
    wuschel()
