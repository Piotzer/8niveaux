"""Petit moteur de synthèse pour les essais de style des 8 niveaux.

Chœur par synthèse à formants, cordes, cor, cor anglais, piano additif,
pizzicato, batterie, basse électro filtrée, réverbération à convolution.
"""
import subprocess
import re

import numpy as np
from scipy.ndimage import maximum_filter1d
from scipy.signal import butter, fftconvolve, lfilter

SR = 44100
rng = np.random.default_rng(11)

_NOTE = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def midi(n):
    if isinstance(n, (int, float, np.integer, np.floating)):
        return float(n)
    name, rest, acc = n[0].upper(), n[1:], 0
    while rest and rest[0] in "#b":
        acc += 1 if rest[0] == "#" else -1
        rest = rest[1:]
    return 12 * (int(rest) + 1) + _NOTE[name] + acc


def hz(n):
    return 440.0 * 2 ** ((midi(n) - 69) / 12)


def tt(dur):
    return np.arange(int(dur * SR)) / SR


# ------------------------------------------------------------------ outils
def one_pole_lp(x, fc):
    a = np.exp(-2 * np.pi * fc / SR)
    return lfilter([1 - a], [1, -a], x)


def smooth(x, tau):
    """Lissage exponentiel en partant de la première valeur."""
    a = np.exp(-1 / (tau * SR))
    x0 = x[0]
    return lfilter([1 - a], [1, -a], x - x0) + x0


def smooth_noise(n, fc, seed=None):
    r = np.random.default_rng(seed) if seed is not None else rng
    x = one_pole_lp(one_pole_lp(r.standard_normal(n), fc), fc)
    s = x.std()
    return x / s if s > 0 else x


def bp(x, lo, hi, order=2):
    nyq = SR / 2
    lo, hi = max(lo, 20) / nyq, min(hi, nyq * 0.95) / nyq
    b, a = butter(order, [lo, hi], "band")
    return lfilter(b, a, x)


def lp(x, fc, order=2):
    b, a = butter(order, min(fc, SR * 0.45) / (SR / 2))
    return lfilter(b, a, x)


def hp(x, fc, order=2):
    b, a = butter(order, fc / (SR / 2), "high")
    return lfilter(b, a, x)


def tv_lowpass(x, fc, q=0.9, block=64):
    """Passe-bas résonant dont la fréquence de coupure varie dans le temps (biquad RBJ par blocs)."""
    y = np.empty_like(x)
    zi = np.zeros(2)
    for i in range(0, len(x), block):
        f = float(np.clip(fc[min(i, len(fc) - 1)], 30, SR * 0.45))
        w = 2 * np.pi * f / SR
        al = np.sin(w) / (2 * q)
        c = np.cos(w)
        b = np.array([(1 - c) / 2, 1 - c, (1 - c) / 2])
        a = np.array([1 + al, -2 * c, 1 - al])
        y[i:i + block], zi = lfilter(b / a[0], a / a[0], x[i:i + block], zi=zi)
    return y


def saw(freq, phase0=None):
    """Dent de scie à bande limitée (polyBLEP) à partir d'une courbe de fréquence."""
    dt = freq / SR
    ph = np.cumsum(dt) + (rng.random() if phase0 is None else phase0)
    ph %= 1.0
    y = 2 * ph - 1
    m = ph < dt
    t = ph[m] / dt[m]
    y[m] -= t + t - t * t - 1
    m = ph > 1 - dt
    t = (ph[m] - 1) / dt[m]
    y[m] -= t * t + t + t + 1
    return y


def pan_st(x, pan):
    a = (pan + 1) * np.pi / 4
    return np.vstack([x * np.cos(a), x * np.sin(a)]) * np.sqrt(2)


