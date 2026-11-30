# Le texte intégral du mémoire, du PDF aux pages web

Ces programmes ont tiré de `livres/memoire-mediation-auctoriale-2023.pdf` les pages
`memoire/<chapitre>/index.html` et les figures de `memoire/figures/`. Ce sont des
**programmes de session** : ils ont tourné une fois, les pages sont enregistrées dans le
dépôt et se retouchent à la main. Il n'y a rien à lancer pour faire vivre le site, et
aucune tâche GitHub ne s'en sert.

## Ce qu'ils font

- `lecture.py` lit le PDF page par page : lignes du texte, notes de bas de page, légendes
  des graphiques.
- `structure.py` remet le tout en ordre : titres, paragraphes (même à cheval sur deux
  pages), appels de note, figures.
- `plan.py` dit quelle page web reçoit quel chapitre, nomme les figures et donne leur
  texte de remplacement.
- `pages.py` écrit les pages et dessine les figures (WebP).
- `controle.py` compare le texte des pages à une seconde lecture du PDF, faite par un
  autre programme (`pdftotext`).
- `transcriptions/` : le texte du guide d'entretien (p. 128 et 129) et du questionnaire
  (p. 210 à 213), qui ne sont que des images dans le PDF. Transcrits le 30 novembre 2026
  et relus mot à mot contre les images ; un fichier par page du mémoire, une ligne par
  paragraphe, « o » en tête d'une réponse à cocher. Sur la page web, le texte vient
  d'abord, les images d'origine se déplient dessous.
  L'adresse de courriel du mémoire y est retirée, à la demande de Karl (texte et images ;
  relancer `pages.py` la ferait revenir dans les images, à masquer de nouveau).

## La règle : le texte du mémoire, tel quel

Rien n'est réécrit ni corrigé : les fautes du PDF restent celles du PDF. Le programme ne
répare que des accidents de mise en page, sans toucher aux mots :

- les lignes dont la justification a espacé toutes les lettres (« p a r t i c i p a n t s »,
  ou une adresse web étirée sur la largeur) ;
- les signes « ↩ » et les liens vides « (about:blank#fnref12) », restes d'un export,
  imprimés dans la bibliographie et la sitographie ;
- les espaces doubles ; les espaces devant « : ; ? ! » et dans les guillemets deviennent
  insécables ;
- les petites capitales des titres (« III. DÉFINITIONS ») redeviennent des minuscules.

Ce qui est ajouté autour du texte : les numéros de page du mémoire (en marge, écrits par la
feuille de style, donc absents du texte copié), les liens des notes et des adresses web, le
nom de qui parle en gras dans les entretiens, le texte de remplacement des figures.

Le sommaire du PDF (p. 5 à 7) n'est pas repris : celui de `memoire/index.html` le remplace.
Le titre « Annexe » (p. 128) devient le surtitre des pages d'annexe. Les annexes 9 à 15,
des images seules, partagent une page.

Les six entretiens et la page des annexes 9 à 15 portent `noindex` (liste `HORS_MOTEURS`
de `plan.py`) : on les lit depuis le sommaire, mais elles ne sont proposées ni aux moteurs
de recherche, ni dans `sitemap.xml`, ni dans `llms.txt`.

## Les relancer (rarement utile)

    pip install pymupdf pillow
    python3 outils/memoire/pages.py              # réécrit les 26 pages et les figures
    python3 outils/memoire/pages.py --controle   # puis compare à pdftotext (Poppler)

Attention : relancer `pages.py` efface les retouches faites à la main dans ces pages.

Le contrôle signale une centaine d'écarts, tous du côté de `pdftotext` : il perd les
ligatures (« dé nition » pour « définition »), certains accents (« S n » pour « Séné »),
colle les mots coupés par un trait d'union en fin de ligne (« celuici », « peutêtre »), lit
lettre à lettre les lignes espacées et mêle au texte les légendes des graphiques. Un écart
d'une autre sorte serait une vraie différence, à regarder.
