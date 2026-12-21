# Site d'auteur de Karl Forterre

Le site qui remplace l'ancien site Adobe Portfolio à l'adresse https://karlforterre.fr :
livres, mémoire de recherche, portfolio, réalisations graphiques et photographies.

C'est un site statique : GitHub Pages publie les fichiers de ce dépôt tels quels, sans
étape de construction. Une modification enregistrée sur la branche `main` est en ligne
une à deux minutes plus tard. Seules les pages anglaise et chinoise (`en/`, `zh/`) sont
écrites par un programme, que GitHub relance tout seul (voir « Langues »). Le site photo, photos.karlforterre.fr, vit dans un autre
dépôt : Willwonderc/PexelsWillwonder.

## 1. Mise en ligne à l'adresse d'essai (une seule fois)

1. Dans ce dépôt : **Settings** → **Pages** → **Build and deployment**.
2. **Source** : « Deploy from a branch ». **Branch** : `main`, dossier `/ (root)`, puis **Save**.
3. Une à deux minutes plus tard, le site est visible à l'adresse d'essai
   https://willwonderc.github.io/karlforterre.fr/. Le site Adobe reste en ligne pendant
   ce temps : prenez le temps de tout relire.

## 2. Bascule de karlforterre.fr, quand le site vous convient

Une dizaine de minutes, puis quelques heures d'attente au plus. Choisissez un moment
calme : le site peut afficher un avertissement de sécurité le temps que GitHub délivre
son certificat.

1. **GitHub** : **Settings** → **Pages** → **Custom domain** : `karlforterre.fr`, puis
   **Save**. GitHub ajoute un fichier `CNAME` au dépôt et signale que le domaine n'est
   pas encore configuré : c'est normal à ce stade.
