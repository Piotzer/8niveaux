"""Quatre essais de style de 30 s sur le thème des 8 niveaux (A3 C4 D4 E4 D4 A3)."""
import sys

import numpy as np

from synth import (SR, Mix, air, crash, crowd_clap, export, hat, hz, kick, midi, part, piano, pluck,
                   riser, rng, saw, snare, sub808, tamb, tom, tv_lowpass, lp, hp, smooth_noise)

THEME = [57, 60, 62, 64, 62, 57]          # la, do, ré, mi, ré, la
RHY = [0.5, 0.5, 1, 1, 0.5, 4.5]          # une phrase de 8 temps


def phrase(t0, beat, shift=0, rhy=RHY, notes=THEME, vel=1.0, vowels=None, legato=1.04):
    ev, t = [], t0
    for i, (n, b) in enumerate(zip(notes, rhy)):
        v = vowels[i] if vowels else "a"
        ev.append((t, b * beat * legato, n + shift, vel, v))
        t += b * beat
    return ev


def norm(x, db):
    """Ramène un pupitre à un niveau RMS donné (mesuré sur sa partie active)."""
    a = np.abs(x).max(axis=0) if x.ndim == 2 else np.abs(x)
    act = a > a.max() * 0.03
    r = np.sqrt(np.mean((x if x.ndim == 1 else x.mean(axis=0))[act] ** 2)) + 1e-12
    return x * 10 ** (db / 20) / r


def chord_events(segments, t0, beat, voicing, voice, vel=0.8, vowel="a", overlap=1.03):
    ev = []
    for (b0, b1, ch) in segments:
        ev.append((t0 + b0 * beat, (b1 - b0) * beat * overlap, voicing[ch][voice], vel, vowel))
    return ev


def sidechain(n, kicks, depth=0.6, rel=0.16):
    g = np.ones(n)
    for t in kicks:
        i = int(t * SR)
        L = min(n - i, int(rel * 4 * SR))
        if L <= 0:
            continue
        tl = np.arange(L) / SR
        g[i:i + L] = np.minimum(g[i:i + L], 1 - depth * np.exp(-tl / rel))
    return g


