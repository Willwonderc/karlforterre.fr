"""Lecture du PDF du mémoire, page par page : lignes du texte, des notes et des figures.

Le texte est lu tel quel dans livres/memoire-mediation-auctoriale-2023.pdf, avec PyMuPDF.
Rien n'y est corrigé. Seuls deux accidents de la mise en page du PDF sont réparés, décrits
plus bas : les lettres espacées par la justification (desserrer) et les signes de renvoi
restés d'un export (RESTES).
"""

import re
from pathlib import Path

import pymupdf

RACINE = Path(__file__).resolve().parent.parent.parent
PDF = RACINE / "livres" / "memoire-mediation-auctoriale-2023.pdf"

MARGE = 72          # bord gauche du texte courant
ALINEA = 115        # première ligne d'un paragraphe
BAS = 770           # au-delà : le numéro de la page
# Restes d'un export, imprimés dans la bibliographie et la sitographie du PDF : la flèche de
# retour d'une note (↩) et son lien vide, « [↩](about:blank#fnref12) ». Retirés.
RESTES = re.compile(r"\s*\[?↩\]?\s*(\(about:blank#fnref\d+\))?")


def style_de(span):
    """Nature d'un fragment d'après sa police : titre, figure, folio, note ou corps."""
    police, taille = span["font"], round(span["size"], 1)
    if police.startswith("SangBleu"):
        return "titre"
    if police.startswith("Calibri"):
        return "figure"
    if police.startswith("HelveticaNeue") and taille == 12:
        return "folio"
    return "corps"


def caracteres(page):
    """Tous les caractères de la page : (x0, y0, x1, y1, lettre, fragment)."""
    for bloc in page.get_text("rawdict")["blocks"]:
        if bloc["type"] != 0:
            continue
        for ligne in bloc["lines"]:
            for span in ligne["spans"]:
                for c in span["chars"]:
                    x0, y0, x1, y1 = c["bbox"]
                    yield {"x0": x0, "y0": y0, "x1": x1, "y1": y1, "c": c["c"], "span": span,
                           "haut": ligne["bbox"][1], "base": c["origin"][1]}


def filet_des_notes(page):
    """Hauteur du filet gris qui sépare le texte des notes de bas de page, ou None."""
    for dessin in page.get_drawings():
        r = dessin["rect"]
        if abs(r.x0 - MARGE) < 1 and 95 < r.width < 105 and r.height < 2 and r.y0 > 150:
            return r.y0
    return None


def lignes_visuelles(cars):
    """Regroupe les caractères en lignes (même hauteur à 4 points près), de gauche à droite."""
    lignes = []
    for c in sorted(cars, key=lambda c: (c["haut"], c["x0"])):
        for ligne in reversed(lignes[-3:]):
            if abs(ligne["haut"] - c["haut"]) <= 4:
                ligne["cars"].append(c)
                break
        else:
            lignes.append({"haut": c["haut"], "cars": [c]})
    for ligne in lignes:
        # Un appel de note garde ses chiffres ensemble, à la place de son premier chiffre.
        ligne["cars"].sort(key=lambda c: (c["span"]["chars"][0]["bbox"][0], c["x0"])
                           if round(c["span"]["size"], 1) <= 8.8 else (c["x0"], c["x0"]))
        ligne["haut"] = min(c["haut"] for c in ligne["cars"])
        ligne["x0"] = min(c["x0"] for c in ligne["cars"])
    return sorted(lignes, key=lambda l: l["haut"])


def nature(c):
    """Mise en forme d'un caractère du corps ou d'une note."""
    span = c["span"]
    police, taille = span["font"], round(span["size"], 1)
    if taille <= 8.8 and c["c"].isdigit():
        return "appel"                      # appel de note, en exposant
    if taille <= 8.8 and police.startswith("SuisseNeue") and span["flags"] & 1:
        return "exposant"                   # XIVe
    if "Italic" in police or "Oblique" in police:
        return "italique"
    if "Medium" in police:
        return "gras"
    return ""


def desserrer(cars):
    """Ligne dont la justification a espacé toutes les lettres (« p a r t i c i p a n t s »,
    ou une adresse web étirée sur toute la largeur) : les espaces lues dans le PDF n'y
    veulent plus rien dire. Elles sont refaites d'après les écarts entre les lettres, seuls
    les écarts nettement plus grands que les autres séparant deux mots."""
    lettres = [c for c in cars if c["c"].strip()]
    if len(lettres) < 6:
        return cars
    ecarts = sorted(b["x0"] - a["x1"] for a, b in zip(lettres, lettres[1:]))
    mediane = ecarts[len(ecarts) // 2]
    if mediane < 0.9:                   # ligne ordinaire : les lettres se touchent
        return cars
    resultat = []
    for a, b in zip(lettres, lettres[1:] + [None]):
        resultat.append(a)
        if b is not None and b["x0"] - a["x1"] > mediane + 4:
            resultat.append({**a, "c": " ", "x0": a["x1"], "x1": b["x0"]})
    return resultat


def morceaux(cars):
    """Suite de (mise en forme, texte) d'une ligne."""
    suite = []
    for c in desserrer(cars):
        n = nature(c)
        if suite and suite[-1][0] == n:
            suite[-1][1] += c["c"]
        else:
            suite.append([n, c["c"]])
    return suite


def lire_page(doc, numero):
    """Une page : ses lignes de corps, de titre et de note, et ses légendes de figure."""
    page = doc[numero - 1]
    filet = filet_des_notes(page)
    corps, notes, legendes = [], [], []
    for c in caracteres(page):
        s = style_de(c["span"])
        if s == "folio" and c["y0"] > BAS:
            continue
        if s == "figure" and numero != 3:
            legendes.append(c)
        elif filet is not None and c["y0"] > filet:
            notes.append(c)
        else:
            corps.append(c)
    return {"numero": numero, "page": page, "corps": lignes_visuelles(corps),
            "notes": lignes_visuelles(notes), "legendes": lignes_visuelles(legendes)}
