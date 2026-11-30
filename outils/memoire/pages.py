#!/usr/bin/env python3
"""Écrit les pages web du texte intégral du mémoire : memoire/<chapitre>/index.html.

Programme de session, lancé une fois : les pages qu'il a écrites sont enregistrées dans le
dépôt et se retouchent ensuite à la main, comme n'importe quelle page. Il n'y a rien à
lancer pour faire vivre le site, et aucune tâche GitHub ne s'en sert.

Le texte est lu dans livres/memoire-mediation-auctoriale-2023.pdf (lecture.py), mis en
ordre (structure.py : titres, paragraphes, notes, figures), puis réparti en pages d'après
plan.py. Rien n'est réécrit ni corrigé : les fautes du PDF restent celles du PDF. Sont
seulement réparés les accidents de mise en page décrits dans lecture.py, les espaces
doubles, et les espaces devant « : ; ? ! » et dans les guillemets, rendues insécables.

    python3 outils/memoire/pages.py            écrit les pages et les figures
    python3 outils/memoire/pages.py --controle compare leur texte à celui que lit pdftotext

Il lui faut PyMuPDF et Pillow (pip install pymupdf pillow), et pdftotext pour le contrôle.
"""

import html
import io
import json
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

import pymupdf
from PIL import Image

import lecture
import plan
import structure

RACINE = lecture.RACINE
SITE = "https://karlforterre.fr"
TITRE_MEMOIRE = "L’influence de la médiation auctoriale du site d’auteur"
PDF_WEB = "/livres/memoire-mediation-auctoriale-2023.pdf"
INSECABLE = " "
OBJET = "￼"            # place d'un appel de note ou d'un numéro de page dans le texte


# ---------------------------------------------------------------------------------------
# Du texte lu au texte propre
# ---------------------------------------------------------------------------------------

def elements(jetons):
    """Jetons d'un paragraphe → liste de caractères stylés et d'objets (appel, page)."""
    suite = []
    for style, valeur in jetons:
        if style in ("appel", "page"):
            suite.append((OBJET, (style, int(valeur))))
        else:
            suite.extend((c, style) for c in valeur)
    return suite


def nettoyer(suite):
    """Retire les restes d'export, les espaces doubles et celles qui précèdent un appel de
    note ; rend insécables les espaces de la ponctuation française."""
    def texte():
        return "".join(c for c, _ in suite)

    i = 1
    while i < len(suite):                               # « e » + accent à part → « é »
        if suite[i][0] != OBJET and unicodedata.combining(suite[i][0]) and suite[i - 1][0] != OBJET:
            suite[i - 1] = (unicodedata.normalize("NFC", suite[i - 1][0] + suite[i][0]), suite[i - 1][1])
            del suite[i]
        else:
            i += 1
    for m in reversed(list(lecture.RESTES.finditer(texte()))):
        if "↩" in m.group(0):
            del suite[m.start():m.end()]
    i = 0
    while i < len(suite):                               # espaces avant et après un appel
        c, objet = suite[i]
        if c == OBJET and objet[0] == "appel":
            while i > 0 and suite[i - 1][0].isspace():
                del suite[i - 1]
                i -= 1
            j = i + 1
            while j < len(suite) and suite[j][0] != OBJET and suite[j][0].isspace():
                j += 1
            if j > i + 1 and j < len(suite) and suite[j][0] in ".,)":
                del suite[i + 1:j]                      # « blog¹² . » : l'appel tenait la place
            elif i + 1 < len(suite) and (suite[i + 1][0].isalnum() or suite[i + 1][0] in "«("):
                suite.insert(i + 1, (" ", ""))
        i += 1
    propre = []
    for c, style in suite:                              # une seule espace à la fois
        if c != OBJET and c.isspace():
            if propre and propre[-1][0] == " ":
                continue
            c = " "
        propre.append((c, style))
    while propre and propre[0][0] == " ":
        propre.pop(0)
    while propre and propre[-1][0] == " ":
        propre.pop()
    for i, (c, style) in enumerate(propre):             # espaces insécables
        if c != " ":
            continue
        avant = propre[i - 1][0] if i else ""
        apres = propre[i + 1][0] if i + 1 < len(propre) else ""
        if avant == "«" or (apres in ":;?!»" and avant not in ":;?!"):
            propre[i] = (INSECABLE, style)
    return propre


def texte_brut(suite):
    return "".join(c for c, _ in suite if c != OBJET)


ADRESSE = re.compile(r"https?://[^\s<>«»]+")
BALISES = {"italique": "i", "gras": "strong", "exposant": "sup", "locuteur": "strong"}


