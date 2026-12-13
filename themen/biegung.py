# Rechenkern M05-BD1-2627
"""Thema 9: Biegespannung und Durchbiegung.

Einfeldträger (gelenkig gelagert) oder Kragträger, Rechteckquerschnitt b × h.
Lastfall Einzellast F an der Stelle a oder Gleichstreckenlast q über die ganze Länge.

Einheiten: L, a in m; F in kN; q in kN/m; b, h in cm; E in N/mm².
Ergebnis: σ_max in N/mm², w_max in mm.
"""

import math

TITEL = "Biegespannung und Durchbiegung"
KURZ = "Größte Biegespannung und größte Durchbiegung am Einfeld- und Kragträger"

EINGABEN = [
    {"name": "system", "gruppe": "traeger", "label": "System", "art": "auswahl", "standard": "einfeld",
     "optionen": [("einfeld", "Einfeldträger"), ("krag", "Kragträger")]},
    {"name": "lastfall", "gruppe": "traeger", "label": "Lastfall", "art": "auswahl", "standard": "einzellast",
     "optionen": [("einzellast", "Einzellast F"), ("strecke", "Gleichstreckenlast q")]},
    {"name": "L", "gruppe": "traeger", "label": "Länge L", "einheit": "m", "standard": "4", "min": 0, "min_inklusiv": False,
     "regler": (0.5, 12, 0.5)},
    {"name": "F", "gruppe": "einzellast", "label": "Einzellast F", "einheit": "kN", "standard": "10", "min": 0, "regler": (0, 100, 1)},
    {"name": "a", "gruppe": "einzellast", "label": "Lage der Einzellast a (vom linken Auflager bzw. von der Einspannung)",
     "einheit": "m", "standard": "2", "min": 0, "min_inklusiv": False,
     "regler": (0.1, 12, 0.1)},
    {"name": "q", "gruppe": "streckenlast", "label": "Streckenlast q", "einheit": "kN/m", "standard": "5", "min": 0, "regler": (0, 50, 0.5)},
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
]
QUELLE = ("Gross, D.; Hauger, W.; Schröder, J.; Wall, W. A.: Technische Mechanik 2 – Elastostatik. "
          "Springer Vieweg, Kapitel „Balkenbiegung“; Schneider Bautabellen für Ingenieure.")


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
    if werte["lastfall"] not in ("einzellast", "strecke"):
        fehler.append("Unbekannter Lastfall.")
    if werte["lastfall"] == "einzellast":
        if werte["a"] > werte["L"]:
            fehler.append("Die Einzellast liegt außerhalb des Trägers: a darf nicht größer als L sein.")
        if werte["system"] == "einfeld" and werte["a"] >= werte["L"]:
            fehler.append("Beim Einfeldträger muss die Last zwischen den Auflagern liegen (0 < a < L).")
    return fehler


# ---------------------------------------------------------------------------
# Einzelne Rechenfunktionen
# ---------------------------------------------------------------------------
def berechne_traegheitsmoment(b, h):
    """I = b·h³/12, b und h in cm, Ergebnis in cm⁴."""
    return b * h ** 3 / 12


def berechne_widerstandsmoment(b, h):
    """W = b·h²/6, b und h in cm, Ergebnis in cm³."""
    return b * h ** 2 / 6


def berechne_max_moment(system, lastfall, L, F, a, q):
    """Größtes Biegemoment (Betrag) in kNm."""
    if system == "einfeld":
        if lastfall == "einzellast":
            return F * a * (L - a) / L
        return q * L ** 2 / 8
    if lastfall == "einzellast":
        return F * a
    return q * L ** 2 / 2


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


# ---------------------------------------------------------------------------
# Gemeinsame Schnittstelle aller Themenmodule
# ---------------------------------------------------------------------------
def ermittle_ergebnis_bd1(werte):
    """Berechnet I, W, M_max, σ_max und w_max."""
    I = berechne_traegheitsmoment(werte["b"], werte["h"])
    W = berechne_widerstandsmoment(werte["b"], werte["h"])
    M = berechne_max_moment(werte["system"], werte["lastfall"], werte["L"], werte["F"], werte["a"], werte["q"])
    sigma = berechne_biegespannung(M, W)
    w = berechne_durchbiegung(werte["system"], werte["lastfall"], werte["L"], werte["F"],
                              werte["a"], werte["q"], werte["E"], I)
    return {
        "I": I, "W": W, "M_max": M, "sigma_max": sigma, "w_max": w,
        "tabelle": [
            ("Flächenträgheitsmoment I", formatiere(I, 1), "cm⁴"),
            ("Widerstandsmoment W", formatiere(W, 1), "cm³"),
            ("Größtes Biegemoment M_max", formatiere(M), "kNm"),
            ("Größte Biegespannung σ_max", formatiere(sigma), "N/mm²"),
            ("Größte Durchbiegung w_max", formatiere(w), "mm"),
        ],
        "grafik": None,
    }