# ------------------------------------------------------------------ formants (Csound, voix de chœur)
F = {
    "bass": {
        "a": [(600, 0, 60), (1040, -7, 70), (2250, -9, 110), (2450, -9, 120), (2750, -20, 130)],
        "e": [(400, 0, 40), (1620, -12, 80), (2400, -9, 100), (2800, -12, 120), (3100, -18, 120)],
        "o": [(400, 0, 40), (750, -11, 80), (2400, -21, 100), (2600, -20, 120), (2900, -40, 120)],
        "u": [(350, 0, 40), (600, -20, 80), (2400, -32, 100), (2675, -28, 120), (2950, -36, 120)],
    },
    "tenor": {
        "a": [(650, 0, 80), (1080, -6, 90), (2650, -7, 120), (2900, -8, 130), (3250, -22, 140)],
        "e": [(400, 0, 70), (1700, -14, 80), (2600, -12, 100), (3200, -14, 120), (3580, -20, 120)],
        "o": [(400, 0, 40), (800, -10, 80), (2600, -12, 100), (2800, -12, 120), (3000, -26, 120)],
        "u": [(350, 0, 40), (600, -20, 60), (2700, -17, 100), (2900, -14, 120), (3300, -26, 120)],
    },
    "alto": {
        "a": [(800, 0, 80), (1150, -4, 90), (2800, -20, 120), (3500, -36, 130), (4950, -60, 140)],
        "e": [(400, 0, 60), (1600, -24, 80), (2700, -30, 120), (3300, -35, 150), (4950, -60, 200)],
        "o": [(450, 0, 70), (800, -9, 80), (2830, -16, 100), (3500, -28, 130), (4950, -55, 135)],
        "u": [(325, 0, 50), (700, -12, 60), (2530, -30, 170), (3500, -40, 180), (4950, -64, 200)],
    },
    "soprano": {
        "a": [(800, 0, 80), (1150, -6, 90), (2900, -32, 120), (3900, -20, 130), (4950, -50, 140)],
        "e": [(350, 0, 60), (2000, -20, 100), (2800, -15, 120), (3600, -40, 150), (4950, -56, 200)],
        "o": [(450, 0, 70), (800, -11, 80), (2830, -22, 100), (3800, -22, 130), (4950, -50, 135)],
        "u": [(325, 0, 50), (700, -16, 60), (2700, -35, 170), (3800, -40, 180), (4950, -60, 200)],
    },
    # instruments à anche double
    "coranglais": {"a": [(950, 0, 260), (2300, -9, 380), (3600, -18, 500)]},
    "hautbois": {"a": [(1150, 0, 300), (2900, -8, 400), (4200, -18, 500)]},
}


def formant_bank(x, table, widen=1.7):
    y = np.zeros_like(x)
    for f, db, bw in table:
        bw = bw * widen
        lo, hi = f - bw / 2, f + bw / 2
        b, a = butter(1, [max(lo, 30) / (SR / 2), min(hi, SR * 0.45) / (SR / 2)], "band")
        y += 10 ** (db / 20) * lfilter(b, a, x)
    return y


