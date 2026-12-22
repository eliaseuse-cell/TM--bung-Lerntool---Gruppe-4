# Rechenkern M05-BD1-2627
"""Thema 4: Kragträger (Hauptthema).

Einspannung links bei x = 0, freies Ende rechts bei x = L.
Lasten: eine Einzellast F, eine Gleichstreckenlast q (von x1 bis x2)
und ein Einzelmoment M0. Im Umfang „erweitert“ zusätzlich:
- Trapez- oder Dreieckslast: q an der Stelle x1, q2 an der Stelle x2 (linear dazwischen)
- waagerechte Kraft H am freien Ende (Normalkraft)
- seitlicher Versatz e der Einzellast F (Torsion, z. B. abgewinkelter Kragarm)

Vorzeichen:
- F und q positiv nach unten.
- M0 positiv gegen den Uhrzeigersinn (linksdrehend).
- Einspannkraft A_v positiv nach oben, Einspannmoment M_A positiv
  gegen den Uhrzeigersinn.
- Schnittgrößen nach der üblichen Konvention: Q positiv am rechten
  Schnittufer nach unten, M positiv, wenn die Unterseite gezogen wird.
"""

import random

TITEL = "Kragträger"
KURZ = "Einspannkraft, Einspannmoment, Querkraft- und Momentenverlauf"

ERWEITERT = {"umfang": ["erweitert"]}  # Felder, die nur im erweiterten Umfang erscheinen

EINGABEN = [
    {"name": "umfang", "gruppe": "traeger", "label": "Umfang", "art": "auswahl", "standard": "einfach",
     "optionen": [("einfach", "Einfach"), ("erweitert", "Erweitert (Trapezlast, Kraft H, Torsion)")]},
    {"name": "L", "gruppe": "traeger", "label": "Länge L", "einheit": "m", "standard": "4", "min": 0, "min_inklusiv": False,
     "regler": (0.5, 10, 0.5)},
    {"name": "F", "gruppe": "einzellast", "label": "Einzellast F (nach unten +)", "einheit": "kN", "standard": "10", "regler": (-50, 50, 1)},
    {"name": "a", "gruppe": "einzellast", "label": "Lage der Einzellast a", "einheit": "m", "standard": "4", "min": 0,
     "regler": (0, 10, 0.1)},
    {"name": "e", "nur": ERWEITERT, "gruppe": "einzellast", "label": "Seitlicher Versatz e der Einzellast (Torsion)", "einheit": "m",
     "standard": "0", "min": 0, "regler": (0, 5, 0.1)},
    {"name": "H", "nur": ERWEITERT, "gruppe": "einzellast", "label": "Waagerechte Kraft H am freien Ende (nach rechts +)", "einheit": "kN",
     "standard": "0", "regler": (-50, 50, 1)},
    {"name": "q", "gruppe": "streckenlast", "label": "Streckenlast q (nach unten +)", "einheit": "kN/m", "standard": "5", "regler": (-20, 20, 0.5)},
    {"name": "q2", "nur": ERWEITERT, "gruppe": "streckenlast", "label": "Streckenlast am Ende q2 (bei x2; bei x1 gilt q)", "einheit": "kN/m",
     "standard": "5", "regler": (-20, 20, 0.5)},
    {"name": "x1", "gruppe": "streckenlast", "label": "Streckenlast von x1", "einheit": "m", "standard": "0", "min": 0,
     "regler": (0, 10, 0.1)},
    {"name": "x2", "gruppe": "streckenlast", "label": "Streckenlast bis x2", "einheit": "m", "standard": "2", "min": 0,
     "regler": (0, 10, 0.1)},
    {"name": "M0", "gruppe": "moment", "label": "Einzelmoment M0 (linksdrehend +)", "einheit": "kNm", "standard": "0", "regler": (-50, 50, 1)},
    {"name": "xm", "gruppe": "moment", "label": "Lage des Einzelmoments xm", "einheit": "m", "standard": "4", "min": 0,
     "regler": (0, 10, 0.1)},
]

