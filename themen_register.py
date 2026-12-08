"""Zentrales Themenregister.

Hier – und nur hier – sind die Themen eingetragen. Themenübersicht und
Navigation werden aus diesem Dictionary erzeugt.

Weiteres Thema ergänzen:
1. Neues Modul im Ordner themen anlegen (gleicher Aufbau wie die anderen).
2. Hier eine Zeile ergänzen: "kurzname": "themen.modulname".
"""

import importlib

THEMEN = {
    "kragtraeger": "themen.kragtraeger",
    "fachwerk": "themen.fachwerk",
    "biegung": "themen.biegung",
}

HAUPTTHEMA = "kragtraeger"


def lade_thema(kurzname):
    """Gibt das Modul zum Kurznamen zurück oder None."""
    if kurzname not in THEMEN:
        return None
    return importlib.import_module(THEMEN[kurzname])


def alle_themen():
    """Liste von (Kurzname, Modul) in der Reihenfolge des Registers."""
    return [(k, lade_thema(k)) for k in THEMEN]
