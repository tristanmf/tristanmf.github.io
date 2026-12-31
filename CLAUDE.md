# tristanmf.github.io — notes pour Claude

Site GitHub Pages de Tristan Mendès France, servi sur **tristan.pro** (fichier `CNAME`).
Propriétaire non technicien, échanges en français, zéro travail manuel attendu de sa part :
automatiser, vérifier soi-même, livrer, expliquer en clair.

- Racine : portfolio (`index.html` + `app.jsx`, Tailwind).
- `/complorama/` : « Mur des épisodes » du podcast Complorama (franceinfo), entièrement automatisé.
- Ce fichier est public : n'importe quelle session Claude (web, Mac, Cowork) peut le lire à
  `https://raw.githubusercontent.com/tristanmf/tristanmf.github.io/main/CLAUDE.md`.

## Règles du site

- **Tout auto-hébergé, zéro tracker.** Aucun CDN, aucune Google Font, aucun domaine tiers au
  chargement d'une page. Polices dans `assets/fonts/`, bibliothèques dans `vendor/`
  (`scripts/vendor-assets.mjs` les rafraîchit). Ne jamais réintroduire une ressource externe.
- **Fichiers générés, ne pas éditer à la main** : `app.js`, `complorama/*.js`, `assets/tailwind.css`.
  Le build ajoute aussi `?v=<empreinte>` à `/app.js` et `/assets/tailwind.css` dans `index.html`
  et les coquilles (`scripts/stamp-versions.mjs`) : sans cela, Safari iOS gardait l'ancien app.js.
  Toujours `git pull` avant d'éditer `index.html`, que le bot réécrit.
  Sources : `app.jsx`, `complorama/episodes-wall.jsx`, `complorama/episode-visual.jsx`,
  `tailwind.css` + `tailwind.config.js`. Le workflow **Build front-end** recompile et commite à
  chaque push d'une source sur `main` (`scripts/build-jsx.mjs`, Tailwind CLI).
- Jekyll est actif (pas de `.nojekyll`) : dossiers `_xxx` et fichiers `.xxx` ne sont pas publiés.
- Mobile d'abord : vérifier les rendus étroits (débordements de texte, contrastes, boutons
  accessibles sans survol).

## Flux de travail

- Développer sur une branche `claude/...`, ouvrir une PR vers `main`, la fusionner soi-même
  (Tristan ne relit pas le code). `main` = production.
- Le bac à sable Claude web ne joint pas l'extérieur (radiofrance.fr, GitHub Pages, unpkg…) :
  tout ce qui touche le réseau passe par un workflow GitHub Actions (`workflow_dispatch`, ref `main`)
  dont on lit ensuite les journaux. Les workflows ne se déclenchent que s'ils existent sur `main`.
  Exception : OVH, qui ne se pilote plus depuis ce dépôt (voir « OVH : plus piloté depuis GitHub »).
- Dans l'outil Bash, `set -e` n'est pas honoré : chaîner avec `&&` et vérifier les sorties.
- Le dépôt est **public** : les journaux Actions le sont aussi. Jamais de donnée personnelle,
  de mot de passe ou de jeton dans un journal.

## Complorama (automatisé)

- Données : `complorama/episodes-data.js`, `RAW_EPISODES`, une ligne par épisode
  (`title, url, img, youtube, date, description, body`). Dédoublonnage par titre, numérotation
  ancrée sur « PODCAST. La 100e de Complorama ».
- Saisons septembre → août, S1 = janvier 2021 ; constantes `SEASON` / `SEASON_START` en tête de
  `episodes-wall.jsx` à mettre à jour à chaque rentrée. Liens d'abonnement : `SUBSCRIBE_LINKS`.
- Workflow **Sync new episodes**, deux fois par jour (08:00 et 18:00 UTC), idempotent :
  RSS Radio France + playlist YouTube → nouveaux épisodes, liens vidéo, descriptions, dates,
  corps d'article (pour la recherche), images miroir dans `complorama/assets/episodes/`.
  Pièges déjà gérés : alias d'URL Radio France, item promo de l'appli, visuel générique de
  l'émission (UUID `39bbb292-…`), formats d'image pikapi / cruiser, entités HTML nommées.
- **Sync episode images** (manuel) : re-miroir des images seules.

### Recherche dans les transcriptions — EN LIGNE depuis le 3 septembre 2026

Les 111 épisodes audio transcrits (94 416 segments, **483 739 mots**) sont interrogeables depuis
le mur. Pour comparaison, la recherche sur les titres et chapôs ne portait que sur ~25 800 mots :
**dix-neuf fois moins**.

**Architecture** — backend privé, décidé pour ne jamais publier le texte intégral d'une
production Radio France, et parce que c'est plus rapide :

```
recherche.complorama.fr  →  dossier complorama/api  (hébergement egoblog.net, PHP 8.4)
complorama/api/search.php     l'unique point d'entrée · réponse en ~10 ms
complorama/api/.htaccess      pas de listing, refus des fichiers de données
complorama/data/              HORS RACINE WEB — rien n'y est joignable par HTTP
  segments-audio.json         déposé par le Mac (9,1 Mo)
  index.sqlite                construit par Actions (5,2 Mo, FTS5)
```

- Le mur appelle ce point d'entrée **après une frappe, jamais au chargement** : c'est le seul
  contact avec un autre domaine de toute la page, et son échec est sans effet (le mur continue).
- Aucun lecteur YouTube n'est intégré : le bouton vidéo est un lien, Google n'est chargé qu'au clic.
- Seuls de courts extraits sortent, jamais le texte complet.

**Workflow `Complorama · Indexer les transcriptions`** — **retiré le 4 décembre 2026** (fichier
gardé dans `.github/workflows-retires/`). Il récupérait le fichier par SFTP, construisait l'index
et le déployait. L'index en ligne reste en place et la recherche fonctionne. La ré-indexation
après un nouveau dépôt de transcriptions est désormais à faire depuis le Mac, avec les mêmes
scripts ; à adapter le jour où de nouvelles transcriptions arrivent.

**Rattachement des transcriptions aux épisodes : par DATE d'abord, puis titre, le numéro en
dernier recours** — et jamais de repli sur le numéro si le fichier annonce une date ou un titre
qui ne correspond à rien (l'épisode est écarté et signalé). Un test avec des titres reformulés
avait montré qu'un repli sur le numéro rattachait silencieusement un passage au mauvais épisode.
Résultat sur les vraies données : 111/111 rattachés par la date.

**Numérotation du mur, vérifiée** : 1 à 112 sans trou, et « La 100e de Complorama » tombe bien
sur le n°100 — l'ancre se contrôle donc elle-même.

**Manque l'épisode n°26** (« Présidentielle 2022 : l'élection qui serait truquée », 31 mars 2022),
absent du lot transcrit. **Ticket #82 ouvert le 4 septembre 2026** pour la session Mac : il suffit
de le transcrire et d'ajouter ses segments au fichier existant, puis de relancer l'indexation.

### Les noms propres, deuxième passe (4 septembre 2026)

Le relevé par groupes de graphies voisines a montré l'ampleur réelle, bien au-delà des six noms
trouvés à la lecture : **103 graphies rétablies**, dont les deux noms les plus prononcés de
l'émission. « Mendès-France » était écorché dans 37 mentions sur 92 ; « Reichstadt » l'était de
25 façons, presque toujours dans le générique de fin.

Méthode qui a fonctionné, à réutiliser : `--noms` donne les groupes, `--contexte <mot>` montre le
passage (épisode, date, phrase), et une recherche en ligne suffit alors à identifier la personne.
C'est ainsi qu'ont été retrouvés Audureau, De Lancer, Agha-Soltan, Sungenis, Boulianne, Didulo,
van Hemelryck, Gillery, Silvano Trotta, Cordonier, Jézéquel, Tokaimura.

**Trois pièges que seule la lecture du contexte a évités**, et qui auraient été des fautes :
« Reichstag » est parfois le Parlement allemand, « Richter » l'échelle sismique, « Leuchter » le
rapport négationniste de Fred Leuchter. Tous laissés intacts, les remerciements à Rudy se
corrigeant par des clés composées. Même précaution pour « mariant » (participe de *marier*) et
« cordonnier » (le métier). **Ne jamais corriger un mot qui est aussi un mot.**

Restent non identifiés : « Christophe Bourloton » (ép. 36) et « David Diboublac » (ép. 71).

