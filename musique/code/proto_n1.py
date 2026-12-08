"""Niveau 1 (Dormeur), style « escalier », 30 s calées sur l'animation.

Tempo 60 : un temps = une seconde, donc les horaires de l'animation s'écrivent tels quels.
"""
import sys

import numpy as np

from levels import LEVELS, Score, harmony, melody, pitch, render, setup_tracks
from synth import export

L = dict(LEVELS[0])
S = Score(L)
setup_tracks(S)
S.track("trem", 44, db=-27, rev=.3, pan=.1)
S.track("flute", 73, db=-22, rev=.35, pan=.35)
P = lambda d: pitch(d, L["tonic"], L["mode"])

# 0-4,8 s : il dort. Harpe, cordes feutrées, le violoncelle chante la signature
harmony(S, 0, [(0, 4.8, 0)], inten=.55)
melody(S, .4, [(0, 1), (2, .5), (1, .5), (4, 2.2)], "lead", .55)
# 4,8-9,3 s : la télé, il ronchonne (basson, mesures 2-3 de sa mélodie)
harmony(S, 4.8, [(0, 2.2, 3), (2.2, 4.5, -1)], acc=False, inten=.6)
melody(S, 5.0, [(3, 1), (2, 1), (1, .7), (0, .6), (-1, 1.2)], "lead2", .6)
# 9,3-12 s : premier visiteur, clarinette souriante (« J'ai fait un gâteau ! »)
harmony(S, 9.3, [(0, 2.7, 5)], acc=False, inten=.55)
melody(S, 9.6, [(4, .5), (5, .5), (7, 1), (6, .5), (4, .7)], "counter", .6)
# 12-13,7 s : colère 1 — cordes en trémolo sur l'accord grinçant, timbales
for p in (P(0) - 12, P(1) - 12, P(1), P(4)):
    S.add(12.0, 1.7, p, .75, "trem")
for k, t in enumerate((12.0, 12.25, 12.5, 13.3)):
    S.add(t, .4, P(0) - 12, .75 - .1 * k, "timp")
# 13,8-15,8 s : le visiteur repart, la clarinette redescend
harmony(S, 13.8, [(0, 2, 3)], acc=False, inten=.45)
melody(S, 13.9, [(5, .5), (4, .5), (3, .5), (2, 1.2)], "counter", .45)
# 15,8-18,6 s : deuxième visiteuse, la flûte plus claire (« Il fait beau, on sort ? »)
harmony(S, 15.8, [(0, 2.8, 2)], acc=False, inten=.55)
melody(S, 16.1, [(4, .5), (6, .5), (7, .5), (9, 1), (7, .7)], "flute", .62)
# 18,6-20,7 s : colère 2, plus forte
for p in (P(0) - 12, P(1) - 12, P(1), P(4), P(5)):
    S.add(18.6, 2.1, p, .9, "trem")
for k in range(10):
    S.add(18.6 + k * .2, .3, P(0) - 12, .55 + .04 * k, "timp")
S.add(18.6, 2, 49, .45, "drums")
# 21,5 s : la porte claque
S.add(21.5, .5, P(0) - 12, 1.0, "timp")
S.add(21.5, .4, 36, .9, "drums")
S.add(21.5, 2.5, 49, .55, "drums")
# 22,1-24 s : « Qu'on me laisse tranquille ! », le basson grommelle
melody(S, 22.1, [(2, .6), (1, .6), (0, .7)], "lead2", .6)
# 24-30 s : il se recouche, berceuse ; la signature revient sur le carton de fin
harmony(S, 24.3, [(0, 3.5, -1), (3.5, 5.7, 0)], inten=.5)
melody(S, 24.5, [(-1, 1), (-2, 1), (-1, 1.3)], "lead", .5)
melody(S, 27.9, [(0, .5), (2, .25), (1, .25), (4, .9)], "counter", .45)
S.add(28.9, 1.0, P(0), .35, "lead")

y, total = render(S, 30.0, rit=0, fade=.8, tail=1.0)
n = int(30.0 * 44100)
y = y[:, :n] if y.shape[1] >= n else np.pad(y, ((0, 0), (0, n - y.shape[1])))
out = sys.argv[1]
print(export(y, f"{out}/n1-escalier"), y.shape[1] / 44100)