# ------------------------------------------------------------------ pupitre (voix, cordes, cuivres…)
def part(events, total, kind="voice", voice="bass", n=4, detune=7, vib_rate=5.4, vib=0.22,
         jit_t=0.015, port=0.05, attack=0.15, release=0.35, spread=0.6, breath=0.04,
         cutoff=None, seed=0):
    """Un pupitre de n exécutants. events : (début s, durée s, note, vel=1, voyelle='a')."""
    r = np.random.default_rng(seed)
    N = int(total * SR)
    out = np.zeros((2, N))
    evs = []
    for e in events:
        t0, d, note = e[0], e[1], e[2]
        vel = e[3] if len(e) > 3 else 1.0
        vow = e[4] if len(e) > 4 else "a"
        evs.append((t0, d, midi(note), vel, vow))
    evs.sort(key=lambda e: e[0])
    if not evs:
        return out
    vowels = sorted({e[4] for e in evs}) if kind == "voice" else ["a"]
    pans = np.linspace(-spread, spread, n) if n > 1 else [0.0]
    for k in range(n):
        target = np.full(N, evs[0][2])
        amp = np.zeros(N)
        wts = {v: np.zeros(N) for v in vowels}
        cents = r.normal(0, detune)
        for (t0, d, m, vel, vow) in evs:
            t0 = t0 + r.normal(0, jit_t)
            i0 = max(0, int(t0 * SR))
            if i0 >= N:
                continue
            target[i0:] = m
            L = min(N - i0, int((d + release * 3) * SR))
            tl = np.arange(L) / SR
            a = min(attack, d * 0.6)
            env = np.where(tl < a, np.sin(np.clip(tl / a, 0, 1) * np.pi / 2) ** 2, 1.0)
            env = np.where(tl > d, np.exp(-(tl - d) / (release / 2.3)), env)
            amp[i0:i0 + L] = np.maximum(amp[i0:i0 + L], vel * env)
            if kind == "voice":
                for v in vowels:
                    wts[v][i0:] = 1.0 if v == vow else 0.0
        pitch = smooth(target, port) + cents / 100
        rate = vib_rate * (1 + r.normal(0, 0.06))
        vdepth = vib * (0.7 + 0.3 * smooth_noise(N, 0.3, seed=seed * 100 + k))
        tvec = np.arange(N) / SR
        wob = vdepth * np.sin(2 * np.pi * rate * tvec + r.random() * 6.28) + 0.06 * smooth_noise(N, 4, seed=seed * 100 + k + 50)
        f = 440 * 2 ** ((pitch + wob - 69) / 12)
        src = saw(f, r.random())
        amp_s = amp * (1 + 0.05 * smooth_noise(N, 3, seed=seed * 100 + k + 70))
        if kind == "voice":
            src = one_pole_lp(src, 900) * 3 + 0.25 * src
            src = src + breath * r.standard_normal(N)
            x = src * amp_s
            y = np.zeros(N)
            for v in vowels:
                w = smooth(wts[v], 0.03)
                y += w * formant_bank(x, F[voice][v])
            y = lp(y, 6000)
        elif kind == "strings":
            x = src * amp_s
            y = lp(hp(x, 70), 3200) + 0.4 * bp(x, 800, 1600, 1)
        elif kind == "horn":
            x = src * amp_s
            y = lp(lp(x, 1300), 2500, 1) + 0.15 * bp(x, 350, 700, 1)
        elif kind == "reed":
            x = (src + 0.6 * saw(f * 2, r.random())) * amp_s
            y = formant_bank(x, F[voice]["a"], widen=1.0) * 2.0 + 0.15 * lp(x, 700)
        elif kind == "pad":
            x = src * amp_s
            y = tv_lowpass(x, cutoff if cutoff is not None else np.full(N, 2000), q=0.8)
        else:
            raise ValueError(kind)
        out += pan_st(y, float(np.clip(pans[k] + r.normal(0, 0.05), -1, 1)))
    return out / np.sqrt(n)


# ------------------------------------------------------------------ instruments percussifs
def piano(note, dur, vel=0.8, cents=0.0, string_detune=2.5):
    f0 = hz(note) * 2 ** (cents / 1200)
    T0 = float(np.interp(np.log2(f0), [np.log2(55), np.log2(1200)], [7.0, 1.4]))
    L = int((min(dur, T0 * 1.3) + 0.35) * SR)
    t = np.arange(L) / SR
    y = np.zeros(L)
    B = 0.00035
    det = 2 ** (string_detune / 1200)
    bright = 0.35 + 0.8 * vel
    for k in range(1, 26):
        fk = k * f0 * np.sqrt(1 + B * k * k)
        if fk > 12000:
            break
        a = (1 / k) * np.exp(-(k - 1) * 0.22 / bright)
        Tk = T0 / (1 + 0.4 * (k - 1))
        ph = rng.random() * 6.28
        y += a * np.exp(-t / Tk) * (np.sin(2 * np.pi * fk * t + ph) + 0.85 * np.sin(2 * np.pi * fk * det * t + ph + 1.1))
    y *= 0.5 + 0.5 * np.exp(-t / 0.3)
    di = int(dur * SR)
    if di < L:
        y[di:] *= np.exp(-(t[di:] - dur) / 0.06)
    hn = int(0.015 * SR)
    h = rng.standard_normal(hn) * np.exp(-np.arange(hn) / (0.002 * SR))
    y[:hn] += 0.25 * vel * bp(h, min(f0 * 2, 3000), min(f0 * 10, 12000))
    a = int(0.003 * SR)
    y[:a] *= np.linspace(0, 1, a)
    return 0.45 * vel * y