def en_html(suite, liens=False, renvois=None):
    """Caractères stylés → HTML. liens : les adresses web deviennent cliquables ; renvois :
    {page: adresse} pour les « p.130 » des notes qui renvoient à une annexe."""
    morceaux, i = [], 0
    while i < len(suite):
        c, style = suite[i]
        if c == OBJET:
            genre, n = style
            if genre == "appel":
                morceaux.append(f'<sup class="appel"><a href="#note-{n}" id="appel-{n}">{n}</a></sup>')
            else:
                morceaux.append(f'<span class="folio" id="p-{n}" data-page="{n}"></span>')
            i += 1
            continue
        j = i
        while j < len(suite) and suite[j][0] != OBJET and suite[j][1] == style:
            j += 1
        texte = "".join(c for c, _ in suite[i:j])
        code = html.escape(texte, quote=False)
        if liens:
            def lien(m):
                adresse = html.unescape(m.group(0)).rstrip(".,;:)")
                reste = html.unescape(m.group(0))[len(adresse):]
                return (f'<a href="{html.escape(adresse, quote=True)}" rel="nofollow noopener">'
                        f'{html.escape(adresse, quote=False)}</a>{html.escape(reste, quote=False)}')
            code = ADRESSE.sub(lien, code)
        if renvois:
            code = re.sub(r"p\.(\d{3})\b", lambda m: f'<a href="{renvois[int(m.group(1))]}">{m.group(0)}</a>'
                          if int(m.group(1)) in renvois else m.group(0), code)
        balise = BALISES.get(style)
        morceaux.append(f"<{balise}>{code}</{balise}>" if balise else code)
        i = j
    return "".join(morceaux)


def identifiant(texte):
    """« 1) Définition de la médiation » → definition-de-la-mediation"""
    texte = re.sub(r"^\s*(\d+\)|[IVX]+\.)\s*", "", texte)
    sans_accents = unicodedata.normalize("NFKD", texte.replace("œ", "oe")).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", sans_accents.lower()).strip("-")


# ---------------------------------------------------------------------------------------
# Répartition en pages
# ---------------------------------------------------------------------------------------

def repartir(blocs):
    """Les blocs du mémoire → liste de pages web {adresse, nom, titre, surtitre, blocs}."""
    chapitres = {titre: (adresse, nom) for titre, adresse, nom in plan.CHAPITRES}
    annexes = {titre: (adresse, nom) for titre, adresse, nom in plan.ANNEXES}
    pages, courante, en_annexe = [], None, False
    for bloc in blocs:
        if bloc["t"] == "h1" and bloc["texte"] == "Annexe":
            en_annexe = True                            # le titre « Annexe » devient le surtitre
            continue
        if bloc["t"] == "h1" and bloc["texte"] not in plan.RATTACHES:
            adresse, nom = chapitres[bloc["texte"]]
            courante = {"adresse": adresse, "nom": nom, "titre": bloc["texte"], "surtitre": "Mémoire de recherche",
                        "debut": bloc["page"], "blocs": []}
            pages.append(courante)
            continue
        if en_annexe and bloc["t"] == "h2" and bloc["texte"] in annexes:
            adresse, nom = annexes[bloc["texte"]]
            groupee = adresse in plan.SANS_TEXTE and bloc["texte"].startswith("9)")
            courante = {"adresse": adresse, "nom": nom, "surtitre": "Annexe du mémoire", "debut": bloc["page"],
                        "titre": plan.TITRE_ANNEXES_GROUPEES if groupee else bloc["texte"], "blocs": []}
            pages.append(courante)
            if not groupee:
                continue
        if bloc["t"] == "h1":                           # « Abstract », rattaché
            bloc = {**bloc, "t": "h2", "langue": "en"}
        courante["blocs"].append(bloc)
    for i, page in enumerate(pages):
        numeros = [n for b in page["blocs"] for s, n in b.get("jetons", []) if s == "page"]
        numeros += [b["page"] for b in page["blocs"]]
        page["fin"] = max(numeros + [page["debut"]])
    return pages


# ---------------------------------------------------------------------------------------
# Figures
# ---------------------------------------------------------------------------------------

