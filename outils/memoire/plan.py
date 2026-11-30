"""Plan des pages web du mémoire : une page par chapitre, dans l'ordre du PDF."""

# (titre de premier niveau dans le PDF, adresse de la page, nom dans le sommaire)
CHAPITRES = [
    ("I. Remerciements", "remerciements", "Remerciements et résumé"),
    ("II. Introduction", "introduction", "Introduction"),
    ("III. Définitions", "definitions", "Définitions"),
    ("IV. Historique portant sur les sites d’auteurs et la médiation", "historique",
     "Historique portant sur les sites d’auteurs et la médiation"),
    ("V. Médiations et visées", "mediations-et-visees", "Médiations et visées"),
    ("VI. Métaphores : auteur et sites d’auteurs", "metaphores", "Métaphores : auteur et sites d’auteurs"),
    ("VII. Site d’auteur, politique et médiation", "politique-et-mediation", "Site d’auteur, politique et médiation"),
    ("VIII. Un auteur est-il davantage lu grâce à son site ?", "un-auteur-est-il-davantage-lu",
     "Un auteur est-il davantage lu grâce à son site ?"),
    ("IX. Qui visite un site d’auteur ?", "qui-visite-un-site-d-auteur", "Qui visite un site d’auteur ?"),
    ("X. Exploitation des entretiens", "exploitation-des-entretiens", "Exploitation des entretiens"),
    ("Grille d’analyse", "grille-d-analyse", "Grille d’analyse"),
    ("Exploitation des données", "exploitation-des-donnees", "Exploitation des données"),
    ("Faire un site d’auteur, une approche ludique de la recherche", "faire-un-site-d-auteur",
     "Faire un site d’auteur, une approche ludique de la recherche"),
    ("Cheminement en tant que futur professionnel", "cheminement", "Cheminement en tant que futur professionnel"),
    ("Conclusion", "conclusion", "Conclusion"),
    ("Bibliographie", "bibliographie", "Bibliographie"),
    ("Sitographie", "sitographie", "Sitographie"),
]
# Le titre « Abstract » (p. 4) reste sur la page des remerciements, en intertitre.
RATTACHES = {"Abstract"}
# L'annexe : une page par pièce (titres de second niveau du PDF) ; les pièces 9 à 15, des
# images seules, partagent une page.
ANNEXES = [
    ("1) Le guide d’entretien", "annexe-guide-d-entretien", "Le guide d’entretien"),
    ("2) Entretien de Yves Aubard", "entretien-yves-aubard", "Entretien de Yves Aubard"),
    ("3) Entretien de Romain Naudin", "entretien-romain-naudin", "Entretien de Romain Naudin"),
    ("4) Entretien avec Emmanuelle Pireyre", "entretien-emmanuelle-pireyre", "Entretien avec Emmanuelle Pireyre"),
    ("5) Entretien avec Jean-Charles Massera", "entretien-jean-charles-massera", "Entretien avec Jean-Charles Massera"),
    ("6) Entretien avec Joachim Séné", "entretien-joachim-sene", "Entretien avec Joachim Séné"),
    ("7) Entretien avec Guillaume Teisseire", "entretien-guillaume-teisseire", "Entretien avec Guillaume Teisseire"),
    ("8) Questionnaire de l’enquête", "annexe-questionnaire", "Questionnaire de l’enquête"),
    ("9) Exemple d’analyse par dimensionnement des éléments", "annexe-site-realise-et-analyses",
     "Site d’auteur réalisé et analyses"),
]
TITRE_ANNEXES_GROUPEES = "Annexes 9 à 15"
# Page faite d'images seules, sans texte à lire.
SANS_TEXTE = {"annexe-site-realise-et-analyses"}
# Annexes qui sont des images de texte dans le PDF : leur texte a été transcrit à part, une
# page du mémoire par fichier (transcriptions/p128.txt…). Une ligne par paragraphe ; une
# ligne qui commence par « o » suivi d'une espace est une réponse à cocher.
TRANSCRITES = {"annexe-guide-d-entretien", "annexe-questionnaire"}
# Pages tenues hors des moteurs de recherche (noindex) et du plan du site : les images
# seules, et les six entretiens, où parlent des personnes nommées (choix de Karl Forterre,
# 30 novembre 2026). Elles restent ouvertes à la lecture, depuis le sommaire.
HORS_MOTEURS = SANS_TEXTE | {"entretien-yves-aubard", "entretien-romain-naudin", "entretien-emmanuelle-pireyre",
                             "entretien-jean-charles-massera", "entretien-joachim-sene",
                             "entretien-guillaume-teisseire"}

LOCUTEURS = (r"(Karl(?: Forterr+e)?|Yves Aubard|Romain Naudin|Emmanuelle Pireyre(?:e Pireyre)?|"
             r"Jean-Charles Massera|Joachim Séné|Guillaume Teisseire)")

