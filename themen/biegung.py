# Rechenkern M05-BD1-2627
"""Thema 9: Biegespannung und Durchbiegung.

Einfeldträger (gelenkig gelagert) oder Kragträger, Rechteckquerschnitt b × h.
Lastfall Einzellast F an der Stelle a, Streckenlast q über die ganze Länge oder beides zusammen.
Dazu Auflagerkräfte und Schnittgrößen (N, Q, M).

Im Umfang „erweitert“ zusätzlich:
- Trapezlast: q am linken Ende, q2 am rechten Ende (linear dazwischen)
- geneigter Einfeldträger (Winkel beta, z. B. Dachsparren), L ist die Länge des Stabes
- schräge Einzellast (Winkel phi gegen die Waagerechte, 90° = senkrecht nach unten)
- Schnittgrößen an einer frei wählbaren Stelle xs

Einheiten: L, a in m; F in kN; q in kN/m; b, h in cm; E in N/mm².
Ergebnis: σ_max in N/mm², w_max in mm.
"""

import math
import random

TITEL = "Biegespannung und Durchbiegung"
KURZ = "Größte Biegespannung und größte Durchbiegung am Einfeld- und Kragträger"

ERWEITERT = {"umfang": ["erweitert"]}
GENEIGT = {"umfang": ["erweitert"], "system": ["einfeld"]}
MIT_F = {"lastfall": ["einzellast", "beides"]}
MIT_Q = {"lastfall": ["strecke", "beides"]}

EINGABEN = [
    {"name": "umfang", "gruppe": "traeger", "label": "Umfang", "art": "auswahl", "standard": "einfach",
     "optionen": [("einfach", "Einfach"), ("erweitert", "Erweitert (Trapezlast, geneigter Träger, Schnitt)")]},
    {"name": "system", "gruppe": "traeger", "label": "System", "art": "auswahl", "standard": "einfeld",
     "optionen": [("einfeld", "Einfeldträger"), ("krag", "Kragträger")]},
    {"name": "lastfall", "gruppe": "traeger", "label": "Lastfall", "art": "auswahl", "standard": "einzellast",
     "optionen": [("einzellast", "Einzellast F"), ("strecke", "Streckenlast q"), ("beides", "Einzellast und Streckenlast")]},
    {"name": "L", "gruppe": "traeger", "label": "Länge L", "einheit": "m", "standard": "4", "min": 0, "min_inklusiv": False,
     "regler": (0.5, 12, 0.5)},
    {"name": "beta", "nur": GENEIGT, "gruppe": "traeger", "label": "Neigung des Trägers β", "einheit": "°", "standard": "0", "min": 0, "max": 80,
     "regler": (0, 80, 1)},
    {"name": "xs", "nur": ERWEITERT, "gruppe": "traeger", "label": "Schnittgrößen an der Stelle x_s", "einheit": "m", "standard": "2", "min": 0,
     "regler": (0, 12, 0.1)},
    {"name": "F", "nur": MIT_F, "gruppe": "einzellast", "label": "Einzellast F", "einheit": "kN", "standard": "10", "min": 0, "regler": (0, 100, 1)},
    {"name": "a", "nur": MIT_F, "gruppe": "einzellast", "label": "Lage der Einzellast a (vom linken Auflager bzw. von der Einspannung)",
     "einheit": "m", "standard": "2", "min": 0, "min_inklusiv": False,
     "regler": (0.1, 12, 0.1)},
    {"name": "phi", "nur": {**GENEIGT, **MIT_F}, "gruppe": "einzellast", "label": "Winkel φ der Einzellast (90° = senkrecht)", "einheit": "°",
     "standard": "90", "min": 1, "max": 179, "regler": (1, 179, 1)},
    {"name": "q", "nur": MIT_Q, "gruppe": "streckenlast", "label": "Streckenlast q", "einheit": "kN/m", "standard": "5", "min": 0, "regler": (0, 50, 0.5)},
    {"name": "q2", "nur": {**ERWEITERT, **MIT_Q}, "gruppe": "streckenlast", "label": "Streckenlast am rechten Ende q2 (links gilt q)", "einheit": "kN/m",
     "standard": "5", "min": 0, "regler": (0, 50, 0.5)},
    {"name": "bezug", "nur": {**GENEIGT, **MIT_Q}, "gruppe": "streckenlast", "label": "Richtung der Streckenlast", "art": "auswahl", "standard": "quer",
     "optionen": [("quer", "quer zum Träger (Wind)"), ("laenge", "senkrecht, je m Trägerlänge (Eigengewicht)"),
                  ("grund", "senkrecht, je m Grundfläche (Schnee)")]},
    {"name": "b", "gruppe": "moment", "label": "Breite b", "einheit": "cm", "standard": "10", "min": 0, "min_inklusiv": False,
     "regler": (1, 60, 1)},
    {"name": "h", "gruppe": "moment", "label": "Höhe h", "einheit": "cm", "standard": "20", "min": 0, "min_inklusiv": False,
     "regler": (1, 100, 1)},
    {"name": "E", "gruppe": "moment", "label": "Elastizitätsmodul E (Stahl 210000, Nadelholz 11000)", "einheit": "N/mm²",
     "standard": "11000", "min": 0, "min_inklusiv": False,
     "regler": (1000, 220000, 1000)},
]

