# Rechenkern M05-BD1-2627
"""Thema 9: Biegespannung und Durchbiegung.

Einfeldträger (gelenkig gelagert) oder Kragträger, Rechteckquerschnitt b × h.
Lastfall Einzellast F an der Stelle a oder Gleichstreckenlast q über die ganze Länge.

Einheiten: L, a in m; F in kN; q in kN/m; b, h in cm; E in N/mm².
Ergebnis: σ_max in N/mm², w_max in mm.
"""

import math
import random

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
    ("Spannungsverteilung", "Die Biegespannung ist über die Höhe linear verteilt: oben Druck, unten Zug "
     "(bei durchhängendem Träger). In der Mitte, der neutralen Faser, ist sie null."),
    ("Wo ist M_max?", "Einfeldträger: unter der Einzellast bzw. in Feldmitte bei Streckenlast. "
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


def berechne_verlauf(system, lastfall, L, F, a, q, E, I, anzahl=121):
    """Momentenverlauf M(x) in kNm (Betrag) und Biegelinie w(x) in mm entlang des Trägers.
    Einfeldträger: x vom linken Auflager. Kragträger: x von der Einspannung.
    Gibt eine Liste von (x in m, M in kNm, w in mm) zurück."""
    EI = E * I * 1e4 / 1e9  # N/mm² · mm⁴ → kN·m²  (1 kNm² = 10⁹ Nmm²)
    punkte = []
    for i in range(anzahl):
        x = L * i / (anzahl - 1)
        if system == "einfeld" and lastfall == "einzellast":
            b = L - a
            if x <= a:
                M = F * b * x / L
                w = F * b * x * (L ** 2 - b ** 2 - x ** 2) / (6 * L * EI)
            else:
                M = F * a * (L - x) / L
                xr = L - x  # von rechts gemessen
                w = F * a * xr * (L ** 2 - a ** 2 - xr ** 2) / (6 * L * EI)
        elif system == "einfeld":
            M = q * x * (L - x) / 2
            w = q * x * (L ** 3 - 2 * L * x ** 2 + x ** 3) / (24 * EI)
        elif lastfall == "einzellast":
            M = F * (a - x) if x < a else 0.0
            w = F * x ** 2 * (3 * a - x) / (6 * EI) if x <= a else F * a ** 2 * (3 * x - a) / (6 * EI)
        else:
            M = q * (L - x) ** 2 / 2
            w = q * x ** 2 * (6 * L ** 2 - 4 * L * x + x ** 2) / (24 * EI)
        punkte.append((x, M, w * 1000))  # w von m in mm
    return punkte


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
    verlauf = berechne_verlauf(werte["system"], werte["lastfall"], werte["L"], werte["F"],
                               werte["a"], werte["q"], werte["E"], I)
    return {
        "I": I, "W": W, "M_max": M, "sigma_max": sigma, "w_max": w,
        "tabelle": [
            # die zwei gesuchten Größen zuerst (werden groß angezeigt)
            ("Größte Biegespannung σ_max", formatiere(sigma), "N/mm²"),
            ("Größte Durchbiegung w_max", formatiere(w), "mm"),
            ("Größtes Biegemoment M_max", formatiere(M), "kNm"),
            ("Flächenträgheitsmoment I", formatiere(I, 1), "cm⁴"),
            ("Widerstandsmoment W", formatiere(W, 1), "cm³"),
        ],
        "grafik": {"typ": "biegung", "werte": dict(werte), "verlauf": verlauf,
                   "M_max": M, "sigma_max": sigma, "w_max": w},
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