def pluck(note, vel=1.0, T=0.7, bright=0.6):
    f0 = hz(note)
    L = int(T * 2.2 * SR)
    t = np.arange(L) / SR
    y = np.zeros(L)
    for k in range(1, 16):
        fk = k * f0 * (1 + 0.0003 * k * k)
        if fk > 9000:
            break
        a = np.exp(-(k - 1) * (1.1 - bright)) / k ** 0.8
        y += a * np.exp(-t / (T / (1 + 0.9 * (k - 1)))) * np.sin(2 * np.pi * fk * t + rng.random() * 6.28)
    y = y + 0.4 * bp(y, 180, 500, 1)
    a = int(0.004 * SR)
    y[:a] *= np.linspace(0, 1, a)
    return 0.5 * vel * y


def kick(dur=0.6, punch=1.0, f_hi=130, f_lo=46, decay=0.33, drive=1.5):
    t = tt(dur)
    f = f_lo + (f_hi - f_lo) * np.exp(-t / 0.035)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / decay)
    c = rng.standard_normal(len(t)) * np.exp(-t / 0.003)
    y += 0.25 * punch * hp(c, 1500)
    return np.tanh(drive * y) / np.tanh(drive)


def snare(dur=0.45, tone=190, decay=0.16):
    t = tt(dur)
    n = bp(rng.standard_normal(len(t)), 1200, 8000) * np.exp(-t / decay)
    b = np.sin(2 * np.pi * tone * t) * np.exp(-t / 0.07)
    return 0.8 * n + 0.6 * b


def hat(dur=0.08, open_=False):
    t = tt(0.5 if open_ else dur)
    n = hp(rng.standard_normal(len(t)), 7000, 2) * np.exp(-t / (0.18 if open_ else 0.025))
    return 0.6 * n


def clap_one(spread=0.0):
    t = tt(0.35)
    env = np.zeros(len(t))
    for d in (0.0, 0.011, 0.022):
        env += np.exp(-np.clip(t - d - spread, 0, None) / 0.004) * (t >= d + spread)
    env += 0.5 * np.exp(-np.clip(t - 0.03 - spread, 0, None) / 0.09) * (t >= 0.03 + spread)
    return bp(rng.standard_normal(len(t)), 900, 2800) * env


def crowd_clap(n=14, jitter=0.014):
    y = np.zeros(int(0.45 * SR))
    for _ in range(n):
        c = clap_one(abs(rng.normal(0, jitter)))
        c = bp(c, rng.uniform(700, 1100), rng.uniform(2200, 3500))
        y[:len(c)] += c * rng.uniform(0.6, 1.0)
    return y / np.sqrt(n)


def tom(note="A1", dur=1.2, decay=0.45):
    t = tt(dur)
    f0 = hz(note)
    f = f0 * (1 + 0.6 * np.exp(-t / 0.05))
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / decay)
    y += 0.3 * lp(rng.standard_normal(len(t)), 900) * np.exp(-t / 0.05)
    return np.tanh(1.8 * y)


def sub808(note, dur, decay=0.9):
    t = tt(dur + 0.1)
    f0 = hz(note)
    f = f0 * (1 + 0.5 * np.exp(-t / 0.03))
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / decay)
    rel = np.clip((dur + 0.1 - t) / 0.08, 0, 1)
    return np.tanh(1.6 * y * rel)


def tamb(dur=0.2):
    t = tt(dur)
    n = rng.standard_normal(len(t))
    y = bp(n, 5500, 12000) * np.exp(-t / 0.05)
    return 0.6 * y


def crash(dur=3.0):
    t = tt(dur)
    n = hp(rng.standard_normal(len(t)), 3500) * np.exp(-t / 0.9)
    ring = sum(np.sin(2 * np.pi * f * t + rng.random() * 6) for f in (3170, 4410, 5230, 6870, 8130)) * 0.06
    return 0.5 * (n + ring * np.exp(-t / 1.2))


