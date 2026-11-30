"""Du PDF au plan du mémoire : titres, paragraphes, notes et figures, dans l'ordre de lecture."""

import re
import unicodedata

import pymupdf

import lecture

PREMIERE, DERNIERE = 3, 223
SOMMAIRE = {5, 6, 7}        # pages du sommaire : refait à partir des titres
REFERENCES = ("Bibliographie", "Sitographie")   # une entrée par alinéa, sans retrait


def titre_de(ligne, numero):
    """(niveau, texte) si la ligne est un titre, sinon None. Les petites capitales du PDF
    (« DÉFINITIONS ») redeviennent des minuscules : seule la grande capitale est gardée."""
    cars = [c for c in ligne["cars"] if c["c"].strip()]
    en_titre = [c for c in cars if c["span"]["font"].startswith("SangBleu")
                or (numero == 3 and c["span"]["font"].startswith("Calibri"))]
    if not cars or len(en_titre) < 0.8 * len(cars):
        return None
    grand = max(round(c["span"]["size"], 1) for c in en_titre)
    petit = min(round(c["span"]["size"], 1) for c in en_titre)
    niveau = 1 if grand >= 12.9 or (grand == petit == 10.4) else 2
    seuil = 11.8 if niveau == 1 else 10.0
    texte = "".join(c["c"].lower() if round(c["span"]["size"], 1) <= seuil else c["c"] for c in ligne["cars"])
    return niveau, texte


def rectangles_des_figures(page_lue):
    """Zones occupées par les figures d'une page : images, tracés des graphiques et leurs
    légendes (en Calibri), réunis quand ils se touchent."""
    page = page_lue["page"]
    zones = []
    for bloc in page.get_text("dict")["blocks"]:
        if bloc["type"] == 1:
            zones.append(pymupdf.Rect(bloc["bbox"]))
    for dessin in page.get_drawings():
        r = dessin["rect"]
        blanc = dessin.get("fill") and min(dessin["fill"]) > 0.99 and dessin["type"] == "f"
        if r.width < 4 or r.height < 4 or r.width > 500 or blanc:
            continue
        zones.append(pymupdf.Rect(r))
    for ligne in page_lue["legendes"]:
        cars = [c for c in ligne["cars"] if c["c"].strip()]
        if cars:
            zones.append(pymupdf.Rect(min(c["x0"] for c in cars), min(c["y0"] for c in cars),
                                      max(c["x1"] for c in cars), max(c["y1"] for c in cars)))
    reunies = True
    while reunies:
        reunies = False
        for i in range(len(zones)):
            for j in range(i + 1, len(zones)):
                a, b = zones[i], zones[j]
                if (a + (-3, -3, 3, 3)).intersects(b):
                    zones[i] = a | b
                    del zones[j]
                    reunies = True
                    break
            if reunies:
                break
    return sorted((z for z in zones if z.width > 40 and z.height > 40), key=lambda z: z.y0)


