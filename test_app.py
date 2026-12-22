"""Tests der Weboberfläche (braucht Flask, aber keinen Browser).

Start:  python -m unittest test_app.py -v
"""

import os
import random
import tempfile
import unittest

import app as webapp
import inhalte
from sprachen import EN, uebersetze
from suche import suche
from themen import kragtraeger
from vorlesung import BEISPIELE


class TestSeiten(unittest.TestCase):
    def setUp(self):
        webapp.app.config["TESTING"] = True
        self.client = webapp.app.test_client()

    def test_alle_seiten_laden(self):
        for url in ["/", "/themen", "/hilfe", "/einstufung", "/feedback", "/suche?q=querkraft",
                    "/thema/kragtraeger", "/thema/fachwerk", "/thema/biegung", "/thema/kragtraeger/uebung",
                    "/thema/fachwerk/uebung", "/thema/biegung/uebung", "/thema/fachwerk/uebung?niveau=schwer",
                    "/projekte"]:
            self.assertEqual(self.client.get(url).status_code, 200, url)
        self.assertEqual(self.client.get("/thema/gibtsnicht").status_code, 404)

    def test_musterbeispiele_rechnen_ohne_fehler(self):
        for b in inhalte.MUSTERBEISPIELE:
            seite = self.client.get(f"/thema/{b['thema']}", query_string=b["werte"]).get_data(as_text=True)
            self.assertIn('class="werte"', seite, b["titel"])
            self.assertNotIn("meldung fehler", seite, b["titel"])

    def test_live_aktualisierung(self):
        daten = {f["name"]: f["standard"] for f in kragtraeger.EINGABEN}
        antwort = self.client.post("/thema/kragtraeger", data=daten, headers={"X-Live": "1"}).get_json()
        self.assertIn("20,00", antwort["ergebnis"])  # A_v = 10 + 5·2
        self.assertIn("Rechenweg", antwort["rechenweg"])
        daten["L"] = "abc"
        antwort = self.client.post("/thema/kragtraeger", data=daten, headers={"X-Live": "1"}).get_json()
        self.assertEqual(antwort["fehlerfelder"], ["L"])

    def test_suche(self):
        self.assertTrue(any(t["art"] == "Begriff" for t in suche("Querkraft")))
        self.assertTrue(any(t["ziel"] == "hilfe" for t in suche("pdf")))
        self.assertEqual(suche("xyzxyz"), [])

    def test_einstufung(self):
        richtig = {f"frage{i}": str(r) for i, (_, _, r) in enumerate(inhalte.EINSTUFUNG)}
        seite = self.client.post("/einstufung", data=dict(richtig, zweck="klausur")).get_data(as_text=True)
        self.assertIn("Schwer", seite)

    def test_feedback_wird_gespeichert(self):
        with tempfile.TemporaryDirectory() as ordner:
            alt = webapp.FEEDBACK_DATEI
            webapp.FEEDBACK_DATEI = os.path.join(ordner, "feedback.csv")
            try:
                leer = self.client.post("/feedback", data={"seite": "allgemein", "text": ""})
                self.assertIn("Bewertung", leer.get_data(as_text=True))
                ok = self.client.post("/feedback", data={"seite": "kragtraeger", "bewertung": "5", "text": "Super Tool"})
                self.assertIn("Danke", ok.get_data(as_text=True))
                with open(webapp.FEEDBACK_DATEI, encoding="utf-8") as datei:
                    self.assertIn("Super Tool", datei.read())
            finally:
                webapp.FEEDBACK_DATEI = alt

    def test_lernfortschritt_zaehlt_nur_einmal(self):
        """Eine richtig gelöste Aufgabe wird für den Lernstand genau einmal markiert."""
        self.client.get("/thema/kragtraeger/uebung?niveau=leicht")
        with self.client.session_transaction() as sitzung:
            loesung = sitzung["aufgabe"]["loesung"]
        erste = self.client.post("/thema/kragtraeger/uebung", data={"antwort": str(loesung), "pruefen": "1"})
        self.assertIn('data-gezaehlt="leicht"', erste.get_data(as_text=True))
        zweite = self.client.post("/thema/kragtraeger/uebung", data={"antwort": str(loesung), "pruefen": "1"})
        self.assertNotIn("data-gezaehlt", zweite.get_data(as_text=True))
        self.assertIn("data-geuebt", zweite.get_data(as_text=True))