def riser(dur, f0=300, f1=7000):
    n = int(dur * SR)
    t = np.arange(n) / SR
    fc = f0 * (f1 / f0) ** (t / dur)
    y = tv_lowpass(rng.standard_normal(n), fc, q=2.0)
    return y * (t / dur) ** 2


def air(dur, fc=500):
    n = int(dur * SR)
    return lp(rng.standard_normal(n), fc) * (1 + 0.4 * smooth_noise(n, 0.3))


# ------------------------------------------------------------------ mixage
def make_ir(rt=2.5, damp=3500, predelay=0.025, seed=3):
    r = np.random.default_rng(seed)
    L = int(rt * 1.3 * SR)
    t = np.arange(L) / SR
    irs = []
    for c in range(2):
        n = r.standard_normal(L)
        dark = one_pole_lp(one_pole_lp(n, damp), damp * 1.5) * 1.6
        ir = 0.35 * n * np.exp(-6.9 * t / (rt * 0.35)) + dark * np.exp(-6.9 * t / rt)
        ir *= np.clip(t / 0.012, 0, 1)
        ir = np.concatenate([np.zeros(int(predelay * SR) + c * 37), ir])
        ir /= np.sqrt(np.sum(ir ** 2))
        irs.append(ir)
    return irs


class Mix:
    def __init__(self, dur, rt=2.5, damp=3500):
        self.n = int(dur * SR)
        self.dry = np.zeros((2, self.n))
        self.send = np.zeros((2, self.n))
        self.rt, self.damp = rt, damp

    def add(self, sig, t, gain=1.0, pan=0.0, rev=0.2):
        sig = np.asarray(sig, dtype=float)
        st = pan_st(sig, pan) if sig.ndim == 1 else sig
        i = int(round(t * SR))
        if i < 0:
            st, i = st[:, -i:], 0
        if i >= self.n:
            return
        m = min(st.shape[1], self.n - i)
        self.dry[:, i:i + m] += st[:, :m] * gain
        self.send[:, i:i + m] += st[:, :m] * gain * rev

    def render(self, fade_out=1.0):
        irs = make_ir(self.rt, self.damp)
        wet = np.vstack([fftconvolve(self.send[c], irs[c])[:self.n] for c in range(2)])
        wet = np.vstack([hp(w, 160, 1) for w in wet])
        y = self.dry + wet
        y = np.vstack([hp(ch, 25, 2) for ch in y])
        if fade_out:
            k = int(fade_out * SR)
            y[:, -k:] *= np.linspace(1, 0, k) ** 1.5
        return y


def limiter(y, ceiling_db=-1.2, release=0.08):
    thr = 10 ** (ceiling_db / 20)
    peak = maximum_filter1d(np.max(np.abs(y), axis=0), size=int(0.004 * SR))
    g = np.minimum(1.0, thr / np.maximum(peak, 1e-9))
    # attaque immédiate, relâchement lissé
    a = np.exp(-1 / (release * SR))
    gs = np.empty_like(g)
    cur = 1.0
    # lissage vectorisé : filtre de minimum glissant puis passe-bas
    gmin = -maximum_filter1d(-g, size=int(0.006 * SR))
    gs = lfilter([1 - a], [1, -a], gmin - 1) + 1
    gs = np.minimum(gs, gmin)
    return y * gs


def lufs(path):
    out = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128=peak=true",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    i = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", out)[-1])
    p = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", out)[-1])
    return i, p


def export(y, base, target=-16.0):
    from scipy.io import wavfile
    y = y / max(1e-9, np.max(np.abs(y))) * 0.5
    tmp = base + ".tmp.wav"
    wavfile.write(tmp, SR, (y.T * 32767).astype(np.int16))
    i, _ = lufs(tmp)
    y = y * 10 ** ((target - i) / 20)
    y = limiter(y)
    y = np.clip(y, -0.98, 0.98)
    wavfile.write(base + ".wav", SR, (y.T * 32767).astype(np.int16))
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", base + ".wav",
                    "-codec:a", "libmp3lame", "-b:a", "192k", base + ".mp3"], check=True)
    import os
    os.remove(tmp)
    return lufs(base + ".wav")