def ecrire_figure(doc, figure):
    """Dessine la figure d'après le PDF et l'enregistre en WebP. Rend (adresse, largeur, hauteur)."""
    nom, _ = plan.FIGURES[(figure["page"], figure["rang"])]
    page = doc[figure["page"] - 1]
    rect = figure["rect"] + (-1, -1, 1, 1)
    images = [b for b in page.get_text("dict")["blocks"] if b["type"] == 1 and pymupdf.Rect(b["bbox"]).intersects(rect)]
    vectorielle = any(d["rect"].intersects(rect) and 4 < d["rect"].width < 500 for d in page.get_drawings())
    if vectorielle or not images:
        dpi = 300                                       # graphique tracé : net à toute taille
    else:                                               # image : à sa définition d'origine
        dpi = max(72 * max(b["width"], b["height"]) / max(pymupdf.Rect(b["bbox"]).width, pymupdf.Rect(b["bbox"]).height)
                  for b in images)
        dpi = min(300, max(150, round(dpi)))
    pix = page.get_pixmap(clip=rect, dpi=dpi)
    image = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    if figure["page"] in plan.TOURNEES:
        image = image.rotate(90, expand=True)
    dossier = RACINE / "memoire" / "figures"
    dossier.mkdir(parents=True, exist_ok=True)
    fichier = f"p{figure['page']:03d}-{nom}.webp"
    sans_perte, avec_perte = io.BytesIO(), io.BytesIO()
    image.save(sans_perte, "WEBP", lossless=True, method=6)
    image.save(avec_perte, "WEBP", quality=90, method=6)
    # Sans perte pour les aplats quand ce n'est guère plus lourd (règle du site).
    donnees = sans_perte if sans_perte.tell() <= 1.3 * avec_perte.tell() else avec_perte
    (dossier / fichier).write_bytes(donnees.getvalue())
    return f"/memoire/figures/{fichier}", image.width, image.height


# ---------------------------------------------------------------------------------------
# Pages HTML
# ---------------------------------------------------------------------------------------

GABARIT = """<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{titre_onglet}</title>
    <meta name="description" content="{description}">
{robots}    <link rel="canonical" href="{adresse}">
    <link rel="icon" type="image/svg+xml" href="/favicon.svg">
    <link rel="apple-touch-icon" href="/apple-touch-icon.png">
    <link rel="describedby" href="/llms.txt" type="text/markdown">

    <!-- Aperçu lors d'un partage -->
    <meta property="og:type" content="article">
    <meta property="og:locale" content="fr_FR">
    <meta property="og:site_name" content="Karl Forterre">
    <meta property="og:title" content="{titre_partage}">
    <meta property="og:description" content="{description}">
    <meta property="og:url" content="{adresse}">
    <meta property="og:image" content="{site}/livres/couverture-memoire.webp">

    <!-- Données structurées : ce chapitre, partie du mémoire -->
    <script type="application/ld+json">
{donnees}
    </script>

    <link rel="stylesheet" href="/memoire/texte.css">
</head>
<body>
    <header>
        <a href="/"><img src="/images/logo-kf.webp" alt="" width="43" height="40"><span>Karl Forterre</span></a>
        <a class="vers-memoire" href="/memoire/">Le mémoire</a>
    </header>

    <main>
        <p class="surtitre"><a href="/memoire/">{surtitre}</a></p>
        <h1 id="p-{debut}">{titre}</h1>
        <p class="reperes">{reperes}</p>

{corps}
{notes}
        <nav class="suite" aria-label="Chapitres du mémoire">
{suite}
        </nav>

        <p class="note">Texte du mémoire <a href="/memoire/"><i>{titre_memoire}</i></a> (Karl Forterre, Université de Poitiers, 2023), tel qu’il a été soutenu. Les numéros en marge sont ceux des pages du mémoire. <a href="{pdf}" download>Télécharger le mémoire (PDF)</a>.</p>
    </main>

    <footer>© 2026 Karl Forterre · <a href="/memoire/">Le mémoire</a> · <a href="/">Retour au site</a></footer>
</body>
</html>
"""