# ====================================================================== 1. Chœur et pulsation
def choeur_pulsation():
    D, beat = 31.0, 0.5
    m = Mix(D, rt=3.2, damp=3000)
    N = int(D * SR)
    A = [(0, 2, "Am"), (2, 3.5, "C"), (3.5, 8, "F")]
    B = [(0, 2, "Am"), (2, 3.5, "C"), (3.5, 6, "Dm"), (6, 8, "Am")]
    V = {
        "Am": {"T2": "E3", "Bar": "C3", "B": "A2", "Oct": "A1", "Al": "E4"},
        "C": {"T2": "G3", "Bar": "E3", "B": "C3", "Oct": "C2", "Al": "E4"},
        "F": {"T2": "F3", "Bar": "C3", "B": "F2", "Oct": "F1", "Al": "F4"},
        "Dm": {"T2": "F3", "Bar": "D3", "B": "A2", "Oct": "D2", "Al": "F4"},
    }
    # --- 0-8 s : ison (bourdon chanté) puis une voix de basse seule chante le thème
    ison = part([(0.2, 8.0, "A2", 0.9, "o")], D, voice="bass", n=4, attack=2.5, release=1.6, vib=0.08, seed=1)
    ison += part([(0.2, 8.0, "A1", 1.0, "o")], D, voice="bass", n=3, attack=2.5, release=1.6, vib=0.06, seed=2)
    m.add(norm(ison, -24), 0, rev=0.5)
    solo = part(phrase(4.0, beat, shift=-12, vowels=["o"] * 6), D, voice="bass", n=2, detune=4,
                attack=0.1, vib=0.3, seed=3)
    m.add(norm(solo, -22), 0, rev=0.55)
    m.add(air(8.5, 400) * np.clip(np.linspace(-1, 3, int(8.5 * SR)), 0, 1) * np.clip(np.linspace(4, 0, int(8.5 * SR)), 0, 1), 0,
          0.004, rev=0.3)
    # battement de cœur étouffé
    for i, t in enumerate(np.arange(6.0, 8.0, beat)):
        m.add(lp(kick(), 400), t, 0.25 + 0.12 * i, rev=0.1)

    # --- 8-24 s : chœur d'hommes puis chœur mixte sur pulsation électro
    starts = [(8.0, A), (12.0, B), (16.0, A), (20.0, B)]
    men = {"T1": [], "T2": [], "Bar": [], "B": [], "Oct": []}
    women = {"S": [], "Al": []}
    for k, (t0, seg) in enumerate(starts):
        vow = ["a"] * 6
        men["T1"] += phrase(t0, beat, 0, vowels=vow)
        for v in ("T2", "Bar", "B", "Oct"):
            men[v] += chord_events(seg, t0, beat, V, v, vel=0.8)
        if t0 >= 16:
            women["S"] += phrase(t0, beat, 12, vowels=vow)
            women["Al"] += chord_events(seg, t0, beat, V, "Al", vel=0.8)
    # --- 24-30 s : le beat s'arrête, grand accord de fa puis la majeur
    finale = {
        "S": [("A4", "o"), ("C#5", "a")], "Al": [("F4", "o"), ("A4", "a")], "T1": [("C4", "o"), ("E4", "a")],
        "T2": [("A3", "o"), ("C#4", "a")], "Bar": [("F3", "o"), ("A3", "a")], "B": [("C3", "o"), ("E3", "a")],
        "Oct": [("F1", "o"), ("A1", "a")],
    }
    for v, ((n1, v1), (n2, v2)) in finale.items():
        ev = [(24.0, 2.6, n1, 0.9, v1), (26.5, 3.6, n2, 1.0, v2)]
        (women if v in women else men)[v] += ev
    kinds = {"T1": "tenor", "T2": "tenor", "Bar": "bass", "B": "bass", "Oct": "bass", "S": "soprano", "Al": "alto"}
    levels = {"T1": -20, "T2": -26, "Bar": -26, "B": -25, "Oct": -26, "S": -21, "Al": -27}
    pans = {"T1": -0.15, "T2": 0.3, "Bar": -0.3, "B": 0.1, "Oct": 0.0, "S": 0.2, "Al": -0.25}
    kicks = list(np.arange(8.0, 24.0, beat)) + [24.0]
    sc = sidechain(N, kicks[:-1], depth=0.25, rel=0.2)
    for i, (v, ev) in enumerate({**men, **women}.items()):
        x = part(ev, D, voice=kinds[v], n=5, detune=9, attack=0.12, release=0.6, spread=0.35, seed=10 + i)
        x = norm(x, levels[v]) * sc
        # placer le pupitre dans l'espace
        x = np.vstack([x[0] * (1 - max(0, pans[v])), x[1] * (1 + min(0, pans[v]))])
        m.add(x, 0, rev=0.45)

    # batterie
    for t in kicks:
        m.add(kick(drive=2.2), t, 0.42 if t < 24 else 0.6, rev=0.05)
    for t in np.arange(8.0, 24.0, beat):
        m.add(hat(), t + beat / 2, 0.16, pan=0.25, rev=0.05)
        if t >= 16:
            m.add(hat(0.05), t + beat / 4, 0.06, pan=-0.3, rev=0.05)
            m.add(hat(0.05), t + 3 * beat / 4, 0.06, pan=-0.3, rev=0.05)
    for t in np.arange(12.0, 22.0, 2 * beat):
        m.add(snare(decay=0.12), t + beat, 0.22, rev=0.25)
    roll = list(np.arange(22.0, 23.0, beat / 2)) + list(np.arange(23.0, 23.5, beat / 4)) + list(np.arange(23.5, 24.0, beat / 8))
    for i, t in enumerate(roll):
        m.add(snare(decay=0.08), t, 0.08 + 0.2 * i / len(roll), rev=0.25)
    m.add(riser(4.0), 20.0, 0.05, rev=0.4)
    m.add(crash(), 24.0, 0.25, rev=0.4)
    m.add(sub808("A1", 3.0, decay=1.2), 24.0, 0.5, rev=0.1)

    # basse saw pompée, octave rebondissante (8-24 s)
    root = {"Am": 33, "C": 36, "F": 29, "Dm": 38}
    n0, n1 = int(8.0 * SR), int(24.0 * SR)
    f = np.full(N, hz(33))
    gate = np.zeros(N)
    fc = np.zeros(N)
    for t0, seg in starts:
        for (b0, b1, ch) in seg:
            for e in np.arange(b0, b1, 0.5):
                t = t0 + e * beat
                i = int(t * SR)
                L = int(beat / 2 * 0.85 * SR)
                note = root[ch] + (12 if (e * 2) % 2 == 1 else 0)
                f[i:i + int(beat / 2 * SR)] = hz(note)
                tl = np.arange(L) / SR
                gate[i:i + L] = np.minimum(1, tl / 0.004) * np.exp(-tl / 0.5)
                prog = (t - 8.0) / 16.0
                fc[i:i + int(beat / 2 * SR)] = (250 + 900 * prog) + (900 + 3200 * prog) * np.exp(-np.arange(int(beat / 2 * SR)) / SR / 0.07)
    bass = saw(f) + saw(f * 1.006) + 0.6 * np.sin(2 * np.pi * np.cumsum(f) / SR)
    bass = tv_lowpass(bass * gate, np.maximum(fc, 80), q=2.2)
    bass = np.tanh(2.0 * bass / np.abs(bass).max()) * sidechain(N, kicks, depth=0.8, rel=0.12)
    m.add(norm(bass, -24), 0, rev=0.08)

    # arpège en doubles croches (16-24 s)
    arp_notes = {"Am": [69, 72, 76, 81], "C": [67, 72, 76, 79], "F": [69, 72, 77, 81], "Dm": [69, 74, 77, 81]}
    for t0, seg in starts[2:]:
        k = 0
        for (b0, b1, ch) in seg:
            for e in np.arange(b0, b1, 0.25):
                t = t0 + e * beat
                note = arp_notes[ch][k % 4]
                k += 1
                L = int(0.12 * SR)
                tl = np.arange(L) / SR
                x = saw(np.full(L, hz(note))) + saw(np.full(L, hz(note) * 1.004))
                x = lp(x, 1800 + 2000 * (t - 16) / 8) * np.exp(-tl / 0.05)
                m.add(x, t, 0.035 + 0.03 * (t - 16) / 8, pan=0.45 if k % 2 else -0.45, rev=0.35)
    return m.render(fade_out=1.2)