ERKLAERUNG = [
    ("Flächenträgheitsmoment I", "Für ein Rechteck um die Schwerachse: I = b·h³/12."),
    ("Widerstandsmoment W", "W = I / (h/2) = b·h²/6."),
    ("Biegespannung", "Die größte Spannung tritt am Rand auf: σ_max = M_max / W."),
    ("Durchbiegung", "Aus der Differentialgleichung der Biegelinie E·I·w'' = −M ergeben sich die "
     "Tabellenformeln für die größte Durchbiegung."),
    ("Spannungsverteilung", "Die Biegespannung ist über die Höhe linear verteilt: oben Druck, unten Zug "
     "(bei durchhängendem Träger). In der Mitte, der neutralen Faser, ist sie null."),
    ("Auflagerkräfte", "Einfeldträger: links Festlager A (waagerecht und senkrecht), rechts Loslager B (nur senkrecht). "
     "B folgt aus ΣM um A, dann A_z aus ΣF_z = 0 und A_x aus ΣF_x = 0."),
    ("Überlagerung (Superposition)", "Wirken mehrere Lasten, darf man ihre Momente an derselben Stelle addieren: M(x) = M1(x) + M2(x). "
     "Die beiden Größtwerte darf man nicht addieren, weil sie an verschiedenen Stellen liegen."),
    ("Geneigter Träger", "Nur der Lastanteil quer zum Träger biegt. Eigengewicht g: q_quer = g · cos β. "
     "Schnee s: q_quer = s · cos² β. Wind w: q_quer = w. Der Anteil längs erzeugt Normalkraft."),
    ("Wo ist M_max?", "Dort, wo die Querkraft null ist oder ihr Vorzeichen wechselt. Einfeldträger: unter der Einzellast bzw. in Feldmitte bei Streckenlast. "
     "Kragträger: immer an der Einspannung."),
    ("Wo ist w_max?", "Einfeldträger: in Feldmitte bei Streckenlast, sonst etwas neben der Last zur Mitte hin. "
     "Kragträger: am freien Ende."),
    ("Einheiten", "Am sichersten in N und mm rechnen: 1 kNm = 10⁶ Nmm, 1 cm³ = 10³ mm³, "
     "1 cm⁴ = 10⁴ mm⁴, 1 kN/m = 1 N/mm. Dann kommt σ in N/mm² und w in mm heraus."),
    ("Vorgehen", "1. I und W aus b und h. 2. M_max aus der Formel für System und Lastfall. "
     "3. σ_max = M_max / W. 4. w_max aus der Tabellenformel mit E · I."),
]
QUELLE = ("Gross, D.; Hauger, W.; Schröder, J.; Wall, W. A.: Technische Mechanik 2 – Elastostatik, Kapitel „Balkenbiegung“ (Biegespannung, Biegelinie). "
          "15. Auflage. Berlin, Heidelberg: Springer Vieweg, 2024. ISBN 978-3-662-68422-1. "
          "Volz, M.: Technische Mechanik 1 – Statik starrer Körper. Vorlesungsbegleitende Unterlagen. THWS, Fakultät für Architektur und Bauingenieurwesen, Kapitel 3.2 (Auflagerkräfte), Kapitel 5.3 (Schnittgrößen in Balken, geneigte und geknickte Träger), S. 5-34 bis 5-45 (Stand 21.11.2026). "
          "Tabellenformeln für die größte Durchbiegung: Albert, A. (Hrsg.): Schneider – Bautabellen für Ingenieure. 26. Auflage. Köln: Reguvis, 2024. ISBN 978-3-8462-1479-4.")


def formatiere(zahl, stellen=2):
    """Zahl mit Komma als Dezimaltrennzeichen und fester Stellenzahl."""
    if abs(zahl) < 0.5 * 10 ** (-stellen):
        zahl = 0.0
    return f"{zahl:.{stellen}f}".replace(".", ",")


def pruefe_werte(werte):
    """Gibt eine Liste mit Fehlermeldungen zurück (leer = alles in Ordnung)."""
    fehler = []
    if werte["system"] not in ("einfeld", "krag"):
        fehler.append("Unbekanntes System.")
    if werte["lastfall"] not in ("einzellast", "strecke", "beides"):
        fehler.append("Unbekannter Lastfall.")
    if werte["lastfall"] in ("einzellast", "beides"):
        if werte["a"] > werte["L"]:
            fehler.append("Die Einzellast liegt außerhalb des Trägers: a darf nicht größer als L sein.")
        if werte["system"] == "einfeld" and werte["a"] >= werte["L"]:
            fehler.append("Beim Einfeldträger muss die Last zwischen den Auflagern liegen (0 < a < L).")
    if werte.get("umfang") == "erweitert":
        if werte["xs"] > werte["L"]:
            fehler.append("Die Schnittstelle liegt außerhalb des Trägers: x_s darf nicht größer als L sein.")
        if not fehler and zerlege_lasten(werte)["F"] < 0:
            fehler.append("Die Einzellast zieht den Träger nach oben. Bitte φ und β so wählen, dass sie auf den Träger drückt.")
    return fehler