def page_html(doc, page, precedente, suivante, notes, renvois):
    lignes, appels, identifiants = [], [], set()
    entretien = page["adresse"].startswith("entretien-")
    premier_texte = ""
    report = []                                         # numéro de page d'un paragraphe vide
    fac_similes = []                                    # images des annexes transcrites
    for bloc in page["blocs"]:
        # Le titre de la page porte déjà le repère de sa première page (id="p-…").
        bloc = {**bloc, "jetons": report + [j for j in bloc.get("jetons", []) if j != ("page", page["debut"])]}
        report = []
        if bloc["t"] == "fig":
            _, alt = plan.FIGURES[(bloc["page"], bloc["rang"])]
            adresse, largeur, hauteur = ecrire_figure(doc, bloc)
            folio = en_html(elements(bloc.get("jetons", [])))
            image = (f'<img src="{adresse}" alt="{html.escape(alt, quote=True)}" width="{largeur}" height="{hauteur}" '
                     f'loading="lazy" decoding="async">')
            if largeur > 1000:
                image = f'<a href="{adresse}" title="Ouvrir l’image en grand">{image}</a>'
            classe = ' class="large"' if largeur > 1000 else ""
            if page["adresse"] in plan.TRANSCRITES:     # image de texte : sa transcription la précède
                fac_similes.append(f"            <figure{classe}>{image}</figure>")
                for i, ligne in enumerate(transcription(bloc["page"])):
                    case = ligne.startswith("o ")
                    suite = nettoyer(elements((bloc["jetons"] if i == 0 else []) + [("", ligne[2:] if case else ligne)]))
                    premier_texte = premier_texte or (texte_brut(suite) if len(ligne) > 80 else "")
                    classe_ligne = ' class="case"' if case else ' class="blanc"' if not re.search(r"\w", ligne) else ""
                    # L'arobase d'une adresse de courriel est écrite en code, contre les robots.
                    lignes.append(f"        <p{classe_ligne}>{en_html(suite).replace('@', '&#64;')}</p>")
                continue
            lignes.append(f"        <figure{classe}>{folio}{image}</figure>")
            continue
        if bloc["t"] == "h2":
            base = identifiant(bloc["texte"]) or "partie"
            ident, n = base, 2
            while ident in identifiants:
                ident, n = f"{base}-{n}", n + 1
            identifiants.add(ident)
            folio = en_html(elements(bloc.get("jetons", [])))
            langue = ' lang="en"' if bloc.get("langue") else ""
            lignes.append(f'\n        <h2 id="{ident}"{langue}>{folio}{html.escape(propre_titre(bloc["texte"]), quote=False)}</h2>')
            continue
        suite = nettoyer(elements(bloc["jetons"]))
        if not texte_brut(suite).strip():
            report = [objet for c, objet in suite if c == OBJET and objet[0] == "page"]
            continue
        appels += [objet[1] for c, objet in suite if c == OBJET and objet[0] == "appel"]
        attributs = ""
        if bloc.get("reference"):
            attributs = ' class="reference"'
        elif entretien:
            m = re.match(plan.LOCUTEURS + r"\s*:", texte_brut(suite))
            if m:
                fin, vus = m.end(1), 0
                for i, (c, style) in enumerate(suite):
                    if c == OBJET:
                        continue
                    if vus < fin:
                        suite[i] = (c, "locuteur")
                    vus += 1
        if page["adresse"] == "remerciements" and any(b.get("langue") for b in page["blocs"][:page["blocs"].index(bloc)]):
            attributs += ' lang="en"'
        if not premier_texte and not bloc.get("reference"):
            premier_texte = texte_brut(suite)
        lignes.append(f"        <p{attributs}>{en_html(suite, liens=bool(bloc.get('reference')))}</p>")

    if fac_similes:
        lignes.append('\n        <p class="note">Dans le mémoire, ces pages sont des images ; le texte ci-dessus en est la transcription.</p>\n'
                      '        <details class="fac-simile">\n            <summary>Voir les pages du mémoire, en image</summary>\n'
                      + "\n".join(fac_similes) + "\n        </details>")
    bloc_notes = ""
    if appels:
        items = []
        for n in appels:
            suite = nettoyer(elements(notes[n]))
            items.append(f'            <li id="note-{n}" value="{n}">{en_html(suite, liens=True, renvois=renvois)} '
                         f'<a class="retour" href="#appel-{n}" aria-label="Retour au texte">↑</a></li>')
        bloc_notes = ('\n        <section class="notes" aria-labelledby="titre-notes">\n            <h2 id="titre-notes">Notes</h2>\n'
                      '            <ol>\n' + "\n".join(items) + "\n            </ol>\n        </section>\n")

    adresse = f"{SITE}/memoire/{page['adresse']}/"
    titre = propre_titre(page["titre"])
    reperes = (f"Page {page['debut']} du mémoire" if page["debut"] == page["fin"]
               else f"Pages {page['debut']} à {page['fin']} du mémoire")
    if page["adresse"] in plan.SANS_TEXTE:
        description = f"{page['nom']} : annexe du mémoire de Karl Forterre, {TITRE_MEMOIRE} (Université de Poitiers, 2023)."
    elif entretien:
        description = (f"{page['nom']}, transcrit en annexe du mémoire de Karl Forterre, {TITRE_MEMOIRE} "
                       f"(Université de Poitiers, 2023).")
    elif premier_texte:
        description = extrait(premier_texte)
    else:
        description = f"{page['nom']} du mémoire de Karl Forterre, {TITRE_MEMOIRE} (Université de Poitiers, 2023)."
    suite_nav = []
    if precedente:
        suite_nav.append(f'            <a class="precedent" href="/memoire/{precedente["adresse"]}/" rel="prev"><span>Précédent</span>{html.escape(precedente["nom"], quote=False)}</a>')
    suite_nav.append('            <a class="sommaire" href="/memoire/#sommaire"><span>Sommaire</span>Tous les chapitres</a>')
    if suivante:
        suite_nav.append(f'            <a class="suivant" href="/memoire/{suivante["adresse"]}/" rel="next"><span>Suivant</span>{html.escape(suivante["nom"], quote=False)}</a>')
    donnees = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "Chapter", "@id": adresse + "#chapitre", "name": titre, "url": adresse,
             "isPartOf": {"@id": f"{SITE}/memoire/#memoire"},
             "author": {"@type": "Person", "@id": f"{SITE}/#auteur", "name": "Karl Forterre", "url": f"{SITE}/"},
             "inLanguage": "fr-FR", "datePublished": "2023-06",
             "pageStart": str(page["debut"]), "pageEnd": str(page["fin"])},
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Karl Forterre", "item": f"{SITE}/"},
                {"@type": "ListItem", "position": 2, "name": TITRE_MEMOIRE, "item": f"{SITE}/memoire/"},
                {"@type": "ListItem", "position": 3, "name": page["nom"], "item": adresse}]},
        ],
    }
    return GABARIT.format(
        titre_onglet=html.escape(f"{page['nom']} — mémoire de Karl Forterre sur la médiation auctoriale", quote=False),
        titre_partage=html.escape(f"{page['nom']} — {TITRE_MEMOIRE}", quote=True),
        description=html.escape(description, quote=True),
        robots='    <meta name="robots" content="noindex, follow">\n' if page["adresse"] in plan.HORS_MOTEURS else "",
        adresse=adresse, site=SITE, surtitre=page["surtitre"], debut=page["debut"],
        titre=html.escape(titre, quote=False), reperes=reperes,
        donnees="\n".join("    " + l for l in json.dumps(donnees, ensure_ascii=False, indent=4).splitlines()),
        corps="\n".join(lignes), notes=bloc_notes, suite="\n".join(suite_nav),
        titre_memoire=TITRE_MEMOIRE, pdf=PDF_WEB)


