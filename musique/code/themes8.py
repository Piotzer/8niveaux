"""Huit mélodies : même ouverture (la-do-si-mi = degrés 0, 2, 1, 4), suite propre à chaque niveau.

Notes en degrés de la gamme du niveau (0 = tonique, 7 = octave), durées en temps.
Harmonie par mesure : liste de (début, fin, degré de la fondamentale).
"""
OPEN = [(0, 1), (2, .5), (1, .5), (4, 2)]

MELS = {
    1: dict(  # Dormeur : tourne en rond, retombe, berce, ne monte jamais loin
        bars=[OPEN, [(3, 2), (2, 2)], [(1, 1), (0, 1), (-1, 2)], [(0, 4)],
              [(0, 1), (2, .5), (1, .5), (3, 2)], [(2, 1), (1, 1), (0, 2)], [(-1, 1), (-2, 1), (-1, 2)], [(0, 4)]],
        harm=[[(0, 4, 0)], [(0, 2, 3), (2, 4, 5)], [(0, 4, -1)], [(0, 4, 0)],
              [(0, 2, 0), (2, 4, 3)], [(0, 2, 5), (2, 4, 0)], [(0, 4, -1)], [(0, 4, 0)]],
        idea="Elle tourne en rond, retombe sous son point de départ et se rendort."),
    2: dict(  # Combattant : notes martelées, sauts, repart avant d'avoir fini
        bars=[OPEN, [(4, .5), (4, .5), (5, .5), (4, .5), (3, 1), (2, 1)], [(0, 1), (2, .5), (1, .5), (4, 1), (7, 1)],
              [(6, .5), (5, .5), (4, .5), (5, .5), (4, 2)], [(4, .5), (4, .5), (4, .5), (4, .5), (5, 1), (6, 1)],
              [(7, 1.5), (6, .5), (5, 1), (4, 1)], [(3, .5), (3, .5), (4, .5), (3, .5), (2, 1), (1, 1)], [(0, 1), (4, 1), (0, 2)]],
        harm=[[(0, 4, 0)], [(0, 2, 0), (2, 4, 3)], [(0, 4, 0)], [(0, 4, 4)], [(0, 2, 2), (2, 4, 3)],
              [(0, 2, 0), (2, 4, 5)], [(0, 2, 3), (2, 4, 2)], [(0, 1, 0), (1, 2, 4), (2, 4, 0)]],
        idea="Elle martèle, saute à l'octave, repart avant d'avoir fini sa phrase."),
    3: dict(  # Chercheur : erre, pose des questions, finit en suspens
        bars=[OPEN, [(3, 1), (5, 1), (4, 1), (2, 1)], [(1, 1), (3, .5), (2, .5), (5, 2)], [(4, 1), (3, .5), (2, .5), (1, 2)],
              [(2, .5), (3, .5), (4, .5), (5, .5), (6, 1), (4, 1)], [(5, 1.5), (4, .5), (3, 1), (5, 1)],
              [(6, 1), (5, .5), (4, .5), (3, 1), (2, 1)], [(1, 2), (4, 2)]],
        harm=[[(0, 4, 0)], [(0, 2, 3), (2, 4, 2)], [(0, 4, 1)], [(0, 2, 2), (2, 4, -1)], [(0, 2, 2), (2, 4, 4)],
              [(0, 2, 5), (2, 4, 3)], [(0, 2, -1), (2, 4, 3)], [(0, 2, -1), (2, 4, 4)]],
        idea="Elle erre, reprend sa question un cran plus haut et finit en suspens."),
    4: dict(  # Personnalité : phrase équilibrée question-réponse, retour ferme à la tonique
        bars=[OPEN, [(3, 1), (2, 1), (1, 1), (2, 1)], [(0, 1), (1, 1), (2, 2)], [(1, 4)],
              OPEN, [(5, 1), (4, 1), (3, 1), (2, 1)], [(3, 1), (2, 1), (1, 2)], [(0, 4)]],
        harm=[[(0, 4, 0)], [(0, 2, 3), (2, 4, -1)], [(0, 4, 0)], [(0, 4, 4)], [(0, 4, 0)], [(0, 4, 3)],
              [(0, 2, -1), (2, 4, 4)], [(0, 4, 0)]],
        idea="Une question, une réponse, et un retour ferme sur la note de départ."),
    5: dict(  # Joueur : rebonds, glissades, sauts d'octave
        bars=[OPEN, [(2, .5), (4, .5), (2, .5), (4, .5), (5, 1), (4, 1)], [(7, .5), (6, .5), (5, .5), (4, .5), (2, 1), (0, 1)],
              [(1, .5), (2, .5), (3, .5), (1, .5), (4, 2)], [(4, .5), (2, .5), (5, .5), (4, .5), (7, 1), (4, 1)],
              [(6, .75), (5, .25), (4, .75), (3, .25), (2, 2)], [(3, .5), (5, .5), (4, .5), (6, .5), (5, .5), (7, .5), (6, 1)],
              [(7, 1), (4, .5), (2, .5), (0, 2)]],
        harm=[[(0, 4, 0)], [(0, 2, 0), (2, 4, 3)], [(0, 4, 0)], [(0, 2, 1), (2, 4, 4)],
              [(0, 1, 0), (1, 2, 3), (2, 3, 3), (3, 4, 0)], [(0, 2, 4), (2, 4, 0)], [(0, 2, 3), (2, 4, 1)],
              [(0, 1, 0), (1, 2, 4), (2, 4, 0)]],
        idea="Elle rebondit, glisse, saute d'une octave à l'autre."),
    6: dict(  # Mage : grands intervalles, notes suspendues, flotte
        bars=[OPEN, [(3, 3), (4, 1)], [(7, 2), (4, 2)], [(5, 1), (3, 1), (4, 2)], [(2, 1), (6, 1), (4, 2)],
              [(8, 3), (7, 1)], [(6, 1), (3, 1), (5, 2)], [(4, 1), (7, 3)]],
        harm=[[(0, 4, 0)], [(0, 4, 1)], [(0, 2, 0), (2, 4, 4)], [(0, 2, 1), (2, 4, 0)], [(0, 2, 2), (2, 4, 0)],
              [(0, 3, 1), (3, 4, 0)], [(0, 2, 6), (2, 4, 5)], [(0, 1, 4), (1, 4, 0)]],
        idea="De grands intervalles, des notes qui flottent, une fin en l'air sur l'octave."),
    7: dict(  # Créateur : le motif empilé marche après marche, puis l'édifice
        bars=[OPEN, [(1, 1), (3, .5), (2, .5), (5, 2)], [(2, 1), (4, .5), (3, .5), (6, 2)], [(3, 1), (5, .5), (4, .5), (7, 2)],
              [(7, 1), (6, 1), (5, 1), (4, 1)], [(5, 1), (4, .5), (3, .5), (4, 2)], [(4, 1), (6, .5), (5, .5), (8, 1), (7, 1)],
              [(7, 4)]],
        harm=[[(0, 4, 0)], [(0, 4, 1)], [(0, 4, 2)], [(0, 4, 3)], [(0, 2, 0), (2, 4, 3)], [(0, 2, 3), (2, 4, 4)],
              [(0, 2, 4), (2, 4, 4)], [(0, 4, 0)]],
        idea="Le motif s'empile, une marche plus haut à chaque mesure, jusqu'à l'octave."),
    8: dict(  # Source : une seule grande courbe, notes longues
        bars=[OPEN, [(5, 2), (4, 2)], [(2, 2), (4, 2)], [(7, 4)], [(6, 2), (5, 1), (4, 1)], [(5, 2), (3, 2)],
              [(4, 2), (2, 1), (1, 1)], [(0, 4)]],
        harm=[[(0, 4, 0)], [(0, 2, 5), (2, 4, 0)], [(0, 2, 2), (2, 4, 0)], [(0, 4, 0)], [(0, 2, 4), (2, 4, 5)],
              [(0, 4, 1)], [(0, 2, 0), (2, 4, 5)], [(0, 4, 0)]],
        idea="Une seule grande courbe en notes longues, qui monte à l'octave et revient se poser."),
}

for n, m in MELS.items():
    for i, b in enumerate(m["bars"]):
        assert abs(sum(d for _, d in b) - 4) < 1e-9, (n, i + 1, sum(d for _, d in b))
    m["theme"] = [x for b in m["bars"] for x in b]
    # la dernière note tient deux temps de plus
    m["theme"][-1] = (m["theme"][-1][0], m["theme"][-1][1] + 0)