2. **OVH** : espace client → **Web Cloud** → **Noms de domaine** → `karlforterre.fr` →
   onglet **Zone DNS**.
   - Ligne de type **A** du domaine `karlforterre.fr` (cible `151.101.192.119`, le
     serveur d'Adobe) : **Modifier** → cible `185.199.108.153`.
   - **Ajouter une entrée** de type **A**, sous-domaine laissé vide, trois fois : cibles
     `185.199.109.153`, `185.199.110.153` et `185.199.111.153`.
   - Ligne de type **A** du sous-domaine `www` (`151.101.192.119`) : **Supprimer**. Puis
     **Ajouter une entrée** de type **CNAME** : sous-domaine `www`, cible
     `willwonderc.github.io.` (avec le point final).
   - Ne touchez à aucune autre ligne : **MX** et **SPF** (vos courriels), **TXT**
     `pinterest-site-verification`, **CNAME** `photos` (le site photo). La ligne TXT
     `1|www.karlforterre.fr`, reste d'une ancienne redirection OVH, est sans effet.
3. **Attendre** : de quelques minutes à quelques heures. Quand **Settings** → **Pages**
   indique que le DNS est correct, cochez **Enforce HTTPS** (la case devient active une
   fois le certificat délivré, au plus tard sous 24 heures).
4. **Vérifier** https://karlforterre.fr et https://www.karlforterre.fr, sur ordinateur
   et sur téléphone, puis envoyez-vous un courriel à contact@karlforterre.fr pour
   contrôler que la messagerie fonctionne toujours.

**Revenir en arrière** : remettre une seule ligne A `karlforterre.fr` et une ligne A
`www`, toutes deux vers `151.101.192.119`. Le site Adobe réapparaît.

Facultatif :
- ajouter quatre lignes **AAAA** (IPv6) au domaine : `2606:50c0:8000::153`,
  `2606:50c0:8001::153`, `2606:50c0:8002::153` et `2606:50c0:8003::153` ;
- faire vérifier le domaine par GitHub, qui empêche alors tout autre compte de s'en
  servir : photo de profil → **Settings** → **Pages** → **Add a domain**, puis ajouter
  chez OVH la ligne TXT indiquée.

## 3. Après la bascule

- **Adobe** : gardez l'ancien site quelques semaines en secours. Ensuite, dans Adobe
  Portfolio, retirez le domaine personnalisé et dépubliez le site. Portfolio est compris
  dans l'abonnement Creative Cloud : ne résiliez l'abonnement que si vous n'utilisez plus
  ses logiciels (Lightroom, Photoshop…).
- **Anciennes adresses** : `/work`, `/projets`, `/tarifs-des-services`,
  `/copie-de-consulter` et `/copie-de-consulter-1` mènent aux nouvelles pages, `/contact` à la
  section Contact de l'accueil ;
  `/mentions-legales` garde son adresse. Les liens existants restent valables.
- **Google Search Console** : propriété « Domaine » `karlforterre.fr` (validée par une
  ligne TXT chez OVH), puis déclaration du plan du site
  `https://karlforterre.fr/sitemap.xml`.

## Modifier le site

Tout se fait sur GitHub : ouvrir le fichier, cliquer sur le crayon, modifier, puis
**Commit changes**.

| Quoi | Où |
|---|---|
| Textes : à propos, livres, mémoire, extraits, contact | `index.html` |
| Réalisations graphiques | `index.html`, section « Graphisme » : un bloc `<article>` par projet, un `<button class="graphisme-carte">` par œuvre (la largeur et la hauteur de la vignette dans `width` et `height`) ; les projets d'une ou deux œuvres sont des fiches côte à côte, regroupées dans `<div class="graphisme-grille">` |
| Œuvres du portfolio (trois tirées au hasard à chaque visite) | `script.js`, liste `allWorks` |
| Photos du carrousel, séries et galeries | rien à faire ici : voir « Photographie » plus bas |
| En-têtes (six variantes : un clic sur l'en-tête passe à la suivante) | `js/header-templates.js` |
| Couleurs, polices, mise en page | `styles.css` |
| Mentions légales | `mentions-legales/index.html` |
| Page du mémoire (définitions, méthode, résultats, référence à citer) | `memoire/index.html` : les citations sont reprises mot pour mot du PDF, avec leur page ; toute phrase ajoutée reçoit sa traduction dans `js/traductions.js`. Ses versions `en/memoire/` et `zh/memoire/` s'écrivent seules, comme celles de l'accueil |
| Texte intégral du mémoire, chapitre par chapitre | `memoire/<chapitre>/index.html` (par exemple `memoire/definitions/index.html`) : le texte du PDF, mot pour mot, avec ses notes et ses figures (`memoire/figures/`). Une page se retouche à la main comme une autre ; leur mise en page commune est dans `memoire/texte.css`. Ces pages restent en français |
| Présentation du site pour les assistants IA (ChatGPT, Claude…) | `llms.txt`, en texte simple : à tenir à jour quand un livre ou une page s'ajoute |
| Traductions anglaise et chinoise | `js/traductions.js` : voir « Langues » plus bas |

### Photographie : reliée au site photo

La section Photographie se remplit toute seule à partir du site photo : à chaque visite,
elle lit `https://photos.karlforterre.fr/apercu.json`, que le site photo publie chaque
nuit (dépôt Willwonderc/PexelsWillwonder).

- **Carrousel** : les photos en largeur de la Sélection du site photo
  (`vitrine/selection.txt`), dans le même ordre, dix au plus. Le titre est le texte écrit
  après le numéro de la photo, jusqu'au tiret long. « Voir la photo » ouvre sa page sur
  le site photo, et la légende mène à sa série ou à sa galerie.
- **Séries et galeries** : les séries racontées (`vitrine/series.ini`), les galeries par
  lieu (`vitrine/galeries.ini`) et les chiffres Pexels. `index.html` en garde aussi une
  copie en HTML (cartes des séries, pastilles des lieux), écrite le 21 décembre 2026 : les
  moteurs de recherche y lisent des liens vers chaque série et chaque lieu du site photo,
  même sans exécuter le script, qui la remplace à chaque visite par l'aperçu du jour.
  Quand une série ou une galerie par lieu apparaît ou change de nom, une session met cette
  copie à jour d'après `apercu.json`, avec ses traductions dans `js/traductions.js`.

Pour changer ces photos, on modifie donc la Sélection du site photo : les deux sites se
mettent à jour ensemble. La liste `photosIntegrees` de `script.js` ne sert qu'en secours,
si le site photo ne répond pas.

### Langues : anglais et chinois

Chaque langue a sa propre adresse : https://karlforterre.fr/ (français),
https://karlforterre.fr/en/ (anglais) et https://karlforterre.fr/zh/ (chinois). Les
moteurs de recherche trouvent ainsi les trois versions, reliées entre elles (balises
`hreflang` et plan du site). La pastille à côté de « Contact » (FR, EN, 中文) mène d'une
version à l'autre.

Le français de `index.html` et de `memoire/index.html` reste la référence :
`js/traductions.js` donne, pour chaque phrase française, son anglais (`en`) et son
chinois (`zh`). Les pages `en/index.html`, `zh/index.html`, `en/memoire/index.html` et
`zh/memoire/index.html` en sont tirées par `outils/pages-langues.py` : **ne les modifiez
pas à la main**. Après chaque modification d'une page française ou de
`js/traductions.js` enregistrée sur `main`, la tâche GitHub « Pages en anglais et en
chinois » les réécrit et les enregistre ; le site est à jour deux ou trois minutes plus
tard. La pastille des langues de la page du mémoire mène au mémoire dans l'autre langue. Les en-têtes, le
carrousel et les titres du site photo, ajoutés par les scripts, sont traduits dans le
navigateur, avec le même fichier.

- **Corriger une traduction** : ouvrir `js/traductions.js`, chercher la phrase
  française et modifier le texte après `en:` ou `zh:`.
- **Changer une phrase française** dans `index.html`, `script.js` ou
  `js/header-templates.js` : changer aussi sa clé, c'est-à-dire la phrase française
  écrite en tête de ligne dans `js/traductions.js`. Sinon, cette phrase restera en
  français dans les deux autres langues.
- **Titres du site photo** (sélection, séries, galeries) : ils sont traduits par le même
  fichier. Un nouveau titre s'affiche en français tant qu'il n'y a pas été ajouté.
- Les anciens liens `https://karlforterre.fr/?lang=en` ou `?lang=zh` mènent à la page
  de la langue.
- Les liens vers le site photo mènent à sa version dans la même langue (`/en/` ou
  `/zh/`).
- Dans `script.js` et `js/header-templates.js`, les chemins des images commencent par
  `/` (`/images/…`) : ils fonctionnent ainsi depuis `/en/` et `/zh/`. Gardez cette forme.
- En chinois, les caractères viennent des polices déjà installées sur l'appareil du
  visiteur (PingFang, Microsoft YaHei, Noto…).
- Google peut indexer les trois versions : déclarez le plan du site,
  https://karlforterre.fr/sitemap.xml, dans Google Search Console. Le plan donne la date
  de dernière modification de chaque page, tirée de l'historique de GitHub.
- Bing, Yandex et les autres moteurs du protocole IndexNow sont prévenus tout seuls : après
  chaque publication, la tâche « Pages en anglais et en chinois » leur signale les pages
  modifiées (`outils/indexnow.py`). Le fichier de clé `bd238327a8daa1482e97920b81e3813d.txt`,
  à la racine, n'a rien de secret : il prouve que l'envoi vient du site. Ne pas le supprimer.

### Ajouter une image

La qualité d'image passe en premier. Chaque œuvre existe en trois tailles, et le
navigateur prend celle qui convient à l'écran du visiteur : la vignette sur un écran
ordinaire, la version moyenne sur un écran haute densité (Retina, téléphone), la grande
dans la visionneuse d'un grand écran. Rien n'est chargé tant que l'œuvre n'approche pas.

1. Partir de l'original le plus grand (TIFF, JPEG ou PDF d'impression) et en tirer trois
   fichiers WebP, qualité 90 :
   - `nom-vignette.webp` : 800 pixels sur le grand côté (1000 pour le portfolio) ;
   - `nom-moyenne.webp` : 1600 pixels ;
   - `nom.webp` : 3200 pixels, ou la taille de l'original s'il est plus petit.

   L'outil gratuit https://squoosh.app le fait dans le navigateur, sans rien installer :
   format **WebP**, **Quality** 90, **Resize** à la taille voulue. Les couleurs doivent
   être en sRGB : un fichier CMJN préparé pour l'imprimeur paraît terne à l'écran
   (Photoshop : **Exporter** → **Exporter sous**, case « Convertir en sRGB »). Ne jamais
   déposer l'original lui-même : le dépôt est public, et ces fichiers sont trop lourds.
2. Leur donner un nom en minuscules, sans espaces ni accents : `affiche-le-plan.webp`,
   `affiche-le-plan-moyenne.webp`, `affiche-le-plan-vignette.webp`.
3. Portfolio : les trois fichiers dans `images/portfolio/`, puis une ligne dans
   `allWorks` (`script.js`), copiée sur une voisine : ses chemins commencent par
   `/images/`.
4. Graphisme : les trois fichiers dans `images/graphisme/`, puis un bloc
   `<button class="graphisme-carte">` copié sur un voisin : y remplacer le nom des
   fichiers (trois fois) et la légende (trois fois), et mettre dans `width` et `height`
   la largeur et la hauteur de la vignette, en pixels.
5. Ajouter la légende et sa traduction à `js/traductions.js` (voir « Langues »).

Pour déposer un fichier : **Add file** → **Upload files**, dans le bon dossier.

## Contenu du dossier

- `index.html`, `styles.css`, `script.js`, `js/` : la page d'accueil et son
  fonctionnement. Dans `js/` : les en-têtes (`header-templates.js`, `header-loader.js`),
  les traductions (`traductions.js`) et le bouton de langue (`langues.js`).
- `en/`, `zh/` : pages anglaises et chinoises (accueil et mémoire), écrites par
  `outils/pages-langues.py` et tenues à jour par la tâche `.github/workflows/langues.yml`.
- `images/` : portrait, logo, fond, `portfolio/` et `graphisme/` (pour chaque œuvre,
  vignette, version moyenne et grande image).
- `livres/` : couvertures, livres en PDF et EPUB, mémoire.
- `docs/plan-darshan.md` : évaluation et plan d'une édition jouable de *Darshan* (EPUB
  « presque jeu vidéo ») ; `docs/plan-darshan-interface.md` : son interface ;
  `docs/darshan-decoupage.md` : tout le livre découpé en 85 tableaux ;
  `docs/darshan-mise-en-scene/` : sa mise en scène ; `outils/darshan/` : la fabrication de
  l'édition jouable (en cours) et de l'édition classique, reliées à aucune page du site
  (état du chantier et mode d'emploi dans son README).
- `fonts/` : polices Cormorant Garamond et Inter, hébergées avec le site (licence
  SIL Open Font License), sans appel à Google.
- `memoire/` : la page du mémoire, avec les balises lues par Google Scholar, son bouton de
  téléchargement et son sommaire ; puis le texte intégral, une page par chapitre et par
  annexe (`memoire/introduction/`, `memoire/definitions/`…, `memoire/entretien-yves-aubard/`…),
  leurs figures (`memoire/figures/`) et leur mise en page (`memoire/texte.css`). Le guide
  d'entretien et le questionnaire, qui sont des images dans le PDF, y sont transcrits en
  texte. Sept pages restent hors des moteurs de recherche (`noindex`, absentes de
  `sitemap.xml` et de `llms.txt`) tout en se lisant depuis le sommaire : les six entretiens,
  où parlent des personnes nommées, et la page des annexes 9 à 15, faite d'images seules.
- `outils/memoire/` : le programme de session qui a tiré ces pages du PDF, gardé pour
  mémoire. Les pages sont enregistrées dans le dépôt : il n'y a rien à lancer. Mode
  d'emploi et contrôle du texte dans son README.
- `llms.txt` : présentation du site pour les assistants IA (format llmstxt.org). Le guide
  du référencement auprès des moteurs et des assistants IA (Bing, Wikidata, Wikimedia
  Commons, dépôt du mémoire) est dans le dépôt du site photo : `referencement/README.md`.
- `mentions-legales/`, `404.html` (page introuvable), `robots.txt`, `sitemap.xml` (écrit par
  `outils/pages-langues.py`), le fichier de clé IndexNow (`bd2383….txt`),
  `favicon.svg`, `apple-touch-icon.png`, `images/partage.jpg` (aperçu lors d'un partage).
- `work/`, `projets/`, `tarifs-des-services/`, `copie-de-consulter/`,
  `copie-de-consulter-1/`, `contact/` : redirections des anciennes adresses d'Adobe.
- `.nojekyll` : demande à GitHub Pages de publier les fichiers tels quels.