def lire_memoire():
    """Rend (blocs, notes). Un bloc : {"t": "h1"|"h2"|"p"|"fig", …} ; un paragraphe porte
    ses « jetons » : ("", texte), ("italique", texte), ("appel", n), ("exposant", texte),
    ("page", n). notes : {numéro: jetons}."""
    doc = pymupdf.open(lecture.PDF)
    blocs, notes = [], {}
    courant = None          # paragraphe en cours
    derniere_note = None
    en_attente = []         # figures à poser après le paragraphe en cours
    references = False

    def fermer():
        nonlocal courant
        courant = None
        while en_attente:
            blocs.append(en_attente.pop(0))

    for numero in range(PREMIERE, DERNIERE + 1):
        if numero in SOMMAIRE:
            continue
        lue = lecture.lire_page(doc, numero)
        figures = [{"t": "fig", "page": numero, "rect": r, "rang": i + 1,
                    "legende": legende_de(lue, r)} for i, r in enumerate(rectangles_des_figures(lue))]
        page_marquee = False
        precedente = None

        def marque():
            nonlocal page_marquee
            if page_marquee:
                return []
            page_marquee = True
            return [("page", numero)]

        for ligne in lue["corps"]:
            if not "".join(c["c"] for c in ligne["cars"]).strip():
                continue
            if any(f["rect"].contains(pymupdf.Point(ligne["cars"][0]["x0"] + 1, ligne["haut"] + 4)) for f in figures):
                continue                                    # texte pris dans une figure
            titre = titre_de(ligne, numero)
            debut = titre or courant is None or ligne["x0"] >= lecture.ALINEA - 5
            if references and not titre and precedente is not None:
                debut = ligne["haut"] - precedente > 28
            elif references and not titre and courant is not None:
                debut = courant.get("complet", False)       # haut de page : entrée finie ?
            while figures and figures[0]["rect"].y0 - 8 <= ligne["haut"]:
                figure = figures.pop(0)
                if debut:
                    fermer()
                    figure["jetons"] = marque()
                    blocs.append(figure)
                else:
                    en_attente.append(figure)
            if titre:
                fermer()
                niveau, texte = titre
                dernier = blocs[-1] if blocs else None
                if dernier and dernier["t"] == f"h{niveau}" and dernier["page"] == numero and ligne["haut"] - dernier["haut"] < 30:
                    dernier["texte"] += " " + texte.strip()
                    dernier["haut"] = ligne["haut"]
                else:
                    blocs.append({"t": f"h{niveau}", "texte": texte.strip(), "page": numero,
                                  "haut": ligne["haut"], "jetons": marque()})
                    if niveau == 1:
                        references = propre(texte).capitalize() in REFERENCES
                precedente = None
                continue
            jetons = [tuple(m) for m in lecture.morceaux(ligne["cars"])]
            if debut:
                fermer()
                courant = {"t": "p", "page": numero, "jetons": marque(), "reference": references}
                blocs.append(courant)
            else:
                courant["jetons"] += marque()
            coudre(courant["jetons"], jetons)
            ligne_lue = "".join(t for _, t in jetons)
            courant["complet"] = "↩" in ligne_lue or "about:blank" in ligne_lue
            precedente = ligne["haut"]
        for figure in figures:                               # figures sous le texte
            if courant is None:
                figure["jetons"] = marque()
                blocs.append(figure)
            else:
                en_attente.append(figure)
        for ligne in lue["notes"]:
            jetons = [tuple(m) for m in lecture.morceaux(ligne["cars"])]
            if not "".join(t for _, t in jetons).strip():
                continue
            if jetons[0][0] == "appel":
                derniere_note = int(jetons[0][1])
                notes[derniere_note] = []
                PAGES_DES_NOTES[derniere_note] = numero
                jetons = jetons[1:]
            coudre(notes[derniere_note], jetons)
    fermer()
    for bloc in blocs:
        if bloc["t"] not in ("h1", "h2"):
            continue
        bloc["texte"] = unicodedata.normalize("NFC", bloc["texte"])     # « e » + accent → « é »
        if not any(c.isupper() for c in bloc["texte"]):     # tout en petites capitales
            bloc["texte"] = bloc["texte"][:1].upper() + bloc["texte"][1:]
    return blocs, notes


def propre(texte):
    return re.sub(r"\s+", " ", texte).strip()


def legende_de(lue, rect):
    """Texte des légendes (Calibri) d'une figure, ligne par ligne."""
    lignes = []
    for ligne in lue["legendes"]:
        cars = [c for c in ligne["cars"] if rect.contains(pymupdf.Point(c["x0"] + 0.5, c["y0"] + 0.5))]
        texte = propre("".join(c["c"] for c in cars))
        if texte:
            lignes.append(texte)
    return lignes


URL_EN_COURS = re.compile(r"(https?://\S*|www\.\S*|\S+\.(net|fr|com|org)/\S*)$")


def coudre(jetons, suite):
    """Ajoute une ligne à un paragraphe. Une espace est remise entre deux mots que la fin de
    ligne séparait ; pas après un trait d'union ni au milieu d'une adresse web."""
    texte = "".join(t for s, t in jetons if s in ("", "italique", "gras"))
    debut = "".join(t for s, t in suite if s in ("", "italique", "gras"))[:1]
    if texte and not texte[-1].isspace() and debut and not debut.isspace():
        if not (texte.endswith("-") or URL_EN_COURS.search(texte[-200:])) and (debut.isalnum() or debut in "«(\"“"):
            jetons.append(("", " "))
    jetons.extend(suite)


PAGES_DES_NOTES = {}     # numéro de la note → page du PDF où elle est imprimée
