"""Bandes-son « escalier » de 30 s des vidéos 2 à 8, calées sur leurs animations.

Même méthode que proto_n1.py : la partition est écrite en secondes (tempo de rendu 60), chaque niveau garde
ses instruments, sa tonalité, son mode et sa mélodie (themes8.py), et chaque geste de l'animation a sa réponse.
    python3 escalier_videos.py <dossier> 2 3 ...  ->  <dossier>/n<N>-escalier.mp3
"""
import sys

import numpy as np

from levels import LEVELS, Score, _cache, harmony, melody, pitch, render, setup_tracks
from synth import export
from themes8 import MELS

SR = 44100
rng = np.random.default_rng(8)


def setup(n):
    L = dict(LEVELS[n - 1], play_bpm=60)
    S = Score(L)
    setup_tracks(S)
    P = lambda d: pitch(d, L["tonic"], L["mode"])
    return S, L, P


def bars(n, i, j):
    """notes des mesures i à j (comptées à partir de 1)"""
    return [x for b in MELS[n]["bars"][i - 1:j] for x in b]


def harm_bars(n, i, j):
    out = []
    for k, segs in enumerate(MELS[n]["harm"][i - 1:j]):
        out += [(4 * k + a, 4 * k + c, r) for a, c, r in segs]
    return out


def mel(S, t0, notes, tr, vel, b, **kw):
    return melody(S, t0, [(d, x * b) for d, x in notes], tr, vel, **kw)


def harm(S, t0, segs, b, **kw):
    harmony(S, t0, [(a * b, c * b, r) for a, c, r in segs], **kw)


def gate_after(S, t):
    """coupe net tout ce qui dépasse t"""
    S.ev = [(b, min(d, t - b), m, v, tr) for (b, d, m, v, tr) in S.ev if b < t]


def go(S, out_gate=None):
    y, _ = render(S, 30.0, rit=0, fade=.8, tail=1.0)
    n = int(30.0 * SR)
    y = y[:, :n] if y.shape[1] >= n else np.pad(y, ((0, 0), (0, n - y.shape[1])))
    return y


