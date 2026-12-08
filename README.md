# Les 8 niveaux

Site [8niveaux.fr](https://8niveaux.fr) : les 8 niveaux de conscience en musique et en courtes vidéos animées, en français, en russe et en anglais, avec deux musiques au choix (steppe ou escalier).

- `index.html` : la page d'accueil (8 cases, choix de la langue et de la musique, thème de chaque niveau, vidéos de 30 s). Le choix est retenu dans l'adresse, par exemple `8niveaux.fr/#ru-escalier`.
- `anim/` : les animations dessinées en code et jouées en direct dans la page (pour l'instant le niveau 1). Chaque fichier contient les textes des trois langues et la feuille de minutage que suivent les musiques.
- `tools/capture.py` : filme une animation dans chaque langue et la pose sur chaque musique (`video/n1-<langue>-<musique>.mp4`).
- `audio/` : la signature et les thèmes courts « steppe », et les bandes-son de 30 s du niveau 1 dans les deux musiques.
- `video/` : les 8 vidéos de 30 secondes (en français, musique steppe) et les six versions du niveau 1.
- `musique/` : les huit mélodies des niveaux (signature, 30 s, version longue), les essais et le code qui les compose. Voir `musique/README.md`.

Le modèle des 8 niveaux est celui d'Elena et Grigori Bolgov, présenté par Alex Practic.
Les images sont dessinées en code (SVG) et la musique est synthétisée en code (instruments des steppes).

Le site n'est pas destiné aux moteurs de recherche pour le moment (`robots.txt` et balise `noindex`).
