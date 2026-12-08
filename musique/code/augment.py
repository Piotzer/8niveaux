"""Ajoute aux données des planches : la seconde voix (basse jouée) et la mesure du timbre de chaque instrument."""
import os
import json

import numpy as np

from melodies import MELODIES, chord_tones, expand_chords
from sf2 import SF2, render_note, SR

sf = SF2(os.environ.get("SF2", "/usr/share/sounds/sf2/TimGM6mb.sf2"))
INST = {0: "piano", 40: "violon", 42: "violoncelle", 46: "harpe", 52: "chœur", 19: "orgue", 60: "cor", 48: "cordes"}


def measure(prog):
    """Richesse harmonique (centre de gravité du spectre / fondamentale), attaque et extinction."""
    out = []
    for key in (57, 69):
        y = render_note(sf, prog, key, 90, 2.5).mean(axis=0)
        f0 = 440 * 2 ** ((key - 69) / 12)
        seg = y[int(0.08 * SR):int(0.6 * SR)]
        sp = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))) ** 2
        f = np.fft.rfftfreq(len(seg), 1 / SR)
        band = (f > f0 * 0.7) & (f < 12000)
        cr = float((f[band] * sp[band]).sum() / sp[band].sum() / f0)
        fr = int(0.02 * SR)
        rms = np.sqrt(np.convolve(y[:int(2.5 * SR)] ** 2, np.ones(fr) / fr, mode="same"))
        pk = int(np.argmax(rms))
        head = rms[:int(0.6 * SR)]
        att = int(np.argmax(head >= 0.7 * head.max())) / SR
        after = np.where(rms[pk:] < rms[pk] / 4)[0]          # -12 dB
        t12 = after[0] / SR if len(after) else 99.0
        late = rms[int(1.0 * SR):int(2.2 * SR)].mean() / rms[pk]
        tau = 99.0 if late > 0.4 else t12 / np.log(4)
        out.append((cr, att, tau))
    cr, att, tau = np.mean(out, axis=0)
    return dict(cr=round(cr, 2), att=round(float(min(att, 0.4)), 3), tau=round(float(min(tau, 20)), 2))


def bass_voice(name, spec):
    beat = 60 / spec["bpm"]
    meter = spec["meter"]
    segs = expand_chords(spec["chords"], meter)
    last_b = segs[-1][1]
    ext = 2.5 / beat
    ns = []
    if name.startswith("A"):
        prog = 0
        for (b0, b1, ch) in segs:
            up, bass = chord_tones(ch)
            pat = [bass, bass + 7, bass + 12, up[1] if len(up) > 1 else up[0]]
            k = 0
            for e in np.arange(b0, b1 + (2 if b1 == last_b else 0), 0.5):
                d = 0.5 if not (b1 == last_b and e >= b1) else ext
                ns.append(dict(m=int(pat[k % 4]), b=float(e), d=float(min(d, 0.5) if e < b1 else d), v=0.25 if k % 4 else 0.4))
                k += 1
        label = "main gauche"
    elif name.startswith("B"):
        prog = 42
        for (b0, b1, ch) in segs:
            _, bass = chord_tones(ch)
            for e in np.arange(b0, b1):
                if e % 3 == 0:
                    ns.append(dict(m=int(bass), b=float(e), d=1.0, v=0.4))
        ns.append(dict(m=int(chord_tones("Am")[1]), b=float(last_b), d=float(ext), v=0.4))
        label = "basse"
    else:
        prog = 19 if name.startswith("C") else 42
        for (b0, b1, ch) in segs:
            _, bass = chord_tones(ch)
            m = bass - 12 if name.startswith("C") else bass
            ns.append(dict(m=int(m), b=float(b0), d=float(b1 - b0 + (ext if b1 == last_b else 0)), v=0.35))
        label = "basse"
    return prog, label, ns


MEL_PROG = {"A": 0, "B": 40, "C": 52, "D": 60}

if __name__ == "__main__":
    data = json.load(open("ac/data.json"))
    names = list(MELODIES)
    progs = sorted(set(MEL_PROG.values()) | {42, 19})
    meas = {p: measure(p) for p in progs}
    lc = {p: np.log(meas[p]["cr"]) for p in progs}
    lo, hi = min(lc.values()), max(lc.values())
    for p in progs:
        meas[p]["rough"] = round(float((lc[p] - lo) / (hi - lo)), 2)
        print(INST[p], meas[p])
    for m, name in zip(data, names):
        prog2, label2, ns2 = bass_voice(name, MELODIES[name])
        p1 = MEL_PROG[m["id"]]
        m["voices"] = [
            dict(role="mélodie", inst=INST[p1], **{k: meas[p1][k] for k in ("rough", "att", "tau", "cr")}),
            dict(role=label2, inst=INST[prog2], notes=ns2, **{k: meas[prog2][k] for k in ("rough", "att", "tau", "cr")}),
        ]
    json.dump(data, open("ac/data.json", "w"), ensure_ascii=False)
