"""Beispiele aus den Vorlesungsfolien (Prof. Volz, Technische Mechanik 1).

Jedes Beispiel öffnet den Rechner mit fertigen Werten. "soll" enthält das Ergebnis
laut Folie; test_vorlesung.py rechnet jedes Beispiel nach und vergleicht.
Steht auf der Folie nur eine Formel ohne Zahlen, sind die Zahlen selbst gewählt
("eigene_zahlen") und das Soll folgt aus der Formel der Folie bzw. aus Gleichgewicht von Hand.

Neues Beispiel ergänzen: einfach einen Eintrag in BEISPIELE anhängen.
"soll": Name der Größe -> Wert. Stäbe heißen wie im Tool, z. B. "U0–O1".
"meldung": Text, der erscheinen muss (Gegenbeispiele, die nicht rechenbar sind).
"""

WURZEL2 = 2 ** 0.5

BEISPIELE = [
    # ------------------------------------------------------------------ Kragträger
    {"thema": "kragtraeger", "titel": "Resultierende der Gleichstreckenlast", "folie": "Kapitel 2.8, Beispiel 1",
     "werte": {"umfang": "erweitert", "L": "10", "F": "0", "a": "0", "q": "2", "q2": "2", "x1": "0", "x2": "10", "xm": "0"},
     "soll": {"R": 20, "x_s": 5}},
    {"thema": "kragtraeger", "titel": "Resultierende der Dreieckslast", "folie": "Kapitel 2.8, Beispiel 2",
     "werte": {"umfang": "erweitert", "L": "12", "F": "0", "a": "0", "q": "0", "q2": "8", "x1": "0", "x2": "12", "xm": "0"},
     "soll": {"R": 48, "x_s": 8}},
    {"thema": "kragtraeger", "titel": "Resultierende der Trapezlast", "folie": "Kapitel 2.8, Beispiel 3",
     "werte": {"umfang": "erweitert", "L": "6", "F": "0", "a": "0", "q": "4", "q2": "7", "x1": "0", "x2": "6", "xm": "0"},
     "soll": {"R": 33, "x_s": 3.27}},
    {"thema": "kragtraeger", "titel": "Wasserdruck auf die Rückhaltewand", "folie": "Kapitel 2.8",
     "hinweis": "x zählt von der Sohle nach oben, 3 m Wassertiefe, 30 kN/m an der Sohle.",
     "werte": {"umfang": "erweitert", "L": "3", "F": "0", "a": "0", "q": "30", "q2": "0", "x1": "0", "x2": "3", "xm": "0"},
     "soll": {"R": 45, "x_s": 1}},
    {"thema": "kragtraeger", "titel": "Kragträger mit Streckenlast", "folie": "Kapitel 3.2, Beispiel 3",
     "werte": {"L": "5", "F": "0", "a": "0", "q": "2", "x1": "0", "x2": "5", "xm": "0"},
     "soll": {"A_v": 10, "M_A": 25}},
    {"thema": "kragtraeger", "titel": "Trägerrost: Last mit seitlichem Versatz", "folie": "Kapitel 3.2 und S. 5-48",
     "werte": {"umfang": "erweitert", "L": "4", "F": "10", "a": "4", "e": "1", "H": "0", "q": "0", "q2": "0", "xm": "0"},
     "soll": {"A_v": 10, "M_A": 40, "M_T": 10}},
    {"thema": "kragtraeger", "titel": "Einzellast am freien Ende", "folie": "S. 5-34", "eigene_zahlen": True,
     "werte": {"L": "3", "F": "10", "a": "3", "q": "0", "xm": "0"},
     "soll": {"A_v": 10, "M_max": -30}},

    # ------------------------------------------------------------------ Fachwerk
    {"thema": "fachwerk", "titel": "Zwei Seile an einem Ring", "folie": "Kapitel 1.5.4",
     "hinweis": "Die Folie rechnet mit β = 30° (im Text steht 20°).",
     "werte": {"typ": "frei", "knoten": "A -2 2; B 3,4641 2; C 0 0", "staebe": "A-C; B-C",
               "lager": "A fest; B fest", "lasten": "C 0 2"},
     "soll": {"A–C": 1.79, "B–C": 1.46}},
    {"thema": "fachwerk", "titel": "Vordach mit zwei Stäben", "folie": "Aufgabe 2.27",
     "werte": {"typ": "frei", "knoten": "K 0 0; A 2,4 3,2; B 2,4 -1,2", "staebe": "K-A; K-B",
               "lager": "A fest; B fest", "lasten": "K -36 80"},
     "soll": {"K–A": 89.1, "K–B": -19.5}},
    {"thema": "fachwerk", "titel": "Bagger: Seile und Ausleger", "folie": "Aufgabe 2.34",
     "hinweis": "B–C ist Seil 1, B–A Seil 2, A–D Seil 3, B–E der Ausleger.",
     "werte": {"typ": "frei", "knoten": "B 8 8; A 6,974 5,181; C 1,072 4; D 3 5,181; E 2,858 1,872",
               "staebe": "B-C; B-A; A-D; B-E", "lager": "C fest; D fest; E fest", "lasten": "A 0 75"},
     "soll": {"B–C": 79.8, "B–A": 79.8, "A–D": 27.3, "B–E": -150}},
    {"thema": "fachwerk", "titel": "Drei Walzen mit Seil", "folie": "Aufgabe 2.35",
     "hinweis": "Die Mittelpunkte der Walzen sind die Knoten. U–V ist das Seil, die Kontaktkräfte sind Druckstäbe.",
     "werte": {"typ": "frei", "knoten": "U 0 0; V 0,6 0; W 0,3 0,51962", "staebe": "U-V; U-W; V-W",
               "lager": "U fest; V los", "lasten": "W 0 100; U 0 25; V 0 25"},
     "soll": {"U–W": -57.7, "V–W": -57.7, "U–V": 28.9, "A_z": 75, "B_z": 75}},
    {"thema": "fachwerk", "titel": "Dreieckscheibe an drei Stäben", "folie": "Kapitel 2.9, Beispiel 2", "eigene_zahlen": True,
     "hinweis": "Die Scheibe ist als Dreieck aus Stäben eingegeben, das Gewicht G = 20 kN liegt auf seiner Wirkungslinie im Knoten C.",
     "werte": {"typ": "frei", "knoten": "A 0 0; B 4 0; C 2 2; P 3 3; Q 4 -1; R 1 -1", "staebe": "A-B; A-C; B-C; C-P; B-Q; A-R",
               "lager": "P fest; Q fest; R fest", "lasten": "C 0 20"},
     "soll": {"C–P": 20 * WURZEL2 / 4, "B–Q": -10, "A–R": -20 * WURZEL2 / 4}},
    {"thema": "fachwerk", "titel": "Ebenes Fachwerk mit Überstand", "folie": "S. 5-8", "eigene_zahlen": True,
     "werte": {"typ": "frei", "knoten": "U0 0 0; U1 2 0; U2 4 0; U3 6 0; U4 8 0; O0 0 1,5; O1 2 1,5; O2 4 1,5; O3 6 1,5; O4 8 1,5",
               "staebe": "U0-U1; U1-U2; U2-U3; U3-U4; O0-O1; O1-O2; O2-O3; O3-O4; U0-O0; U1-O1; U2-O2; U3-O3; U4-O4; "
                         "U0-O1; U1-O2; U2-O3; U3-O4",
               "lager": "U0 fest; U3 los", "lasten": "O0 5 10; O1 0 10; O2 0 10; O3 0 10; O4 0 10"},
     "soll": {"A_x": -5, "A_z": 185 / 12, "B_z": 415 / 12, "U0–O0": -10}},
    {"thema": "fachwerk", "titel": "Fachwerk aus zwei Teilen mit Gelenk", "folie": "S. 5-11", "eigene_zahlen": True,
     "werte": {"typ": "frei", "knoten": "A 0 0; B 4 0; C 0 1,5; D 4 1,5; G 2 1,5", "staebe": "A-C; C-G; A-G; G-D; B-D; B-G",
               "lager": "A fest; B fest", "lasten": "C 0 10; G 0 10; D 0 10"},
     "soll": {"A_x": 20 / 3, "A_z": 15, "B_x": -20 / 3, "B_z": 15, "A–G": -25 / 3, "C–G": 0}},
    {"thema": "fachwerk", "titel": "Parallelträger mit zwei Feldern", "folie": "S. 5-12 bis 5-14", "eigene_zahlen": True,
     "werte": {"typ": "parallel", "n": "2", "a": "2", "h": "1,5", "gurt": "obergurt", "F": "10", "k": "0", "Fx": "0", "Fz": "0"},
     "soll": {"A_z": 15, "B_z": 15, "U0–O0": -15, "O0–U1": 25 / 3, "O0–O1": -20 / 3, "U1–O1": -10, "U0–U1": 0}},
    {"thema": "fachwerk", "titel": "Gegenbeispiel: bewegliches Teilsystem", "folie": "S. 5-15",
     "werte": {"typ": "frei", "knoten": "A 0 2; B 0 0; C 2 2; D 2 0; E 4 2; G 4 0",
               "staebe": "A-B; A-C; B-D; C-D; C-E; D-G; E-G; C-G; D-E", "lager": "A wand; B fest", "lasten": "C 0 10; E 0 10"},
     "meldung": "Das Fachwerk ist beweglich"},
    {"thema": "fachwerk", "titel": "Einfaches Fachwerk aus Dreiecken", "folie": "S. 5-16 und 5-18", "eigene_zahlen": True,
     "werte": {"typ": "frei", "knoten": "A 0 2; B 0 0; C 1 2; D 1 0; E 2 2; G 0 -2",
               "staebe": "A-B; A-C; B-C; B-D; C-D; C-E; D-E; B-G; D-G", "lager": "A wand; B fest", "lasten": "E 0 10"},
     "soll": {"A_x": -10, "B_x": 10, "B_z": 10, "C–E": 5, "D–E": -5 * 5 ** 0.5, "B–G": 0, "D–G": 0}},
    {"thema": "fachwerk", "titel": "Gegenbeispiel: Knoten auf gerader Linie", "folie": "S. 5-17",
     "werte": {"typ": "frei", "knoten": "A 0 0; M 2 0; B 4 0; C 0 1,5; N 2 1,5; D 4 1,5; E 0 3; P 2 3; G 4 3",
               "staebe": "A-M; M-B; A-C; M-N; B-D; C-M; D-M; C-N; N-D; C-E; D-G; E-N; G-N; E-P; P-G",
               "lager": "A fest; B los", "lasten": "P 0 10"},
     "meldung": "Das Fachwerk ist beweglich"},
    {"thema": "fachwerk", "titel": "Fachwerk an der Wand (Knotenpunktverfahren)", "folie": "S. 5-20",
     "werte": {"typ": "wand", "n": "2", "a": "4", "h": "3", "gurt": "untergurt", "F": "18", "k": "2", "Fx": "24", "Fz": "0"},
     "soll": {"A_x": -72, "A_z": 36, "B_x": 48, "U2–O2": 18, "U1–U2": 24, "U1–O2": -30, "O1–O2": 24, "U1–O1": 36,
              "U0–U1": 0, "U0–O1": -60, "O0–O1": 72, "U0–O0": 36}},
    {"thema": "fachwerk", "titel": "Nullstäbe am unbelasteten Knoten", "folie": "S. 5-21", "eigene_zahlen": True,
     "werte": {"typ": "frei", "knoten": "A 0 0; M 2 0; B 4 0; C 0 1,5; D 2 1,5; E 4 1,5; G 6 1,5",
               "staebe": "A-M; M-B; C-D; D-E; A-C; D-M; B-E; C-M; E-M; E-G; B-G", "lager": "A fest; B los",
               "lasten": "C 0 10; D 0 10; E 0 10"},
     "soll": {"E–G": 0, "B–G": 0, "A_z": 15, "B_z": 15}},
    {"thema": "fachwerk", "titel": "Last in Richtung eines Stabes", "folie": "S. 5-22", "eigene_zahlen": True,
     "werte": {"typ": "frei", "knoten": "A 0 0; M 2 0; B 4 0; C 0 1,5; D 2 1,5; E 4 1,5; G 6 1,5",
               "staebe": "A-M; M-B; C-D; D-E; A-C; D-M; B-E; C-M; E-M; E-G; B-G", "lager": "A fest; B los", "lasten": "G 10 0"},
     "soll": {"E–G": 10, "B–G": 0, "D–M": 0}},
    {"thema": "fachwerk", "titel": "Nicht einfaches Fachwerk (Ritterschnitt)", "folie": "S. 5-23 und 5-26", "eigene_zahlen": True,
     "hinweis": "L–M ist Stab 3, M–N ist Stab 10 der Folie. Die Maße sind gewählt, die Folie nennt keine.",
     "werte": {"typ": "frei",
               "knoten": "A 0 0; B 12 0; K 2 4; T 6 8; V 10 4; L 2 1,5; M 4 3; N 8 3; P 5 5,5; Q 7 5,5; R 10 1,5",
               "staebe": "A-K; A-L; L-M; K-L; K-M; K-P; K-T; P-T; M-P; M-N; N-Q; Q-T; V-Q; V-T; V-N; N-R; R-B; V-R; V-B",
               "lager": "A fest; B los", "lasten": "K 0 10; P 0 10; L 0 10; T -10 0"},
     "soll": {"A_x": 10, "B_z": 5 / 6, "A_z": 175 / 6, "M–N": 1, "L–M": 55 / 6, "V–Q": 0, "V–R": 0}},
    {"thema": "fachwerk", "titel": "Fachwerk nur aus Knoten mit drei Stäben", "folie": "S. 5-24", "eigene_zahlen": True,
     "werte": {"typ": "frei", "knoten": "A 0 4; B 0 0; C 6 4; D 6 0; E 1,5 3; G 4,5 3; H 4,5 1",
               "staebe": "A-B; A-C; C-D; B-D; A-E; E-G; G-C; G-H; H-D; B-E; B-H", "lager": "A fest; B wand", "lasten": "C 0 10"},
     "soll": {"A_x": -15, "A_z": 10, "B_x": 15}},
    {"thema": "fachwerk", "titel": "Trapezförmiges Fachwerk", "folie": "S. 5-28", "eigene_zahlen": True,
     "hinweis": "Die Folie rechnet allgemein mit F und l, hier F = 10 kN und l = 1 m.",
     "werte": {"typ": "trapez", "n": "2", "a": "2", "h": "1", "gurt": "obergurt", "F": "10", "k": "1", "Fx": "0", "Fz": "10"},
     "soll": {"A_z": 15, "B_z": 15, "U0–U1": 15, "U1–U2": 15, "U0–O1": -15 * WURZEL2, "O2–U2": -15 * WURZEL2,
              "O1–U1": 5 * WURZEL2, "U1–O2": 5 * WURZEL2, "O1–O2": -20}},

    # ------------------------------------------------------------------ Biegung
    {"thema": "biegung", "titel": "Balken an drei Stäben, schräge Last", "folie": "Kapitel 2.9, Beispiel 1", "eigene_zahlen": True,
     "werte": {"umfang": "erweitert", "system": "einfeld", "lastfall": "einzellast", "L": "4", "beta": "0", "xs": "1",
               "F": "10", "a": "2", "phi": "60"},
     "soll": {"A_x": 5, "A_z": 2.5 * 3 ** 0.5, "B": 2.5 * 3 ** 0.5}},
    {"thema": "biegung", "titel": "Auflagerkräfte, Last in Feldmitte", "folie": "Kapitel 3.2, Beispiel 1", "eigene_zahlen": True,
     "werte": {"system": "einfeld", "lastfall": "einzellast", "L": "4", "F": "10", "a": "2"},
     "soll": {"A_x": 0, "A_z": 5, "B": 5}},
    {"thema": "biegung", "titel": "Auflagerkräfte, Last im Viertelspunkt", "folie": "Kapitel 3.2, Beispiel 2", "eigene_zahlen": True,
     "werte": {"system": "einfeld", "lastfall": "einzellast", "L": "4", "F": "20", "a": "1"},
     "soll": {"A_z": 15, "B": 5}},
    {"thema": "biegung", "titel": "Geneigter Träger mit Eigengewicht", "folie": "Kapitel 3.2, Beispiel 5",
     "werte": {"umfang": "erweitert", "system": "einfeld", "lastfall": "strecke", "L": "5", "beta": "36,87", "xs": "2,5",
               "q": "4", "q2": "4", "bezug": "laenge"},
     "soll": {"A_x": 0, "A_z": 10, "B": 10}},
    {"thema": "biegung", "titel": "Auflagerkräfte bei Trapezlast", "folie": "Kapitel 3.2, Beispiel 6",
     "werte": {"umfang": "erweitert", "system": "einfeld", "lastfall": "strecke", "L": "12", "beta": "0", "xs": "6",
               "q": "6", "q2": "12", "bezug": "quer"},
     "soll": {"A_z": 48, "B": 60}},
    {"thema": "biegung", "titel": "Schnittgrößen unter der Einzellast", "folie": "S. 5-34",
     "werte": {"umfang": "erweitert", "system": "einfeld", "lastfall": "einzellast", "L": "8", "beta": "0", "xs": "2",
               "F": "20", "a": "2", "phi": "90"},
     "soll": {"A_z": 15, "B": 5, "N_s": 0, "Q_s": 15, "Q_s_rechts": -5, "M_s": 30, "M_max": 30}},
    {"thema": "biegung", "titel": "Schnittgrößen in Feldmitte", "folie": "S. 5-34",
     "werte": {"umfang": "erweitert", "system": "einfeld", "lastfall": "einzellast", "L": "8", "beta": "0", "xs": "4",
               "F": "20", "a": "2", "phi": "90"},
     "soll": {"N_s": 0, "Q_s": -5, "M_s": 20}},
    {"thema": "biegung", "titel": "Einfeldträger mit Gleichstreckenlast", "folie": "S. 5-34 und 5-37", "eigene_zahlen": True,
     "werte": {"umfang": "erweitert", "system": "einfeld", "lastfall": "strecke", "L": "4", "beta": "0", "xs": "0",
               "q": "5", "q2": "5", "bezug": "quer"},
     "soll": {"A_z": 10, "B": 10, "Q_s": 10, "M_max": 10, "x_M": 2}},
    {"thema": "biegung", "titel": "Überlagerung von Einzellast und Streckenlast", "folie": "S. 5-34", "eigene_zahlen": True,
     "hinweis": "Das größte Moment (15,63 kNm) ist kleiner als die Summe der beiden Größtwerte (7,5 + 10 = 17,5 kNm).",
     "werte": {"umfang": "erweitert", "system": "einfeld", "lastfall": "beides", "L": "4", "beta": "0", "xs": "1",
               "F": "10", "a": "1", "phi": "90", "q": "5", "q2": "5", "bezug": "quer"},
     "soll": {"M_s": 15, "M_max": 125 / 8, "x_M": 1.5, "A_z": 17.5, "B": 12.5}},
    {"thema": "biegung", "titel": "Zustandslinien, Einzellast in Feldmitte", "folie": "S. 5-37, Beispiel 2", "eigene_zahlen": True,
     "werte": {"umfang": "erweitert", "system": "einfeld", "lastfall": "einzellast", "L": "4", "beta": "0", "xs": "2",
               "F": "10", "a": "2", "phi": "90"},
     "soll": {"Q_s": 5, "Q_s_rechts": -5, "M_max": 10}},
    {"thema": "biegung", "titel": "Dachsparren mit Mannlast", "folie": "S. 5-41", "eigene_zahlen": True,
     "werte": {"umfang": "erweitert", "system": "einfeld", "lastfall": "einzellast", "L": "4", "beta": "30", "xs": "1",
               "F": "1", "a": "2", "phi": "90"},
     "soll": {"A_x": 0, "A_z": 0.5, "B": 0.5, "M_max": 3 ** 0.5 / 2}},
    {"thema": "biegung", "titel": "Dachsparren, Lastfall Eigengewicht", "folie": "S. 5-42", "eigene_zahlen": True,
     "werte": {"umfang": "erweitert", "system": "einfeld", "lastfall": "strecke", "L": "4", "beta": "30", "xs": "0",
               "q": "2", "q2": "2", "bezug": "laenge"},
     "soll": {"M_max": 2 * 3 ** 0.5, "A_x": 0, "N_s": -2}},
    {"thema": "biegung", "titel": "Dachsparren, Lastfall Schnee", "folie": "S. 5-43", "eigene_zahlen": True,
     "werte": {"umfang": "erweitert", "system": "einfeld", "lastfall": "strecke", "L": "4", "beta": "30", "xs": "2",
               "q": "2", "q2": "2", "bezug": "grund"},
     "soll": {"M_max": 3, "A_x": 0}},
    {"thema": "biegung", "titel": "Dachsparren, Lastfall Wind", "folie": "S. 5-44", "eigene_zahlen": True,
     "werte": {"umfang": "erweitert", "system": "einfeld", "lastfall": "strecke", "L": "4", "beta": "30", "xs": "2",
               "q": "2", "q2": "2", "bezug": "quer"},
     "soll": {"M_max": 4, "A_x": -4}},
    {"thema": "biegung", "titel": "Treppe: Last je m Grundfläche", "folie": "S. 5-45", "eigene_zahlen": True,
     "hinweis": "Waagerechte Länge der Treppe l = 4 m, Stablänge L = 5 m.",
     "werte": {"umfang": "erweitert", "system": "einfeld", "lastfall": "strecke", "L": "5", "beta": "36,87", "xs": "2,5",
               "q": "5", "q2": "5", "bezug": "grund"},
     "soll": {"M_max": 10, "A_z": 10, "B": 10}},
]


def einheit(groesse):
    """Einheit einer Soll-Größe: Momente in kNm, Lagen (x_…) in m, alles andere in kN."""
    if groesse.startswith("M_"):
        return "kNm"
    return "m" if groesse.startswith("x_") else "kN"


NAMEN = {"Q_s": "Q", "Q_s_rechts": "Q (rechts der Last)", "N_s": "N", "M_s": "M", "R": "R"}


def beispiele_fuer(thema):
    """Beispiele eines Themas für die Anzeige, mit Nummer und dem Ergebnis der Folie als Text."""
    liste = []
    for nr, b in enumerate(b for b in BEISPIELE if b["thema"] == thema):
        werte = [f"{NAMEN.get(name, name)} = {wert:.2f} {einheit(name)}".replace(".", ",").replace("-", "−")
                 for name, wert in b.get("soll", {}).items()]
        liste.append({**b, "nr": str(nr + 1), "ergebnis": werte or [b["meldung"]]})
    return liste