# ---------------------------------------------------------------------------
# Lasten: Anteile quer und längs zum Träger
# ---------------------------------------------------------------------------
def zerlege_lasten(werte):
    """Zerlegt die Lasten in Anteile quer (F, q1, q2) und längs (F_l, q1_l, q2_l) zum Träger.
    Quer ist nach unten positiv, längs in Richtung des rechten Endes. Beim waagerechten Träger
    mit senkrechten Lasten sind die Längsanteile null."""
    F = werte["F"] if werte["lastfall"] in ("einzellast", "beides") else 0.0
    q1 = werte["q"] if werte["lastfall"] in ("strecke", "beides") else 0.0
    q2, beta, phi, bezug = q1, 0.0, 90.0, "quer"
    if werte.get("umfang") == "erweitert":
        q2 = werte["q2"] if q1 or werte["lastfall"] != "einzellast" else 0.0
        if werte["system"] == "einfeld":
            beta, phi, bezug = werte["beta"], werte["phi"], werte["bezug"]
    winkel = math.radians(beta)
    cos, sin = math.cos(winkel), math.sin(winkel)
    quer, laengs = {"quer": (1.0, 0.0), "laenge": (cos, -sin), "grund": (cos ** 2, -sin * cos)}[bezug]
    dphi = math.radians(phi - beta)
    # 1e-15 kN aus cos(90°) auf null runden
    return {"F": F * math.sin(dphi), "F_l": round(-F * math.cos(dphi), 12),
            "q1": q1 * quer, "q2": q2 * quer, "q1_l": q1 * laengs, "q2_l": q2 * laengs,
            "beta": beta, "phi": phi, "bezug": bezug, "a": werte["a"], "L": werte["L"], "system": werte["system"]}


def streckenlast_bis(q1, q2, L, x):
    """Resultierende der (linearen) Streckenlast von 0 bis x und ihr Moment um den Schnitt x."""
    steigung = (q2 - q1) / L
    return q1 * x + steigung * x ** 2 / 2, q1 * x ** 2 / 2 + steigung * x ** 3 / 6


def berechne_auflagerkraefte(last):
    """Auflagerkräfte in kN: Einfeldträger (A_x, A_z, B), Kragträger (0, A_z, 0)."""
    L = last["L"]
    R, moment_rechts = streckenlast_bis(last["q1"], last["q2"], L, L)
    R_l, _ = streckenlast_bis(last["q1_l"], last["q2_l"], L, L)
    quer, laengs = last["F"] + R, last["F_l"] + R_l
    if last["system"] == "krag":
        return 0.0, quer, 0.0
    cos, sin = math.cos(math.radians(last["beta"])), math.sin(math.radians(last["beta"]))
    moment_A = last["F"] * last["a"] + R * L - moment_rechts  # Σ Last · Abstand von A
    B = moment_A / (L * cos)
    A_x = -(quer * sin + laengs * cos)
    A_z = quer * cos - laengs * sin - B
    return A_x, A_z, B


def berechne_schnittgroessen(last, x, rechts_der_last=False):
    """N, Q (kN) und M (kNm) an der Stelle x. Beim Kragträger ist M der Betrag.
    Genau unter der Einzellast springt Q: rechts_der_last wählt die Seite."""
    L, F, a = last["L"], last["F"], last["a"]
    vorbei = x > a or (x == a and rechts_der_last)  # liegt F links vom Schnitt?
    R, M_q = streckenlast_bis(last["q1"], last["q2"], L, x)
    if last["system"] == "krag":  # Gleichgewicht am rechten Teil
        gesamt, _ = streckenlast_bis(last["q1"], last["q2"], L, L)
        Q = gesamt - R + (0.0 if vorbei else F)
        # Streckenlast rechts vom Schnitt: von rechts gemessen beginnt sie mit q2
        q_x = last["q1"] + (last["q2"] - last["q1"]) * x / L
        rest = L - x
        M = q_x * rest ** 2 / 2 + (last["q2"] - q_x) * rest ** 2 / 3 + (F * (a - x) if x < a else 0.0)
        return 0.0, Q, M
    A_x, A_z, _ = berechne_auflagerkraefte(last)
    cos, sin = math.cos(math.radians(last["beta"])), math.sin(math.radians(last["beta"]))
    A_quer, A_laengs = A_z * cos - A_x * sin, A_x * cos + A_z * sin
    R_l, _ = streckenlast_bis(last["q1_l"], last["q2_l"], L, x)
    N = -A_laengs - R_l - (last["F_l"] if vorbei else 0.0)
    Q = A_quer - R - (F if vorbei else 0.0)
    M = A_quer * x - M_q - (F * (x - a) if vorbei else 0.0)
    return N, Q, M


def finde_max_moment(last):
    """Größtes Biegemoment und seine Lage (M, x). Es liegt dort, wo Q null ist oder das Vorzeichen wechselt."""
    if last["system"] == "krag":
        return berechne_schnittgroessen(last, 0.0)[2], 0.0
    links, rechts = 0.0, last["L"]
    for _ in range(60):  # Halbierungsverfahren: Q nimmt von links nach rechts ab
        mitte = (links + rechts) / 2
        if berechne_schnittgroessen(last, mitte)[1] > 0:
            links = mitte
        else:
            rechts = mitte
    x = (links + rechts) / 2
    return berechne_schnittgroessen(last, x)[2], x


def ist_grundfall(last):
    """True, wenn nur eine Einzellast oder nur eine Gleichstreckenlast wirkt (dann gibt es Tabellenformeln)."""
    return (last["q1"] == 0 and last["q2"] == 0) or (last["F"] == 0 and last["q1"] == last["q2"])