# Figures : (page, rang sur la page) → (nom du fichier, texte de remplacement).
FIGURES = {
    (29, 1): ("modele-engestrom", "Schéma du modèle d’Engestrom : des flèches relient entre eux les instruments, le sujet, l’objet, les règles, la communauté et la division du travail ; une flèche mène de l’objet au résultat."),
    (101, 1): ("grille-d-analyse", "Grille d’analyse d’un site d’auteur : pour chaque fonctionnalité constatée, de la présence de boutons aux langues alternatives, une appréciation sur une échelle de 0 à 2 et trois questions (est-elle accessible, utile, stimulante ?) ; résultat sur 72."),
    (102, 1): ("repartition-du-public", "Graphique « Répartition du public » : étudiants du supérieur ou enseignants, 36 % ; professionnels du livre, 27 % ; tout autre public, 36 %."),
    (103, 1): ("grands-lecteurs", "Graphique « Proportion de grands lecteurs » : plus de 20 livres par an, 63 % ; moins de 20 livres par an, 37 %."),
    (103, 2): ("visite-d-un-site-d-auteur", "Graphique « Proportion de personnes ayant visité un site d’auteur » : oui, 58 % ; non, 42 %."),
    (103, 3): ("visites-et-participants", "Graphique « Visites et participants » : nombre de participants et nombre de visites annuelles d’un site d’auteur ; 48 participants n’en visitent aucun."),
    (104, 1): ("habitudes-de-visite", "Graphique « Habitudes de visite » : « Je ne visite pas ce type de site habituellement », 60 % ; « Je visite ce type de site généralement après la lecture », 25 % ; « généralement avant la lecture », 15 %."),
    (105, 1): ("influence-representation-de-l-auteur", "Graphique « Influence sur la présentation de l’auteur » : « Elle n’a pas changé ma représentation », 64 participants ; « Elle a changé ma représentation en positif », 35 ; « en négatif », 3."),
    (105, 2): ("influence-relation-a-l-ouvrage", "Graphique « Influence de la relation à l’ouvrage après visite du site d’auteur » : « Non, elle n’a pas été impactée », 70 % ; « Oui, elle a été bonifiée », 30 %."),
    (105, 3): ("influence-achat-de-livres", "Graphique « Influence sur les comportement d’achat de livres » : « Elle n’a pas influencé selon moi mon comportement », 71 % ; « Elle a déjà motivé mon achat », 27 % ; « Elle a plutôt dissuadé mon achat », 2 %."),
    (106, 1): ("visees-du-site-d-auteur", "Graphique « Visées du site d’auteur selon les participants » : promotionnelle de l’auteur et de son œuvre, 56 % ; paratextuelle, 18 % ; communautaire, 17 % ; artistique, 10 %."),
    (109, 1): ("element-le-plus-represente", "Graphique « Element le plus représenté », en pourcentage : l’œuvre, 38,5 ; biographie, 30,8 ; espaces d’échanges, 11,5 ; actualité, 9,6 ; représentation de l’auteur, 5,8 ; réseaux sociaux, 1,9 ; mentions légales, 1,9."),
    (110, 1): ("repartition-des-sites", "Graphique « Répartition des sites » : site d’éditeur, 37 % ; site participatif, 33 % ; site personnel, 25 % ; autres, 6 %."),
    (128, 1): ("guide-d-entretien-1", "Guide d’entretien « Confection d’un site d’auteur », première page : préambule et questions 1 à 5."),
    (129, 1): ("guide-d-entretien-2", "Guide d’entretien, seconde page : questions 6 à 13."),
    (210, 1): ("questionnaire-1", "Questionnaire « Lecteur », première page : préambule et questions 1 et 2."),
    (211, 1): ("questionnaire-2", "Questionnaire « Lecteur », deuxième page : questions 3 à 6."),
    (212, 1): ("questionnaire-3", "Questionnaire « Lecteur », troisième page : questions 7 à 10."),
    (213, 1): ("questionnaire-4", "Questionnaire « Lecteur », quatrième page : questions 11 à 15."),
    (214, 1): ("analyse-par-dimensionnement", "Page d’accueil du site d’auteur réalisé, chaque élément recouvert d’une couleur selon sa catégorie ; légende : plan du site, réseaux sociaux, newsletter, mention légale, espace d’échange, relatif à l’œuvre, actualité ou nouveauté, représentation de l’auteur, biographie, option de langue."),
    (215, 1): ("site-realise-accueil", "Page d’accueil du site d’auteur réalisé : un paysage de montagnes, le logo KF et la phrase « La plus belle des montagnes est celle que l’on ne se voit pas gravir. »"),
    (216, 1): ("site-realise-auteur", "Page « auteur » du site réalisé : le portrait de Karl Forterre et son texte de présentation."),
    (217, 1): ("site-realise-oeuvres", "Page des œuvres du site réalisé : L’histoire de mélusine, Darshan et L’histoire du petit Théo."),
    (218, 1): ("site-realise-elements-graphiques", "Page des éléments graphiques du site réalisé."),
    (219, 1): ("site-realise-mentions-legales", "Page des mentions légales du site réalisé."),
    (220, 1): ("analyse-proportionnelle-1", "Tableau d’analyse proportionnelle des éléments des sites d’auteurs du corpus, première partie."),
    (221, 1): ("analyse-proportionnelle-2", "Tableau d’analyse proportionnelle des éléments des sites d’auteurs du corpus, deuxième partie."),
    (222, 1): ("analyse-proportionnelle-3", "Tableau d’analyse proportionnelle des éléments des sites d’auteurs du corpus, troisième partie."),
    (223, 1): ("analyse-proportionnelle-4", "Tableau d’analyse proportionnelle des éléments des sites d’auteurs du corpus, quatrième partie."),
}
TOURNEES = {220, 221, 222, 223}     # tableaux couchés dans le PDF : remis à l'endroit