ERKLAERUNG = [
    ("Kragträger", "Ein Balken, der an einem Ende fest eingespannt und am anderen Ende frei ist. "
     "Die Einspannung kann eine vertikale Kraft, eine horizontale Kraft und ein Moment aufnehmen."),
    ("Einspannkraft A_v", "Aus ΣF_z = 0: Die Einspannung trägt die Summe aller senkrechten Lasten. "
     "A_v = F + q·l_q mit l_q = x2 − x1."),
    ("Einspannmoment M_A", "Aus ΣM_A = 0 um die Einspannung: M_A = F·a + q·l_q·x_s − M0. "
     "x_s ist der Schwerpunkt der Streckenlast, x_s = (x1 + x2)/2."),
    ("Dreiecks- und Trapezlast", "Die Resultierende ist der Flächeninhalt der Last, sie wirkt im Schwerpunkt. "
     "Ein Trapez teilt man in ein Rechteck (Schwerpunkt bei l/2) und ein Dreieck (Schwerpunkt bei 2/3 · l, zur größeren Last hin)."),
    ("Torsionsmoment M_T", "Greift F seitlich versetzt an (Abstand e), verdreht die Last den Träger: M_T = F·e. "
     "Das ist der Sonderfall Trägerrost aus der Vorlesung."),
    ("Querkraft Q(x)", "Schnitt an der Stelle x, Gleichgewicht am rechten Teil (dort liegen keine "
     "Lagerkräfte): Q(x) ist die Summe der Lasten rechts vom Schnitt. Bei einer Einzellast springt Q, "
     "unter einer Streckenlast verläuft Q linear."),
    ("Biegemoment M(x)", "Momentengleichgewicht am rechten Teil um die Schnittstelle: "
     "M(x) = −Σ F_i·(a_i − x) + Σ M0. Unter einer Streckenlast ist M eine Parabel, bei einem "
     "Einzelmoment springt M. Es gilt dM/dx = Q."),
    ("Größtes Moment", "Beim Kragträger mit Lasten in eine Richtung liegt das betragsgrößte "
     "Moment an der Einspannung: |M_max| = |M_A|."),
]
QUELLE = ("Gross, D.; Hauger, W.; Schröder, J.; Wall, W. A.: Technische Mechanik 1 – Statik, "
          "Kapitel „Balken, Rahmen, Bogen“. 15. Auflage. Berlin, Heidelberg: Springer Vieweg, 2024. "
          "ISBN 978-3-662-69442-8. "
          "Volz, M.: Technische Mechanik 1 – Statik starrer Körper. Vorlesungsbegleitende Unterlagen. THWS, Fakultät für Architektur und Bauingenieurwesen, Kapitel 2.8 „Die Resultierende einer Gruppe paralleler Kräfte“ (Linienlast), 2.9 „Gleichgewichtsbedingungen für den starren Körper“ (Stand 05.10.2026), Kapitel 3.1 „Das Lager oder Auflager“ (feste Einspannung, 3-wertig) und 3.2 „Statisch bestimmte Lagerung eines starren Körpers“ sowie Kapitel 5 „Innere Kräfte und Momente“, Abschnitt 5.3 (Balken), S. 5-29 bis 5-36 (Stand 21.11.2026).")


# ---------------------------------------------------------------------------
# Hilfsfunktion
# ---------------------------------------------------------------------------
def formatiere(zahl, stellen=2):
    """Zahl mit Komma als Dezimaltrennzeichen und fester Stellenzahl."""
    if abs(zahl) < 0.5 * 10 ** (-stellen):
        zahl = 0.0
    return f"{zahl:.{stellen}f}".replace(".", ",")


def klammer(zahl, stellen=2):
    """Wie formatiere, aber negative Zahlen in Klammern, z. B. (−5,00), damit kein „+ -5“ entsteht."""
    text = formatiere(zahl, stellen)
    return f"({text})" if text.startswith("-") else text


