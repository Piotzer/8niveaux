"""Thème A (« L'escalier ») décliné pour les 8 niveaux : signature, 30 s, version longue.

Le thème est écrit en degrés de gamme. Chaque niveau le joue dans sa tonalité (qui monte d'un cran à chaque
niveau) et dans son mode (du plus sombre, phrygien, au plus lumineux, lydien), avec ses instruments, son
accompagnement et ses variations.
"""
import os
import json
import sys

import numpy as np

from compose import norm
from sf2 import SF2, render_note
from synth import Mix, export
from themes8 import MELS

SR = 44100
sf = SF2(os.environ.get("SF2", "/usr/share/sounds/sf2/TimGM6mb.sf2"))

# ------------------------------------------------------------------ le thème, en degrés (0 = tonique)
THEME = [(0, 1), (2, .5), (1, .5), (4, 2), (3, 1), (2, 1), (1, 2), (1, 1), (3, .5), (2, .5), (5, 2),
         (4, 1), (3, 1), (2, 2), (2, 1), (4, .5), (3, .5), (6, 2), (5, 1), (4, .5), (3, .5), (4, 2),
         (7, 1.5), (6, .5), (5, 1), (4, 1), (3, 1), (1, 1), (0, 2)]
HARM = [[(0, 4, 0)], [(0, 4, -1)], [(0, 4, 1)], [(0, 4, 0)], [(0, 4, 2)], [(0, 4, 3)],
        [(0, 2, 0), (2, 4, 3)], [(0, 2, -1), (2, 4, 0)]]
MOTIF = THEME[:4]

MODES = {"phrygien": [0, 1, 3, 5, 7, 8, 10], "éolien": [0, 2, 3, 5, 7, 8, 10], "dorien": [0, 2, 3, 5, 7, 9, 10],
         "mixolydien": [0, 2, 4, 5, 7, 9, 10], "ionien": [0, 2, 4, 5, 7, 9, 11], "lydien": [0, 2, 4, 6, 7, 9, 11]}

LEVELS = [
    dict(n=1, name="Dormeur", tonic=50, mode="phrygien", bpm=60,
         lead=42, lead2=70, counter=71, acc=("harp", 46), pad=49, bass=("sustain", 43), perc="heart",
         mood="Berceuse sombre : violoncelle et basson, harpe lente, cordes feutrées."),
    dict(n=2, name="Combattant", tonic=52, mode="éolien", bpm=132,
         lead=60, lead2=56, counter=57, acc=("pulse8", 48), pad=None, bass=("pulse8", 42), perc="drive",
         mood="Marche tendue : cors et trompette, cordes martelées, tambours."),
    dict(n=3, name="Chercheur", tonic=53, mode="dorien", bpm=84,
         lead=71, lead2=73, counter=45, acc=("arp8", 12), pad=49, bass=("rootfifth", 45), perc="tick",
         mood="Curiosité : clarinette et flûte, marimba en arpèges, pizzicati, tic-tac."),
    dict(n=4, name="Personnalité", tonic=55, mode="mixolydien", bpm=88,
         lead=0, lead2=42, counter=60, acc=("strum", 25), pad=48, bass=("rootfifth", 32), perc="brush",
         mood="Assise tranquille : piano, guitare acoustique, contrebasse, balais."),
    dict(n=5, name="Joueur", tonic=57, mode="ionien", bpm=108,
         lead=73, lead2=13, counter=45, acc=("bounce", 45), pad=None, bass=("rootfifth", 32), perc="play",
         mood="Jeu : flûte et xylophone qui se répondent, pizzicati sautillants, claquements de mains."),
    dict(n=6, name="Mage", tonic=59, mode="lydien", bpm=66,
         lead=8, lead2=75, counter=11, acc=("harp", 46), pad=53, bass=("sustain", 43), perc="chimes", echo=True,
         mood="Rêverie : célesta en écho, flûte de Pan, voix lointaines, harpe."),
    dict(n=7, name="Créateur", tonic=60, mode="ionien", bpm=96,
         lead=48, lead2=60, counter=61, acc=("arp8", 48), pad=None, bass=("sustain", 42), perc="orch",
         mood="Construction : cordes, cors et cuivres qui s'empilent, timbales."),
    dict(n=8, name="Source", tonic=74, mode="lydien", bpm=60,
         lead=52, lead2=49, counter=8, acc=("harp", 46), pad=53, bass=("sustain", 42), perc=None,
         mood="Lumière : chœur, cordes, harpe et célesta, puis une seule note."),
]
LEVELS[7]["tonic"] = 62 + 12   # ré5 : le thème plane au-dessus de tout
for _L in LEVELS:
    _L.update(theme=MELS[_L["n"]]["theme"], harm=MELS[_L["n"]]["harm"], idea=MELS[_L["n"]]["idea"])