# ---------------------------------------------------------------------------
# Einzelne Rechenfunktionen
# ---------------------------------------------------------------------------
def berechne_traegheitsmoment(b, h):
    """I = b·h³/12, b und h in cm, Ergebnis in cm⁴."""
    return b * h ** 3 / 12


def berechne_widerstandsmoment(b, h):
    """W = b·h²/6, b und h in cm, Ergebnis in cm³."""
    return b * h ** 2 / 6


def berechne_biegespannung(M_max, W):
    """σ = M/W; M in kNm, W in cm³, Ergebnis in N/mm²."""
    return M_max * 1e6 / (W * 1e3)


def berechne_durchbiegung(system, lastfall, L, F, a, q, E, I):
    """Größte Durchbiegung in mm. Umrechnung: L in mm, F in N, q in N/mm, I in mm⁴."""
    L_mm, a_mm = L * 1000, a * 1000
    F_N = F * 1000
    q_Nmm = q  # 1 kN/m = 1 N/mm
    I_mm4 = I * 1e4
    EI = E * I_mm4
    if system == "einfeld":
        if lastfall == "einzellast":
            b = min(a_mm, L_mm - a_mm)  # kürzerer Abstand zum Auflager
            return F_N * b * (L_mm ** 2 - b ** 2) ** 1.5 / (9 * math.sqrt(3) * L_mm * EI)
        return 5 * q_Nmm * L_mm ** 4 / (384 * EI)
    if lastfall == "einzellast":
        return F_N * a_mm ** 2 * (3 * L_mm - a_mm) / (6 * EI)
    return q_Nmm * L_mm ** 4 / (8 * EI)


def durchbiegung_bei(last, E, I, x):
    """Durchbiegung w(x) in mm quer zum Träger: Anteile aus F, q (Rechteck) und q2 − q (Dreieck) addiert."""
    EI = E * I * 1e4 / 1e9  # N/mm² · mm⁴ → kN·m²  (1 kNm² = 10⁹ Nmm²)
    L, F, a, q, dq = last["L"], last["F"], last["a"], last["q1"], last["q2"] - last["q1"]
    if last["system"] == "einfeld":
        if x <= a:
            b = L - a
            w = F * b * x * (L ** 2 - b ** 2 - x ** 2) / (6 * L * EI)
        else:
            xr = L - x  # von rechts gemessen
            w = F * a * xr * (L ** 2 - a ** 2 - xr ** 2) / (6 * L * EI)
        w += q * x * (L ** 3 - 2 * L * x ** 2 + x ** 3) / (24 * EI)
        w += dq * x * (7 * L ** 4 - 10 * L ** 2 * x ** 2 + 3 * x ** 4) / (360 * L * EI)
    else:
        w = F * x ** 2 * (3 * a - x) / (6 * EI) if x <= a else F * a ** 2 * (3 * x - a) / (6 * EI)
        w += q * x ** 2 * (6 * L ** 2 - 4 * L * x + x ** 2) / (24 * EI)
        w += dq * x ** 2 * (20 * L ** 3 - 10 * L ** 2 * x + x ** 3) / (120 * L * EI)
    return w * 1000  # von m in mm


def finde_max_durchbiegung(last, E, I):
    """Größte Durchbiegung (w in mm, Lage x in m)."""
    L = last["L"]
    if last["system"] == "krag":
        return durchbiegung_bei(last, E, I, L), L
    links, rechts = 0.0, L
    for _ in range(100):  # Suchbereich um das Maximum immer weiter verkleinern
        x1, x2 = links + (rechts - links) / 3, rechts - (rechts - links) / 3
        if durchbiegung_bei(last, E, I, x1) < durchbiegung_bei(last, E, I, x2):
            links = x1
        else:
            rechts = x2
    x = (links + rechts) / 2
    return durchbiegung_bei(last, E, I, x), x


def berechne_verlauf(last, E, I, anzahl=121):
    """Verlauf entlang des Trägers als Liste (x in m, M in kNm, w in mm, Q in kN, N in kN).
    Einfeldträger: x vom linken Auflager. Kragträger: x von der Einspannung, M als Betrag."""
    L = last["L"]
    stellen = [(L * i / (anzahl - 1), False) for i in range(anzahl)]
    if last["F"]:
        stellen += [(last["a"], False), (last["a"], True)]  # Q springt unter der Einzellast
    punkte = []
    for x, rechts in sorted(set(stellen)):
        N, Q, M = berechne_schnittgroessen(last, x, rechts)
        punkte.append((x, M, durchbiegung_bei(last, E, I, x), Q, N))
    return punkte