# ---------------------------------------------------------------------------
# Prüfung der Eingaben (physikalisch sinnvoll?)
# ---------------------------------------------------------------------------
def pruefe_werte(werte):
    """Gibt eine Liste mit Fehlermeldungen zurück (leer = alles in Ordnung)."""
    fehler = []
    L = werte["L"]
    if werte["a"] > L:
        fehler.append("Die Einzellast liegt außerhalb des Trägers: a darf nicht größer als L sein.")
    if werte["xm"] > L:
        fehler.append("Das Einzelmoment liegt außerhalb des Trägers: xm darf nicht größer als L sein.")
    if hat_streckenlast(werte):
        if werte["x2"] > L:
            fehler.append("Die Streckenlast endet außerhalb des Trägers: x2 darf nicht größer als L sein.")
        if werte["x2"] <= werte["x1"]:
            fehler.append("Bei der Streckenlast muss x2 größer als x1 sein.")
    return fehler


# ---------------------------------------------------------------------------
# Einzelne Rechenfunktionen (je Größe eine Funktion)
# ---------------------------------------------------------------------------
def erweiterte_werte(werte):
    """Gibt (q2, H, e) zurück. Im einfachen Umfang ist die Streckenlast gleichmäßig und H = e = 0."""
    if werte.get("umfang") != "erweitert":
        return werte["q"], 0.0, 0.0
    return werte["q2"], werte["H"], werte["e"]


def hat_streckenlast(werte):
    return werte["q"] != 0 or erweiterte_werte(werte)[0] != 0


def berechne_streckenlast_resultierende(q, x1, x2, q2=None):
    """Resultierende R in kN: Fläche der Last, (q + q2)/2 · (x2 − x1). Ohne q2: Gleichstreckenlast."""
    q2 = q if q2 is None else q2
    return (q + q2) / 2 * (x2 - x1)


def berechne_streckenlast_moment(q, x1, x2, q2=None):
    """Moment der Streckenlast um x = 0 in kNm: Rechteck q im Abstand x1 + l/2, Dreieck (q2 − q) bei x1 + 2/3·l."""
    q2 = q if q2 is None else q2
    laenge = x2 - x1
    rechteck = q * laenge * (x1 + laenge / 2)
    dreieck = (q2 - q) * laenge / 2 * (x1 + 2 / 3 * laenge)
    return rechteck + dreieck


def berechne_streckenlast_schwerpunkt(x1, x2, q=1.0, q2=None):
    """Lage der Resultierenden x_s in m (bei Gleichstreckenlast die Mitte). None, wenn R = 0 ist."""
    R = berechne_streckenlast_resultierende(q, x1, x2, q2)
    return berechne_streckenlast_moment(q, x1, x2, q2) / R if abs(R) > 1e-12 else None


def berechne_einspannkraft(F, q, x1, x2, q2=None):
    """Vertikale Einspannkraft A_v (nach oben +) aus ΣF_z = 0."""
    return F + berechne_streckenlast_resultierende(q, x1, x2, q2)


def berechne_einspannmoment(F, a, q, x1, x2, M0, q2=None):
    """Einspannmoment M_A (gegen Uhrzeigersinn +) aus ΣM_A = 0."""
    return F * a + berechne_streckenlast_moment(q, x1, x2, q2) - M0


def streckenlast_rechts(x, werte):
    """Teil der Streckenlast rechts vom Schnitt x: (Anfang, Länge, Wert am Anfang, Wert am Ende) oder None."""
    if not hat_streckenlast(werte):
        return None
    q, x1, x2 = werte["q"], werte["x1"], werte["x2"]
    q2 = erweiterte_werte(werte)[0]
    anfang = max(x, x1)
    if x2 - anfang <= 0:
        return None
    q_anfang = q + (q2 - q) * (anfang - x1) / (x2 - x1)
    return anfang, x2 - anfang, q_anfang, q2


def querkraft(x, werte):
    """Querkraft Q(x) aus dem Gleichgewicht am rechten Teil."""
    Q = 0.0
    if werte["a"] > x:
        Q += werte["F"]
    last = streckenlast_rechts(x, werte)
    if last:
        _, laenge, qa, qe = last
        Q += (qa + qe) / 2 * laenge
    return Q


def biegemoment(x, werte):
    """Biegemoment M(x) aus dem Gleichgewicht am rechten Teil."""
    M = 0.0
    if werte["a"] > x:
        M -= werte["F"] * (werte["a"] - x)
    last = streckenlast_rechts(x, werte)
    if last:
        anfang, laenge, qa, qe = last
        M -= qa * laenge * (anfang - x + laenge / 2)                 # Rechteck
        M -= (qe - qa) * laenge / 2 * (anfang - x + 2 / 3 * laenge)  # Dreieck
    if werte["xm"] > x:
        M += werte["M0"]
    return M