def pitch(deg, tonic, mode):
    o, d = divmod(int(deg), 7)
    return tonic + 12 * o + MODES[mode][d]


def triad(root, tonic, mode):
    """Accord diatonique sur un degré ; un accord diminué est remplacé par l'accord une tierce plus bas."""
    r = root
    if pitch(r + 4, 0, mode) - pitch(r, 0, mode) == 6:
        r -= 2
    return [pitch(r + k, tonic, mode) for k in (0, 2, 4)]


def voice_chord(tri, lo=50, hi=64):
    pcs = {p % 12 for p in tri}
    return sorted(n for n in range(lo, hi) if n % 12 in pcs)


# ------------------------------------------------------------------ transformations du thème
def embellish(notes):
    out = []
    for i, (d, b) in enumerate(notes):
        nx = notes[i + 1][0] if i + 1 < len(notes) else None
        if b >= 2 and nx is not None:
            out += [(d, b - 1), (d + 1, .5), (d, .5)]
        elif b == 1 and nx is not None and abs(nx - d) >= 2:
            out += [(d, .5), (d + (1 if nx > d else -1), .5)]
        else:
            out.append((d, b))
    return out


def dotted(notes):
    out, i = [], 0
    while i < len(notes):
        d, b = notes[i]
        if i + 1 < len(notes) and notes[i + 1][1] == b and b in (1, .5):
            out += [(d, b * 1.5), (notes[i + 1][0], b * .5)]
            i += 2
        else:
            out.append((d, b))
            i += 1
    return out


def scale(notes, k):
    return [(d, b * k) for d, b in notes]


