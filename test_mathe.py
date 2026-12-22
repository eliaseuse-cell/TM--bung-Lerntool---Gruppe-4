"""Tests für die Formeldarstellung (mathe.py)."""
import unittest

from mathe import groessen, indizes, mathe


class TestMathe(unittest.TestCase):
    def test_bruch_mit_klammer(self):
        html = mathe("x_s = (x1 + x2) / 2", True)
        self.assertIn('class="m-bruch"', html)
        self.assertIn("<sub>s</sub>", html)
        self.assertIn("<sub>1</sub>", html)
        self.assertNotIn(" / ", html)

    def test_einheit_ohne_bruch(self):
        html = mathe("R = 5,00 kN/m · (2,00 m − 0,00 m)")
        self.assertNotIn("m-bruch", html)
        self.assertIn("kN/m", html)

    def test_minuszeichen(self):
        self.assertIn("−50,00", mathe("M(0) = -50,00 kNm"))

    def test_erklaertext(self):
        html = mathe("Q(L) = 0  (rechts vom Schnitt liegen keine Lasten mehr)")
        self.assertIn('class="m-text"', html)

    def test_zug_bleibt_formel(self):
        html = mathe("S(U0–U1) = 10,00 kN (Zug)")
        self.assertIn("m-schild zug", html)
        self.assertNotIn("m-text", html)

    def test_html_wird_maskiert(self):
        self.assertNotIn("<script>", mathe("<script> = 1"))
        self.assertEqual(str(indizes("B_z aus ΣM")), "B<sub>z</sub> aus ΣM")

    def test_groessen_im_aufgabentext(self):
        html = str(groessen("Länge L = 2,50 m. Last q = 5,00 kN/m und n = 6 Felder <b>."))
        self.assertIn('<strong class="groesse">L = 2,50 m</strong>.', html)
        self.assertIn('<strong class="groesse">q = 5,00 kN/m</strong>', html)
        self.assertIn('<strong class="groesse">n = 6</strong> Felder &lt;b&gt;', html)


if __name__ == "__main__":
    unittest.main()