# ---------------------------------------------------------------------------
# Gemeinsame Schnittstelle aller Themenmodule
# ---------------------------------------------------------------------------
def ermittle_ergebnis_bd1(werte):
    """Berechnet Auflagerkräfte, I, W, M_max, σ_max und w_max."""
    last = zerlege_lasten(werte)
    E, L, a = werte["E"], werte["L"], werte["a"]
    I = berechne_traegheitsmoment(werte["b"], werte["h"])
    W = berechne_widerstandsmoment(werte["b"], werte["h"])
    M, x_M = finde_max_moment(last)
    sigma = berechne_biegespannung(M, W)
    w, x_w = finde_max_durchbiegung(last, E, I)
    if ist_grundfall(last):  # genau die Tabellenformeln
        fall = "einzellast" if last["F"] else "strecke"
        w = berechne_durchbiegung(werte["system"], fall, L, last["F"], a, last["q1"], E, I)
    A_x, A_z, B = berechne_auflagerkraefte(last)
    ergebnis = {
        "I": I, "W": W, "M_max": M, "x_M": x_M, "sigma_max": sigma, "w_max": w, "x_w": x_w,
        "A_x": A_x, "A_z": A_z, "B": B,
        "tabelle": [
            # die zwei gesuchten Größen zuerst (werden groß angezeigt)
            ("Größte Biegespannung σ_max", formatiere(sigma), "N/mm²"),
            ("Größte Durchbiegung w_max", formatiere(w), "mm"),
            ("Größtes Biegemoment M_max", formatiere(M), "kNm"),
            ("Lage von M_max", formatiere(x_M), "m"),
        ],
        "grafik": {"typ": "biegung", "werte": dict(werte), "last": last, "verlauf": berechne_verlauf(last, E, I),
                   "M_max": M, "sigma_max": sigma, "w_max": w, "x_M": x_M},
    }
    if werte["system"] == "einfeld":
        ergebnis["tabelle"] += [
            ("Auflagerkraft A_x (Festlager links, nach rechts +)", formatiere(A_x), "kN"),
            ("Auflagerkraft A_z (Festlager links, nach oben +)", formatiere(A_z), "kN"),
            ("Auflagerkraft B (Loslager rechts, nach oben +)", formatiere(B), "kN"),
        ]
    else:
        ergebnis["tabelle"].append(("Einspannkraft A_z (nach oben +)", formatiere(A_z), "kN"))
    if werte.get("umfang") == "erweitert":
        N_l, Q_l, M_s = berechne_schnittgroessen(last, werte["xs"])
        N_r, Q_r, _ = berechne_schnittgroessen(last, werte["xs"], True)
        ergebnis.update({"N_s": N_l, "Q_s": Q_l, "Q_s_rechts": Q_r, "M_s": M_s})
        ergebnis["tabelle"] += [("Normalkraft N an der Stelle x_s", _links_rechts(N_l, N_r), "kN"),
                                ("Querkraft Q an der Stelle x_s", _links_rechts(Q_l, Q_r), "kN"),
                                ("Biegemoment M an der Stelle x_s", formatiere(M_s), "kNm")]
    ergebnis["tabelle"] += [("Flächenträgheitsmoment I", formatiere(I, 1), "cm⁴"),
                            ("Widerstandsmoment W", formatiere(W, 1), "cm³")]
    return ergebnis


def _links_rechts(links, rechts):
    """Ein Wert, oder zwei Werte „links / rechts“, wenn die Schnittgröße unter der Einzellast springt."""
    if abs(links - rechts) < 1e-9:
        return formatiere(links)
    return f"{formatiere(links)} / {formatiere(rechts)}"


def _summe(teile):
    return " + ".join(teile) or "0"


def rechenweg_lasten(werte, last):
    """Schritte, die nur bei Neigung, schräger Einzellast oder Trapezlast nötig sind."""
    f = formatiere
    schritte = []
    beta, phi = last["beta"], last["phi"]
    mit_q = werte["lastfall"] != "einzellast"
    if (beta or phi != 90) and werte["lastfall"] != "strecke":
        schritte.append({
            "titel": "Einzellast zerlegen",
            "formel": "F_quer = F · sin(φ − β),   F_längs = −F · cos(φ − β)",
            "eingesetzt": f"F_quer = {f(werte['F'])} kN · sin({f(phi, 1)}° − {f(beta, 1)}°)\n"
                          f"F_längs = −{f(werte['F'])} kN · cos({f(phi, 1)}° − {f(beta, 1)}°)",
            "ergebnis": f"F_quer = {f(last['F'])} kN,   F_längs = {f(last['F_l'])} kN",
        })
    if beta and mit_q:
        formeln = {"quer": ("q_quer = q", "1"), "laenge": ("q_quer = q · cos β,   q_längs = −q · sin β", f"cos {f(beta, 1)}°"),
                   "grund": ("q_quer = q · cos² β,   q_längs = −q · sin β · cos β", f"cos² {f(beta, 1)}°")}
        formel, faktor = formeln[last["bezug"]]
        schritte.append({
            "titel": "Streckenlast zerlegen",
            "formel": formel,
            "eingesetzt": f"q_quer = {f(werte['q'])} kN/m · {faktor}",
            "ergebnis": f"q_quer = {f(last['q1'])} kN/m,   q_längs = {f(last['q1_l'])} kN/m",
        })
    if last["q1"] != last["q2"]:
        L = last["L"]
        R1, R2 = last["q1"] * L, (last["q2"] - last["q1"]) * L / 2
        schritte.append({
            "titel": "Trapezlast zerlegen: Rechteck und Dreieck",
            "formel": "R1 = q · L  (bei L/2),   R2 = (q2 − q) · L / 2  (bei 2/3 · L)",
            "eingesetzt": f"R1 = {f(last['q1'])} kN/m · {f(L)} m\n"
                          f"R2 = ({f(last['q2'])} − {f(last['q1'])}) kN/m · {f(L)} m / 2",
            "ergebnis": f"R1 = {f(R1)} kN,   R2 = {f(R2)} kN",
        })
    return schritte


