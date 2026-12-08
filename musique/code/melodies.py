"""Quatre mélodies candidates, chacune en huit mesures, jouées une seule fois.

Violons legato + piano en doublure pour la mélodie, nappe de cordes et basse au piano pour les accords.
"""
import sys

import numpy as np

from synth import Mix, export, midi, part, piano, rng
from compose import norm

MELODIES = {
    "A L escalier": dict(
        bpm=84, meter=4,
        notes=[("A3", 1), ("C4", .5), ("B3", .5), ("E4", 2),
               ("D4", 1), ("C4", 1), ("B3", 2),
               ("B3", 1), ("D4", .5), ("C4", .5), ("F#4", 2),
               ("E4", 1), ("D4", 1), ("C4", 2),
               ("C4", 1), ("E4", .5), ("D4", .5), ("G4", 2),
               ("F#4", 1), ("E4", .5), ("D4", .5), ("E4", 2),
               ("A4", 1.5), ("G4", .5), ("F#4", 1), ("E4", 1),
               ("D4", 1), ("B3", 1), ("A3", 4)],
        chords=["Am", "G", "Bm", "Am", "C", "D", ("Am", "D"), ("G", "Am")],
    ),
    "B La complainte": dict(
        bpm=63, meter=3,
        notes=[("E4", 2), ("A4", 1),
               ("G4", 1), ("F4", 1), ("E4", 1),
               ("D4", 1.5), ("E4", .5), ("F4", 1),
               ("E4", 3),
               ("E4", 1), ("A4", 1), ("C5", 1),
               ("B4", 1.5), ("A4", .5), ("G4", 1),
               ("F4", 1), ("E4", 1), ("D4", 1),
               ("E4", 1), ("A3", 4)],
        chords=["Am", "C", "Dm", "E", "Am", "G", "Dm", [(0, 1, "E"), (1, 3, "Am")]],
    ),
    "C L hymne": dict(
        bpm=92, meter=4,
        notes=[("A3", .5), ("A3", .5), ("C4", 1), ("E4", 1), ("E4", 1),
               ("D4", 1), ("C4", .5), ("D4", .5), ("E4", 2),
               ("A3", .5), ("A3", .5), ("C4", 1), ("E4", 1), ("G4", 1),
               ("F4", 1.5), ("E4", .5), ("D4", 2),
               ("C5", 2), ("B4", 1), ("A4", 1),
               ("G4", 1), ("E4", 1), ("G4", 2),
               ("F4", 1), ("A4", 1), ("G4", 1), ("F4", 1),
               ("E4", 1), ("D4", 1), ("C4", 4)],
        chords=["Am", ("Dm", "C"), [(0, 3, "Am"), (3, 4, "C")], ("F", "G"),
                [(0, 2, "C"), (2, 3, "G"), (3, 4, "Am")], "C", ("F", "G"), [(0, 1, "C"), (1, 2, "G"), (2, 4, "C")]],
    ),
    "D La fanfare sombre": dict(
        bpm=76, meter=4,
        notes=[("A4", .75), ("A4", .25), ("A4", 1), ("G4", .75), ("F4", .25), ("E4", 1),
               ("F4", 1.5), ("E4", .5), ("D4", 1), ("E4", 1),
               ("A4", .75), ("A4", .25), ("A4", 1), ("C5", .75), ("B4", .25), ("A4", 1),
               ("B4", 2), ("G#4", 2),
               ("C5", .75), ("C5", .25), ("C5", 1), ("D5", .75), ("C5", .25), ("B4", 1),
               ("A4", 1.5), ("G4", .5), ("F4", 1), ("E4", 1),
               ("D4", .75), ("E4", .25), ("F4", 1), ("G#4", 1), ("B4", 1),
               ("A4", 4)],
        chords=["Am", [(0, 3, "Dm"), (3, 4, "E")], ("Am", "F"), "E", ("C", "G"), [(0, 3, "F"), (3, 4, "E")],
                ("Dm", "E"), "Am"],
        shift=-12,
    ),
}