def ermittle_rechenweg(werte):
    """Rechenweg Schritt für Schritt."""
    f = formatiere
    b, h, L, F, a, q, E = (werte[k] for k in ("b", "h", "L", "F", "a", "q", "E"))
    system, lastfall = werte["system"], werte["lastfall"]
    I = berechne_traegheitsmoment(b, h)
    W = berechne_widerstandsmoment(b, h)
    M = berechne_max_moment(system, lastfall, L, F, a, q)
    sigma = berechne_biegespannung(M, W)
    w = berechne_durchbiegung(system, lastfall, L, F, a, q, E, I)
    schritte = [
        {"titel": "Flächenträgheitsmoment", "formel": "I = b · h³ / 12",
         "eingesetzt": f"I = {f(b)} cm · ({f(h)} cm)³ / 12", "ergebnis": f"I = {f(I, 1)} cm⁴"},
        {"titel": "Widerstandsmoment", "formel": "W = b · h² / 6",
         "eingesetzt": f"W = {f(b)} cm · ({f(h)} cm)² / 6", "ergebnis": f"W = {f(W, 1)} cm³"},
    ]
    if system == "einfeld" and lastfall == "einzellast":
        mf, me = "M_max = F · a · (L − a) / L", f"M_max = {f(F)} kN · {f(a)} m · ({f(L)} m − {f(a)} m) / {f(L)} m"
    elif system == "einfeld":
        mf, me = "M_max = q · L² / 8", f"M_max = {f(q)} kN/m · ({f(L)} m)² / 8"
    elif lastfall == "einzellast":
        mf, me = "M_max = F · a  (an der Einspannung)", f"M_max = {f(F)} kN · {f(a)} m"
    else:
        mf, me = "M_max = q · L² / 2  (an der Einspannung)", f"M_max = {f(q)} kN/m · ({f(L)} m)² / 2"
    schritte.append({"titel": "Größtes Biegemoment", "formel": mf, "eingesetzt": me,
                     "ergebnis": f"M_max = {f(M)} kNm"})
    schritte.append({"titel": "Größte Biegespannung", "formel": "σ_max = M_max / W",
                     "eingesetzt": f"σ_max = {f(M)} · 10⁶ Nmm / ({f(W, 1)} · 10³ mm³)",
                     "ergebnis": f"σ_max = {f(sigma)} N/mm²"})
    EI = f"{f(E, 0)} N/mm² · {f(I, 1)} · 10⁴ mm⁴"
    if system == "einfeld" and lastfall == "einzellast":
        bb = min(a, L - a)
        wf = "w_max = F · b · (L² − b²)^1,5 / (9 · √3 · L · E · I),  b = kürzerer Abstand zum Auflager"
        we = f"w_max = {f(F * 1000, 0)} N · {f(bb * 1000, 0)} mm · (({f(L * 1000, 0)} mm)² − ({f(bb * 1000, 0)} mm)²)^1,5 / (9 · √3 · {f(L * 1000, 0)} mm · {EI})"
    elif system == "einfeld":
        wf = "w_max = 5 · q · L⁴ / (384 · E · I)"
        we = f"w_max = 5 · {f(q)} N/mm · ({f(L * 1000, 0)} mm)⁴ / (384 · {EI})"
    elif lastfall == "einzellast":
        wf = "w_max = F · a² · (3L − a) / (6 · E · I)  (am freien Ende)"
        we = f"w_max = {f(F * 1000, 0)} N · ({f(a * 1000, 0)} mm)² · (3 · {f(L * 1000, 0)} mm − {f(a * 1000, 0)} mm) / (6 · {EI})"
    else:
        wf = "w_max = q · L⁴ / (8 · E · I)  (am freien Ende)"
        we = f"w_max = {f(q)} N/mm · ({f(L * 1000, 0)} mm)⁴ / (8 · {EI})"
    schritte.append({"titel": "Größte Durchbiegung", "formel": wf, "eingesetzt": we,
                     "ergebnis": f"w_max = {f(w)} mm"})
    return schritte