**Deux pièges de méthode, découverts en vérifiant l'index SERVI et non celui qu'on venait de
construire** — la leçon à retenir de la journée :

1. *Une correction sur un nom accentué ne s'appliquait jamais.* En JavaScript, `\b` ne connaît que
   `[A-Za-z0-9_]` : « Rochatoudé » finit par une lettre accentuée, donc aucune frontière, et la
   substitution était silencieusement sans effet. On délimite désormais par `\p{L}\p{N}`.
2. *Le relevé `--noms` était aveugle aux fautes fréquentes.* Il écartait tout mot vu plus de trois
   fois, jugé « ordinaire ». Or « Rechtat » (35 passages) et « Rechstadt » (40) — les deux graphies
   fautives les plus répandues du corpus, le nom de Rudy dans le générique — passaient au travers.
   Le bon critère n'est pas la fréquence mais **la casse** : un nom propre est presque toujours
   capitalisé, un mot ordinaire seulement en début de phrase.

Et un rappel utile : « Mariant » n'était pas Thierry Mariani mais **Maud Marian**, avocate vue sur
Nexus (ép. 96). La clé composée a évité la faute — elle ne trouvait rien, ce qui était le bon
comportement.

### Qui parle, et le minutage vidéo (4 septembre 2026)

Les deux fichiers du Mac sont arrivés et exploités.

- **`speakers-audio.json`** : 6 565 plages, dont 2 574 nommées. Le croisement avec les passages se
  fait à l'indexation (`whoSpeaks` dans `build-search-index.mjs`). Un passage à cheval sur deux
  locuteurs affiche « Tristan puis Rudy ». **Règle qui a demandé une correction** : se contenter du
  moindre chevauchement nommait 83 % des passages — c'était le remplissage par défaut qu'on
  s'interdit. On exige maintenant que les locuteurs nommés portent **la moitié** du passage.
- **`segments-video.json`** : 37 épisodes. `scripts/align-video.mjs` aligne audio et vidéo **par le
  texte** — n-grammes de six mots uniques des deux côtés, ancres filtrées par plus longue
  sous-suite croissante (le montage coupe, il ne réordonne pas), regroupement des ancres de même
  décalage en plages. Résultat : **982 plages sur 37 épisodes**, 77 à 98 % de l'audio retrouvé.
  Un épisode mal aligné est écarté : mieux vaut « voir la vidéo » sans minutage qu'un minutage faux.
  Ce que ne couvre aucune plage a donc bien été coupé au montage — c'est désormais une
  constatation, plus une supposition.

#### Noms propres mal transcrits — deux mécanismes

Whisper écrit les noms propres à l'oreille : « Meyssan » était devenu « Messant ».
Un relevé de 59 noms contre l'index a mesuré l'ampleur réelle : **53 corrects, 6 fautifs**.
La qualité des transcriptions est donc bonne, le problème est ciblé.

1. **`_backend/complorama/corrections.json`**, appliqué à la construction de l'index.
   Répare la recherche **et la citation affichée** — citer l'émission de quelqu'un avec un nom
   mal orthographié n'est pas acceptable. N'y entrent que les graphies dont on a **lu le
   passage** : substituer sur une simple ressemblance phonétique reviendrait à faire dire à
   Tristan un nom qu'il n'a pas prononcé. Section `a_confirmer` pour les cas en attente.
   Confirmés au 3 septembre : Meyssan (messant, messand), Perronne (perrone),
   Reynouard (reynoir), Rassinier (racinier).
2. **Repli automatique du moteur**, pour tout ce qu'on n'a pas anticipé : une recherche sans
   résultat déclenche une recherche des graphies voisines réellement présentes dans le
   vocabulaire de l'index (distance d'édition, sans seuil de fréquence — un nom prononcé une
   seule fois en six ans est justement ce qu'on veut retrouver), et le mur l'annonce en clair.

**Workflow `Complorama · Diagnostic de recherche`** — **retiré le 4 décembre 2026**, comme le
précédent. Il donnait, pour une liste de mots, ceux que l'index ne contient pas et les graphies
voisines qu'il contient ; c'est l'outil qui alimentait la table de corrections. À relancer depuis
le Mac si besoin.

**Pour les futurs épisodes**, la session Mac passe à Whisper un `initial_prompt` contenant les
noms du champ (Meyssan, Soral, Chouard, Raoult, Casasnovas, Perronne, Faurisson, Rassinier,
Reynouard, Daillet, Azalbert, QAnon, Bilderberg, adrénochrome…). Plafonné à ~220 jetons ;
n'agit que sur les nouvelles transcriptions. Cela évite que le problème se reproduise.

#### Ce qui reste à faire

- **`segments-video.json`** (côté Mac) : transcriptions des vidéos YouTube. Elles ne servent pas
  de contenu indexé mais de **règle graduée** pour calculer la correspondance `moment audio →
  moment vidéo`, stockée dans la table `video_map`. Tant qu'elle est vide, un résultat d'épisode
  filmé affiche « voir la vidéo » sans minutage — et surtout **ne prétend pas** que le passage a
  été coupé au montage, ce qui serait faux.
- Le script d'alignement audio/vidéo lui-même (à écrire, côté GitHub, une fois le fichier là).
- ~~L'alerte par ticket GitHub quand un nouvel épisode ou une nouvelle vidéo paraît.~~ **Fait le
  4 septembre 2026** : la synchronisation ouvre un ticket « Épisode NNN à transcrire »
  (`scripts/open-transcription-issues.mjs`, label `transcription`), GitHub envoie le mail à
  Tristan, la session Mac lit le ticket et le referme. Le corps du ticket se suffit à lui-même :
  liens, numéro, date, format attendu, où déposer. Idempotent — la clé est l'URL Radio France,
  inscrite en commentaire HTML dans le corps, et on ne rouvre jamais un ticket déjà fermé.

#### Vérifications faites le 3 septembre, à ne pas refaire

- **Radio France ne permet pas de lien vers un minutage.** Ni `SeekToAction` schema.org, ni aucun
  marqueur de saut ; JSON-LD vide, et l'URL du MP3 absente du HTML servi (chargée en JavaScript).
- **Pas de transcription officielle** : aucune balise `<podcast:transcript>` dans le flux RSS.
- **Le flux RSS ne contient que 7 épisodes** (fenêtre glissante). Il sert à détecter les
  nouveautés, pas à reconstituer le catalogue ; les MP3 anciens ne sont pas récupérables par là.
- **Les sous-titres YouTube ne sont pas récupérables depuis GitHub Actions** : le runner reçoit
  une page dégradée, sans `captionTracks`. D'où l'alignement calculé depuis le Mac.
- **Audio et vidéo ne sont pas le même montage** : l'audio est la version longue (~30 min et
  plus), la vidéo un montage raccourci (~20 min). L'audio est le sur-ensemble, donc **on n'indexe
  que l'audio** — indexer les deux créerait des doublons et fausserait le classement.
- **Une tâche OVH `hostedssl/multisite/create` est bloquée en statut *doing* depuis le 31 août.**
  Elle n'a empêché ni le rattachement ni l'émission du certificat du sous-domaine. Anomalie à
  garder en tête, sans conséquence connue à ce jour.

#### Répartition des rôles entre les deux Claude