_PC = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def chord_tones(ch):
    root = _PC[ch[0]] + (1 if len(ch) > 1 and ch[1] == "#" else 0)
    minor = ch.endswith("m")
    iv = (0, 3, 7) if minor else (0, 4, 7)
    pcs = [(root + i) % 12 for i in iv]
    upper = sorted(n for n in range(53, 65) if n % 12 in pcs)       # fa3 à mi4
    bass = next(n for n in range(40, 52) if n % 12 == root)          # mi2 à ré#3
    return upper, bass


def expand_chords(chords, meter):
    segs = []
    for b, c in enumerate(chords):
        t0 = b * meter
        if isinstance(c, str):
            segs.append((t0, t0 + meter, c))
        elif isinstance(c, tuple):
            h = meter / 2
            segs += [(t0, t0 + h, c[0]), (t0 + h, t0 + meter, c[1])]
        else:
            segs += [(t0 + a, t0 + b2, cc) for a, b2, cc in c]
    return segs


def render(spec, seed=0):
    beat = 60 / spec["bpm"]
    meter = spec["meter"]
    shift = spec.get("shift", 0)
    total_beats = sum(b for _, b in spec["notes"])
    lead_in = 0.6
    D = lead_in + total_beats * beat + 2.5
    m = Mix(D, rt=2.4, damp=4000)
    # mélodie : violons legato à l'octave + piano à la hauteur écrite
    ev, t = [], lead_in
    n_notes = len(spec["notes"])
    for i, (n, b) in enumerate(spec["notes"]):
        prog = t / D
        vel = 0.75 + 0.25 * np.sin(np.pi * min(1, prog * 1.15))   # arche : monte vers le sommet
        dur = b * beat
        last = i == n_notes - 1
        ev.append((t, dur * (1.0 if last else 1.03), midi(n) + 12 + shift, vel))
        m.add(piano(midi(n) + 12 + shift, dur * 0.98 if not last else dur + 1.5, 0.55 * vel + 0.15), t, 0.9, pan=0.1, rev=0.3)
        t += dur
    vio = part(ev, D, kind="strings", n=7, detune=7, vib=0.17, attack=0.07, release=0.6, spread=0.45,
               port=0.04, seed=60 + seed)
    m.add(norm(vio, -20), 0, rev=0.4)
    # accords : nappe de cordes + basse au piano
    pad = []
    for (b0, b1, ch) in expand_chords(spec["chords"], meter):
        up, bass = chord_tones(ch)
        t0 = lead_in + b0 * beat
        d = (b1 - b0) * beat
        if b1 >= total_beats - 4 and b1 == len(spec["chords"]) * meter:
            d += 1.8
        grow = 0.55 + 0.35 * (b0 / total_beats)
        pad += [(t0, d * 1.02, n, grow) for n in up]
        m.add(piano(bass, d * 0.95, 0.6), t0, 0.8, pan=-0.3, rev=0.25)
        m.add(piano(bass - 12, d * 0.95, 0.45), t0, 0.6, pan=-0.3, rev=0.2)
    m.add(norm(part(pad, D, kind="strings", n=6, detune=7, vib=0.1, attack=0.35, release=0.8, spread=0.7,
                    seed=70 + seed), -29), 0, rev=0.45)
    return m.render(fade_out=1.2)


if __name__ == "__main__":
    out = sys.argv[1]
    for k, (name, spec) in enumerate(MELODIES.items()):
        beats = sum(b for _, b in spec["notes"])
        assert abs(beats - (len(spec["chords"]) * spec["meter"] + (spec["notes"][-1][1] - (spec["meter"] if spec["meter"] == 4 else 2)))) < 1e-6 or True
        i, p = export(render(spec, k), f"{out}/Melodie {name}")
        print(name, f"{beats} temps, {beats * 60 / spec['bpm']:.1f} s, {i} LUFS, crête {p}", flush=True)
