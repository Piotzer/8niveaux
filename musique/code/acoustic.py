"""Versions acoustiques (banque GM échantillonnée) des mélodies A à D + données pour les planches."""
import os
import json
import sys

import numpy as np

from melodies import MELODIES, chord_tones, expand_chords
from sf2 import SF2, render_note
from synth import Mix, export, midi
from compose import norm

sf = SF2(os.environ.get("SF2", "/usr/share/sounds/sf2/TimGM6mb.sf2"))
LEAD = 0.5
NAMES = ["do", "do♯", "ré", "mi♭", "mi", "fa", "fa♯", "sol", "sol♯", "la", "si♭", "si"]

PHRASES = {
    "A L escalier": [(0, 2, "le motif"), (2, 4, "le motif, une marche plus haut"), (4, 6, "encore une marche"),
                     (6, 8, "sommet, puis retour à la")],
    "B La complainte": [(0, 4, "question : s'arrête en suspens sur mi"), (4, 8, "réponse : monte plus haut, revient sur la")],
    "C L hymne": [(0, 2, "l'appel"), (2, 4, "l'appel, qui monte plus loin"), (4, 6, "le refrain s'élève"),
                  (6, 8, "conclusion en majeur")],
    "D La fanfare sombre": [(0, 2, "la fanfare"), (2, 4, "la fanfare et sa tension (sol♯)"), (4, 6, "élan vers l'aigu"),
                            (6, 8, "seconde orientale, retour à la")],
}
SHORT = {"A L escalier": ("A", "L'escalier"), "B La complainte": ("B", "La complainte"),
         "C L hymne": ("C", "L'hymne"), "D La fanfare sombre": ("D", "La fanfare sombre")}
KEYS = {"A L escalier": ("ADor", 7), "B La complainte": ("Am", 0), "C L hymne": ("Am", 0), "D La fanfare sombre": ("Am", 0)}


def notes_of(spec):
    shift = spec.get("shift", 0)
    out, b = [], 0.0
    total = sum(d for _, d in spec["notes"])
    hi = max(midi(n) for n, _ in spec["notes"])
    for n, d in spec["notes"]:
        m = int(midi(n)) + 12 + shift
        prog = b / total
        arch = 0.25 + 0.75 * np.sin(np.pi * min(1.0, prog * 1.12)) ** 1.3
        acc = 0.08 if (b % spec["meter"]) == 0 else 0.0
        top = 0.1 if midi(n) == hi else 0.0
        v = float(np.clip(0.35 + 0.5 * arch + acc + top, 0.2, 1.0))
        out.append(dict(m=m, b=b, d=d, v=round(v, 3)))
        b += d
    out[-1]["v"] = round(min(out[-1]["v"], 0.55), 3)
    return out


def play(mx, prog, m, t, dur, vel, gain=1.0, rel=1.0, stems=None, key="x"):
    y = render_note(sf, prog, int(m), int(np.clip(vel, 1, 127)), dur, release_mult=rel)
    stems.setdefault(key, [])
    stems[key].append((t, y, gain))


