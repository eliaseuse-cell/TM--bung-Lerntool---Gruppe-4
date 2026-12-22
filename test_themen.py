"""Testfälle zur Validierung (läuft ohne Oberfläche).

Start:  python -m unittest test_themen.py -v

Je Thema: Handrechnung (Anlage der Dokumentation) und ein Lehrbuch-/Vorlesungsbeispiel.
Die Soll-Werte der Lehrbuchbeispiele bitte mit eurer Quelle abgleichen und die Quelle
im Kommentar eintragen.
"""

import unittest

from eingabe import lies_formular, lies_zahl
from themen import biegung, fachwerk, kragtraeger

TOL = 1e-6


def krag(**k):
    werte = {"L": 4.0, "F": 0.0, "a": 4.0, "q": 0.0, "x1": 0.0, "x2": 0.0, "M0": 0.0, "xm": 4.0}
    werte.update(k)
    return werte


class TestKragtraeger(unittest.TestCase):
    def test_handrechnung_einzellast_und_streckenlast(self):
        # Handrechnung: L = 4 m, F = 10 kN bei a = 4 m, q = 5 kN/m von 0 bis 2 m
        # A_v = 10 + 5·2 = 20 kN;  M_A = 10·4 + 10·1 = 50 kNm
        e = kragtraeger.ermittle_ergebnis_bd1(krag(F=10, q=5, x1=0, x2=2))
        self.assertAlmostEqual(e["A_v"], 20.0, delta=TOL)
        self.assertAlmostEqual(e["M_A"], 50.0, delta=TOL)
        self.assertAlmostEqual(e["M_max"], -50.0, delta=TOL)
        self.assertAlmostEqual(e["x_max"], 0.0, delta=TOL)

    def test_lehrbuch_streckenlast_ganze_laenge(self):
        # Standardfall Kragträger mit q über die ganze Länge: A = q·L, M_A = q·L²/2
        # (z. B. Gross et al., TM 1, Kapitel Balken; Schneider Bautabellen)
        e = kragtraeger.ermittle_ergebnis_bd1(krag(q=6, x1=0, x2=4))
        self.assertAlmostEqual(e["A_v"], 24.0, delta=TOL)
        self.assertAlmostEqual(e["M_A"], 48.0, delta=TOL)
        self.assertAlmostEqual(kragtraeger.biegemoment(2.0, krag(q=6, x1=0, x2=4)), -12.0, delta=TOL)

    def test_vorlesung_streckenlast(self):
        # Vorlesung Volz, TM 1, Kap. 3.2 „Statisch bestimmte Lagerung“, Beispiel 3:
        # Kragträger mit q = 2 kN/m über l = 5 m → A_y = q·l = 10 kN, M_A = −q·l²/2 = −25 kNm
        # (Folie: M_A im Uhrzeigersinn positiv angesetzt, im Tool gegen den Uhrzeigersinn → +25 kNm)
        w = krag(L=5, a=5, xm=5, q=2, x1=0, x2=5)
        e = kragtraeger.ermittle_ergebnis_bd1(w)
        self.assertAlmostEqual(e["A_v"], 10.0, delta=TOL)
        self.assertAlmostEqual(e["M_A"], 25.0, delta=TOL)

    def test_vorlesung_einzellast_am_ende(self):
        # Vorlesung Volz, TM 1, Folie 5-34: Kragträger mit Einzellast F am freien Ende
        # A_y = F, Moment an der Einspannung M = −F·l; eingesetzt F = 10 kN, l = 4 m
        w = krag(F=10, a=4)
        e = kragtraeger.ermittle_ergebnis_bd1(w)
        self.assertAlmostEqual(e["A_v"], 10.0, delta=TOL)
        self.assertAlmostEqual(kragtraeger.biegemoment(0.0, w), -40.0, delta=TOL)

    def test_einzelmoment(self):
        # Linksdrehendes Moment M0 = 10 kNm am Ende: M(x) = +10 kNm überall, M_A = −10 kNm
        w = krag(M0=10, xm=4)
        e = kragtraeger.ermittle_ergebnis_bd1(w)
        self.assertAlmostEqual(e["A_v"], 0.0, delta=TOL)
        self.assertAlmostEqual(e["M_A"], -10.0, delta=TOL)
        self.assertAlmostEqual(kragtraeger.biegemoment(1.0, w), 10.0, delta=TOL)

    def test_querkraftsprung(self):
        w = krag(F=10, a=2)
        self.assertAlmostEqual(kragtraeger.querkraft(1.9, w), 10.0)
        self.assertAlmostEqual(kragtraeger.querkraft(2.1, w), 0.0)

    def test_eingabepruefung(self):
        self.assertTrue(kragtraeger.pruefe_werte(krag(a=5)))
        self.assertTrue(kragtraeger.pruefe_werte(krag(q=5, x1=3, x2=2)))
        self.assertFalse(kragtraeger.pruefe_werte(krag(F=10)))

    def test_uebung(self):
        import random
        for s in range(20):
            u = kragtraeger.erzeuge_uebung(random.Random(s))
            self.assertGreater(u["loesung"], 0)
            self.assertTrue(kragtraeger.pruefe_antwort(u["loesung"] * 1.01, u["loesung"]))
            self.assertFalse(kragtraeger.pruefe_antwort(u["loesung"] * 1.10, u["loesung"]))