Le partage se fait par **tickets GitHub** : la synchronisation ouvre un ticket
« Épisode NNN à transcrire » quand elle voit un nouvel épisode ou une nouvelle vidéo (GitHub
envoie l'alerte par mail à Tristan) ; la session Mac le lit, fait le travail, le referme. Aucun
copier-coller pour Tristan.

*Côté GitHub (cette session)* : détecter les nouveautés, ouvrir le ticket. Indexer et déployer
reviennent au Mac depuis le 4 décembre 2026.

*Côté Mac (en skill, il a seul les outils)* : télécharger l'audio et, s'il existe, la vidéo ;
transcrire les deux avec la chaîne Whisper habituelle ; déposer par SFTP dans
`complorama/data/` ; mettre à jour le répertoire Notion ; refermer le ticket. Format attendu :
`{"episodes":[…],"segments":[{"id","ep","t","t_fin","txt"},…]}`, audio et vidéo dans deux
fichiers distincts (`segments-audio.json`, `segments-video.json`).

**Accès SFTP** : de septembre à début décembre 2026, GitHub utilisait un utilisateur SFTP dédié,
cloisonné dans le dossier `complorama/`, dont le mot de passe n'existait que dans les secrets de
ce dépôt. Ce secret a été retiré le 4 décembre 2026 : GitHub n'a plus aucun accès à
l'hébergement. Le Mac utilise son propre accès.

**Qui écrit quoi — aucun fichier n'a deux auteurs.** Depuis le 4 décembre 2026, GitHub n'écrit
plus rien sur l'hébergement : dans le tableau ci-dessous, tout ce qui est noté « GitHub » pour les
fichiers `complorama/data/` et `complorama/api/` revient au Mac. Le tableau garde la répartition
d'origine pour mémoire.

| Fichier | GitHub | Mac |
|---|---|---|
| `complorama/data/segments-audio.json` | lecture seule | **écriture** |
| `complorama/data/segments-video.json` | lecture seule | **écriture** |
| `complorama/data/speakers-audio.json` | lecture seule | **écriture** (attendu) |
| `complorama/data/index.sqlite` | **écriture** | — |
| `complorama/api/search.php`, `.htaccess` | **écriture** | — |
| dépôt : `_backend/`, `scripts/`, workflows, `complorama/*.jsx` | **écriture** | — |
| dépôt : `app.jsx` / `app.js` (portfolio) | — | autre session |

Trois croisements restent possibles, et un seul est réellement dangereux :

1. *Dépôt pendant une indexation* — le fichier à moitié téléversé ne se lit pas, le workflow
   s'arrête, rien n'est déployé. Sans gravité : on relance.
2. *Deux poussées Git simultanées sur `main`* — Git refuse, on rebase. D'où la règle de toujours
   repartir de `main` à jour.
3. *La session Mac « Zone egoblog avec APIs OVH/WordPress »* a elle aussi les clés OVH. Aucun
   garde-fou technique de ce côté : une modification de la zone `complorama.fr` ou du multisite
   couperait `recherche.complorama.fr`. À annoncer avant, dans les deux sens.

**La vidéo appartient au Mac.** Côté GitHub, rien n'est commencé : la table `video_map` de l'index
est vide et le mur affiche « voir la vidéo » sans minutage. Le script d'alignement audio→vidéo ne
sera écrit qu'une fois `segments-video.json` déposé, et sur demande explicite de Tristan.

#### Qui parle — format demandé au Mac (4 septembre 2026)

La session Mac a produit une diarisation et proposait deux formes : `attributions`
(65 868 lignes `id de passage → qui`) ou `tours` (2 574 plages `épisode, début, fin, qui`).
**Réponse : `tours`**, le croisement se refait à l'indexation. Trois raisons :

1. Les passages sont une découpe **calculée ici** (`PASSAGE_WORDS = 60` dans
   `build-search-index.mjs`) et recalculée à chaque indexation : des attributions par identifiant
   de passage seraient périmées au premier changement de constante. Les plages horaires, non.
2. 2 574 lignes contre 65 868 — vingt-cinq fois plus léger.
3. Un passage de 60 mots chevauche souvent deux locuteurs. Avec les plages on peut dire
   « Tristan puis Rudy » ; avec une seule étiquette par passage, l'information est déjà perdue.

Format attendu, déposé en `complorama/data/speakers-audio.json` :

```json
{"tours":[{"ep":57,"t0":124.5,"t1":186.2,"qui":"Rudy Reichstadt"}, …]}
```

- `ep` : le même numéro d'épisode que dans `segments-audio.json` ;
- `t0` / `t1` : secondes, **la même horloge que les segments audio** — c'est la seule condition
  qui rend le croisement possible ;
- `qui` : le nom **en clair et correctement orthographié**, tel qu'il sera affiché. Jamais une
  étiquette technique (`SPEAKER_01`). Si le locuteur est inconnu : champ absent ou `null`.

**Environ 30 % des passages n'ont volontairement aucun nom** (animateur de franceinfo, invités,
archives, cas ambigus) — signalé par la session Mac, et c'est la bonne décision. L'index stockera
`NULL` et le mur n'affichera rien : jamais de remplissage par défaut avec « Rudy » ou « Tristan ».
C'est la même règle que pour le rattachement des transcriptions aux épisodes — ne jamais deviner.

## OVH : plus piloté depuis GitHub (depuis le 4 décembre 2026)

De septembre à début décembre 2026, ce dépôt portait un jeton OVH dans ses secrets et des
workflows `Tools · OVH …` pour piloter l'hébergement. **C'est terminé** : audit de sécurité du
4 décembre 2026, secrets retirés, clé supprimée chez OVH, workflows rangés dans
`.github/workflows-retires/` (voir son `LISEZ-MOI.md`).

- **Ce dépôt ne peut plus rien lire ni écrire chez OVH.** Une session qui a besoin d'OVH (DNS,
  hébergement, base) le demande à Tristan : cela se fait depuis son Mac, qui a son propre accès.
- **Ne pas recréer de secret OVH ici, ni remettre un workflow retiré en service**, sans l'accord
  explicite de Tristan.
- Restent utilisables, sans secret : **Tools · HTTP probe** (`tools-http-probe.yml`, comportement
  réel d'un nom de domaine vu de l'extérieur : réponses http/https, redirections, certificats) et
  **Tools · OVH API schema** (`tools-ovh-schema.yml`, schéma public de l'API).
- `tristan.pro` → GitHub Pages (ce dépôt). `complorama.fr` et `www.complorama.fr` → 301 vers
  `https://tristan.pro/complorama/`. Faire de complorama.fr l'adresse principale du mur
  demanderait un second dépôt GitHub Pages, que seul Tristan peut créer.
- Le détail de l'hébergement (offre, dossiers, bases) n'est plus tenu dans ce fichier public :
  il est côté Mac.

## Autres outils Actions

- **Tools · Fetch asset** (`url`, `dest`) : miroir d'un fichier distant dans le dépôt.
- **Poids des tuiles (novembre 2026)** : le miroir (`scripts/download-episode-images.mjs`) réécrit en
  WebP, 800 px de large au plus, toute image du dossier plus large ou qui n'est pas du vrai WebP.
  Il lui faut `sharp`, installé par le workflow juste avant (étape tolérante à l'échec : sans
  `sharp`, le miroir tourne comme avant et la passe suivante rattrape). Il reconnaît aussi les
  adresses `franceinfo.fr/pictures/…` (fichier local `franceinfo-<nom>.webp`). Sur le Mac, sans
  Node : `deno` avec `{"nodeModulesDir":"auto","imports":{"sharp":"npm:sharp@^0.34"}}`.
- **Aperçu de partage du mur** : `apercus/complorama.jpg` (entrée dans `apercus.json`, fond
  `scripts/apercus/fonds/complorama-mur.jpg` = mosaïque de 18 visuels, figée). Balises, JSON-LD
  `PodcastSeries` et `<noscript>` sont écrits en dur dans `complorama/index.html`.
- **Tools · Vendor assets** : re-télécharge polices et bibliothèques (`scripts/vendor-assets.mjs`).
- **Tools · SRI hashes** : historique, plus utilisé depuis l'auto-hébergement complet.

## Journal de bord — Complorama, OVH, outillage (état au 3 septembre 2026)

*Note du 4 décembre 2026 : ce qui suit décrit OVH piloté depuis GitHub Actions. C'est de
l'histoire : le jeton et les workflows OVH ont été retirés ce jour-là (voir « OVH : plus piloté
depuis GitHub »).*

Tenir cette section à jour à la fin de chaque chantier (état, décisions, reste à faire).

### Fait (PR #11 → #46, toutes fusionnées sur `main`)

- **Mur Complorama** : 112 épisodes ; tuiles avec numéro, date, badge VIDÉO lisible sur image
  claire, boutons Écouter / Vidéo visibles sans survol sur mobile, tuiles 4:5 et titres tronqués
  proprement sur petit écran. Recherche multi-mots (ET) sur titre, description, corps d'article
  et date, avec classement par pertinence. Puces de saison filtrantes + barre de suivi qui suit le
  défilement. En-tête : kicker « PODCAST · FRANCEINFO », auteurs (Tristan en premier, lien
  tristan.pro), avatar auto-hébergé → page Radio France, boutons d'abonnement aux couleurs des
  plateformes (Apple, Spotify, Deezer, Amazon, Podcast Addict, YouTube, RSS).
- **Pipeline automatique** (deux fois par jour) : nouveaux épisodes, liens YouTube (dont vidéos
  bonus rattachées par titre), descriptions, dates, corps d'article, visuels miroirs, remplacement
  du visuel générique. Dédoublonnage par URL, titre normalisé et UUID d'image.