# ====================================================================== 2. Britell à la russe
def britell():
    D, beat = 31.0, 60 / 88
    bar = 4 * beat
    m = Mix(D, rt=2.6, damp=4000)
    N = int(D * SR)

    def pno(t, note, dur, vel, pan=0.0, rev=0.3, gain=1.0):
        m.add(piano(note, dur, vel, cents=rng.normal(0, 6)), t, gain, pan=pan, rev=rev)

    # mesures 1-4 : piano seul, puis le beat entre
    for k, (t0, ch2) in enumerate([(0.0, "F"), (2 * bar, "Dm")]):
        for (n, b, d) in zip(THEME, np.cumsum([0] + RHY[:-1]), RHY):
            pno(t0 + b * beat, n + 12, d * beat * 1.05, 0.7, pan=0.15)
            pno(t0 + b * beat, n + 24, d * beat * 1.05, 0.45, pan=0.25)
        pno(t0, "A1", bar * 1.02, 0.7, pan=-0.3)
        pno(t0, "A2", bar * 1.02, 0.6, pan=-0.3)
        if ch2 == "F":
            pno(t0 + bar, "F1", bar, 0.7, pan=-0.3)
            pno(t0 + bar, "F2", bar, 0.6, pan=-0.3)
            for n in ("F3", "A3", "C4"):
                pno(t0 + bar + 2 * beat, n, 2 * beat, 0.35, pan=-0.05)
        else:
            pno(t0 + bar, "D2", 2 * beat, 0.7, pan=-0.3)
            pno(t0 + bar, "D3", 2 * beat, 0.55, pan=-0.3)
            pno(t0 + bar + 2 * beat, "A1", 2 * beat, 0.7, pan=-0.3)
            pno(t0 + bar + 2 * beat, "A2", 2 * beat, 0.55, pan=-0.3)
        for n in ("E3", "A3", "C4"):
            pno(t0 + 2 * beat, n, 2 * beat, 0.3, pan=-0.05)

    # mesures 5-8 : les cordes prennent le thème, le piano pulse en croches
    prog = ["Am", "F", "Dm", "E"]
    ch_notes = {"Am": ["A3", "C4", "E4"], "F": ["A3", "C4", "F4"], "Dm": ["A3", "D4", "F4"], "E": ["G#3", "B3", "E4"],
                "A": ["A3", "C4", "E4"]}
    roots = {"Am": "A1", "F": "F1", "Dm": "D2", "E": "E1"}
    t5 = 4 * bar
    for i, ch in enumerate(prog):
        tb = t5 + i * bar
        for e in range(8):
            for n in ch_notes[ch]:
                pno(tb + e * beat / 2, n, beat / 2 * 0.9, 0.22 + 0.06 * (e % 2 == 0), pan=0.05, rev=0.25)
        pno(tb, roots[ch], bar, 0.75, pan=-0.3)
        pno(tb, midi(roots[ch]) + 12, bar, 0.6, pan=-0.3)
    vio = phrase(t5, beat, 12, vowels=None) + phrase(t5 + 2 * bar, beat, 12, rhy=[0.5, 0.5, 1, 1, 0.5, 1, 3.5],
                                                       notes=[57, 60, 62, 64, 62, 57, 56])
    cello = [(t5 + k * 2 * beat, 2 * beat * 1.03, n) for k, n in enumerate(["A3", "G3", "F3", "E3", "D3", "F3", "E3", "E3"])]
    pad = []
    pad_v = {"Am": ["C4", "E4"], "F": ["C4", "F4"], "Dm": ["D4", "F4"], "E": ["G#3", "B3", "E4"], "A": ["C4", "E4"]}
    for i, ch in enumerate(prog):
        pad += [(t5 + i * bar, bar * 1.02, n, 0.7) for n in pad_v[ch]]

    # mesures 9-10 : sommet ; mesure 11 : le beat s'arrête
    t9 = 8 * bar
    rhy_c = [0.5, 0.5, 1, 1, 0.5, 1, 3.5]
    not_c = [57, 60, 62, 64, 62, 57, 56]
    vio += phrase(t9, beat, 12, rhy=rhy_c, notes=not_c)
    vio_hi = phrase(t9, beat, 24, rhy=rhy_c, notes=not_c, vel=0.8)
    cello += [(t9, 2 * beat, "A2"), (t9 + 2 * beat, 2 * beat, "C3"), (t9 + bar, beat * 1.03, "F2"), (t9 + bar + beat, 3 * beat, "E2")]
    pad += [(t9, bar, n, 0.9) for n in ("A3", "C4", "E4")]
    pad += [(t9 + bar, beat, n, 0.9) for n in ("A3", "C4", "F4")] + [(t9 + bar + beat, 3 * beat, n, 0.9) for n in ("G#3", "B3", "E4")]
    for (tb, ch) in [(t9, "Am"), (t9 + bar, "F"), (t9 + bar + beat, "E")]:
        for n in ch_notes[ch]:
            pno(tb, midi(n) + 12, 2 * beat if ch == "Am" else beat * 3, 0.6, pan=0.1)
        pno(tb, roots[ch], 2 * beat, 0.85, pan=-0.3)
        pno(tb, midi(roots[ch]) + 12, 2 * beat, 0.7, pan=-0.3)
    t11 = 10 * bar
    vio += [(t11, 3.0, 69, 0.8)]
    pad += [(t11, 3.2, n, 0.7) for n in ("A3", "C4", "E4")]
    cello += [(t11, 3.2, "A2")]
    for n in ("A1", "A2", "E3", "A3", "C4"):
        pno(t11, n, 3.4, 0.6, pan=-0.1)
    pno(t11 + 1.2, "A5", 2.0, 0.3, pan=0.35, rev=0.5)

    m.add(norm(part(vio, D, kind="strings", n=8, detune=8, vib=0.16, attack=0.08, release=0.5, spread=0.5, seed=21), -21), 0, rev=0.4)
    m.add(norm(part(vio_hi, D, kind="strings", n=6, detune=8, vib=0.16, attack=0.08, release=0.5, spread=0.6, seed=22), -26), 0, rev=0.4)
    m.add(norm(part(cello, D, kind="strings", n=5, detune=7, vib=0.18, attack=0.15, release=0.6, spread=0.3, seed=23), -24), 0, rev=0.35)
    m.add(norm(part(pad, D, kind="strings", n=6, detune=7, vib=0.12, attack=0.4, release=0.8, spread=0.7, seed=24), -29), 0, rev=0.45)

    # beat hip-hop (mesures 3 à 10)
    t_on, t_off = 2 * bar, 10 * bar
    for tb in np.arange(t_on, t_off - 1e-6, bar):
        for b in (0, 2.5):
            m.add(kick(decay=0.45, f_hi=110, f_lo=48, drive=2.5), tb + b * beat, 0.6, rev=0.05)
        for b in (1, 3):
            m.add(snare(decay=0.2, tone=180), tb + b * beat, 0.42, rev=0.45)
        for e in range(8):
            sw = 0.07 * beat if e % 2 else 0
            m.add(hat(0.06), tb + e * beat / 2 + sw, 0.12 if e % 2 == 0 else 0.07, pan=0.3, rev=0.08)
    bass_line = [(2 * bar, "A1", 2.5), (2 * bar + 2.5 * beat, "A1", 1.5), (3 * bar, "D2", 2), (3 * bar + 2 * beat, "A1", 2)]
    for i, ch in enumerate(prog):
        bass_line += [(t5 + i * bar, roots[ch] if ch != "E" else "E2", 2.5), (t5 + i * bar + 2.5 * beat, roots[ch] if ch != "E" else "E2", 1.5)]
    bass_line += [(t9, "A1", 4), (t9 + bar, "F1", 1), (t9 + bar + beat, "E1", 3)]
    for (t, n, b) in bass_line:
        m.add(sub808(n, b * beat * 0.95), t, 0.32, rev=0.02)
    m.add(crash(), t9, 0.18, rev=0.3)
    m.add(crash(), 4 * bar, 0.1, rev=0.3)
    return m.render(fade_out=1.0)