def rechenweg_auflager(last, A_x, A_z, B):
    """Auflagerkräfte des Einfeldträgers aus ΣM um A, ΣF_z und ΣF_x."""
    f = formatiere
    L, F, a, beta = last["L"], last["F"], last["a"], last["beta"]
    R1, R2 = last["q1"] * L, (last["q2"] - last["q1"]) * L / 2
    formel, zahlen = [], []
    if F:
        formel.append("F · a")
        zahlen.append(f"{f(F)} kN · {f(a)} m")
    if R1:
        formel.append("q · L · L/2")
        zahlen.append(f"{f(R1)} kN · {f(L / 2)} m")
    if R2:
        formel.append("R2 · 2/3 · L")
        zahlen.append(f"{f(R2)} kN · {f(2 / 3 * L)} m" if R2 > 0 else f"({f(R2)}) kN · {f(2 / 3 * L)} m")
    arm_f, arm_z = ("L · cos β", f"({f(L)} m · cos {f(beta, 1)}°)") if beta else ("L", f"{f(L)} m")
    index = "  (F, q = Anteile quer zum Träger)" if beta or last["phi"] != 90 else ""
    winkel = math.radians(beta)
    R_l, _ = streckenlast_bis(last["q1_l"], last["q2_l"], L, L)
    senkrecht = (F + R1 + R2) * math.cos(winkel) - (last["F_l"] + R_l) * math.sin(winkel)
    waagerecht = (F + R1 + R2) * math.sin(winkel) + (last["F_l"] + R_l) * math.cos(winkel)
    return [
        {"titel": "Auflagerkraft B aus ΣM um A", "formel": f"B = ({_summe(formel)}) / ({arm_f}){index}",
         "eingesetzt": f"B = ({_summe(zahlen)}) / {arm_z}", "ergebnis": f"B = {f(B)} kN"},
        {"titel": "Auflagerkraft A_z aus ΣF_z = 0", "formel": "A_z = ΣF_z − B  (alle Lasten, senkrechter Anteil)",
         "eingesetzt": f"A_z = {f(senkrecht)} kN − {f(B)} kN", "ergebnis": f"A_z = {f(A_z)} kN"},
        {"titel": "Auflagerkraft A_x aus ΣF_x = 0", "formel": "A_x = −ΣF_x  (alle Lasten, waagerechter Anteil)",
         "eingesetzt": f"A_x = −({f(waagerecht)} kN)", "ergebnis": f"A_x = {f(A_x)} kN"},
    ]


def rechenweg_max_moment(last, M, x_M):
    """Größtes Biegemoment: Tabellenformel im Grundfall, sonst über die Nullstelle der Querkraft."""
    f = formatiere
    L, F, a, q = last["L"], last["F"], last["a"], last["q1"]
    system = last["system"]
    if ist_grundfall(last):
        if system == "einfeld" and F:
            mf, me = "M_max = F · a · (L − a) / L", f"M_max = {f(F)} kN · {f(a)} m · ({f(L)} m − {f(a)} m) / {f(L)} m"
        elif system == "einfeld":
            mf, me = "M_max = q · L² / 8", f"M_max = {f(q)} kN/m · ({f(L)} m)² / 8"
        elif F:
            mf, me = "M_max = F · a  (an der Einspannung)", f"M_max = {f(F)} kN · {f(a)} m"
        else:
            mf, me = "M_max = q · L² / 2  (an der Einspannung)", f"M_max = {f(q)} kN/m · ({f(L)} m)² / 2"
        return [{"titel": "Größtes Biegemoment", "formel": mf, "eingesetzt": me, "ergebnis": f"M_max = {f(M)} kNm"}]

    dq = last["q2"] - q
    if system == "krag":
        formel, zahlen = [], []
        if F:
            formel.append("F · a")
            zahlen.append(f"{f(F)} kN · {f(a)} m")
        if q:
            formel.append("q · L² / 2")
            zahlen.append(f"{f(q)} kN/m · ({f(L)} m)² / 2")
        if dq:
            formel.append("(q2 − q) · L² / 3")
            zahlen.append(f"({f(dq)}) kN/m · ({f(L)} m)² / 3")
        return [{"titel": "Größtes Biegemoment", "formel": f"M_max = {_summe(formel)}  (an der Einspannung)",
                 "eingesetzt": f"M_max = {_summe(zahlen)}", "ergebnis": f"M_max = {f(M)} kNm"}]

    A = berechne_schnittgroessen(last, 0.0)[1]  # Querkraft am linken Auflager
    links_f, links_z = "Q(0) · x − q · x² / 2", f"{f(A)} kN · {f(x_M)} m − {f(q)} kN/m · ({f(x_M)} m)² / 2"
    if dq:
        links_f += " − (q2 − q) · x³ / (6 · L)"
        links_z += f" − ({f(dq)}) kN/m · ({f(x_M)} m)³ / (6 · {f(L)} m)"
    if F and x_M > a + 1e-9:
        links_f += " − F · (x − a)"
        links_z += f" − {f(F)} kN · ({f(x_M)} m − {f(a)} m)"
    unter_last = F and abs(x_M - a) < 1e-9
    return [
        {"titel": "Stelle des größten Moments", "formel": "M'(x) = Q(x) = 0  (oder Vorzeichenwechsel von Q unter der Einzellast)",
         "eingesetzt": f"Q(0) = {f(A)} kN\n" + ("Q wechselt unter der Einzellast das Vorzeichen." if unter_last
                                               else f"Q({f(x_M)} m) = 0"),
         "ergebnis": f"x = {f(x_M)} m"},
        {"titel": "Größtes Biegemoment", "formel": f"M(x) = {links_f}", "eingesetzt": f"M_max = {links_z}",
         "ergebnis": f"M_max = {f(M)} kNm"},
    ]