- **Auto-hébergement total** : JSX précompilé, Tailwind compilé, React / hls.js / framer-motion
  et polices dans le dépôt. Audit fait : aucun domaine tiers au chargement de tristan.pro ni de
  /complorama/ (la bannière « protection avancée » de Safari venait de l'avatar twimg).
- **OVH depuis GitHub Actions** : jeton en secrets, quatre workflows outils, rapport de zone,
  sonde HTTP, schéma d'API. Diagnostic complorama.fr fait : le renvoi 301 vers
  tristan.pro/complorama/ est servi par l'hébergement egoblog.net avec Let's Encrypt sur les deux
  noms ; l'alerte « connexion non sécurisée » sur mobile venait de l'ancien service de redirection
  OVH (sans HTTPS) et n'a plus lieu d'être.

### Décisions prises

- Saisons en puces filtrantes, pas de séparateurs dans la grille : préserver l'effet « mur ».
- Sync par cron idempotent 2×/jour plutôt qu'un calendrier calé sur les vendredis de diffusion.
- Vidéos bonus (hors RSS) : pas de section dédiée ; rattachées à l'épisode dont le titre
  correspond (≥ 70 %), sinon lien `youtube` ajouté à la main dans `episodes-data.js`.
- complorama.fr reste pour l'instant un renvoi 301 vers tristan.pro/complorama/ ; en faire
  l'adresse principale du mur est **en réflexion chez Tristan** (voir « Reste à faire »).
- OVH : un seul jeton, droits larges hors facturation, stocké uniquement dans les secrets GitHub ;
  lectures libres, écritures annoncées et validées ; aucun accès OVH depuis le Mac n'est requis.
- Aucune dépendance externe, y compris pas de Cloudflare ni de CDN devant les sites.
- Pas de PR à faire relire par Tristan : Claude fusionne lui-même après vérification.

### Reste à faire / à surveiller

- ~~**Rentrée du 11 septembre 2026**~~ **Passée sans encombre.** L'épisode 113 (« 11 septembre
  2001, 25 ans après ») est remonté seul le 11 au soir, et **le ticket #91 s'est ouvert tout
  seul** à 20:07 sous le compte `github-actions` — c'était le seul maillon de la chaîne qui
  n'avait jamais été éprouvé en conditions réelles. Rentrée 2027 : passer `SEASON` à 8 et
  `SEASON_START` à la date annoncée.
- **Deux domaines pour les liens d'épisode** — constaté le 12 septembre 2026, laissé en l'état,
  **rien n'est cassé** : les deux formes fonctionnent et servent le même MP3
  (`media.radiofrance-podcast.net`). À reprendre si l'envie vient, sans refaire l'enquête.
  - 109 épisodes sur 113 : `radiofrance.fr/franceinfo/podcasts/complorama/…` — « franceinfo » y
    est le nom de l'antenne, pas le domaine.
  - Les 4 plus récents (n°110 du 5 juin, 111, 112, 113) : `franceinfo.fr/replay-radio/complorama/…`
    Radio France a changé l'URL qu'elle publie dans son flux RSS vers juin 2026, et cela continuera.
  - *Pour* préférer radiofrance.fr : la page franceinfo.fr tourne sur l'infrastructure de France
    Télévisions (`_sf_async_config.domain = "francetvinfo.fr"` dans son HTML), alors que
    Complorama est une production Radio France. Plus cohérent, et sans doute plus pérenne.
  - *Contre* : cette page **se déclare elle-même canonique** (`<link rel="canonical">` sur
    elle-même) — c'est l'éditeur qui désigne l'adresse qui fait foi. Et l'équivalent Radio France
    existe mais sous un slug générique (`…/complorama/complorama-4980605`, relevé sur la page du
    podcast), pas sous un titre lisible.
  - Si on le fait : un résolveur dans la synchronisation qui retrouve l'URL Radio France à partir
    du titre, en lisant `https://www.radiofrance.fr/franceinfo/podcasts/complorama`.
- **complorama.fr comme adresse principale** (si Tristan le décide) : il crée un dépôt GitHub
  (par ex. `tristanmf/complorama`) et y autorise l'application GitHub de Claude ; ensuite, côté
  Claude : y publier le mur (ou une simple page de renvoi), configurer le domaine personnalisé
  dans Pages, pointer la zone via l'API OVH (A 185.199.108/109/110/111.153 + AAAA
  2606:50c0:8000/8001/8002/8003::153 sur `@`, CNAME `www` → `tristanmf.github.io`), retirer
  complorama.fr et www du multisite egoblog.net, activer « Enforce HTTPS », vérifier avec HTTP probe.
- **`https://www.tristan.pro`** : certificat GitHub toujours limité à l'apex au 3 septembre
  (détails et marche à suivre dans la section « Portfolio » ci-dessous, « DNS / certificat »).
- **Nettoyages optionnels** : supprimer les TXT `1|…` / `4|…` inertes de la zone complorama.fr ;
  supprimer `tools-sri.yml` ; charger `hls.js` (529 Ko) seulement quand une vidéo `.m3u8` est lue
  sur la page racine.
- **Jeton OVH** : il lui manque le droit sur le chemin nu `GET /hosting/web` (liste des
  hébergements). Non bloquant grâce au repli par domaine rattaché ; à inclure si le jeton est un
  jour recréé, avec les autres chemins nus (`/domain`, `/email/domain`, `/me`).
- `app.jsx` (portfolio) est aussi modifié par une autre session Claude : toujours repartir de
  `main` à jour avant d'y toucher, et laisser le workflow Build front-end recompiler.

---

# Portfolio (page d'accueil) — état, décisions, reste à faire

Ce site est un **showcase** : sa fonction est d'amener à la prise de contact (conférences,
interviews). Ne pas le surcharger. Section rédigée le 2 septembre 2026.

## Repères pratiques (page d'accueil)

- On travaille dans **`app.jsx`** ; `index.html` ne porte que le `<head>` (SEO, Open Graph,
  JSON-LD) et le CSS global. Le build (~15-20 s) recompile aussi Tailwind, qui scanne
  `index.html` + `app.jsx` : toute nouvelle classe est prise en compte sans rien faire.
- **Valider `app.jsx` avant tout commit** — une erreur de syntaxe = page blanche :
  `node -e 'const p=require("/tmp/node_modules/@babel/parser");p.parse(require("fs").readFileSync("app.jsx","utf8"),{sourceType:"script",plugins:["jsx"]});console.log("ok")'`
  (`npm install @babel/parser` dans `/tmp` si absent.)
- Toujours `git pull --rebase origin main` avant de pousser : plusieurs conversations
  (Complorama, TMF Lab, outillage) écrivent sur `main` en parallèle.
- Les images **collées** dans le chat n'arrivent jamais sur disque. Seul canal fiable :
  déposer les fichiers dans le dépôt et pousser (Tristan sait faire, ou une session Claude
  sur son Mac le fait pour lui).
- Pillow (installable) pour composer les visuels. Formats des cartes : standard 4:3 →
  **1200 × 900** ; compact (section 02) 3:2 → **1200 × 800**. Style maison : visuel ou icône
  du projet plutôt que capture d'écran (cf. `clipflow.jpg`).
- `README.md` est obsolète (parle de `styles.css`/`script.js`). `portfolio-site.zip` traîne à
  la racine, origine inconnue : demander avant de supprimer.
- Projets hébergés ailleurs, **absents de ce dépôt**, impossibles à casser d'ici :
  ComploScore (`tristanmf/carte-complotisme` → `tristan.pro/carte-complotisme/`),
  Technofascisme (`tristanmf/TECHNOFASCISME-Infographie-interactive`),
  Happy World (`egoblog.net/happyworld/`), TMF Lab (`tmflab.tech`).

## Accueil « Chapitres » — EN LIGNE depuis le 11 novembre 2026 (PR #138)

Tristan a choisi la formule sur maquette (trois formules comparées), puis validé la publication.
Vérifié en ligne le jour même : six chapitres, police chargée, aucun domaine tiers.

- **Composant `HomeChapitres`** (`app.jsx`), styles `.ch-*` dans le `<style>` d'`index.html`.
  L'ancien accueil (Hero, StartSection, FeaturesChess, FeaturesGrid, Conferencier…) reste dans le
  fichier : `ACCUEIL_CHAPITRES = false` le rétablit. La section « Structure de la page » ci-dessous
  décrit cet ancien accueil.