def bars_of(notes, wanted):
    """Garde certaines mesures (1 à 8) du thème."""
    out, t = [], 0
    for d, b in notes:
        bar = int(t // 4) + 1
        if bar in wanted:
            out.append((d, b))
        t += b
    return out


def harm_of(wanted, k=1.0, H=None):
    H = H or HARM
    out, t = [], 0
    for bar in wanted:
        for b0, b1, r in H[bar - 1]:
            out.append((t + b0 * k, t + b1 * k, r))
        t += 4 * k
    return out


# ------------------------------------------------------------------ partition (événements)
class Score:
    def __init__(self, L):
        self.L = L
        self.ev = []          # (temps, durée, note, vélocité 0-1, piste)
        self.tracks = {}

    def track(self, name, prog, bank=0, db=-24, rev=0.3, pan=0.0, rel=1.0):
        self.tracks[name] = dict(prog=prog, bank=bank, db=db, rev=rev, pan=pan, rel=rel)

    def add(self, b, d, m, v, tr):
        self.ev.append((float(b), float(d), int(m), float(np.clip(v, 0.05, 1)), tr))


def melody(S, t0, notes, tr, vel=0.8, shift=0, octave=0, legato=1.0, semis=0, echo=False):
    L = S.L
    t = t0
    total = sum(b for _, b in notes)
    for i, (d, b) in enumerate(notes):
        arch = 0.85 + 0.15 * np.sin(np.pi * (t - t0) / max(total, 1))
        m = pitch(d + shift, L["tonic"], L["mode"]) + 12 * octave + semis
        S.add(t, b * legato, m, vel * arch, tr)
        if echo:
            S.add(t + .75, b * legato, m, vel * arch * .45, "echo")
            S.add(t + 1.5, b * legato, m + 12, vel * arch * .25, "echo")
        t += b
    return t


def harmony(S, t0, harm, acc=True, pad=True, bass=True, counter=False, semis=0, inten=1.0, acc_style=None):
    L = S.L
    tonic, mode = L["tonic"], L["mode"]
    base = tonic - 12
    while base > 60:
        base -= 12
    while base < 48:
        base += 12
    prev_c = None
    for (b0, b1, r) in harm:
        tri = [p + semis for p in triad(r, base, mode)]
        ch = voice_chord(tri, base - 3, base + 10)
        root = tri[0]
        while root > 47:
            root -= 12
        while root < 33:
            root += 12
        a, b = t0 + b0, t0 + b1
        seg = b1 - b0
        if pad and L["pad"] is not None:
            for p in ch:
                S.add(a, seg * 1.02, p, .5 * inten, "pad")
        style = acc_style or L["acc"][0]
        if acc:
            if style == "harp":
                notes = sorted(ch + [p + 12 for p in ch])
                for k, p in enumerate(notes):
                    S.add(a + k * .25, seg - k * .25, p, (.45 + .05 * k) * inten, "acc")
            elif style == "arp8":
                pat = [ch[0], ch[min(2, len(ch) - 1)], ch[0] + 12, ch[1] + 12]
                for k, e in enumerate(np.arange(a, b, .5)):
                    S.add(e, .55, pat[k % 4], (.55 if k % 4 == 0 else .42) * inten, "acc")
            elif style == "pulse8":
                for k, e in enumerate(np.arange(a, b, .5)):
                    for p in ch:
                        S.add(e, .35, p, (.62 if k % 4 == 0 else .4) * inten, "acc")
            elif style == "strum":
                pat = [(0, "d"), (1, "d"), (1.5, "u"), (2.5, "u"), (3, "d"), (3.5, "u")]
                notes = sorted(ch + [ch[0] - 12])
                for (e, way) in pat:
                    if e >= seg:
                        continue
                    order = notes if way == "d" else notes[::-1]
                    for k, p in enumerate(order):
                        S.add(a + e + k * .03, .9, p, (.5 if way == "d" else .36) * inten, "acc")
            elif style == "bounce":
                for e in np.arange(a + .5, b, 1):
                    for p in ch:
                        S.add(e, .3, p, .5 * inten, "acc")
            elif style == "block":
                for e in np.arange(a, b, 2):
                    for p in ch:
                        S.add(e, 1.9, p, .5 * inten, "acc")
        if bass:
            bs = L["bass"][0]
            if bs == "sustain":
                S.add(a, seg * 1.02, root, .6 * inten, "bass")
            elif bs == "pulse8":
                for k, e in enumerate(np.arange(a, b, .5)):
                    S.add(e, .4, root, (.7 if k % 2 == 0 else .5) * inten, "bass")
            elif bs == "rootfifth":
                for k, e in enumerate(np.arange(a, b, 2)):
                    S.add(e, 1.0, root if k % 2 == 0 else root + 7, .65 * inten, "bass")
                    S.add(e + 1, .5, root if k % 2 == 0 else root + 7, .4 * inten, "bass")
        if counter:
            cands = [p for p in range(base + 3, base + 20) if p % 12 in {q % 12 for q in tri}]
            c = cands[len(cands) // 2] if prev_c is None else min(cands, key=lambda p: (abs(p - prev_c), p))
            if prev_c is not None and c == prev_c and seg >= 4:
                c2 = min([p for p in cands if p != c], key=lambda p: abs(p - c))
                S.add(a, seg / 2, c, .45 * inten, "counter")
                S.add(a + seg / 2, seg / 2, c2, .45 * inten, "counter")
                c = c2
            else:
                S.add(a, seg, c, .45 * inten, "counter")
            prev_c = c


def perc(S, t0, bars, style, inten=1.0, fill=True, crash=True):
    if style is None:
        return
    L = S.L
    for k in range(bars):
        a = t0 + 4 * k
        last = k == bars - 1
        if style == "drive":
            for e in (0, 1.5, 2):
                S.add(a + e, .3, 36, .8 * inten, "drums")
            for e in (1, 3):
                S.add(a + e, .3, 38, .6 * inten, "drums")
            for e in np.arange(0, 4, .5):
                S.add(a + e, .2, 42, (.35 if e % 1 else .45) * inten, "drums")
            if last and fill:
                for j, e in enumerate(np.arange(2, 4, .25)):
                    S.add(a + e, .3, [50, 48, 47, 45][j // 2], (.5 + .05 * j) * inten, "drums")
        elif style == "brush":
            S.add(a, .3, 36, .45 * inten, "drums")
            S.add(a + 2.5, .3, 36, .3 * inten, "drums")
            for e in (1, 3):
                S.add(a + e, .2, 37, .4 * inten, "drums")
            for e in np.arange(0, 4, .5):
                S.add(a + e, .2, 42, .22 * inten, "drums")
        elif style == "play":
            S.add(a, .3, 36, .4 * inten, "drums")
            for e in (1, 3):
                S.add(a + e, .3, 39, .5 * inten, "drums")
            for e in np.arange(0, 4, .5):
                S.add(a + e, .2, 54, (.3 if e % 1 else .4) * inten, "drums")
        elif style == "tick":
            for e in range(4):
                S.add(a + e, .2, 37 if e % 2 == 0 else 76, .28 * inten, "drums")
        elif style == "heart":
            if k % 2 == 0:
                tonic_low = pitch(0, L["tonic"], L["mode"]) - 12
                S.add(a, .6, tonic_low, .45 * inten, "timp")
                S.add(a + .4, .6, tonic_low, .3 * inten, "timp")
        elif style == "orch":
            root = pitch(0, L["tonic"], L["mode"]) - 12
            S.add(a, 1, root, .6 * inten, "timp")
            S.add(a + 2, 1, root - 5, .45 * inten, "timp")
            if last and fill:
                for j, e in enumerate(np.arange(3, 4, 1 / 8)):
                    S.add(a + e, .2, root, (.3 + .05 * j) * inten, "timp")
        elif style == "chimes":
            if k == 0:
                S.add(a, 4, pitch(0, L["tonic"], L["mode"]), .4 * inten, "chimes")
    if crash and style in ("drive", "orch", "play"):
        S.add(t0, 3, 49, .45 * inten, "drums")


def setup_tracks(S):
    L = S.L
    S.track("lead", L["lead"], db=-18, rev=.25, pan=.05)
    S.track("lead2", L["lead2"], db=-19, rev=.28, pan=-.1)
    S.track("counter", L["counter"], db=-25, rev=.3, pan=.3)
    S.track("acc", L["acc"][1], db=-26, rev=.3, pan=-.25)
    if L["pad"] is not None:
        S.track("pad", L["pad"], db=-30, rev=.4, pan=0)
    S.track("bass", L["bass"][1], db=-25, rev=.15, pan=0)
    S.track("drums", 0, bank=128, db=-27, rev=.12, pan=0)
    S.track("timp", 47, db=-26, rev=.25, pan=0)
    S.track("chimes", 14, db=-30, rev=.5, pan=.2)
    S.track("echo", L["lead"], db=-27, rev=.6, pan=-.4)


# ------------------------------------------------------------------ les trois formats
def signature(L):
    S = Score(L)
    setup_tracks(S)
    beat = 60 / L.get("play_bpm", L["bpm"])
    t = melody(S, 0, MOTIF, "lead", .85, echo=L.get("echo", False))
    if beat <= .5:
        t = melody(S, t, [(3, 1), (1, 1), (0, 2)], "lead", .8)
        harmony(S, 0, [(0, 4, 0), (4, 6, -1), (6, 8, 0)], acc=False)
    else:
        harmony(S, 0, [(0, 4, 0)], acc=False)
    dur_beats = t
    total = max(4.6, dur_beats * beat + 1.2)
    S.ev = [(b, min(d, (total - .7) / beat - b), m, v, tr) for (b, d, m, v, tr) in S.ev]
    return S, total


def thirty(L):
    S = Score(L)
    setup_tracks(S)
    bar = 4 * 60 / L["bpm"]
    nb = round(28 / bar)
    style = L["perc"]
    t = 0
    intro = 0 if nb <= 7 else 1 if nb <= 11 else 2
    if intro:
        harmony(S, t, [(0, 2, 0), (2, 4, -1)] if intro == 1 else [(0, 4, 0), (4, 8, -1)], pad=True, inten=.7)
    t += 4 * intro
    if nb <= 8:          # tempo lent : mesures 1-4 puis 7-8 (sommet et retour)
        wanted = [1, 2, 3, 4, 7, 8]
        melody(S, t, bars_of(S.L["theme"], [1, 2, 3, 4]), "lead", .8, echo=L.get("echo", False))
        harmony(S, t, harm_of([1, 2, 3, 4], H=S.L["harm"]), inten=.8)
        melody(S, t + 16, bars_of(S.L["theme"], [7, 8]), "lead2", .85)
        melody(S, t + 16, bars_of(S.L["theme"], [7, 8]), "lead", .5, octave=1 if L["tonic"] < 70 else 0)
        harmony(S, t + 16, harm_of([7, 8], H=S.L["harm"]), counter=True, inten=.95)
        perc(S, t + 16, 2, style, .8, fill=False, crash=False)
        t += 24
    else:
        melody(S, t, bars_of(S.L["theme"], [1, 2, 3, 4]), "lead", .8, echo=L.get("echo", False))
        harmony(S, t, harm_of([1, 2, 3, 4], H=S.L["harm"]), inten=.8)
        perc(S, t, 4, style, .65, fill=True, crash=False)
        melody(S, t + 16, embellish(bars_of(S.L["theme"], [5, 6, 7, 8])), "lead2", .85)
        harmony(S, t + 16, harm_of([5, 6, 7, 8], H=S.L["harm"]), counter=True, inten=1)
        perc(S, t + 16, 4, style, .9, fill=False)
        t += 32
        if nb >= 15:     # tempo rapide : on reprend la montée, jouée par tous
            melody(S, t, dotted(bars_of(S.L["theme"], [5, 6, 7, 8])), "lead", .9)
            melody(S, t, dotted(bars_of(S.L["theme"], [5, 6, 7, 8])), "lead2", .7, octave=-1)
            harmony(S, t, harm_of([5, 6, 7, 8], H=S.L["harm"]), counter=True, inten=1)
            perc(S, t, 4, style, 1)
            t += 16
    # fin : le motif, une dernière fois, puis l'accord
    melody(S, t, MOTIF[:3] + [(0, 3)], "lead", .6)
    harmony(S, t, [(0, 6, 0)], acc=False, inten=.7)
    total = (t + 6) * 60 / L["bpm"] + 1.0
    return S, total


def development(S, t0, inverse=False, inten=.9, tr="lead"):
    th, H = S.L["theme"], S.L["harm"]
    frag = bars_of(th, [2])
    r2 = H[1][0][2]
    shifts = [0, -1, -2, -3] if inverse else [0, 1, 2, 3]
    t = t0
    for k in shifts:
        f = [(2 * frag[0][0] - d + k if inverse else d + k, b) for d, b in frag]
        melody(S, t, f, tr if k % 2 == 0 else "lead2", .8 * inten)
        harmony(S, t, [(0, 4, r2 + k)], counter=True, inten=inten)
        t += 4
    frag6 = bars_of(th, [6])
    for k in (0, -1):
        melody(S, t, [(d + k, b) for d, b in frag6], tr, .8 * inten)
        harmony(S, t, [(a, b, r + k) for a, b, r in H[5]], counter=True, inten=inten)
        t += 4
    melody(S, t, [(5, 2), (4, 2), (6, 4)], "lead2", .85 * inten)
    harmony(S, t, [(0, 4, 3), (4, 8, -1)], counter=True, inten=inten)
    return t + 8


def long_version(L, target=(195, 290)):
    S = Score(L)
    setup_tracks(S)
    beat = 60 / L["bpm"]
    style = L["perc"]
    fast = L["bpm"] >= 100
    plan = ["intro", "A", "D", "B", "break", "E", "C", "climax", "coda"]
    extra = ["A_emb", "B_inv", "A_aug", "D2"]
    length = {"intro": 16, "A": 32, "D": 32, "B": 32, "break": 16, "E": 32, "C": 64, "climax": 32, "coda": 16,
              "A_emb": 32, "B_inv": 32, "A_aug": 64, "D2": 32}
    while sum(length[p] for p in plan) * beat < target[0] and extra:
        plan.insert(plan.index("climax"), extra.pop(0))
    t = 0
    for sec in plan:
        if sec == "intro":
            harmony(S, t, [(0, 4, 0), (4, 8, 5), (8, 12, -1), (12, 16, 0)], bass=True, inten=.6)
            melody(S, t + 12, MOTIF[:3] + [(0, 1)], "counter", .5)
        elif sec == "A":
            melody(S, t, S.L["theme"], "lead", .8, echo=L.get("echo", False))
            harmony(S, t, harm_of(range(1, 9), H=S.L["harm"]), inten=.75)
            if style in ("tick", "brush", "heart"):
                perc(S, t, 8, style, .6, crash=False)
        elif sec in ("D", "D2"):           # dialogue : les mesures passent d'un instrument à l'autre
            emb = embellish(S.L["theme"]) if sec == "D" else dotted(S.L["theme"])
            tt_, cur = t, 0
            for d, b in emb:
                bar = int(cur // 4)
                tr = "lead" if bar % 2 == 0 else "lead2"
                melody(S, tt_, [(d, b)], tr, .8, octave=0 if tr == "lead" else (1 if L["tonic"] < 66 else 0))
                tt_ += b
                cur += b
            harmony(S, t, harm_of(range(1, 9), H=S.L["harm"]), counter=True, inten=.85)
            perc(S, t, 8, style, .8)
        elif sec in ("B", "B_inv"):
            development(S, t, inverse=(sec == "B_inv"), inten=.85)
            perc(S, t, 8, style, .7)
        elif sec == "break":
            melody(S, t, scale(MOTIF, 2), "lead2", .6)
            melody(S, t + 8, [(d + 2, b * 2) for d, b in MOTIF], "lead2", .65)
            harmony(S, t, [(0, 8, 0), (8, 16, 2)], acc=False, bass=True, inten=.55)
        elif sec == "E":                   # le thème dans une autre tonalité, rythme pointé
            melody(S, t, dotted(S.L["theme"]), "lead", .8, semis=5)
            harmony(S, t, harm_of(range(1, 9), H=S.L["harm"]), counter=True, semis=5, inten=.85)
            perc(S, t, 8, style, .75)
        elif sec == "A_emb":
            melody(S, t, embellish(S.L["theme"]), "lead2", .8)
            harmony(S, t, harm_of(range(1, 9), H=S.L["harm"]), counter=True, inten=.85, acc_style="block" if L["acc"][0] != "strum" else None)
            perc(S, t, 8, style, .8)
        elif sec in ("C", "A_aug"):        # choral : le thème deux fois plus lent, en accords tenus
            tr = "lead2" if sec == "C" else "lead"
            melody(S, t, scale(S.L["theme"], 2), tr, .75, octave=0)
            harmony(S, t, harm_of(range(1, 9), 2, H=S.L["harm"]), acc=(sec == "A_aug" or fast), counter=True, inten=.75,
                    acc_style="block" if sec == "C" else None)
            if fast:
                perc(S, t, 16, style, .55, crash=False)
        elif sec == "climax":
            melody(S, t, S.L["theme"], "lead", .95, echo=L.get("echo", False))
            melody(S, t, S.L["theme"], "lead2", .75, octave=-1 if L["tonic"] >= 60 else 1)
            harmony(S, t, harm_of(range(1, 9), H=S.L["harm"]), counter=True, inten=1)
            perc(S, t, 8, style, 1)
        elif sec == "coda":
            melody(S, t, MOTIF, "lead", .65)
            harmony(S, t, [(0, 4, 0), (4, 8, 3)], inten=.6)
            melody(S, t + 4, [(d, b) for d, b in MOTIF[:3]] + [(0, 2)], "lead2", .5)
            harmony(S, t + 8, [(0, 8, 0)], acc=False, inten=.5)
            if L["n"] == 8:   # la Source finit sur une seule note
                S.ev = [e for e in S.ev if not (e[0] >= t + 8 and e[4] in ("pad", "acc", "counter"))]
                S.add(t + 8, 8, pitch(0, L["tonic"], L["mode"]), .55, "lead")
        t += length[sec]
    total = t * beat + 3.5
    return S, total, plan


# ------------------------------------------------------------------ rendu
_cache = {}


def note_audio(prog, bank, m, v, dur, rel):
    key = (prog, bank, m, int(v * 127) // 6, round(dur, 2), rel)
    if key not in _cache:
        _cache[key] = render_note(sf, prog, m, max(1, int(v * 127)), dur, bank=bank, release_mult=rel)
    return _cache[key]


def render(S, total, rit_beats=6, rit=0.3, fade=1.2, tail=2.5):
    bpm = S.L.get("play_bpm", S.L["bpm"])
    last = max(b + d for b, d, *_ in S.ev)
    grid = np.arange(0, last + 64, 1 / 64)
    f = 1 + rit * np.clip((grid - (last - rit_beats - 2)) / rit_beats, 0, 1) ** 2
    tsec = np.concatenate([[0], np.cumsum(f[:-1] * (60 / bpm) / 64)])
    T = lambda b: float(np.interp(b, grid, tsec))
    total = T(last) + tail
    N = int(total * SR)
    mx = Mix(total, rt=2.2, damp=5000)
    for name, tr in S.tracks.items():
        buf = np.zeros((2, N))
        evs = [e for e in S.ev if e[4] == name]
        if not evs:
            continue
        for (b, d, m, v, _) in evs:
            t0, t1 = T(b), T(b + d)
            y = note_audio(tr["prog"], tr["bank"], m, v, max(.05, t1 - t0), tr["rel"])
            i = int(t0 * SR)
            k = min(y.shape[1], N - i)
            if k > 0:
                buf[:, i:i + k] += y[:, :k]
        if np.abs(buf).max() == 0:
            continue
        buf = norm(buf, tr["db"])
        a = (tr["pan"] + 1) * np.pi / 4
        buf = np.vstack([buf[0] * np.cos(a) * np.sqrt(2), buf[1] * np.sin(a) * np.sqrt(2)])
        mx.add(buf, 0, rev=tr["rev"])
    return mx.render(fade_out=fade), total


def slug(L):
    return f"Niveau {L['n']} {L['name'].replace('é', 'e')}"


if __name__ == "__main__":
    out = sys.argv[1]
    which = [int(x) for x in sys.argv[2:]] or list(range(1, 9))
    info = []
    for L in LEVELS:
        if L["n"] not in which:
            continue
        res = {}
        _cache.clear()
        S, tot = signature(dict(L, play_bpm=max(L["bpm"], 78)))
        y, tot = render(S, tot, rit_beats=2, rit=.15, fade=.6, tail=1.6)
        res["signature"] = (export(y, f"{out}/{slug(L)} - signature"), y.shape[1] / SR)
        S, tot = thirty(L)
        y, tot = render(S, tot, tail=1.8)
        res["30s"] = (export(y, f"{out}/{slug(L)} - 30s"), y.shape[1] / SR)
        S, tot, plan = long_version(L)
        y, tot = render(S, tot, rit_beats=8, rit=.35, fade=2.5)
        res["long"] = (export(y, f"{out}/{slug(L)} - long"), y.shape[1] / SR)
        print(L["n"], L["name"], {k: (round(v[1], 1), v[0]) for k, v in res.items()}, plan, flush=True)
        info.append(dict(n=L["n"], name=L["name"], mode=L["mode"], bpm=L["bpm"], mood=L["mood"],
                         durs={k: round(v[1], 1) for k, v in res.items()}, plan=plan))
    json.dump(info, open(f"{out}/levels_{'_'.join(map(str, which))}.json", "w"), ensure_ascii=False)