# ====================================================================== 3. Steppe symphonique
def steppe():
    D, beat = 31.0, 60 / 72
    m = Mix(D, rt=3.0, damp=3200)
    # pédale aiguë des violons (comme chez Borodine)
    ped = part([(0.3, 29.5, "E6", 0.6)], D, kind="strings", n=3, detune=4, vib=0.04, attack=2.5, release=2.0, seed=31)
    m.add(norm(lp(ped, 2500), -36), 0, rev=0.5)

    harmA = [(0, 2, "Am"), (2, 4, "Dm"), (4, 6, "Am"), (6, 7, "Dm"), (7, 10, "Am")]
    harmC = [(0, 2, "Am"), (2, 4, "Dm"), (4, 6, "Am"), (6, 7, "E7"), (7, 10, "Am")]
    tA, tB, tC = 2 * beat, 12 * beat, 24 * beat
    pz = {"Am": ("A2", "E2"), "Dm": ("D3", "A2"), "E7": ("E2", "B1")}
    plan = [(0, 2, "Am")] + [(2 + a, 2 + b, c) for a, b, c in harmA] + [(12, 24, "Am")] + [(24 + a, 24 + b, c) for a, b, c in harmC]
    for (b0, b1, ch) in plan:
        for i, b in enumerate(np.arange(b0, b1)):
            m.add(pluck(pz[ch][int(b) % 2], 0.9, T=0.5, bright=0.45), b * beat, 0.5, pan=-0.2, rev=0.3)
    m.add(pluck("A2", 1.0, T=1.2), 34 * beat, 0.6, pan=-0.2, rev=0.4)
    m.add(pluck("A1", 1.0, T=1.5), 34 * beat, 0.5, pan=-0.2, rev=0.4)

    slow = [1, 1, 2, 2, 1, 3]
    # A : le cor chante le thème russe
    horn = phrase(tA, beat, 0, rhy=slow, legato=1.02)
    # C : les violons reprennent le thème, le cor le double doucement
    horn += phrase(tC, beat, 0, rhy=slow, vel=0.55, legato=1.02)
    m.add(norm(part(horn, D, kind="horn", n=2, detune=4, vib=0.06, attack=0.12, release=0.5, spread=0.2, seed=32), -21), 0, pan=0, rev=0.45)
    vio = phrase(tC, beat, 12, rhy=slow, legato=1.02)
    m.add(norm(part(vio, D, kind="strings", n=8, detune=8, vib=0.17, attack=0.2, release=0.7, spread=0.5, seed=33), -22), 0, rev=0.45)

    # B : le cor anglais chante la mélodie orientale
    orient = [("E5", 1), ("F5", .5), ("E5", .5), ("D5", .5), ("C5", .5), ("B4", 1), ("C5", .5), ("B4", .25), ("A4", .25),
              ("G#4", 1), ("A4", .5), ("B4", .5), ("C5", 1), ("D5", .5), ("C5", .5), ("B4", .5), ("A4", 2.5)]
    # C : contre-chant du cor anglais sous les violons
    counter = [("E4", 1), ("D4", .5), ("C4", .5), ("F4", 1), ("E4", .5), ("D4", .5), ("C4", 1), ("B3", .5), ("C4", .5),
               ("B3", .5), ("G#3", .5), ("A3", 1.5), ("B3", .25), ("A3", .25), ("G#3", .5), ("A3", 1.5)]
    ev, t = [], tB
    for n, b in orient:
        ev.append((t, b * beat * 1.02, n, 0.9))
        t += b * beat
    t = tC
    for n, b in counter:
        ev.append((t, b * beat * 1.02, n, 0.85))
        t += b * beat
    ca = part(ev, D, kind="reed", voice="coranglais", n=1, detune=0, vib=0.16, vib_rate=5.6, port=0.07,
              attack=0.06, release=0.4, seed=34)
    m.add(norm(ca, -21), 0, pan=0.2, rev=0.4)

    # nappe de cordes graves (altos, violoncelles)
    voic = {"Am": ["E3", "A3", "C4"], "Dm": ["D3", "F3", "A3"], "E7": ["D3", "G#3", "B3"]}
    pad = []
    for (b0, b1, ch) in [(2 + a, 2 + b, c) for a, b, c in harmA]:
        pad += [(b0 * beat, (b1 - b0) * beat * 1.03, n, 0.5) for n in voic[ch]]
    pad += [(tB, 12 * beat, n, 0.45) for n in ("E3", "A3")]
    for (b0, b1, ch) in [(24 + a, 24 + b, c) for a, b, c in harmC]:
        pad += [(b0 * beat, (b1 - b0) * beat * 1.03, n, 0.9) for n in voic[ch]]
    pad += [(34 * beat, 2.0, n, 0.7) for n in ("A2", "E3", "A3", "C4")]
    m.add(norm(part(pad, D, kind="strings", n=6, detune=7, vib=0.12, attack=0.5, release=1.0, spread=0.7, seed=35), -28), 0, rev=0.5)
    return m.render(fade_out=1.5)