def torsionsmoment(x, werte):
    """Torsionsmoment M_T(x) = F · e links von der Einzellast, sonst 0."""
    return werte["F"] * erweiterte_werte(werte)[2] if werte["a"] > x else 0.0


def moment_rechenweg(x, werte):
    """Rechenweg-Text für M an der Stelle x (Gleichgewicht am rechten Teil), nur Lasten rechts vom Schnitt.
    Gibt (formel, eingesetzt) zurück."""
    f = formatiere
    formel, zahlen = [], []
    if werte["a"] > x:
        formel.append("− F · (a − x)")
        zahlen.append(f"− {klammer(werte['F'])} kN · ({f(werte['a'])} m − {f(x)} m)")
    last = streckenlast_rechts(x, werte)
    if last:
        anfang, laenge, qa, qe = last
        s_txt = "x" if anfang == x else "x1"
        name = "q" if abs(qa - werte["q"]) < 1e-12 else "q(x)"
        formel.append(f"− {name} · (x2 − {s_txt}) · ((x2 + {s_txt}) / 2 − x)")
        zahlen.append(f"− {klammer(qa)} kN/m · ({f(werte['x2'])} m − {f(anfang)} m) · "
                      f"(({f(werte['x2'])} m + {f(anfang)} m) / 2 − {f(x)} m)")
        if abs(qe - qa) > 1e-12:
            formel.append(f"− (q2 − {name}) · (x2 − {s_txt}) / 2 · ({s_txt} + 2/3 · (x2 − {s_txt}) − x)")
            zahlen.append(f"− ({f(qe)} − {klammer(qa)}) kN/m · {f(laenge)} m / 2 · "
                          f"({f(anfang)} m + 2/3 · {f(laenge)} m − {f(x)} m)")
    if werte["xm"] > x and werte["M0"] != 0:
        formel.append("+ M0")
        zahlen.append(f"+ {klammer(werte['M0'])} kNm")

    def verbinde(teile):
        text = " ".join(teile) or "0"
        if text.startswith("+ "):
            return text[2:]
        if text.startswith("− "):
            return "−" + text[2:]
        return text
    return verbinde(formel), verbinde(zahlen)


def berechne_verlauf(werte, anzahl=200):
    """Liste von Punkten (x, Q, M). An Sprungstellen werden zwei Punkte erzeugt."""
    L = werte["L"]
    stellen = {L * i / anzahl for i in range(anzahl + 1)}
    sprungstellen = [werte["a"], werte["xm"]]
    if hat_streckenlast(werte):
        sprungstellen += [werte["x1"], werte["x2"]]
    eps = L * 1e-6
    for s in sprungstellen:
        for x in (s - eps, s, s + eps):
            if 0 <= x <= L:
                stellen.add(x)
    punkte = []
    for x in sorted(stellen):
        punkte.append((x, querkraft(x, werte), biegemoment(x, werte)))
    return punkte


def berechne_max_moment(werte):
    """Betragsgrößtes Moment und seine Lage: (M, x)."""
    punkte = berechne_verlauf(werte)
    x, _, M = max(punkte, key=lambda p: abs(p[2]))
    return M, x


