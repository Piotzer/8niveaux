# Les 8 niveaux

Site [8niveaux.fr](https://8niveaux.fr) : les 8 niveaux de conscience en musique et en courtes vidéos animées, en français, en russe et en anglais, avec deux musiques au choix (steppe ou escalier).

- `index.html` : la page d'accueil (8 cases, choix de la langue et de la musique, thème de chaque niveau, vidéos de 30 s). Le choix est retenu dans l'adresse, par exemple `8niveaux.fr/#ru-escalier`.
- `anim/lignec.js` : les personnages en ligne claire (visage, cheveux, badge de niveau sur la poitrine), partagés par toutes les animations.
- `anim/n1.js` : l'animation du niveau 1, jouée en direct dans la page, avec les textes des trois langues.
- `anim/niveaux/` : les animations des niveaux 2 à 8 (`niveauN_30s.html?lang=ru`), leur bibliothèque commune `personnage.js` et leurs textes en trois langues `textes.js`.
- `tools/capture.py` (niveau 1) et `tools/capture_niveaux.py` (niveaux 2 à 8) : filment une animation dans une langue et la posent sur chaque musique (`video/n<N>-<langue>-<musique>.mp4`).
- `audio/` : la signature et les thèmes courts « steppe », et les bandes-son de 30 s des huit vidéos dans les deux musiques (`n<N>-<musique>-30s.mp3`). Les bandes-son « escalier » des niveaux 2 à 8 sont composées par `musique/code/escalier_videos.py`, calées sur chaque animation.
- `anim/histoire/` : les vidéos « histoire + fiche » des niveaux 1 et 2 (une histoire continue, et la fiche des 8 rubriques qui se remplit en dessous), en 1 min 30 (`histoire`) et en 30 s (`fiche`). `python3 build.py <niveau> v90|v30 fr ru en`.
- `video/` : les 8 vidéos de 30 secondes, chacune en 6 versions (3 langues × 2 musiques), et pour les niveaux 1 et 2 les versions `n<N>-histoire-…` et `n<N>-fiche-…`.
- `musique/` : les huit mélodies des niveaux (signature, 30 s, version longue), les essais et le code qui les compose. Voir `musique/README.md`.

Le modèle des 8 niveaux est celui d'Elena et Grigori Bolgov, présenté par Alex Practic.
Les images sont dessinées en code (SVG) et la musique est synthétisée en code (instruments des steppes).

Le site n'est pas destiné aux moteurs de recherche pour le moment (`robots.txt` et balise `noindex`).