def fw(**k):
    werte = {"typ": "parallel", "n": 4, "a": 2.0, "h": 2.0, "F": 10.0, "k": 1, "Fx": 0.0, "Fz": 0.0}
    werte.update(k)
    return werte


class TestFachwerk(unittest.TestCase):
    def test_handrechnung_dreiecksbinder(self):
        # Dreiecksbinder n = 2, a = 2 m, h = 2 m, F = 10 kN am First O1
        # A_z = B_z = 5 kN; Knoten U0: S(U0–O1)·sin45° + 5 = 0 ⇒ S = −7,071 kN (Druck)
        # S(U0–U1) = +5 kN (Zug); Pfosten U1–O1 ist Nullstab
        e = fachwerk.ermittle_ergebnis_bd1(fw(typ="dreieck", n=2))
        self.assertAlmostEqual(e["A_z"], 5.0, delta=TOL)
        self.assertAlmostEqual(e["B_z"], 5.0, delta=TOL)
        self.assertAlmostEqual(e["stabkraefte"]["U0–O1"], -7.0710678, delta=1e-5)
        self.assertAlmostEqual(e["stabkraefte"]["U0–U1"], 5.0, delta=TOL)
        self.assertEqual(e["art"]["U1–O1"], "Nullstab")

    def test_parallel_symmetrie_und_gleichgewicht(self):
        # Parallelträger n = 4, a = h = 2 m, 10 kN an jedem der 5 Obergurtknoten
        e = fachwerk.ermittle_ergebnis_bd1(fw())
        self.assertAlmostEqual(e["A_z"], 25.0, delta=TOL)
        self.assertAlmostEqual(e["B_z"], 25.0, delta=TOL)
        s = e["stabkraefte"]
        # Knoten U0: nur Endpfosten (senkrecht) und Untergurt (waagerecht) ⇒ S(U0–O0) = −A_z = −25 kN
        self.assertAlmostEqual(s["U0–O0"], -25.0, delta=TOL)
        # Untergurt am Auflager ist Nullstab (keine horizontale Kraft)
        self.assertEqual(e["art"]["U0–U1"], "Nullstab")
        # Kontrolle mit Ritterschnitt im 2. Feld, Momente um U2 (x = 4 m):
        # S(O1–O2) = −(25·4 − 10·4 − 10·2)/2 = −20 kN
        self.assertAlmostEqual(s["O1–O2"], -20.0, delta=TOL)
        # Ritterschnitt im 3. Feld, Momente um O3 (x = 6 m):
        # S(U2–U3) = (25·6 − 10·6 − 10·4 − 10·2)/2 = 15 kN
        self.assertAlmostEqual(s["U2–U3"], 15.0, delta=TOL)
        # Symmetrie
        self.assertAlmostEqual(s["O0–U1"], s["U3–O4"], delta=TOL)

    def test_eingabepruefung(self):
        self.assertTrue(fachwerk.pruefe_werte(fw(typ="dreieck", n=3)))
        self.assertTrue(fachwerk.pruefe_werte(fw(k=9)))


def bg(**k):
    werte = {"system": "einfeld", "lastfall": "einzellast", "L": 4.0, "F": 10.0, "a": 2.0,
             "q": 5.0, "b": 10.0, "h": 20.0, "E": 11000.0}
    werte.update(k)
    return werte