class TestSprache(unittest.TestCase):
    def setUp(self):
        webapp.app.config["TESTING"] = True
        self.client = webapp.app.test_client()

    def test_umschalten_auf_englisch(self):
        self.client.get("/sprache/en")
        seite = self.client.get("/thema/kragtraeger?L=4&F=10&a=4&q=5&x1=0&x2=2&M0=0&xm=4").get_data(as_text=True)
        self.assertIn("Cantilever beam", seite)
        self.assertIn("Vertical fixed-end force", seite)
        self.assertIn('lang="en"', seite)
        self.client.get("/sprache/de")
        self.assertIn("Kragträger", self.client.get("/thema/kragtraeger").get_data(as_text=True))

    def test_alle_festen_texte_uebersetzt(self):
        """Jeder Text in t("...") der Vorlagen und alle Texte der Themen haben eine Übersetzung."""
        import re
        from themen_register import alle_themen
        texte = []
        ordner = os.path.join(os.path.dirname(__file__), "templates")
        for name in os.listdir(ordner):
            with open(os.path.join(ordner, name), encoding="utf-8") as datei:
                texte += re.findall(r"""t\((?:"([^"]+)"|'([^']+)')\)""", datei.read())
        texte = [a or b for a, b in texte]
        for kurzname, modul in alle_themen():
            texte += [modul.TITEL, modul.KURZ]
            for feld in modul.EINGABEN:
                texte.append(feld["label"])
                texte += [o[1] for o in feld.get("optionen", [])]
            for begriff, text in modul.ERKLAERUNG:
                texte += [begriff, text]
            texte += [text for _, _, text in modul.NIVEAUS]
            standard = {f["name"]: f["standard"] for f in modul.EINGABEN}
            # Standardwerte und alle Vorlesungsbeispiele, damit auch der erweiterte Umfang geprüft wird
            for beispiel in [{}] + [b["werte"] for b in BEISPIELE if b["thema"] == kurzname and "meldung" not in b]:
                werte, _ = webapp.pruefe_alles(modul, {**standard, **beispiel})
                texte += [z[0] for z in modul.ermittle_ergebnis_bd1(werte)["tabelle"]]
                texte += [s["titel"] for s in modul.ermittle_rechenweg(werte)]
        for b in BEISPIELE:
            texte += [b["titel"], b["folie"], b.get("hinweis", b["titel"])]
        for gruppe in (inhalte.FAQ, inhalte.ANLEITUNG):
            for a, b in gruppe:
                texte += [a, b]
        fehlend = sorted({x for x in texte if uebersetze(x, "en") == x and x not in EN})
        self.assertEqual(fehlend, [])

    def test_aufgabentext_englisch(self):
        for s in range(10):
            u = kragtraeger.erzeuge_uebung(random.Random(s), "schwer")
            en = uebersetze(u["text"], "en")
            self.assertNotIn("Kragträger", en)
            self.assertNotIn("wirkt", en)


class TestNiveaus(unittest.TestCase):
    def test_alle_niveaus_loesbar(self):
        for niveau, _, _ in kragtraeger.NIVEAUS:
            for s in range(30):
                u = kragtraeger.erzeuge_uebung(random.Random(s), niveau)
                self.assertGreater(u["loesung"], 0)
                self.assertEqual(u["niveau"], niveau)
                self.assertFalse(kragtraeger.pruefe_werte(u["werte"]))

    def test_leicht_nur_einzellast_am_ende(self):
        u = kragtraeger.erzeuge_uebung(random.Random(1), "leicht")
        self.assertEqual(u["werte"]["a"], u["werte"]["L"])
        self.assertEqual(u["werte"]["q"], 0)


if __name__ == "__main__":
    unittest.main()