# ---------------------------------------------------------------- 2 : Combattant
def n2():
    S, L, P = setup(2)
    S.track("flute", 73, db=-24, rev=.3, pan=.4)
    S.track("trem", 44, db=-28, rev=.25, pan=-.1)
    b1, b2 = 60 / 144, 60 / 168
    # réveil : la sonnerie, puis le saut
    for k, t in enumerate(np.arange(.05, 1.5, .1)):
        S.add(t, .09, P(7) + 12 + (2 if k % 2 else 0), .6, "chimes")
    S.add(1.5, .4, P(0) - 12, .6, "timp")
    S.add(2.0, .5, P(0) - 12, .95, "timp"); S.add(2.0, 2.5, 49, .55, "drums")
    # le galop : grosse caisse, caisse claire, cordes martelées, basse en croches ; plus vite après 12,3 s
    t, k = 2.0, 0
    while t < 19.25:
        b = b1 if t < 12.3 else b2
        soft = .55 if 8.1 < t < 12.3 else 1.0
        S.add(t, .2, 36, .8 * soft, "drums"); S.add(t + b / 2, .2, 36, .55 * soft, "drums")
        S.add(t + b, .2, 38, .7 * soft, "drums")
        for e in (0, b / 2, b, 1.5 * b):
            S.add(t + e, .15, 42, .35 * soft, "drums")
            S.add(t + e, b / 2 * .8, P(0) - 12, (.7 if e == 0 else .5) * soft, "bass")
        for p in (P(0), P(2), P(4)):
            S.add(t, b * .4, p, .5 * soft, "acc"); S.add(t + b, b * .4, p, .45 * soft, "acc")
        t += 2 * b; k += 1
    # le thème haché, recommencé avant d'être fini (cors)
    th = MELS[2]["theme"]
    for start, cnt, b in [(2.4, 3, b1), (3.6, 4, b1), (5.0, 6, b1), (6.7, 2, b1), (12.5, 5, b2), (13.9, 2, b2),
                          (14.6, 3, b2), (17.2, 5, b2), (18.3, 4, b2)]:
        mel(S, start, th[:cnt], "lead", .85, b)
    # la promotion du voisin : petite fanfare moqueuse à la trompette
    for i, d in enumerate([0, 2, 4, 7]):
        S.add(9.0 + i * .17, .16 if i < 3 else .6, P(d) + 12, .75, "lead2")
    # il serre les dents : cordes tendues, deux coups de timbale
    S.add(8.1, 4.2, P(0) - 12, .55, "trem"); S.add(8.1, 4.2, P(1) - 12, .45, "trem")
    S.add(12.3, 6.95, P(1) - 12, .6, "trem"); S.add(12.3, 6.95, P(4) - 12 + 1, .4, "trem")
    S.add(10.8, .4, P(0) - 12, .9, "timp"); S.add(11.05, .4, P(0) - 12, .9, "timp")
    # la voisine propose un café : deux notes douces à la flûte
    S.add(14.3, .5, P(4) + 12, .5, "flute"); S.add(14.85, .8, P(2) + 12, .45, "flute")
    # « Pas le temps ! » : accord sec
    for p in (P(0), P(1), P(4)):
        S.add(15.8, .25, p, .95, "acc")
    S.add(15.8, .3, 38, .9, "drums")
    gate_after(S, 19.25)
    # la chute
    S.add(19.28, .6, P(0) - 12, 1.0, "timp"); S.add(19.28, 3, 49, .6, "drums"); S.add(19.28, .5, 36, .9, "drums")
    S.track("pad2", 49, db=-30, rev=.4)
    for p in (P(0) - 12, P(2) - 12):
        S.add(19.9, 7.2, p, .4, "pad2")
    # « À quoi bon ? » : une note en l'air
    S.add(24.25, 2.4, P(4) + 12, .5, "flute")
    # carton : l'ouverture lente, qui reste suspendue
    mel(S, 27.6, bars(2, 1, 1), "lead", .55, .5)
    for p in (P(0) - 12, P(4) - 12):
        S.add(27.4, 2.6, p, .35, "pad2")
    return go(S)


# ---------------------------------------------------------------- 3 : Chercheur
def n3():
    S, L, P = setup(3)
    b = 60 / 84
    S.track("trem", 44, db=-29, rev=.25, pan=.2)
    S.track("pad2", 49, db=-29, rev=.5)
    S.add(.55, .2, 76, .7, "drums")                                   # la lampe
    t = .3
    while t < 21.5:                                                   # tic-tac, sauf pendant l'évasion
        if not 10.4 < t < 20.0:
            S.add(t, .15, 76 if int(t / b) % 2 else 77, .4, "drums")
        t += b
    harm(S, .8, [(0, 4.4, 0)], b, pad=False, inten=.55)               # marimba calme
    # le thème, pendant que les livres s'empilent ; chaque livre fait monter une note en pizzicato
    mel(S, 4.3, bars(3, 1, 2), "lead", .75, b)
    harm(S, 4.3, harm_bars(3, 1, 2), b, acc=False, inten=.5)
    for i in range(14):
        S.add(4.0 + i * .42, .3, P(i % 8) + 12, .45, "counter")
    # les questions, en montant (flûte)
    mel(S, 5.4, [(4, .75), (6, .75), (7, 1.5)], "lead2", .6, b)
    mel(S, 7.4, [(6, .75), (7, .75), (9, 1.5)], "lead2", .62, b)
    S.add(8.45, 3, P(14), .55, "chimes")                              # la couronne
    # l'évasion : nappe de cordes et cloches lointaines
    for p in (P(0) - 12, P(4) - 12, P(2)):
        S.add(10.0, 10.4, p, .45, "pad2")
    for x in (10.6, 13.2, 16.4, 19.0):
        S.add(x, 3.5, P(11), .4, "chimes")
    mel(S, 11.2, bars(3, 5, 6), "lead", .45, b * 1.3)
    # le voisin : deux notes ; réponse floue
    S.add(16.0, .45, P(7) + 12, .5, "lead2"); S.add(16.5, .6, P(9) + 12, .5, "lead2")
    # vacillement, puis avalanche
    for x in (20.7, 21.05, 21.35):
        S.add(x, .25, P(1) - 12, .7, "trem")
    for i in range(14):
        S.add(21.6 + i * .06, .3, P(14 - i), .6, "acc")
    S.add(22.05, .5, P(0) - 12, 1.0, "timp"); S.add(22.05, 2.5, 49, .5, "drums")
    # un premier pas
    S.add(25.0, .3, P(0) - 12, .5, "timp")
    S.add(25.95, .3, 45, .5, "drums")
    S.add(26.45, .3, 41, .7, "drums"); S.add(26.6, .3, 41, .7, "drums")
    for x in (26.95, 27.45, 27.95):
        S.add(x, .3, P(0) - 12, .5, "counter")
    # carton : le thème, cette fois jusqu'au bout, et posé
    mel(S, 28.1, [(0, 1), (2, .5), (1, .5), (4, 1), (0, 2)], "lead", .7, .33)
    harm(S, 28.1, [(0, 2.5, 4), (2.5, 6, 0)], .33, acc=False, inten=.55)
    return go(S)