- **Ordre** : accroche (nom, phrase, quatre entrées « Me solliciter », ligne revue de presse) puis
  cinq chapitres, un aplat de couleur chacun, qui s'empilent au défilement (`position: sticky`) :
  **Enquêter** (newsletter) · **Raconter** (Complorama, puis LCI et France Inter au passé) ·
  **Transmettre** (Paris Cité, CELSA, les deux livres, conférences en dernier) · **Veiller**
  (Conspiracy Watch, CHIPIP) · **Expérimenter** (TMF Lab) · puis **Parlons-en** (`#contact`).
- **Décisions de Tristan** : le nom sur trois lignes identiques ; dans Enquêter, chaque capsule dit
  **le sujet en une phrase**, pas le titre de la lettre (jugé abscons) ; la revue de presse est en
  haut, sous « Me solliciter », comme preuve ; les livres sont dans Transmettre, le plus récent
  d'abord ; la prise de contact doit être « très présente et très facile ».
- **Sujets des lettres** : table `LETTRES_SUJETS` dans `app.jsx` (clé = fin de l'adresse Substack →
  thème + phrase). Sans entrée, la capsule montre le sous-titre de la lettre (`resume` de
  `newsletter/dernieres.json`). À compléter quand un sous-titre ne dit pas le sujet.
- **« Me solliciter »** : composant `Solliciter` monté dans `App` pour toutes les vues (bouton
  flottant + volet, quatre demandes qui ouvrent un mail avec le bon objet, et « copier mon adresse »).
  `openSolliciter()` l'ouvre de n'importe où. Sur mobile, l'accueil masque le bouton flottant (il
  recouvrait le contenu) : le bouton est dans le dock des chapitres. Hors application (`EMBED`), le
  menu garde « Me contacter ».
- **Ancres** : `#enqueter`, `#raconter`, `#transmettre`, `#veiller`, `#experimenter`, `#contact`.
  Les anciennes (`#projets`, `#productions`, `#conferences`, `#institutionnel`, `#apropos`) sont
  redirigées par `ANCRES_ANCIENNES`. Les chapitres étant sticky, `scrollIntoView` ne marche pas :
  passer par `scrollToChapitre(id)`. Même raison pour le repère du menu : `HomeChapitres` émet
  `tmf:chapitre`, la barre l'écoute (plus d'IntersectionObserver sur l'accueil).
- **Polices** : Unbounded (titres) et DM Mono ajoutées à `assets/fonts/site.css` par
  `scripts/vendor-assets.mjs`, auto-hébergées.
- **Aperçu local sur le Mac** : pas de Node, mais `deno` compile `app.jsx` (Babel par `npm:`). Le
  serveur d'aperçu de l'app Claude ne lit pas `~/Documents` : servir une copie du dépôt depuis le
  dossier temporaire. Ne pas commiter l'`app.js` compilé à la main, le workflow s'en charge.

- **Revue de presse dans le même langage** (11/11/2026, demande de Tristan) : `PressReview` en
  aplats successifs (nuit, ivoire, cobalt, jaune, nuit), titres Unbounded, cartes à contour,
  classes `.pr-*`. Pied commun `ContactContenu` (accueil et presse). Plus d'aurora sur ces deux vues.
  **Piège** : `presse/index.html` est une copie générée d'`index.html` ; pour un aperçu local, la
  recopier à la main, sinon la page s'affiche sans ses styles.
- **Capture de TMF Lab** dans « Expérimenter » : `tmflab-accueil.jpg` (1200 × 750, accueil de
  tmflab.tech pris au navigateur sans interface). À refaire si l'accueil du labo change beaucoup.

## Structure de la page (ordre réel dans `App`)

1. **Hero** `#top` — vidéo `hero.mp4`, titre, boutons, réseaux, indicateur « Défiler ».
   `min-height` (pas `height` fixe) pour ne jamais rogner l'indicateur.
2. **À propos** `#apropos` — sans vidéo (retirée volontairement).
3. **[01] Télé, radio, podcast** `#projets` — Complorama, Antidote, Les Vérificateurs.
4. **[02] Recherche, livres & institutionnel** `#institutionnel` — Conspiracy Watch, CHIPIP,
   *Internet, une infographie*, *Les Faussaires de la nation*.
5. **Productions** `#productions` — **tuile TMF Lab seule** (`tmflab.mp4`, `tmflab-logo.svg`,
   accent `#ff5b2e`, fond `#07080a`) + ligne discrète « Voir aussi » vers ComploScore,
   Technofascisme, Happy World. La grille de cartes est retirée mais son tableau `items`
   est **conservé dans `app.jsx`** pour réactivation.
6. **Conférencier** `#conferences` — vidéo `conf.mp4` ; cartes Entreprises / Universités /
   Médias (« Interventions & plateaux ») / Administrations (« Formations & conférences »).
7. **Parlons-en** `#contact` — vidéo `bottom.mp4` en crossfade, bouton « Écrivez-moi ».

Transversal : navbar (scroll-spy, menu mobile), aurora blobs bleu/violet, barre de
progression, parallax hero et fonds vidéo. La dérive parallax des cartes est **désactivée**
(`speed={0}`) : elle donnait l'impression d'un défaut d'alignement.

## Revue de presse — `tristan.pro/presse/` (en ligne le 11 octobre 2026, PR #96)

**C'est une vue de l'application, pas une page à part.** `App` choisit entre l'accueil et
`PressReview` selon `location.pathname` ; navbar, aurora, barre de progression et pied
« Parlons-en » (`CtaFooter`) sont communs. Tristan l'a demandé explicitement : rester dans
le site, seul le milieu change.

- **Navigation** : `navigate(href)` (pushState + événement `tmf:navigate`) et le composant
  `NavLink`. Clic simple = sans rechargement ; Cmd/Ctrl-clic et clic du milieu restent
  natifs. `popstate` gère le retour. Les liens du menu sont en `/#ancre`, pour qu'ils
  ramènent à l'accueil depuis la presse. Toute nouvelle entrée de menu doit passer par
  `NavLink`, sinon elle rechargera la page.
- **Chemins absolus obligatoires** dans `app.jsx` (`/hero.mp4`, pas `./hero.mp4`) : la même
  application tourne aussi sous `/presse/`, où un chemin relatif casse.
- **`presse/index.html` est GÉNÉRÉ** depuis `index.html` par `scripts/build-jsx.mjs` (seuls
  titre, description, canonical et balises de partage changent) ; le workflow Build
  front-end le régénère et le commite. Ne jamais l'éditer à la main.
- **Données** : `presse/data.json` = `{articles:[{d,s,t,c,q,o}], av:{n,lede,items:[{k,m,e,u}]}}`.
  Instantané arrêté au **10 octobre 2026** (1 783 articles, 360 médias, 327 passages
  audiovisuels, 46 cartes). Mettre à jour = remplacer ce fichier, rien d'autre à toucher.
  Les articles n'ont pas d'URL : titres non cliquables.
- **Favicons** : `presse/sources.json` (nom de média → domaine, 112 entrées, ~83 % des
  articles) ; icônes copiées une fois dans `presse/favicons/` par **Tools · Press favicons**
  (`scripts/fetch-press-favicons.mjs` : Google, puis DuckDuckGo, puis `/favicon.ico`). Le
  domaine des cartes audiovisuelles est pris automatiquement dans leur lien. Aucun domaine
  tiers à l'affichage — le chargement direct depuis `google.com/s2/favicons`, demandé au
  départ, a été écarté pour cette raison. Repli : pastille aux initiales.
- Un lien d'entrée dans le menu (« Revue de presse ») et une pastille dans le hero
  (« Revue de presse · 1 700+ articles », chiffre arrondi exprès pour rester vrai).

**Décisions de contenu, prises par Tristan — ne pas rouvrir sans lui :**
- Texte à la première personne, comme le reste du site ; titre « Revue de presse ».
- **Pas de section méthode** (ni Europresse, ni Google Actualités, ni « Sources et
  limites »), pas de signature « Prompté par ». Les articles trouvés par Google sont rangés
  dans leur famille de médias.
- **Sources exclues** (25 articles) : France Soir, Boulevard Voltaire, Observatoire du
  journalisme, Réseau Voltaire, Égalité et Réconciliation — choisies sur leurs titres, pas
  sur leur nom. CNews, JDD, Europe 1, Marianne restent (articles factuels). Valeurs Actuelles
  et Causeur restent, faute de décision. L'exclusion n'est plus mentionnée sur la page
  depuis la suppression de la méthode.