# ====================================================================== 4. Hymne de foule
def foule():
    D, beat = 31.0, 60 / 112
    bar = 4 * beat
    m = Mix(D, rt=2.2, damp=4500)
    P = [bar * (1 + 2 * k) for k in range(6)]            # six phrases de deux mesures
    second = ["F", "Dm", "F", "Dm", "F", "E"]
    t_end = bar * 13
    ev_vow = ["e", "o", "e", "o", "e", "o"]
    men, women, bass_v, harm, desc = [], [], [], [], []
    last_h = {"F": 60, "Dm": 62, "E": 59}
    for k, t0 in enumerate(P):
        men += phrase(t0, beat, 0, vowels=ev_vow, vel=0.85 + 0.03 * k)
        if k >= 1:
            women += phrase(t0, beat, 12, vowels=ev_vow, vel=0.8 + 0.03 * k)
        if k >= 2:
            bass_v += phrase(t0, beat, -12, vowels=ev_vow, vel=0.8)
            harm += phrase(t0, beat, 0, notes=[60, 64, 65, 67, 65, last_h[second[k]]], vowels=ev_vow, vel=0.7)
        if k >= 4:
            top = {"F": "F5", "Dm": "F5", "E": "E5"}[second[k]]
            desc += [(t0, 4 * beat * 1.02, "E5", 0.75, "a"), (t0 + bar, 4 * beat, top, 0.8, "a")]
    # final : la majeur sur « oh »
    men += [(t_end, 2.6, "A3", 1.0, "o")]
    harm += [(t_end, 2.6, "C#4", 0.9, "o"), (t_end, 2.6, "E4", 0.9, "o")]
    women += [(t_end, 2.6, "A4", 1.0, "o"), (t_end, 2.6, "C#5", 0.9, "o")]
    bass_v += [(t_end, 2.6, "A2", 1.0, "o")]
    desc += [(t_end, 2.6, "E5", 0.9, "a")]
    crowd = dict(detune=15, jit_t=0.03, vib=0.18, attack=0.06, release=0.35, spread=0.8, breath=0.07)
    m.add(norm(part(men, D, voice="tenor", n=10, seed=41, **crowd), -16), 0, rev=0.35)
    m.add(norm(part(women, D, voice="alto", n=10, seed=42, **crowd), -18), 0, rev=0.35)
    m.add(norm(part(bass_v, D, voice="bass", n=6, seed=43, **crowd), -25), 0, rev=0.35)
    m.add(norm(part(harm, D, voice="tenor", n=8, seed=44, **crowd), -26), 0, rev=0.35)
    m.add(norm(part(desc, D, voice="soprano", n=6, seed=45, detune=10, attack=0.3, release=0.6, spread=0.6), -27), 0, rev=0.5)
    # « Hey ! »
    for k in (4, 5):
        hey = part([(P[k] + 6 * beat, 0.16, "E4", 1.0, "e")], D, voice="tenor", n=12, detune=40, jit_t=0.02,
                   attack=0.01, release=0.12, breath=0.3, port=0.01, seed=50 + k)
        m.add(norm(hey, -21), 0, rev=0.3)

    # batterie : tom + claps de foule, puis batterie complète
    for tb in np.arange(0, t_end, bar):
        for b in (0, 2):
            m.add(tom("A1", decay=0.5), tb + b * beat, 0.3, rev=0.3)
        m.add(tom("E2", decay=0.3), tb + 1.5 * beat, 0.22, rev=0.3)
        for b in (1, 3):
            m.add(crowd_clap(), tb + b * beat, 0.6, rev=0.3)
        if tb >= P[2] - 1e-6:
            for b in (0, 2):
                m.add(kick(drive=1.8), tb + b * beat, 0.3, rev=0.05)
            for b in (1, 3):
                m.add(snare(), tb + b * beat, 0.3, rev=0.3)
            for e in range(8):
                m.add(tamb(), tb + e * beat / 2, 0.1 if e % 2 else 0.06, pan=0.4, rev=0.2)
    fill = P[4] + 7 * beat
    for i, t in enumerate(np.arange(fill, fill + beat, beat / 4)):
        m.add(tom(["E2", "D2", "C2", "A1"][i], decay=0.25), t, 0.4, pan=0.3 - 0.2 * i, rev=0.3)
    m.add(crash(), P[2], 0.12, rev=0.3)
    m.add(crash(), P[4], 0.16, rev=0.3)
    m.add(crash(3.5), t_end, 0.28, rev=0.4)
    m.add(tom("A1", decay=0.9), t_end, 0.7, rev=0.4)
    m.add(kick(), t_end, 0.5)

    # piano qui martèle les noires + orgue
    chords = {"Am": ["A3", "C4", "E4"], "F": ["A3", "C4", "F4"], "Dm": ["A3", "D4", "F4"], "E": ["G#3", "B3", "E4"]}
    roots = {"Am": "A2", "F": "F2", "Dm": "D3", "E": "E2"}
    organ = []
    for k, t0 in enumerate(P):
        for j, ch in enumerate(["Am", second[k]]):
            tb = t0 + j * bar
            if k >= 1:
                for b in range(4):
                    for n in chords[ch]:
                        m.add(piano(n, beat * 0.8, 0.55), tb + b * beat, 0.8, pan=-0.15, rev=0.25)
                    m.add(piano(roots[ch], beat * 0.9, 0.7), tb + b * beat, 0.9, pan=-0.2, rev=0.2)
                m.add(pluck(midi(roots[ch]) - 12, 1.0, T=0.6, bright=0.3), tb, 0.6, rev=0.1)
                m.add(pluck(midi(roots[ch]) - 12, 0.8, T=0.6, bright=0.3), tb + 2 * beat, 0.5, rev=0.1)
            if k >= 3:
                organ += [(tb, bar * 1.02, n, 0.7) for n in chords[ch]]
    for n in ("A2", "A3", "C#4", "E4"):
        m.add(piano(n, 2.6, 0.8), t_end, 0.9, pan=-0.15, rev=0.35)
    m.add(pluck("A1", 1.0, T=1.2, bright=0.3), t_end, 1.0, rev=0.2)
    organ += [(t_end, 2.6, n, 0.9) for n in ("A3", "C#4", "E4")]
    N = int(D * SR)
    org = part(organ, D, kind="pad", n=4, detune=6, vib=0.03, attack=0.25, release=0.5, spread=0.6,
               cutoff=np.full(N, 1600.0), seed=46)
    m.add(norm(org, -31), 0, rev=0.4)
    return m.render(fade_out=1.0)


PIECES = {
    "1 Choeur et pulsation": choeur_pulsation,
    "2 Britell a la russe": britell,
    "3 Steppe symphonique": steppe,
    "4 Hymne de foule": foule,
}

if __name__ == "__main__":
    import time
    out = sys.argv[1]
    which = sys.argv[2:] or list(PIECES)
    for name in which:
        t = time.time()
        y = PIECES[name]()
        i, p = export(y, f"{out}/Essai {name} - 30s")
        print(f"{name}: {time.time() - t:.0f}s, {i} LUFS, crête {p} dB", flush=True)