def rechenweg_durchbiegung(last, E, I, w, x_w):
    """Größte Durchbiegung: Tabellenformel im Grundfall, sonst Anteile an der Stelle x_w addiert."""
    f = formatiere
    L, F, a, q = last["L"], last["F"], last["a"], last["q1"]
    system = last["system"]
    if not ist_grundfall(last):
        leer = {**last, "F": 0.0, "q1": 0.0, "q2": 0.0}
        dq = last["q2"] - q
        anteile = []
        if F:
            anteile.append(("w_F", durchbiegung_bei({**leer, "F": F}, E, I, x_w)))
        if q:
            anteile.append(("w_q", durchbiegung_bei({**leer, "q1": q, "q2": q}, E, I, x_w)))
        if dq:
            anteile.append(("w_Dreieck", durchbiegung_bei({**leer, "q2": dq}, E, I, x_w)))
        return {"titel": "Größte Durchbiegung", "formel": f"w_max = {' + '.join(n for n, _ in anteile)}  (Überlagerung der Grundfälle an der Stelle x)",
                "eingesetzt": f"x = {f(x_w)} m\nw_max = " + " + ".join(f"{f(v)} mm" if v >= 0 else f"({f(v)}) mm" for _, v in anteile),
                "ergebnis": f"w_max = {f(w)} mm"}
    EI = f"{f(E, 0)} N/mm² · {f(I, 1)} · 10⁴ mm⁴"
    if system == "einfeld" and F:
        bb = min(a, L - a)
        wf = "w_max = F · b · (L² − b²)^1,5 / (9 · √3 · L · E · I),  b = kürzerer Abstand zum Auflager"
        we = f"w_max = {f(F * 1000, 0)} N · {f(bb * 1000, 0)} mm · (({f(L * 1000, 0)} mm)² − ({f(bb * 1000, 0)} mm)²)^1,5 / (9 · √3 · {f(L * 1000, 0)} mm · {EI})"
    elif system == "einfeld":
        wf = "w_max = 5 · q · L⁴ / (384 · E · I)"
        we = f"w_max = 5 · {f(q)} N/mm · ({f(L * 1000, 0)} mm)⁴ / (384 · {EI})"
    elif F:
        wf = "w_max = F · a² · (3L − a) / (6 · E · I)  (am freien Ende)"
        we = f"w_max = {f(F * 1000, 0)} N · ({f(a * 1000, 0)} mm)² · (3 · {f(L * 1000, 0)} mm − {f(a * 1000, 0)} mm) / (6 · {EI})"
    else:
        wf = "w_max = q · L⁴ / (8 · E · I)  (am freien Ende)"
        we = f"w_max = {f(q)} N/mm · ({f(L * 1000, 0)} mm)⁴ / (8 · {EI})"
    return {"titel": "Größte Durchbiegung", "formel": wf, "eingesetzt": we, "ergebnis": f"w_max = {f(w)} mm"}


def ermittle_rechenweg(werte):
    """Rechenweg Schritt für Schritt."""
    f = formatiere
    b, h = werte["b"], werte["h"]
    last = zerlege_lasten(werte)
    e = ermittle_ergebnis_bd1(werte)
    I, W, M, sigma = e["I"], e["W"], e["M_max"], e["sigma_max"]
    schritte = rechenweg_lasten(werte, last)
    if werte["system"] == "einfeld":
        schritte += rechenweg_auflager(last, e["A_x"], e["A_z"], e["B"])
    schritte += rechenweg_max_moment(last, M, e["x_M"])
    if werte.get("umfang") == "erweitert":
        xs = werte["xs"]
        Q_text = f"Q = {f(e['Q_s'])} kN"
        if abs(e["Q_s"] - e["Q_s_rechts"]) > 1e-9:  # Sprung unter der Einzellast
            Q_text += f" (links der Last),   Q = {f(e['Q_s_rechts'])} kN (rechts der Last)"
        teil = "linken" if werte["system"] == "einfeld" else "rechten"
        schritte.append({
            "titel": "Schnittgrößen an der Stelle x_s",
            "formel": f"Schnitt bei x_s, Gleichgewicht am {teil} Trägerteil:  ΣF_längs = 0,  ΣF_quer = 0,  ΣM = 0",
            "eingesetzt": f"x_s = {f(xs)} m",
            "ergebnis": f"N = {f(e['N_s'])} kN,   {Q_text},   M = {f(e['M_s'])} kNm",
        })
    schritte += [
        {"titel": "Flächenträgheitsmoment", "formel": "I = b · h³ / 12",
         "eingesetzt": f"I = {f(b)} cm · ({f(h)} cm)³ / 12", "ergebnis": f"I = {f(I, 1)} cm⁴"},
        {"titel": "Widerstandsmoment", "formel": "W = b · h² / 6",
         "eingesetzt": f"W = {f(b)} cm · ({f(h)} cm)² / 6", "ergebnis": f"W = {f(W, 1)} cm³"},
        {"titel": "Größte Biegespannung", "formel": "σ_max = M_max / W",
         "eingesetzt": f"σ_max = {f(M)} · 10⁶ Nmm / ({f(W, 1)} · 10³ mm³)",
         "ergebnis": f"σ_max = {f(sigma)} N/mm²"},
        rechenweg_durchbiegung(last, werte["E"], I, e["w_max"], e["x_w"]),
    ]
    return schritte