- **Pas de mur défilant** : il alourdissait, et Booba y occupait 77 titres sur 240 (170
  articles au total, 2025-2026). L'index les garde tous.
- Section **« À l'international »** : pays (`PRESS_COUNTRY`), un article par média dans
  l'ordre `PRESS_INTL_ORDER` (titres de référence d'abord), faits divers Booba / Gims et
  extraits tronqués `[…]` écartés ; RTS, TV5MONDE, France 24 côté antenne.
- Audiovisuel : une carte « La fabrique du mensonge » (France 5, quatre documentaires
  2022-2024) ; tous les passages LCI 2025-2026 regroupés dans « LCI / Les Vérificateurs » ;
  RTL 2015 identifiée comme *L'heure du crime* (Jacques Pradel). Pas de carte « émission
  non identifiée ».

## Aperçus de partage et icône d'onglet (17 octobre 2026)

**Règle : toute page partageable de tristan.pro a son propre aperçu soigné** (image Open Graph
1200 × 630), jamais l'image générique. Demande explicite de Tristan : « que l'aperçu soit
sympa, raccord et propre », y compris pour les projets hébergés ailleurs.

- **Gabarit** : `scripts/apercus/gabarit.html` (fond noir, aurora bleu/violet, Instrument
  Serif italique + Barlow + DM Mono, pied « tristan.pro »). Modèles : `accueil`,
  `accueil-portrait` (portrait passé en bichromie bleu/violet), `article` (rubrique, titre,
  grand chiffre en couleur d'accent), `section`.
- **Liste** : `scripts/apercus/apercus.json`, une entrée par image. **Rendu** sur le Mac :
  `python3 scripts/apercus/rendre.py [sortie…]` (Chrome sans interface + Pillow). Les JPEG
  sont commités : `apercus/` pour les pages du site, `<dossier de l'article>/apercu.jpg`.
- **Branchement** : l'accueil dans `index.html` ; les autres pages par `image` / `imageAlt`
  dans le tableau `PAGES` de `scripts/build-jsx.mjs`.
- **Nouvel article** = une entrée dans `apercus.json` (modèle `article`), le rendu, et
  `image` dans `PAGES`. À faire **avant** le premier partage : les réseaux gardent en cache le
  premier aperçu vu.
- **Logo du site = le « t. » de TMF Lab** (11 novembre 2026, choix de Tristan) : exactement le même
  « t. » que le labo (Space Grotesk gras, contour extrait de la police et dessiné en vectoriel, donc
  sans charger la police), **point bleu `#5b8cff`** ici, point orange au labo. Jamais d'italique ni
  de graisse fine pour ce logo. Fichiers : `favicon.svg`, `favicon.png` (96 px),
  `apple-touch-icon.png` (180 px), fond `#07080a`. Dans la barre de navigation : composant `LogoT`
  (`app.jsx`) dans le rond de gauche, suivi de « tristan.pro » en caractères droits. **Le portrait
  reste** sur la page et dans les aperçus de partage. Anciennes icônes : historique Git.

## Productions, bouton « Nouveau », dernier Complorama (17 octobre 2026)

- **30/12/2026 — `/productions/` revient dans le menu** (décision de Tristan, qui inverse celle du
  28/10). La page n'est plus tenue à la main : sous les cartes de `PRODUCTIONS`, `LettresListe`
  affiche « Dans la newsletter », lue dans **`newsletter/toutes.json`**. Ce fichier est écrit par
  `scripts/newsletter-dernieres.mjs` (workflow quotidien « Newsletter · dernières lettres ») : il
  fusionne le flux Substack (20 lettres au plus) avec le fichier existant, donc rien n'en sort tout
  seul. `HORS_LISTE`, dans le script, écarte les lettres qui ont déjà leur carte (Perplexity,
  Google santé, Promptomètre) ou qui ne sont pas des enquêtes : pour en retirer ou en remettre
  une, modifier cette liste. Le même script réécrit la section « Enquêtes parues dans la
  newsletter » de `llms.txt`. La coquille sans JavaScript (`PAGES`, `LETTRES_STATIQUE`) reprend la
  liste à chaque compilation.
- **Menu à sept entrées** : la barre large n'apparaît qu'à partir de 1024 px (`lg`), le menu
  déroulant en dessous (elle débordait entre 768 et 1024 px).

- **`PRODUCTIONS`** (tableau en tête de `app.jsx`, la plus récente en premier) alimente la page
  **`/productions/`** (vue `productions`, coquille générée par `PAGES`) et le **bouton
  « Nouveau »** sous le portrait (étiquette `court`, 25 caractères au plus : il doit tenir sur une
  ligne sur iPhone). Publier une production = une ligne en tête du tableau (+ son aperçu de
  partage). **Depuis le 28/10/2026 (demande de Tristan), le menu dit « Newsletter » et mène à
  `/#productions`** (bloc newsletter + tuile TMF Lab) : `/productions/`, tenue à la main, n'était
  plus à jour depuis que les enquêtes paraissent sur Substack, et « productions » se confondait
  avec TMF Lab. La page reste en ligne mais n'est plus liée nulle part (ni menu, ni bloc newsletter).
  **Nom de la newsletter : « Nouvelles du front numérique »** (renommée le 27/10/2026, ex « Aux
  frontières de l'extrême »), constantes `NEWSLETTER_NOM` / `NEWSLETTER_LOGO` dans `app.jsx`. Logo
  « ligne de front » copié du Drive (`08 - Outils et IA/front-numerique-logo.svg`) en
  `newsletter/logo.svg` : en tête de `NewsletterBloc` et à gauche des invitations à s'abonner.
  Décision de Tristan : le bouton montre la **dernière production seule**, pas « Productions »
  (sinon doublon avec le menu). Pas de section « À la une » sur l'accueil (repousserait tout).
  **Remplacé le 24/10/2026 (PR #120)** : Tristan pousse désormais la newsletter, ses enquêtes
  paraissent d'abord sur Substack. Le bouton sous le portrait est `NewsletterPill`
  (« Newsletter · Je m'abonne » → `SUBSTACK_URL`) ; `NouveauPill` est gardé, inutilisé. Dans la
  section `#productions` de l'accueil, la grille de cartes est remplacée par `NewsletterBloc` :
  gros bouton « Abonnez-vous à ma newsletter », les trois premières lignes de `PRODUCTIONS` en
  petites vignettes dessous. Un bouton Ko-fi à cet endroit : « peut-être pas, on verra ».
  Même jour (PR #122) : les trois pastilles du hero sont des liens (« Disponible… » → `/#contact`)
  et, **au toucher seulement**, se valident aussi en glissant vers la droite (composant `Glisse`,
  animation `tmf-nudge` dans `index.html`). L'en-tête « Productions · Enquêtes & expérimentations »
  de l'accueil est retiré, jugé redondant ; « Toutes mes productions » est dans `NewsletterBloc`.
  **Glisser = « glisser pour déverrouiller »** (demande précise de Tristan) : le contour de la
  pastille ne bouge pas, seule la languette (étiquette colorée, attribut `data-languette`) glisse
  jusqu'au bord droit ; le reste s'efface. Écouteur `touchmove` non passif, sinon Safari iOS
  annule le geste pour faire défiler la page.
  **Dernières lettres Substack** dans `NewsletterBloc` : workflow `Newsletter · dernières lettres`
  (une passe par jour, ~une lettre par semaine) → `scripts/newsletter-dernieres.mjs` lit
  `newsletter.tristan.pro/feed`, écrit `newsletter/dernieres.json` (3 lettres, « Coming soon »
  écarté) et copie les images dans `newsletter/img/`. Substack n'offre pas de module d'aperçu
  des lettres, et un module tiers chargerait un autre domaine. Après un envoi, on peut lancer
  le workflow à la main. Repli sur `PRODUCTIONS` si le fichier manque.
- **Carte Complorama de l'accueil = dernier épisode**, lu dans `complorama/dernier.json`
  (écrit par `scripts/complorama-dernier.mjs`, étape du workflow « Sync new episodes »). L'accueil
  ne charge que ce fichier, pas le catalogue. Image : miroir local uniquement ; repli sur la carte
  habituelle si le fichier manque.
- **Piège réglé le même jour** : Radio France publie ses visuels dans un nouveau seau
  `s3/rf-cruiser-embed-production/` que `download-episode-images.mjs` ne reconnaissait pas → les
  épisodes 113 à 115 avaient leur image chargée depuis radiofrance.fr (domaine tiers). Expression
  élargie, images recopiées et réduites à 600 px. Reste une image `franceinfo.fr/pictures/…`
  (épisode du 5 juin) non prise en charge.

## En-tête et pied de tristan.pro sur les autres pages (17 octobre 2026)

Décision de Tristan : **toute production publiée sous tristan.pro porte la barre de navigation
et le pied « Parlons-en » du site**, même si ce n'est pas une vue de l'application.

- **Mécanisme** : mode `EMBED` d'`app.js`. Une page qui contient `<div id="tmf-entete"
  data-vue="productions"></div>` (en haut) et/ou `<div id="tmf-pied" data-vue="productions"></div>`
  (en bas), puis charge `/assets/fonts/site.css`, `/vendor/react.production.min.js`,
  `/vendor/react-dom.production.min.js`, `/vendor/framer-motion.js` et `/app.js`, reçoit `Navbar`
  et `CtaFooter` montés dans des **Shadow DOM** : les styles du site (`/assets/tailwind.css`,
  `/assets/site-inline.css`, extrait du `<style>` d'`index.html` par `build-jsx.mjs`) et ceux de la
  page ne se mélangent pas. En mode EMBED, `NavLink` est un lien ordinaire.
- La barre est fixe : la page doit réserver ~84 px en haut (76 px sur mobile).
- **Pages concernées** : `/carte-complotisme/` (dépôt `tristanmf/carte-complotisme` — l'appli tient
  dans un cadre `.cs-app` de la hauteur de l'écran, le pied du site en dessous ; sur mobile la page
  défile) et **`/productions/super-propagateurs/`**, copie de `tmflab.tech/super-propagateurs/`
  (Three.js r128 dans `vendor/three-r128.min.js`, polices TMF Lab dans `assets/fonts/tmflab.css` :
  tout auto-hébergé). La version tristan.pro est la canonique.

## Articles — `tristan.pro/ia/…` (premier : 17 octobre 2026)

**Même principe que la revue de presse : une vue de l'application.** `viewFromPath()` renvoie
`"pravda"` pour `/ia/pravda-perplexity/`, `App` affiche `PravdaArticle` entre la navbar et
`CtaFooter`. Le titre d'onglet vient de `VIEW_TITLES`. La coquille
`ia/pravda-perplexity/index.html` est **générée** par `scripts/build-jsx.mjs` (tableau `PAGES`,
qui produit aussi `presse/index.html`) et commitée par le workflow Build front-end.
Ajouter un article = une vue dans `app.jsx`, une entrée dans `PAGES`, le chemin dans le
`git add` du workflow, et une ligne dans `sitemap.xml`.

**Pravda / Perplexity** (« Présidentielle : quand Perplexity puise dans la propagande russe… »).
- Texte : `contenu-v2.md` de Tristan (Drive, « 05 - Recherche et veille/enquete-ia-sources/
  tristan.pro - article Pravda/ », version définitive du 17 octobre 2026), repris tel quel.
  **C'est la seule référence** : l'ancien `contenu.md` est périmé. Article recentré sur
  Perplexity. Le `.xlsx` publié est une copie de celui du Drive, réduite aux cinq onglets
  Perplexity.
- Données dans `ia/pravda-perplexity/` : `graphique.json` (barres), les deux CSV (lus par la
  page pour les tableaux dépliables **et** proposés au téléchargement — une seule source), le
  `.xlsx`, la capture. Liens Pravda en `rel="nofollow noopener"`.
- Visuels en HTML/SVG natif, aucune bibliothèque. Schéma horizontal à partir de `lg`, vertical
  en dessous. Espaces insécables françaises via `pvNb()`.

**Google / santé** (« Santé : l'aperçu IA de Google met en avant des figures complotistes et covido-sceptiques », `/ia/google-sante/`, vue `sante`).
- Préparé le 17 octobre 2026 sur la branche `claude/article-sante-google`. Texte court (~1 600 signes)
  validé sur le fond par Tristan ; chiffres de la consolidation du 17/10 (Drive, enquete-ia-sources,
  « [DATA] Santé aperçus IA »), gardés tels quels même si un contrôle du soir n'a pas reproduit les
  deux cas Chaillot. Captures dans `ia/google-sante/` (navigateur sans compte ; Chaillot : capture
  Google du même jour, 14 h 49). **Pas de signature « Prompté par »** (retirée à la demande de Tristan le 19/10/2026).
- Mis en ligne le 19/10/2026 sans mise en avant, puis **mis en avant le même jour à la demande de Tristan** :
  en tête de `PRODUCTIONS` (bouton « Nouveau ») et dans `sitemap.xml`. Pas d'envoi Substack à ce stade.
- DataForSEO (outil de collecte des aperçus IA) est nommé, avec un lien, dans la section « Méthode et
  données » : décision de Tristan du 17/10/2026 pour cet article, contre la règle habituelle de l'enquête.

**Substack partout où c'est utile (20/10/2026, demande de Tristan)** : icône dans la rangée des réseaux sociaux
de l'accueil (7 icônes, réduites à 40 px sous `sm` pour tenir sur une ligne en 375 px), bloc `SubstackInvite`
juste avant « Parlons-en » sur l'accueil, lien « Newsletter » dans le pied de page de toutes les pages.
Les articles et /productions/ gardent `SuivreSoutenir` (Substack + Ko-fi).

## Référencement Google et IA : leçons du 5 décembre 2026

Leçons tirées de l'analyse de conspiracydebunk.info (site qui attaque Conspiracy Watch, très optimisé
pour Google et les assistants d'IA). Relevé de tristan.pro fait le même jour.

**Ce que fait ce site, et qui marche**
- Un `llms.txt` à la racine : résumé en Markdown pour les assistants d'IA, avec ses « chiffres clés »
  tout en haut, et un lien `<link rel="alternate" type="text/plain" href="/llms.txt">` dans chaque page.
- Une version Markdown de chaque page (`…/index.md`), facile à lire pour une IA.
- Un `robots.txt` qui invite nommément les robots d'IA (GPTBot, OAI-SearchBot, ClaudeBot,
  Claude-SearchBot, PerplexityBot, Google-Extended, Applebot-Extended, MistralAI-User…).
- Des données structurées par page (`ClaimReview` sur chaque vérification, `BreadcrumbList`),
  un auteur `Person` relié à son site.
- Des milliers de pages titrées au nom de personnalités : il occupe les recherches « <nom> +
  Conspiracy Watch ». `sitemap.xml` complet, daté du jour.

**État de tristan.pro au 5 décembre 2026**
- Bien : titre, description, canonique, Open Graph et carte X soignés ; JSON-LD `Person` complet
  (`jobTitle`, `knowsAbout`, `affiliation`, `sameAs`).
- **Point faible principal : l'accueil n'affiche aucun texte sans JavaScript** (contenu rendu par
  `app.js`). La plupart des robots d'IA ne lancent pas JavaScript : ils ne voient que les balises
  `<meta>`. Pour eux, la page est vide.
- `sameAs` ne contient pas la page Wikipédia (`https://fr.wikipedia.org/wiki/Tristan_Mend%C3%A8s_France`),
  le lien le plus utile pour que Google et les IA reconnaissent la personne.
- Pas de `llms.txt`, pas de version Markdown.
- `robots.txt` minimal (tout autorisé, aucun robot d'IA nommé) ; `sitemap.xml` de 6 adresses
  seulement (manquent notamment `presse/`, `enquetes/`, `donnees/`, `newsletter/`, les articles).

**Fait le 14 décembre 2026 (branche `claude/geo-referencement-ia`)**
- **Notice « Repères » (30/12/2026)** : même texte dans `llms.txt` (section « Repères ») et dans le
  `#statique` d'`index.html` : enseignement, médias, Conspiracy Watch, indépendance, méthode,
  instances, livres, documentaires, contact. Validé par Tristan mot à mot ; ne pas l'étendre aux
  sujets disputés sur sa fiche Wikipédia (décision : pas de page `/faq/` visible). Première ligne
  des deux textes : « Podcasteur et enseignant ». Tenir les deux copies identiques.
- **Texte de secours `#statique`** dans `index.html`, à l'intérieur de `#root`, entre les repères
  `<!-- statique:debut -->` et `<!-- statique:fin -->` : biographie, enquêtes, antenne, cours, liens.
  Les robots sans JavaScript le lisent ; React le remplace au montage. La classe `js` posée sur
  `<html>` le masque (`visibility:hidden`) le temps du chargement, pour éviter un éclair de texte brut.
  **Ce texte doit dire la même chose que la page** : le mettre à jour quand une activité change
  (et `llms.txt` avec). Ne pas retirer les repères : `scripts/build-jsx.mjs` s'en sert.
- **Coquilles** (`PAGES` de `build-jsx.mjs`) : chaque page reçoit son propre texte de secours (titre,
  résumé, champ `statique`, date) et sa propre fiche JSON-LD (`Article` si `ogType: 'article'` et
  `date`, sinon `WebPage`). Pour un nouvel article : renseigner `date` et `statique`.
- **JSON-LD de l'accueil** : `@graph` `WebSite` + `ProfilePage` + `Person`
  (`@id` `https://tristan.pro/#tristan-mendes-france`), `sameAs` avec Wikipédia FR/EN, Wikidata
  (Q3539641), VIAF, ISNI, BnF, Library of Congress. `dateModified` à tenir à jour à la main.
- **`llms.txt`** à la racine (lien `alternate` dans chaque page), **`robots.txt`** qui nomme les
  robots d'IA, **`sitemap.xml`** à 11 adresses (à compléter à chaque nouvelle page).
- Reste possible : pré-rendu complet du texte des articles `ia/…` (aujourd'hui : titre, résumé et
  liens vers les données seulement) ; `ClaimReview` quand un article vérifie une affirmation.

**Promptomètre (`/promptometre/`, en ligne le 14 décembre 2026)**
- Page **générée** : ne jamais modifier `promptometre/` à la main. Modèle `scripts/promptometre/modele.html`,
  puis `python3 scripts/promptometre/generer.py <resultats.json du Drive> AAAA-MM-JJ`. Le script refait aussi
  `donnees.csv`, `donnees.json`, `llms.txt` (classement en Markdown) et la fiche JSON-LD (`WebPage` + `Dataset`).
- À chaque nouvelle publication : mettre à jour sa date dans `sitemap.xml`.
- Toujours écrire « selon Pangram » : c'est une estimation. Aperçu `apercus/promptometre.jpg` sans score ni nom.
- Textes et règles de mesure : Drive, « 05 - Recherche et veille/test-presidentielle-2027-ia/ ».

## Page 404 (`404.html`, 14 décembre 2026)

Servie par GitHub Pages pour toute adresse inconnue, à n'importe quelle profondeur : **chemins absolus
obligatoires**. Fichier autonome, sans build : `vendor/three-r128.min.js` et `assets/fonts/site.css`.
Le 404 en 3D tombe, s'excuse deux fois ; l'œil du zéro suit le pointeur ; un clic n'importe où (le
lien « Retour à l'accueil » couvre la page) plonge dans la pupille, puis ouvre `/`. Phrase tirée au
hasard dans le tableau `pensees`. Replis : 404 en texte sans WebGL ni JavaScript, scène fixe si
l'appareil demande moins d'animations.

## Décisions prises (et pourquoi) — ne pas rouvrir sans raison

**Contact**
- Adresse : `contact@tristan.pro`, alias OVH (MX Plan) redirigé vers Gmail, **vérifié** avec
  cinq expéditeurs. Choisi pour être révocable sans exposer l'adresse personnelle.
- Obfusquée en codes de caractères décalés (`MAIL_A`/`MAIL_B`, offset 7), jamais en clair ni
  en base64. Pas de formulaire : risque de perte de messages, dépendance tierce.
- **Piège connu** : un mail envoyé *depuis* `tristanmf@gmail.com` vers `contact@` n'arrive
  jamais (Gmail déduplique le Message-ID). Ce n'est pas une panne, ne pas rediagnostiquer.
- Le SPF de tristan.pro contient encore `include:icloud.com` : inoffensif, **ne pas toucher**.

**Contenu**
- LCI non reconduit → carte au passé (« de 2025 à 2026 »), en dernière position.
- Livre CNRS monté en section 02 avec le nouveau collectif (Philippe Rey, 1er oct. 2026).
- TMF Lab : charte **orange sur fond sombre**, pas jaune. Titre = accroche réelle du labo :
  « Je ne code pas. J'expérimente. » Le logo est blanc : jamais sur fond clair.
- ClipFlow et Blogtrotters ne sont plus sur le site : ils vivent dans TMF Lab.
- Refusé : replier une section derrière un bouton (contenu caché = contenu non vu) ;
  pastille TMF Lab dans le hero (dilue le message « disponible pour confs »).
- Médias : Tristan **intervient**, il n'**anime** pas. Éviter « tables rondes » en libellé.
- Positionnement : « cultures numériques » en tête des descriptions SEO ; « transforme la
  société » (pas « l'information ») dans le hero.

**Technique**
- Mode économie d'énergie iOS bloque l'autoplay vidéo → bouton play natif. Accepté, aucun
  contournement fiable (CSS testé, inefficace).

## DNS / certificat www.tristan.pro

- `www CNAME tristanmf.github.io.` corrigé chez OVH le 14/08/2026, propagé.
- Le certificat GitHub ne couvrait pas `www` (cassé depuis juin 2025 — le CNAME pointait sur
  l'apex). Renouvellement naturel attendu vers le **6 octobre 2026**.
- Tristan a supprimé puis recréé le `CNAME` (commits `f22bb57` / `d410181`, 3 septembre
  ~08:07 UTC, contenu inchangé) — empreinte d'un vidage/resaisie du *Custom domain* dans
  Settings › Pages, qui redéclenche la demande de certificat.
- **Sonde HTTP du 3 sept. 08:09 UTC** (run 33731822540) : `www` toujours **non couvert**
  (certificat `*.github.io` présenté) ; apex inchangé (`tristan.pro` seul, émis 7 août,
  expire 5 nov.). Deux minutes après la resaisie, c'est trop tôt pour conclure.
- **Sonde HTTP du 3 sept. 11:19 UTC** (run 33749009094, ~3h après la resaisie) : `www`
  toujours **non couvert**, apex inchangé — même résultat qu'à 08:09. La resaisie du
  Custom domain n'a donc pas suffi à elle seule à déclencher l'émission.
- ✅ **Résolu** (constaté le 25/10/2026 par l'API GitHub Pages) : le certificat est approuvé
  pour `tristan.pro` **et** `www.tristan.pro`, et *Enforce HTTPS* est activé. Plus rien à faire.
- (Historique) Il ne fallait pas répéter le remove/re-add, mais attendre le renouvellement
  naturel du 6 octobre.
- Ne jamais activer l'hébergement web OVH sur tristan.pro (réécrit A et MX). Ne toucher qu'à
  `www` ; A, MX, NS, TXT et CNAME de service OVH sont à préserver.

## Reste à faire / à surveiller

- [x] **Certificat www** : réglé (certificat approuvé pour l'apex et `www`, *Enforce HTTPS*
      activé — constaté le 25/10/2026).
- [ ] **1er octobre 2026** : sortie des *Faussaires de la nation* → lien vers la page éditeur,
      retirer « Parution le 1er octobre » de la carte.
- [ ] Vérifications visuelles impossibles depuis le bac à sable (Tristan) : rendu de la tuile
      TMF Lab et de la ligne « Voir aussi ».
- [ ] Réécrire `README.md` ; décider du sort de `portfolio-site.zip`.
- [ ] Option ouverte : variante sombre du logo TMF Lab (inutile tant que la tuile est sombre).
- [ ] Option ouverte : réactiver la grille de cartes sous la tuile (données en place).
- [ ] **Revue de presse** — favicons manquantes pour *20 Minutes*, l'AFP et Bourse Direct
      (requêtes automatisées bloquées) ; ~250 médias peu cités sans correspondance dans
      `presse/sources.json`. Pour en ajouter : compléter le fichier, lancer
      **Tools · Press favicons**.
- [ ] **Revue de presse** — Tristan pense être intervenu plus de quatre fois dans *La
      fabrique du mensonge* ; seuls quatre épisodes sont confirmés. Compléter s'il donne
      les titres.
- [ ] **Revue de presse** — instantané au 10 octobre 2026 : prévoir une mise à jour
      (remplacer `presse/data.json`). Si le total dépasse 2 000, ajuster la pastille du hero.