# ---------------------------------------------------------------------------
# Gemeinsame Schnittstelle aller Themenmodule
# ---------------------------------------------------------------------------
def ermittle_ergebnis_bd1(werte):
    """Berechnet alle Ergebnisse. werte: Dictionary mit Zahlen (float)."""
    q, x1, x2 = werte["q"], werte["x1"], werte["x2"]
    q2, H, e = erweiterte_werte(werte)
    A_v = berechne_einspannkraft(werte["F"], q, x1, x2, q2)
    M_A = berechne_einspannmoment(werte["F"], werte["a"], q, x1, x2, werte["M0"], q2)
    M_max, x_max = berechne_max_moment(werte)
    ergebnis = {
        "A_v": A_v,
        "A_h": -H,
        "M_A": M_A,
        "M_T": werte["F"] * e,
        "R": berechne_streckenlast_resultierende(q, x1, x2, q2),
        "x_s": berechne_streckenlast_schwerpunkt(x1, x2, q, q2),
        "M_max": M_max,
        "x_max": x_max,
        "tabelle": [
            ("Einspannkraft vertikal A_v (nach oben +)", formatiere(A_v), "kN"),
            ("Einspannkraft horizontal A_h", formatiere(-H), "kN"),
            ("Einspannmoment M_A (gegen Uhrzeigersinn +)", formatiere(M_A), "kNm"),
            ("Querkraft an der Einspannung Q(0)", formatiere(querkraft(0, werte)), "kN"),
            ("Biegemoment an der Einspannung M(0)", formatiere(biegemoment(0, werte)), "kNm"),
            ("Betragsgrößtes Biegemoment M_max", formatiere(M_max), "kNm"),
            ("Lage von M_max", formatiere(x_max), "m"),
        ],
        "grafik": {"typ": "kragtraeger", "werte": {**werte, "q2": q2, "H": H, "e": e}, "verlauf": berechne_verlauf(werte)},
    }
    if werte.get("umfang") == "erweitert":
        if ergebnis["x_s"] is not None:
            ergebnis["tabelle"] += [("Resultierende der Streckenlast R", formatiere(ergebnis["R"]), "kN"),
                                    ("Lage der Resultierenden x_s", formatiere(ergebnis["x_s"]), "m")]
        ergebnis["tabelle"] += [("Normalkraft N (im ganzen Träger, Zug +)", formatiere(H), "kN"),
                                ("Torsionsmoment M_T (von x = 0 bis a)", formatiere(ergebnis["M_T"]), "kNm")]
    return ergebnis


