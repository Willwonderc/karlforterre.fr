"""Contrôle : le texte des pages web, page du mémoire par page du mémoire, comparé à une
seconde lecture du PDF, faite par un autre programme (pdftotext, de Poppler)."""

import difflib
import re
import subprocess
from html.parser import HTMLParser

import lecture
import plan
import structure

MOT = re.compile(r"\w+")
PAGES_A_FIGURES = {p for p, _ in plan.FIGURES}


class Lecteur(HTMLParser):
    """Rend, pour une page web, {page du mémoire: texte} et {numéro de note: texte}."""

    def __init__(self, debut):
        super().__init__(convert_charrefs=True)
        self.page, self.corps, self.notes = debut, {}, {}
        self.dans, self.note, self.saut, self.pile = False, None, 0, []

    def handle_starttag(self, balise, attributs):
        a = dict(attributs)
        self.pile.append(balise)
        if balise == "h1":
            self.dans = True
        if balise == "nav" or (balise == "p" and a.get("class") in ("note", "reperes")):
            self.saut += 1
        if balise == "section" and a.get("class") == "notes":
            self.dans = False
        if balise == "li" and a.get("id", "").startswith("note-"):
            self.note = int(a["id"][5:])
            self.notes[self.note] = ""
        if a.get("class") == "folio":
            self.page = int(a["data-page"])
        if balise == "a" and a.get("class") == "retour":
            self.saut += 1
        if balise in ("p", "h2", "figure", "li") and self.dans and not self.saut:
            self.corps[self.page] = self.corps.get(self.page, "") + " "

    def handle_endtag(self, balise):
        if balise == "main":
            self.dans = False
        if balise == "nav" or (balise == "p" and self.saut and self.pile.count("p") == 1 and self.note is None) \
                or (balise == "a" and self.saut and self.note is not None):
            self.saut = max(0, self.saut - 1)
        if balise == "li":
            self.note = None
        if balise in self.pile:
            while self.pile.pop() != balise:
                pass

    def handle_data(self, texte):
        if self.saut:
            return
        if self.note is not None:
            self.notes[self.note] += texte
        elif self.dans:
            self.corps[self.page] = self.corps.get(self.page, "") + texte


def mots(texte):
    return [m.casefold() for m in MOT.findall(texte.replace("’", "'"))]


def controler(pages):
    par_page = {}
    for page in pages:
        lecteur = Lecteur(page["debut"])
        lecteur.feed((lecture.RACINE / "memoire" / page["adresse"] / "index.html").read_text(encoding="utf-8"))
        for n, texte in lecteur.corps.items():
            par_page.setdefault(n, []).append(texte)
        for n, texte in lecteur.notes.items():
            par_page.setdefault(structure.PAGES_DES_NOTES[n], []).append(f" {n} {texte}")
    ecarts = 0
    transcrites = {n for page in pages if page["adresse"] in plan.TRANSCRITES
                   for n in range(page["debut"], page["fin"] + 1)}
    for numero in range(structure.PREMIERE, structure.DERNIERE + 1):
        if numero in structure.SOMMAIRE or numero in transcrites:
            continue                                    # images de texte : rien à comparer
        brut = subprocess.run(["pdftotext", "-f", str(numero), "-l", str(numero), str(lecture.PDF), "-"],
                              capture_output=True, text=True).stdout
        brut = re.sub(r"\[?↩\]?\s*(\(about:blank#fnref\d+\))?", " ", brut)
        attendu = mots(brut)
        if attendu and attendu[-1] == str(numero):
            attendu.pop()                               # le numéro de la page
        obtenu = mots(" ".join(par_page.get(numero, [])))
        if attendu == obtenu:
            continue
        if numero in PAGES_A_FIGURES:                   # légendes des graphiques mêlées au texte
            import collections
            manque = collections.Counter(attendu) - collections.Counter(obtenu)
            trop = collections.Counter(obtenu) - collections.Counter(attendu)
            print(f"p. {numero} (figures) : en plus dans pdftotext {dict(manque)} ; en plus dans la page web {dict(trop)}")
            continue
        for operation, a0, a1, b0, b1 in difflib.SequenceMatcher(None, attendu, obtenu, autojunk=False).get_opcodes():
            if operation == "equal":
                continue
            a, b = " ".join(attendu[a0:a1]), " ".join(obtenu[b0:b1])
            if a.replace(" ", "") == b.replace(" ", "") and len(a) > 1.7 * len(a.replace(" ", "")):
                continue                                # lettres espacées, lues une à une par pdftotext
            ecarts += 1
            print(f"p. {numero} : pdftotext « {a[:90]} » / page web « {b[:90]} »")
    print(f"{ecarts} écart(s).")
    return ecarts