def transcription(numero):
    """Lignes de la transcription d'une page du mémoire qui n'est qu'une image de texte."""
    fichier = Path(__file__).resolve().parent / "transcriptions" / f"p{numero}.txt"
    return [ligne.strip() for ligne in fichier.read_text(encoding="utf-8").splitlines() if ligne.strip()]


def propre_titre(texte):
    """Espaces insécables d'un titre : « lu grâce à son site ? »"""
    return re.sub(r" ([:;?!»])", INSECABLE + r"\1", re.sub(r"\s+", " ", texte).strip())


def extrait(texte, longueur=155):
    """Début du chapitre, pour la description de la page : ses premiers mots, tels quels."""
    texte = re.sub(r"\s+", " ", texte).strip()
    if len(texte) <= longueur:
        return texte
    coupe = texte[:longueur].rsplit(" ", 1)[0].rstrip(" ,;:" + INSECABLE)
    return coupe + "…"


def ecrire():
    blocs, notes = structure.lire_memoire()
    pages = repartir(blocs)
    doc = pymupdf.open(lecture.PDF)
    renvois = {}
    for page in pages:                                  # « p.130 » d'une note → page de l'annexe
        if page["surtitre"].startswith("Annexe"):
            renvois[page["debut"]] = f"/memoire/{page['adresse']}/"
    renvois[215] = "/memoire/annexe-site-realise-et-analyses/#p-215"
    for i, page in enumerate(pages):
        sortie = RACINE / "memoire" / page["adresse"] / "index.html"
        sortie.parent.mkdir(parents=True, exist_ok=True)
        sortie.write_text(page_html(doc, page, pages[i - 1] if i else None,
                                    pages[i + 1] if i + 1 < len(pages) else None, notes, renvois), encoding="utf-8")
        print(f"memoire/{page['adresse']}/ : pages {page['debut']} à {page['fin']}, {page['nom']}")
    return pages


if __name__ == "__main__":
    pages = ecrire()
    if "--controle" in sys.argv:
        import controle
        controle.controler(pages)