# ---------------------------------------------------------------- 4 : Personnalité
def n4():
    S, L, P = setup(4)
    b = 60 / 92
    S.track("flute", 73, db=-26, rev=.3, pan=-.45)
    S.track("glock", 9, db=-30, rev=.35, pan=.55)
    # réveil calme : accord de piano qui monte, puis l'oiseau
    for j, d in enumerate([0, 4, 7, 9]):
        S.add(.6 + j * .35, 2.5, P(d) - 12, .55, "lead")
    for x in (4.05, 4.3, 4.45, 5.0, 5.15):
        S.add(x, .08, P(14) + (2 if x > 4.4 else 0), .5, "flute")
    # le système : guitare, contrebasse et balais qui tournent seuls (silence assumé 12,35-13,2)
    segs = harm_bars(4, 1, 8)
    bar = 4 * b
    for t0, stop in ((4.4, 12.35), (13.2, 26.5)):
        t, k = t0, 0
        while t < stop - .1:
            seg = [s for s in segs if s[0] <= (k % 8) * 4 < s[1]][0]
            d = min(bar, stop - t)
            harmony(S, t, [(0, d, seg[2])], acc=True, pad=False, inten=.55, acc_style="strum")
            for e in np.arange(0, d - .05, b):
                S.add(t + e, .2, 42, .22, "drums")
            S.add(t, .3, 36, .35, "drums")
            if d > 2 * b:
                S.add(t + 2 * b, .2, 38, .25, "drums")
            t += bar; k += 1
    S.ev = [e for e in S.ev if not (12.35 <= e[0] < 13.2)]
    S.ev = [(t0, min(d, 12.3 - t0) if t0 < 12.35 else d, m, v, tr) for (t0, d, m, v, tr) in S.ev]
    for x, j in zip([4.6, 5.3, 6.0, 6.6, 7.2, 7.9, 8.5, 9.2, 11.5], [0, 0, 0, 1, 2, 0, 1, 2, 0]):
        S.add(x + .35, .5, P(14 + 2 * j), .45, "glock")              # pièces dans les bocaux
    for x, j in zip([13.6, 15.6, 17.6, 19.6, 21.6, 23.6, 25.6], [1, 2, 0, 1, 2, 0, 1]):
        S.add(x + .35, .5, P(14 + 2 * j), .3, "glock")
    # le thème, complet et résolu (piano)
    mel(S, 5.2, bars(4, 1, 4), "lead", .7, b * .75)
    # le voisin pressé : petites notes agitées
    for i, d in enumerate([4, 5, 4, 7, 5, 4, 7, 8]):
        S.add(10.6 + i * .16, .12, P(d) + 12, .5, "flute")
    # la réponse calme : deux notes posées au violoncelle
    S.add(13.25, .7, P(0), .75, "lead2"); S.add(13.95, 1.3, P(-3), .7, "lead2")
    # le café : la deuxième moitié du thème, piano et violoncelle ensemble
    mel(S, 16.5, bars(4, 5, 6), "lead", .6, b * .75)
    mel(S, 16.5, bars(4, 5, 6), "lead2", .45, b * .75, octave=-1)
    S.add(19.45, 2.5, P(18), .55, "glock")                          # « Merci. »
    # la lumière du matin : le thème qui monte, puis la note finale posée
    mel(S, 22.6, bars(4, 7, 8), "lead", .65, b * .75, octave=1)
    for d in (0, 2, 4, 7):
        S.add(27.2, 2.8, P(d), .55, "lead")
    S.add(27.2, 2.8, P(0) - 12, .6, "lead2"); S.add(27.25, 2.7, P(14), .45, "glock")
    return go(S)


