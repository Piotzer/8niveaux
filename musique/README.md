# Musique des 8 niveaux

Huit mélodies de la même famille, une par niveau de conscience. Elles s'ouvrent toutes sur les quatre notes
de la mélodie A (la-do-si-mi), qui servent de signature commune ; chaque niveau poursuit ensuite avec sa
propre ligne. D'un niveau à l'autre, la tonalité monte d'un cran et le mode s'éclaircit (phrygien pour le
Dormeur, jusqu'au lydien pour le Mage et la Source).

## Ce que contient ce dossier

| Dossier | Contenu |
|---|---|
| `ecoute/` | Page d'écoute des 8 niveaux et ses 24 enregistrements (`audio/n1-signature.mp3`, `n1-30s.mp3`, `n1-long.mp3`, etc.) |
| `planches/` | Les quatre mélodies candidates (A à D) en six planches graphiques, de la partition à la « ligne colorée », avec le son |
| `essais/` | Les essais qui ont mené au choix : quatre styles de 30 s, puis les mélodies A à D en synthèse et en instruments échantillonnés |
| `code/` | Le code qui compose et produit toute la musique |

Pour chaque niveau :

- **signature** (4 à 6 s) : les quatre notes communes, dans la tonalité, le mode et les instruments du niveau ;
- **30 s** : la mélodie du niveau une fois, la seconde moitié variée (autre instrument, ornements, contre-chant) ;
- **version longue** (3 min 20 à 4 min 36) : introduction, thème, dialogue entre deux instruments, développement,
  respiration, autre tonalité, choral lent, sommet, fin.

## Le code

| Fichier | Rôle |
|---|---|
| `themes8.py` | Les huit mélodies et leurs harmonies, écrites en degrés de gamme |
| `levels.py` | Les huit niveaux (tonalité, mode, tempo, instruments) et la composition des trois formats |
| `sf2.py` | Petit lecteur de banque de sons SoundFont 2 |
| `synth.py` | Mixage, réverbération, normalisation du volume, export MP3 ; synthèse des premiers essais |
| `compose.py` | Les quatre essais de style de 30 s (synthèse) |
| `melodies.py`, `acoustic.py`, `augment.py` | Les mélodies candidates A à D et les données des planches |

Pour régénérer les enregistrements d'un ou plusieurs niveaux :

```sh
cd musique/code
pip install numpy scipy
python3 levels.py ../sortie 1 2 3      # numéros des niveaux ; sans numéro, les huit
```

Il faut `ffmpeg` pour l'export MP3 et la banque de sons libre **TimGM6mb** (paquet Debian/Ubuntu
`timgm6mb-soundfont`). Si elle est ailleurs que dans `/usr/share/sounds/sf2/`, indiquer son chemin :
`SF2=/chemin/TimGM6mb.sf2 python3 levels.py ../sortie`.

Les fichiers WAV intermédiaires ne sont pas conservés dans le dépôt.