def ermittle_rechenweg(werte):
    """Rechenweg als Liste von Schritten (Titel, Formel, eingesetzt, Ergebnis)."""
    F, a, q, x1, x2, M0, L = (werte[k] for k in ("F", "a", "q", "x1", "x2", "M0", "L"))
    q2, H, e = erweiterte_werte(werte)
    f = formatiere
    schritte = []
    gleichmaessig = q2 == q
    R = 0.0
    if q != 0 and gleichmaessig:
        R = berechne_streckenlast_resultierende(q, x1, x2)
        xs = berechne_streckenlast_schwerpunkt(x1, x2)
        schritte.append({
            "titel": "Resultierende der Streckenlast",
            "formel": "R = q · (x2 − x1)",
            "eingesetzt": f"R = {klammer(q)} kN/m · ({f(x2)} m − {f(x1)} m)",
            "ergebnis": f"R = {f(R)} kN",
        })
        schritte.append({
            "titel": "Lage der Resultierenden",
            "formel": "x_s = (x1 + x2) / 2",
            "eingesetzt": f"x_s = ({f(x1)} m + {f(x2)} m) / 2",
            "ergebnis": f"x_s = {f(xs)} m",
        })
        moment_formel, moment_zahlen = "R·x_s", f"{klammer(R)} kN · {f(xs)} m"
    elif not gleichmaessig:
        laenge = x2 - x1
        R1, R2 = q * laenge, (q2 - q) * laenge / 2
        s1, s2 = x1 + laenge / 2, x1 + 2 / 3 * laenge
        R = R1 + R2
        schritte.append({
            "titel": "Trapezlast zerlegen: Rechteck und Dreieck",
            "formel": "R1 = q · (x2 − x1),   R2 = (q2 − q) · (x2 − x1) / 2",
            "eingesetzt": f"R1 = {klammer(q)} kN/m · {f(laenge)} m\n"
                          f"R2 = ({f(q2)} − {klammer(q)}) kN/m · {f(laenge)} m / 2",
            "ergebnis": f"R1 = {f(R1)} kN,   R2 = {f(R2)} kN,   R = R1 + R2 = {f(R)} kN",
        })
        schritte.append({
            "titel": "Lage der beiden Teilkräfte",
            "formel": "s1 = x1 + (x2 − x1) / 2,   s2 = x1 + 2/3 · (x2 − x1)",
            "eingesetzt": f"s1 = {f(x1)} m + {f(laenge)} m / 2\ns2 = {f(x1)} m + 2/3 · {f(laenge)} m",
            "ergebnis": f"s1 = {f(s1)} m,   s2 = {f(s2)} m",
        })
        gesamt = berechne_streckenlast_schwerpunkt(x1, x2, q, q2)
        if gesamt is not None:
            schritte.append({
                "titel": "Lage der gesamten Resultierenden",
                "formel": "x_s = (R1 · s1 + R2 · s2) / R",
                "eingesetzt": f"x_s = ({klammer(R1)} kN · {f(s1)} m + {klammer(R2)} kN · {f(s2)} m) / {klammer(R)} kN",
                "ergebnis": f"x_s = {f(gesamt)} m",
            })
        moment_formel = "R1·s1 + R2·s2"
        moment_zahlen = f"{klammer(R1)} kN · {f(s1)} m + {klammer(R2)} kN · {f(s2)} m"
    else:
        moment_formel, moment_zahlen = "R·x_s", f"{f(0.0)} kN · {f(0.0)} m"
    A_v = berechne_einspannkraft(F, q, x1, x2, q2)
    schritte.append({
        "titel": "Horizontales Gleichgewicht",
        "formel": "ΣF_x = 0:  A_h + H = 0  ⇒  A_h = −H" if H else "ΣF_x = 0:  A_h = 0",
        "eingesetzt": f"A_h = −{klammer(H)} kN" if H else "Es wirken keine horizontalen Lasten.",
        "ergebnis": f"A_h = {f(-H)} kN" + (f",   N = H = {f(H)} kN" if H else ""),
    })
    schritte.append({
        "titel": "Vertikales Gleichgewicht",
        "formel": "ΣF_z = 0:  A_v − F − R = 0  ⇒  A_v = F + R",
        "eingesetzt": f"A_v = {klammer(F)} kN + {klammer(R)} kN",
        "ergebnis": f"A_v = {f(A_v)} kN",
    })
    M_A = berechne_einspannmoment(F, a, q, x1, x2, M0, q2)
    schritte.append({
        "titel": "Momentengleichgewicht um die Einspannung",
        "formel": f"ΣM_A = 0  ⇒  M_A = F·a + {moment_formel} − M0" if not gleichmaessig else
                  "ΣM_A = 0:  M_A − F·a − R·x_s + M0 = 0  ⇒  M_A = F·a + R·x_s − M0",
        "eingesetzt": f"M_A = {klammer(F)} kN · {f(a)} m + {moment_zahlen} − {klammer(M0)} kNm",
        "ergebnis": f"M_A = {f(M_A)} kNm",
    })
    if e and F:
        schritte.append({
            "titel": "Torsionsmoment durch die versetzte Last",
            "formel": "M_T = F · e",
            "eingesetzt": f"M_T = {klammer(F)} kN · {f(e)} m",
            "ergebnis": f"M_T = {f(F * e)} kNm  (von der Einspannung bis x = a)",
        })
    schritte.append({
        "titel": "Schnittgrößen an der Einspannung (x = 0)",
        "formel": "Q(0) = A_v,   M(0) = −M_A",
        "eingesetzt": f"Q(0) = {f(A_v)} kN,   M(0) = −{klammer(M_A)} kNm",
        "ergebnis": f"Q(0) = {f(querkraft(0, werte))} kN,   M(0) = {f(biegemoment(0, werte))} kNm",
    })
    schritte.append({
        "titel": "Schnittgrößen am freien Ende (x = L)",
        "formel": "Q(L) = 0,   M(L) = 0  (rechts vom Schnitt liegen keine Lasten mehr)",
        "eingesetzt": f"x = L = {f(L)} m",
        "ergebnis": f"Q(L) = {f(querkraft(L, werte))} kN,   M(L) = {f(biegemoment(L, werte))} kNm",
    })
    M_max, x_max = berechne_max_moment(werte)
    mf, me = moment_rechenweg(x_max, werte)
    schritte.append({
        "titel": "Betragsgrößtes Biegemoment",
        "formel": f"Schnitt an der Stelle x, Gleichgewicht am rechten Teil:  M(x) = {mf}",
        "eingesetzt": f"Größtes |M(x)| im Momentenverlauf bei x = {f(x_max)} m\nM({f(x_max)} m) = {me}",
        "ergebnis": f"M_max = {f(M_max)} kNm  (bei x = {f(x_max)} m)",
    })
    return schritte