class TestBiegung(unittest.TestCase):
    def test_handrechnung_einfeld_einzellast_mitte(self):
        # M = F·L/4 = 10 kNm; W = 10·20²/6 = 666,7 cm³; σ = 15,0 N/mm²
        # w = F·L³/(48·E·I) = 10000·4000³/(48·11000·6,667·10⁷) = 18,18 mm
        e = biegung.ermittle_ergebnis_bd1(bg())
        self.assertAlmostEqual(e["M_max"], 10.0, delta=TOL)
        self.assertAlmostEqual(e["sigma_max"], 15.0, delta=1e-6)
        self.assertAlmostEqual(e["w_max"], 18.1818, delta=1e-3)

    def test_lehrbuch_kragtraeger_streckenlast(self):
        # Kragträger q·L⁴/(8EI): q = 5 kN/m, L = 4 m ⇒ M = 40 kNm, σ = 60 N/mm², w = 218,18 mm
        e = biegung.ermittle_ergebnis_bd1(bg(system="krag", lastfall="strecke"))
        self.assertAlmostEqual(e["M_max"], 40.0, delta=TOL)
        self.assertAlmostEqual(e["sigma_max"], 60.0, delta=1e-6)
        self.assertAlmostEqual(e["w_max"], 5 * 4000 ** 4 / (8 * 11000 * 6.6666667e7), delta=1e-3)

    def test_vorlesung_einfeld_einzellast(self):
        # Vorlesung Volz, TM 1, Folie 5-34: Einfeldträger, F = 20 kN, a = 2 m, b = 6 m, l = 8 m
        # Biegemoment unter der Einzellast M = 30 kNm
        w = {"system": "einfeld", "lastfall": "einzellast", "L": 8.0, "F": 20.0, "a": 2.0, "q": 0.0,
             "b": 10.0, "h": 20.0, "E": 11000.0}
        self.assertAlmostEqual(biegung.ermittle_ergebnis_bd1(w)["M_max"], 30.0, delta=TOL)

    def test_vorlesung_einfeld_streckenlast(self):
        # Vorlesung Volz, TM 1, Folie 5-37: Einfeldträger mit Gleichstreckenlast, M_max = q·l²/8
        # eingesetzt q = 5 kN/m, l = 6 m → 22,5 kNm
        w = {"system": "einfeld", "lastfall": "strecke", "L": 6.0, "F": 0.0, "a": 3.0, "q": 5.0,
             "b": 10.0, "h": 20.0, "E": 11000.0}
        self.assertAlmostEqual(biegung.ermittle_ergebnis_bd1(w)["M_max"], 22.5, delta=TOL)

    def test_einfeld_streckenlast(self):
        e = biegung.ermittle_ergebnis_bd1(bg(lastfall="strecke"))
        self.assertAlmostEqual(e["M_max"], 10.0, delta=TOL)
        self.assertAlmostEqual(e["w_max"], 5 * 5 * 4000 ** 4 / (384 * 11000 * 6.6666667e7), delta=1e-3)

    def test_eingabepruefung(self):
        self.assertTrue(biegung.pruefe_werte(bg(a=4.0)))

    def test_biegelinie_passt_zu_w_max(self):
        # Der größte Wert der Biegelinie muss die Tabellenformel w_max treffen (alle vier Fälle)
        for system in ("einfeld", "krag"):
            for lastfall in ("einzellast", "strecke"):
                for a in (1.0, 2.0, 3.0):
                    e = biegung.ermittle_ergebnis_bd1(bg(system=system, lastfall=lastfall, a=a))
                    w_verlauf = max(p[2] for p in e["grafik"]["verlauf"])
                    M_verlauf = max(p[1] for p in e["grafik"]["verlauf"])
                    self.assertAlmostEqual(w_verlauf, e["w_max"], delta=0.002 * e["w_max"], msg=(system, lastfall, a))
                    self.assertAlmostEqual(M_verlauf, e["M_max"], delta=0.01 * e["M_max"], msg=(system, lastfall, a))

    def test_uebung(self):
        import random
        for niveau, _, _ in biegung.NIVEAUS:
            for s in range(40):
                u = biegung.erzeuge_uebung(random.Random(s), niveau)
                self.assertFalse(biegung.pruefe_werte(u["werte"]), u["werte"])
                self.assertGreater(u["loesung"], 0)
                self.assertTrue(biegung.pruefe_antwort(u["loesung"] * 1.01, u["loesung"], u["toleranz"]))
                self.assertFalse(biegung.pruefe_antwort(u["loesung"] * 1.1, u["loesung"], u["toleranz"]))
        self.assertEqual(biegung.erzeuge_uebung(random.Random(1), "schwer")["gesucht"], "w_max")


class TestFachwerkUebung(unittest.TestCase):
    def test_uebung_alle_niveaus(self):
        import random
        for niveau, _, _ in fachwerk.NIVEAUS:
            for s in range(40):
                u = fachwerk.erzeuge_uebung(random.Random(s), niveau)
                self.assertFalse(fachwerk.pruefe_werte(u["werte"]), u["werte"])
                skizze = fachwerk.erzeuge_skizze(u)
                if u["gesucht"] != "A_z":
                    self.assertIn(u["gesucht"], [s_["name"] for s_ in skizze["staebe"]])
                self.assertTrue(fachwerk.pruefe_antwort(u["loesung"], u["loesung"], u["toleranz"]))

    def test_loesungsfolge_berechnet_jeden_stab_genau_einmal(self):
        e = fachwerk.ermittle_ergebnis_bd1(fw())
        folge = e["loesungsfolge"]
        neu = [s for schritt in folge["schritte"] for s in schritt["neu"]]
        self.assertEqual(sorted(neu), sorted(s["name"] for s in folge["staebe"]))
        self.assertEqual(folge["schritte"][0]["knoten"], "U0")  # Start am Festlager


class TestEingabe(unittest.TestCase):
    def test_komma_und_punkt(self):
        self.assertEqual(lies_zahl("0,71", "x")[0], 0.71)
        self.assertEqual(lies_zahl("0.71", "x")[0], 0.71)

    def test_fehler(self):
        self.assertIsNotNone(lies_zahl("", "x")[1])
        self.assertIsNotNone(lies_zahl("abc", "x")[1])
        self.assertIsNotNone(lies_zahl("1e999", "x")[1])
        _, fehler = lies_formular(kragtraeger.EINGABEN, {"L": "-2", "F": "1", "a": "0", "q": "0",
                                                          "x1": "0", "x2": "0", "M0": "0", "xm": "0"})
        self.assertTrue(any("größer als 0" in f for f in fehler))


if __name__ == "__main__":
    unittest.main()