# ---------------------------------------------------------------- 5 : Joueur
def n5():
    S, L, P = setup(5)
    b = 60 / 108
    S.track("glock", 9, db=-30, rev=.35, pan=.5)
    S.add(.28, .2, 75, .6, "drums")                                   # la porte
    for j, d in enumerate([0, 2, 4, 7, 9]):                           # il sort en riant
        S.add(.6 + j * .16, .25, P(d) + 12, .7, "lead2")
    for x in np.arange(.75, 2.7, .28):                                # ses pas
        S.add(x, .15, 39 if int(x / .28) % 2 else 42, .35, "drums")
    # le jeu : grosse caisse, claquements de mains, pizzicati sautillants
    t = 3.9
    while t < 21.4:
        soft = .6 if t > 16 else 1.0
        S.add(t, .2, 36, .5 * soft, "drums"); S.add(t + b, .2, 39, .55 * soft, "drums")
        S.add(t + b / 2, .1, 54, .3 * soft, "drums"); S.add(t + 1.5 * b, .1, 54, .3 * soft, "drums")
        t += 2 * b
    hs = harm_bars(5, 1, 8)
    harm(S, 3.9, hs[:6], b, inten=.55)
    # jonglage : le thème au xylophone
    mel(S, 4.2, bars(5, 1, 3), "lead2", .75, b)
    # « Attrapez ! » puis le jeu à trois : flûte, xylophone et pizzicati se passent les notes
    for j, d in enumerate([0, 2, 4, 7]):
        S.add(11.0 + j * .12, .12, P(d) + 12, .6, "lead")
    trs = ["lead", "lead2", "counter"]
    x = 12.2
    for k, (d, du) in enumerate(bars(5, 4, 5)):
        S.add(x, du * b * .9, P(d) + (12 if trs[k % 3] != "counter" else 0), .65, trs[k % 3])
        x += du * b
    harm(S, 12.2, harm_bars(5, 4, 5), b, inten=.5)
    # pluie de pièces : scintillements ; il donne pour l'école : cascade qui descend
    for i in range(26):
        S.add(16.2 + rng.random() * 5.6, .4, P([7, 9, 11, 14, 16][i % 5]), .3, "glock")
    for i, d in enumerate([14, 11, 9, 7, 4]):
        S.add(19.7 + i * .12, .6, P(d), .5, "glock")
    for d in (0, 2, 4, 7):                                            # l'école est finie
        S.add(21.0, 1.6, P(d), .55, "acc")
    S.add(21.0, 1.2, P(9) + 12, .5, "lead")
    # départ à cheval : galop, le thème en entier, plus vite
    g = 60 / 150
    t = 21.6
    while t < 27.0:
        S.add(t, .15, 36, .5, "drums"); S.add(t + g / 2, .15, 36, .45, "drums"); S.add(t + g, .2, 38, .6, "drums")
        t += 2 * g
    S.add(21.6, 3, 49, .5, "drums")
    mel(S, 23.2, bars(5, 6, 8), "lead", .7, g * 1.2)
    mel(S, 23.2, bars(5, 6, 8), "lead2", .55, g * 1.2)
    harm(S, 23.2, harm_bars(5, 6, 8), g * 1.2, inten=.55)
    # carton
    for d in (0, 4, 7):
        S.add(27.3, 2.6, P(d), .5, "acc")
    S.add(27.3, 2.6, P(7) + 12, .55, "lead"); S.add(27.3, 2.5, P(14), .4, "glock")
    return go(S)