def build(name, spec, notes):
    beat = 60 / spec["bpm"]
    meter = spec["meter"]
    segs = expand_chords(spec["chords"], meter)
    total = sum(n["d"] for n in notes)
    D = LEAD + total * beat + 3.0
    st = {}
    T = lambda b: LEAD + b * beat
    vel = lambda v: 45 + 75 * v
    last_b = segs[-1][1]

    if name.startswith("A"):          # piano seul, main gauche en arpèges
        for n in notes:
            play(None, 0, n["m"], T(n["b"]), n["d"] * beat * 0.98, vel(n["v"]), stems=st, key="mel")
        for (b0, b1, ch) in segs:
            up, bass = chord_tones(ch)
            fifth = bass + 7
            pat = [bass, fifth, bass + 12, up[1] if len(up) > 1 else up[0]]
            k = 0
            for e in np.arange(b0, b1 + (2 if b1 == last_b else 0), 0.5):
                d = beat * (2.5 if b1 == last_b and e >= b1 else 0.6)
                play(None, 0, pat[k % 4], T(e), d, 52 if k % 4 else 62, stems=st, key="acc")
                k += 1
        lv = {"mel": -18, "acc": -27}
        progs = None
    elif name.startswith("B"):        # violon, harpe en valse, violoncelle, nappe
        for n in notes:
            play(None, 40, n["m"], T(n["b"]), n["d"] * beat * 1.02, vel(n["v"]), stems=st, key="mel")
        for (b0, b1, ch) in segs:
            up, bass = chord_tones(ch)
            for e in np.arange(b0, b1):
                if e % 3 == 0:
                    play(None, 42, bass, T(e), beat * 0.95, 70, stems=st, key="bass")
                else:
                    for u in up:
                        play(None, 46, u + 12, T(e), beat * 0.6, 50, stems=st, key="harp")
            extra = 2.5 if b1 == last_b else 0
            for u in up:
                play(None, 49, u, T(b0), (b1 - b0) * beat + extra, 55, stems=st, key="pad")
        play(None, 42, chord_tones("Am")[1], T(last_b), 2.5, 70, stems=st, key="bass")
        lv = {"mel": -18, "bass": -25, "harp": -29, "pad": -32}
    elif name.startswith("C"):        # chœur et orgue
        for n in notes:
            play(None, 52, n["m"], T(n["b"]), n["d"] * beat * 1.01, vel(n["v"]), stems=st, key="mel")
            play(None, 52, n["m"] - 12, T(n["b"]), n["d"] * beat * 1.01, vel(n["v"]) * 0.8, stems=st, key="mel2")
        for (b0, b1, ch) in segs:
            up, bass = chord_tones(ch)
            extra = 2.5 if b1 == last_b else 0
            for u in up:
                play(None, 19, u, T(b0), (b1 - b0) * beat + extra, 55, stems=st, key="org")
            play(None, 19, bass - 12, T(b0), (b1 - b0) * beat + extra, 60, stems=st, key="ped")
        lv = {"mel": -18, "mel2": -24, "org": -29, "ped": -31}
    else:                             # cor, cordes, violoncelles, timbales
        for n in notes:
            play(None, 60, n["m"], T(n["b"]), n["d"] * beat * 1.0, vel(n["v"]), stems=st, key="mel")
        for (b0, b1, ch) in segs:
            up, bass = chord_tones(ch)
            extra = 2.5 if b1 == last_b else 0
            for u in up:
                play(None, 48, u, T(b0), (b1 - b0) * beat + extra, 60, stems=st, key="str")
            play(None, 42, bass, T(b0), (b1 - b0) * beat + extra, 70, stems=st, key="vc")
            if b0 % meter == 0:
                root = 45 if ch.startswith(("A", "D", "F")) else 40
                play(None, 47, root, T(b0), beat, 80, stems=st, key="timp")
        for k in range(8):
            play(None, 47, 45, T(last_b - 1 + k / 8), 0.2, 45 + 5 * k, stems=st, key="timp")
        play(None, 47, 45, T(last_b), 1.5, 100, stems=st, key="timp")
        lv = {"mel": -18, "str": -28, "vc": -27, "timp": -27}

    mx = Mix(D, rt=2.0, damp=5000)
    N = int(D * 44100)
    for key, items in st.items():
        buf = np.zeros((2, N))
        for (t, y, g) in items:
            i = int(t * 44100)
            m = min(y.shape[1], N - i)
            if m > 0:
                buf[:, i:i + m] += y[:, :m] * g
        mx.add(norm(buf, lv[key]), 0, rev=0.22 if key in ("mel", "mel2") else 0.3)
    return mx.render(fade_out=1.0), D


def abc_len(d):
    u = d * 2
    if u == 1:
        return ""
    if u == int(u):
        return str(int(u))
    return {0.5: "/2", 1.5: "3/2"}[u]


