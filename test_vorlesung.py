"""Rechnet jedes Beispiel aus den Vorlesungsfolien nach und vergleicht mit dem Ergebnis der Folie.

Start:  python -m unittest test_vorlesung.py -v
"""

import unittest

import app as webapp
from eingabe import pruefe_alles
from themen import fachwerk
from themen_register import lade_thema
from vorlesung import BEISPIELE, beispiele_fuer


def rechne(beispiel):
    """Rechnet ein Beispiel mit denselben Texten, die auch im Formular stehen würden."""
    modul = lade_thema(beispiel["thema"])
    formular = {f["name"]: f["standard"] for f in modul.EINGABEN}
    formular.update(beispiel["werte"])
    werte, fehler = pruefe_alles(modul, formular)
    if fehler:
        raise ValueError(fehler[0])
    ergebnis = modul.ermittle_ergebnis_bd1(werte)
    modul.ermittle_rechenweg(werte)  # muss ohne Fehler durchlaufen
    return ergebnis


class TestVorlesungsbeispiele(unittest.TestCase):
    """Für jedes Beispiel wird unten automatisch ein eigener Test angelegt."""

    def pruefe(self, beispiel):
        if "meldung" in beispiel:  # Gegenbeispiel: das Tool muss den Fehler erkennen
            with self.assertRaisesRegex(ValueError, beispiel["meldung"]):
                rechne(beispiel)
            return
        ergebnis = rechne(beispiel)
        for name, soll in beispiel["soll"].items():
            ist = ergebnis["stabkraefte"][name] if "–" in name else ergebnis[name]
            # Die Folien runden auf drei Stellen
            self.assertLessEqual(abs(ist - soll), 0.005 * abs(soll) + 0.001, f"{name}: Tool {ist}, Folie {soll}")


def _test_fuer(beispiel):
    return lambda self: self.pruefe(beispiel)


for _nr, _beispiel in enumerate(BEISPIELE, 1):
    _test = _test_fuer(_beispiel)
    _test.__doc__ = f"{_beispiel['titel']} ({_beispiel['folie']})"
    setattr(TestVorlesungsbeispiele, f"test_{_nr:02d}_{_beispiel['thema']}", _test)


class TestVorlesungImRechner(unittest.TestCase):
    def test_beispiele_per_klick(self):
        webapp.app.config["TESTING"] = True
        client = webapp.app.test_client()
        for thema in ("kragtraeger", "fachwerk", "biegung"):
            for b in beispiele_fuer(thema):
                seite = client.get(f"/thema/{thema}", query_string={**b["werte"], "beispiel": b["nr"]}).get_data(as_text=True)
                self.assertIn("vorlesung-ergebnis", seite, b["titel"])
                self.assertIn(b["meldung"] if "meldung" in b else 'class="werte"', seite, b["titel"])

    def test_eigenes_fachwerk_meldet_eingabefehler(self):
        gut = {"typ": "frei", "knoten": "A 0 0; B 4 0; C 2 2", "staebe": "A-B; A-C; B-C", "lager": "A fest; B los", "lasten": ""}
        self.assertEqual(fachwerk.pruefe_werte(gut), [])
        for feld, text in [("knoten", "A 0; B 4 0; C 2 2"), ("knoten", "A 0 0; A 4 0; C 2 2"), ("staebe", "A-B; A-X; B-C"),
                           ("staebe", "A-B; A-C"), ("lager", "A fest; B fest"), ("lager", "A klebt; B los"), ("lasten", "Z 0 1")]:
            self.assertTrue(fachwerk.pruefe_werte({**gut, feld: text}), f"{feld}: {text}")


if __name__ == "__main__":
    unittest.main()