# ---------------------------------------------------------------------------
# Übungsmodus
# ---------------------------------------------------------------------------
NIVEAUS = [
    ("leicht", "Leicht", "Querschnittswerte und größtes Biegemoment. Gesucht ist W oder M_max."),
    ("mittel", "Mittel", "Einfeld- oder Kragträger, Einzellast oder Streckenlast. Gesucht ist die größte Biegespannung."),
    ("schwer", "Schwer", "Holz oder Stahl, beliebige Last. Gesucht ist die größte Durchbiegung."),
]

SYSTEMNAMEN = {"einfeld": "Ein Einfeldträger (links und rechts gelenkig gelagert)",
               "krag": "Ein Kragträger (links eingespannt)"}


def erzeuge_uebung(zufall=None, niveau="mittel"):
    """Erzeugt eine Übungsaufgabe mit zufälligen, sinnvollen Werten."""
    zufall = zufall or random.Random()
    system = zufall.choice(["einfeld", "krag"])
    lastfall = zufall.choice(["einzellast", "strecke"])
    # Kragträger kürzer, damit die Durchbiegung realistisch bleibt
    L = zufall.choice([2.0, 3.0, 4.0, 5.0, 6.0] if system == "einfeld" else [1.5, 2.0, 2.5, 3.0])
    F, q, a = 0.0, 0.0, L / 2
    if lastfall == "einzellast":
        F = float(zufall.randrange(5, 31, 5))
        if system == "einfeld":
            a = zufall.choice([L / 4, L / 2, 3 * L / 4])
        else:
            a = zufall.choice([L / 2, L])
    else:
        q = float(zufall.randrange(2, 11, 2))
    b = float(zufall.choice([8, 10, 12, 14, 16, 20]))
    h = float(zufall.choice([16, 20, 24, 28, 30]))
    E = 11000.0
    if niveau == "schwer" and zufall.random() < 0.5:
        E = 210000.0
    werte = {"system": system, "lastfall": lastfall, "L": L, "F": F, "a": a, "q": q, "b": b, "h": h, "E": E}
    ergebnis = ermittle_ergebnis_bd1(werte)

    f = formatiere
    text = f"{SYSTEMNAMEN[system]} hat die Länge L = {f(L)} m. "
    if lastfall == "einzellast":
        ort = "vom linken Auflager" if system == "einfeld" else "von der Einspannung"
        text += f"Eine Einzellast F = {f(F)} kN wirkt im Abstand a = {f(a)} m {ort}. "
    else:
        text += f"Über die ganze Länge wirkt eine Gleichstreckenlast q = {f(q)} kN/m. "
    text += f"Der Querschnitt ist ein Rechteck mit b = {f(b, 0)} cm und h = {f(h, 0)} cm"
    text += f", E = {f(E, 0)} N/mm² ({'Stahl' if E > 100000 else 'Nadelholz'})." if niveau == "schwer" else "."

    if niveau == "leicht":
        gesucht = zufall.choice(["W", "M_max"])
    elif niveau == "mittel":
        gesucht = "sigma_max"
    else:
        gesucht = "w_max"
    fragen = {
        "W": ("Wie groß ist das Widerstandsmoment W des Querschnitts?", "cm³"),
        "M_max": ("Wie groß ist das größte Biegemoment M_max (Betrag)?", "kNm"),
        "sigma_max": ("Wie groß ist die größte Biegespannung σ_max?", "N/mm²"),
        "w_max": ("Wie groß ist die größte Durchbiegung w_max?", "mm"),
    }
    frage, einheit = fragen[gesucht]
    tipps = {
        "W": "Tipp: Für ein Rechteck gilt W = b · h² / 6. Rechne in cm.",
        "M_max": "Tipp: Nimm die Formel aus der Tabelle für dein System und deinen Lastfall.",
        "sigma_max": "Tipp: Erst W = b · h² / 6 und M_max bestimmen, dann σ = M / W. Achte auf die Einheiten "
                     "(kNm in Nmm umrechnen: · 10⁶, cm³ in mm³: · 10³).",
        "w_max": "Tipp: I = b · h³ / 12 und dann die Tabellenformel. Am sichersten in N und mm rechnen.",
    }
    return {
        "text": text,
        "frage": frage,
        "gesucht": gesucht,
        "einheit": einheit,
        "niveau": niveau,
        "loesung": abs(ergebnis[gesucht]),
        "toleranz": 0.02,
        "tipp": tipps[gesucht],
        "werte": werte,
    }


def pruefe_antwort(antwort, loesung, toleranz=0.02):
    """True, wenn die Antwort höchstens um die relative Toleranz abweicht."""
    if loesung == 0:
        return abs(antwort) < 0.01
    return abs(antwort - loesung) <= toleranz * abs(loesung)