# ---------------------------------------------------------------- 6 : Mage
def n6():
    S, L, P = setup(6)
    b = 60 / 66
    S.track("trem", 44, db=-28, rev=.3)
    harm(S, 0, [(0, 5.4, 0)], 1, inten=.5)
    S.add(.4, 5, P(7) + 12, .45, "chimes"); S.add(2.0, 5, P(11) + 12, .4, "chimes")
    # les ondes : le thème lent au célesta, en échos
    mel(S, 5.4, bars(6, 1, 2), "lead", .7, b * .8, echo=True)
    harm(S, 5.4, harm_bars(6, 1, 2), b * .8, inten=.45)
    # la dispute : cordes qui grincent, gauche et droite
    for x, d, k in [(12.0, 1, 0), (12.5, 3, 0), (12.85, 4, 1), (13.3, 1, 1), (13.7, 3, 0), (14.1, 4, 1), (14.5, 1, 0)]:
        S.add(x, .38, P(d) - 12 + (1 if k else 0), .75, "trem")
    S.add(14.2, 3, P(14), .5, "chimes")                              # il ouvre les yeux
    # les bulles deviennent musique : flûte de Pan et vibraphone en tierces
    mel(S, 15.1, bars(6, 3, 4), "lead2", .6, b * .55)
    mel(S, 15.1, bars(6, 3, 4), "counter", .45, b * .55, shift=2)
    harm(S, 15.1, harm_bars(6, 3, 4), b * .55, inten=.45)
    # les fleurs : une note qui monte à chaque fleur
    for i, d in enumerate([0, 2, 4, 5, 7, 9, 11, 14]):
        S.add(18.6 + i * .7, 1.4, P(d), .55, "lead")
        S.add(18.65 + i * .7, 1.8, P(d) + 12, .3, "echo")
    harm(S, 18.6, [(0, 3, 0), (3, 6.4, 4)], 1, inten=.45)
    # la nuit : les étoiles s'allument
    harm(S, 25.0, [(0, 2.9, 1)], 1, acc=False, inten=.4)
    for i in range(14):
        S.add(25.0 + i * .22 + rng.random() * .1, 1.5, P([7, 9, 11, 14, 16][i % 5]) + 12, .3, "counter")
    # carton : l'ouverture, une dernière fois, qui se pose en l'air sur l'octave
    mel(S, 27.9, [(0, 1), (2, .5), (1, .5), (7, 2)], "lead", .65, .3, echo=True)
    harm(S, 27.9, [(0, 2.1, 0)], 1, acc=False, inten=.4)
    return go(S)


# ---------------------------------------------------------------- 7 : Créateur
def n7():
    S, L, P = setup(7)
    b = 60 / 96
    S.track("pizz", 45, db=-25, rev=.25, pan=-.2)
    S.track("glock", 9, db=-30, rev=.35, pan=.4)
    S.track("flute", 73, db=-24, rev=.3, pan=.3)
    # il trace le plan : une note pincée à chaque trait
    for j, d in enumerate([0, 2, 4, 3, 5]):
        S.add(.9 + j * .78 + .16, .6, P(d), .7, "pizz")
    # la ville pousse : le thème qui s'empile, en canon (cordes puis cors), et un pas de timbale par étage
    mel(S, 5.0, bars(7, 1, 4), "lead", .7, b)
    mel(S, 5.0 + 4 * b, bars(7, 1, 3), "lead2", .55, b)
    harm(S, 5.0, harm_bars(7, 1, 4), b, inten=.5)
    k = 5.0
    while k < 15.0:
        S.add(k, .2, P(0) - 12, .25 + .25 * (k - 5) / 10, "timp")
        k += .6
    for i in range(7):                                                # les arbres
        S.add(10.6 + i * .3, .5, P([0, 2, 4, 7, 4, 2, 0][i]) + 12, .45, "glock")
    # l'école sonne, les enfants courent
    S.add(15.0, 3, P(7) + 12, .55, "chimes")
    for i, d in enumerate([7, 8, 9, 11, 9, 8, 7, 9, 11, 14]):
        S.add(15.6 + i * .22, .18, P(d), .45, "flute")
    mel(S, 16.4, bars(7, 5, 6), "lead2", .65, b)
    mel(S, 16.4, bars(7, 5, 6), "counter", .5, b, octave=1)
    harm(S, 16.4, harm_bars(7, 5, 6), b, inten=.55)
    perc(S_=S, t0=16.4, b=b)
    # « À toi ! » : la musique s'écarte ; une cloche quand le bâton change de main
    S.add(21.7, 3, P(4) + 12, .6, "chimes")
    for j, d in enumerate([0, 2, 4]):                                 # l'enfant trace son plan
        S.add(22.6 + j * .9, .6, P(d) + 24, .55, "flute")
    # toutes les voix réunies
    for d in (0, 2, 4, 7):
        S.add(23.0, 3.2, P(d), .55, "lead")
        S.add(23.0, 3.2, P(d) - 12, .45, "lead2")
    S.add(23.0, .5, P(0) - 12, .8, "timp"); S.add(23.0, 2.5, 49, .4, "drums")
    # carton : la phrase reste ouverte (« Que puis-je créer ? »)
    mel(S, 26.3, [(0, 1), (2, .5), (1, .5), (4, 1.5), (5, 2.5)], "lead", .6, .6)
    harm(S, 26.3, [(0, 3.7, 3)], 1, acc=False, inten=.45)
    return go(S)


