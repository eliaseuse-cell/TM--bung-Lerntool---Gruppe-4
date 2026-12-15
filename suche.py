"""Einfache Suche über Themen, Begriffe, FAQ und Hilfeseiten (ohne Oberflächencode).

Jeder Treffer ist ein Dictionary mit titel, text, art, ziel (Name der Flask-Route),
args (Parameter der Route) und anker (Sprungmarke auf der Seite oder "").
"""

import inhalte
from sprachen import uebersetze
from themen_register import alle_themen

SEITEN = [
    ("Themenübersicht", "Alle Themen auf einen Blick", "uebersicht", {}, ""),
    ("Anleitung zur Bedienung", "Schritt für Schritt erklärt, wie das Tool funktioniert", "hilfe", {}, "anleitung"),
    ("Häufig gestellte Fragen (FAQ)", "Antworten auf typische Fragen", "hilfe", {}, "faq"),
    ("Wissens-Check / Einstufung", "Kurzer Test, welches Übungsniveau passt", "einstufung", {}, ""),
    ("Feedback geben", "Fehler melden, Ideen vorschlagen", "feedback", {}, ""),
    ("Meine Projekte", "Gespeicherte Eingaben öffnen, umbenennen, löschen", "projekte", {}, ""),
    ("Übungsaufgabe Kragträger", "Zufallsaufgaben mit Schwierigkeitslevel üben", "uebung",
     {"kurzname": "kragtraeger"}, ""),
    ("Übungsaufgabe Ebenes Fachwerk", "Stabkräfte üben, mit Skizze und Lösung Knoten für Knoten", "uebung",
     {"kurzname": "fachwerk"}, ""),
    ("Übungsaufgabe Biegespannung und Durchbiegung", "Widerstandsmoment, Biegespannung und Durchbiegung üben",
     "uebung", {"kurzname": "biegung"}, ""),
]


def _normal(text):
    """Kleinbuchstaben; die englische Übersetzung wird mit durchsucht."""
    text = text or ""
    englisch = uebersetze(text, "en")
    if englisch != text:
        text += " " + englisch
    return text.lower().replace("_", " ")


def _alle_eintraege():
    eintraege = []
    for kurz, modul in alle_themen():
        eintraege.append({"titel": modul.TITEL, "text": modul.KURZ, "art": "Thema",
                          "ziel": "thema", "args": {"kurzname": kurz}, "anker": ""})
        for begriff, erklaerung in getattr(modul, "ERKLAERUNG", []):
            eintraege.append({"titel": f"{begriff} ({modul.TITEL})", "text": erklaerung, "art": "Begriff",
                              "ziel": "thema", "args": {"kurzname": kurz}, "anker": "begriffe"})
    for frage, antwort in inhalte.FAQ:
        eintraege.append({"titel": frage, "text": antwort, "art": "FAQ",
                          "ziel": "hilfe", "args": {}, "anker": "faq"})
    for titel, text in inhalte.ANLEITUNG:
        eintraege.append({"titel": f"Anleitung: {titel}", "text": text, "art": "Anleitung",
                          "ziel": "hilfe", "args": {}, "anker": "anleitung"})
    for titel, text, ziel, args, anker in SEITEN:
        eintraege.append({"titel": titel, "text": text, "art": "Seite",
                          "ziel": ziel, "args": args, "anker": anker})
    return eintraege


def suche(anfrage, hoechstens=20):
    """Gibt die passenden Einträge zurück, die besten zuerst.
    Ein Treffer im Titel zählt mehr als ein Treffer im Text."""
    woerter = [w for w in _normal(anfrage).split() if len(w) >= 2]
    if not woerter:
        return []
    treffer = []
    for e in _alle_eintraege():
        titel, text = _normal(e["titel"]), _normal(e["text"])
        punkte = 0
        for w in woerter:
            if w in titel:
                punkte += 3
            elif w in text:
                punkte += 1
            else:
                punkte = 0
                break
        if punkte:
            treffer.append((punkte, e))
    treffer.sort(key=lambda t: -t[0])
    return [e for _, e in treffer[:hoechstens]]