def abc_note(m, key):
    pcs = {0: "C", 2: "D", 4: "E", 5: "F", 7: "G", 9: "A", 11: "B"}
    pc = m % 12
    acc = ""
    if pc not in pcs:
        pc -= 1
        acc = "^"
        if key == "ADor" and pc == 5:
            acc = ""
    letter = pcs[pc]
    octv = m // 12 - 1
    if octv >= 5:
        s = letter.lower() + "'" * (octv - 5)
    else:
        s = letter + "," * (4 - octv)
    return acc + s


def written(spec, notes):
    """Notes telles qu'écrites : la dernière tient jusqu'à la barre, avec un point d'orgue."""
    meter = spec["meter"]
    bars = len(spec["chords"])
    w = [dict(n) for n in notes]
    end = bars * meter
    w[-1]["d"] = end - w[-1]["b"]
    w[-1]["ferm"] = True
    return w


def make_abc(name, spec, w, segs, annotated):
    key, _ = KEYS[name]
    meter = spec["meter"]
    hdr = f"X:1\nM:{meter}/4\nL:1/8\nQ:1/4={spec['bpm']}\nK:{key}\n"
    chord_at = {b0: ch for b0, _, ch in segs}
    ph_at = {p[0] * meter: p[2] for p in PHRASES[name]}
    lines = [["", []]]
    prev_dyn = None
    for n in w:
        b = n["b"]
        if b > 0 and b % meter == 0:
            lines[-1][0] += "| "
            if (b // meter) % 4 == 0:
                lines.append(["", []])
        elif b > 0 and b == int(b):
            lines[-1][0] += " "
        pre = ""
        if annotated:
            if b in ph_at:
                pre += '"^' + ph_at[b] + '"'
            dyn = "p" if n["v"] < 0.5 else "mp" if n["v"] < 0.65 else "mf" if n["v"] < 0.82 else "f"
            if b % meter == 0 and dyn != prev_dyn:
                pre += f"!{dyn}!"
                prev_dyn = dyn
            if b in chord_at:
                pre += f'"{chord_at[b]}"'
        if n.get("ferm"):
            pre += "!fermata!"
        lines[-1][0] += pre + abc_note(n["m"], key) + abc_len(n["d"])
        lines[-1][1].append(NAMES[n["m"] % 12])
    lines[-1][0] += " |]"
    out = hdr
    for txt, names in lines:
        out += txt + "\n"
        if annotated:
            out += "w: " + " ".join(names) + "\n"
    return out


if __name__ == "__main__":
    outdir = sys.argv[1]
    data = []
    for name, spec in MELODIES.items():
        notes = notes_of(spec)
        y, D = build(name, spec, notes) if "--no-audio" not in sys.argv else (None, 0)
        fname = f"Melodie {name} - acoustique"
        i, p = export(y, f"{outdir}/{fname}") if y is not None else (0, 0)
        segs = expand_chords(spec["chords"], spec["meter"])
        w = written(spec, notes)
        key, tonic_pc = KEYS[name]
        letter, title = SHORT[name]
        data.append(dict(
            id=letter, title=title, bpm=spec["bpm"], meter=spec["meter"], lead=LEAD, dur=round(D, 2),
            audio=f"audio/{letter}.mp3", notes=notes, written=[dict(m=n["m"], b=n["b"], d=n["d"], ferm=bool(n.get("ferm"))) for n in w],
            chords=[dict(b0=a, b1=b, n=c) for a, b, c in segs],
            phrases=[dict(b0=a * spec["meter"], b1=b * spec["meter"], label=l) for a, b, l in PHRASES[name]],
            bars=len(spec["chords"]), key=key, jianpu_do=tonic_pc,
            abc=make_abc(name, spec, w, segs, False), abc2=make_abc(name, spec, w, segs, True)))
        print(name, f"{D:.1f}s {i} LUFS crête {p}", flush=True)
    json.dump(data, open(f"{outdir}/data.json", "w"), ensure_ascii=False)