# ---------------------------------------------------------------------------
# Übungsmodus (nur im Hauptthema)
# ---------------------------------------------------------------------------
NIVEAUS = [
    ("leicht", "Leicht", "Nur eine Einzellast am freien Ende. Gesucht ist die Einspannkraft oder das Moment."),
    ("mittel", "Mittel", "Einzellast an beliebiger Stelle, oft zusätzlich eine Streckenlast über die ganze Länge."),
    ("schwer", "Schwer", "Einzellast, Streckenlast auf einem Teilstück und ein Einzelmoment."),
]


def erzeuge_uebung(zufall=None, niveau="mittel"):
    """Erzeugt eine Übungsaufgabe mit zufälligen, sinnvollen Werten.
    niveau: "leicht", "mittel" (Standard) oder "schwer"."""
    zufall = zufall or random.Random()
    L = zufall.choice([2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0, 6.0])
    F = float(zufall.randrange(5, 41, 5))
    q, x1, x2, M0 = 0.0, 0.0, 0.0, 0.0
    if niveau == "leicht":
        a = L
    elif niveau == "schwer":
        L = zufall.choice([2.0, 3.0, 4.0, 5.0, 6.0])  # Viertelpunkte bleiben runde Zahlen
        a = zufall.choice([L / 4, L / 2, 3 * L / 4, L])
        q = float(zufall.randrange(2, 13, 2))
        x1 = zufall.choice([0.0, L / 4, L / 2])
        x2 = zufall.choice([v for v in (L / 2, 3 * L / 4, L) if v > x1])
        M0 = float(zufall.randrange(2, 11, 2))
    else:
        a = zufall.choice([L / 2, L])
        if zufall.random() < 0.5:
            q, x1, x2 = float(zufall.randrange(2, 13, 2)), 0.0, L
    werte = {"L": L, "F": F, "a": a, "q": q, "x1": x1, "x2": x2, "M0": M0, "xm": L}
    gesucht = "M_A" if niveau == "schwer" else zufall.choice(["A_v", "M_A"])
    f = formatiere
    text = f"Ein Kragträger der Länge L = {f(L)} m ist links eingespannt. "
    text += f"Eine Einzellast F = {f(F)} kN wirkt bei a = {f(a)} m nach unten. "
    if q and x1 == 0 and x2 == L:
        text += f"Zusätzlich wirkt über die ganze Länge eine Streckenlast q = {f(q)} kN/m. "
    elif q:
        text += f"Zusätzlich wirkt von x1 = {f(x1)} m bis x2 = {f(x2)} m eine Streckenlast q = {f(q)} kN/m. "
    if M0:
        text += f"Am freien Ende greift ein linksdrehendes Einzelmoment M0 = {f(M0)} kNm an. "
    if gesucht == "A_v":
        frage, einheit = "Wie groß ist die vertikale Einspannkraft A_v?", "kN"
    else:
        frage, einheit = "Wie groß ist das Einspannmoment M_A (Betrag)?", "kNm"
    loesung = ermittle_ergebnis_bd1(werte)[gesucht]
    return {
        "text": text,
        "frage": frage,
        "gesucht": gesucht,
        "einheit": einheit,
        "niveau": niveau,
        "loesung": abs(loesung),
        "toleranz": 0.02,
        "tipp": ("Tipp: Stellen Sie das Gleichgewicht um die Einspannung auf und ersetzen Sie "
                 "die Streckenlast durch ihre Resultierende. Versuchen Sie es noch einmal "
                 "oder lassen Sie sich den Lösungsweg zeigen."),
        "werte": werte,
    }


def pruefe_antwort(antwort, loesung, toleranz=0.02):
    """True, wenn die Antwort höchstens um die relative Toleranz abweicht."""
    if loesung == 0:
        return abs(antwort) < 0.01
    return abs(antwort - loesung) <= toleranz * abs(loesung)