def perc(S_, t0, b):
    for k in range(4):
        S_.add(t0 + 4 * b * k, .4, pitch(0, S_.L["tonic"], S_.L["mode"]) - 12, .5, "timp")
        S_.add(t0 + 4 * b * k + 2 * b, .4, pitch(-3, S_.L["tonic"], S_.L["mode"]) - 12, .4, "timp")


# ---------------------------------------------------------------- 8 : Source
def n8():
    S, L, P = setup(8)
    S.track("pad2", 49, db=-29, rev=.45)
    for d in (0, 4):                                                  # nappe lumineuse, qui se retire
        S.add(0, 25.4, P(d) - 24, .45, "pad2")
    S.add(.5, 6, P(7), .45, "counter"); S.add(3.0, 6, P(11), .35, "counter")
    # le thème, au chœur, quand les passants approchent ; harpe qui monte quand ils se redressent
    mel(S, 6.4, bars(8, 1, 2), "lead", .6, .8, octave=-1)
    harm(S, 6.4, harm_bars(8, 1, 2), .8, acc=False, inten=.4)
    for j, d in enumerate([0, 2, 4, 7]):
        S.add(9.5 + j * .3, 1.4, P(d) - 12, .5, "acc")
    # le thé et le pain : les cordes reprennent la courbe ; une goutte de célesta à chaque tasse
    mel(S, 13.0, bars(8, 3, 4), "lead2", .55, .55, octave=-1)
    harm(S, 13.0, harm_bars(8, 3, 4), .55, acc=False, inten=.4)
    for at in (14.55, 15.95):
        S.add(at, 1, P(9), .45, "counter")
    S.add(16.95, .6, P(0) - 12, .6, "acc")                            # le pain se rompt
    mel(S, 17.3, bars(8, 5, 5), "lead", .5, .5, octave=-1)
    # les sept niveaux s'assoient : chacun fait sonner la tonique de son propre niveau
    for i in range(7):
        S.add(19.4 + i * .75, 3.5, LEVELS[i]["tonic"] + 12, .5, "counter")
        S.add(19.4 + i * .75, 2.5, LEVELS[i]["tonic"], .5, "acc")
    # les voix se retirent une à une
    for j, d in enumerate([0, 2, 4, 7, 9]):
        S.add(19.6, 6.5 - j * .9, P(d) - 12, .4, "lead")
    # la tonique du niveau 1 revient, claire, puis une seule note
    S.add(25.4, 3.5, LEVELS[0]["tonic"], .45, "pad2")
    S.add(27.7, 2.3, P(0), .5, "counter")
    return go(S)


if __name__ == "__main__":
    out = sys.argv[1]
    for n in [int(x) for x in sys.argv[2:]]:
        _cache.clear()
        y = globals()[f"n{n}"]()
        print(n, export(y, f"{out}/n{n}-escalier"), y.shape[1] / SR, flush=True)
