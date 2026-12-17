# Rechenkern M05-BD1-2627
"""Thema 4: Kragträger (Hauptthema).

Einspannung links bei x = 0, freies Ende rechts bei x = L.
Lasten: eine Einzellast F, eine Gleichstreckenlast q (von x1 bis x2)
und ein Einzelmoment M0.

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

EINGABEN = [
    {"name": "L", "gruppe": "traeger", "label": "Länge L", "einheit": "m", "standard": "4", "min": 0, "min_inklusiv": False,
     "regler": (0.5, 10, 0.5)},
    {"name": "F", "gruppe": "einzellast", "label": "Einzellast F (nach unten +)", "einheit": "kN", "standard": "10", "regler": (-50, 50, 1)},
    {"name": "a", "gruppe": "einzellast", "label": "Lage der Einzellast a", "einheit": "m", "standard": "4", "min": 0,
     "regler": (0, 10, 0.1)},
    {"name": "q", "gruppe": "streckenlast", "label": "Streckenlast q (nach unten +)", "einheit": "kN/m", "standard": "5", "regler": (-20, 20, 0.5)},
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
    if werte["q"] != 0:
        if werte["x2"] > L:
            fehler.append("Die Streckenlast endet außerhalb des Trägers: x2 darf nicht größer als L sein.")
        if werte["x2"] <= werte["x1"]:
            fehler.append("Bei der Streckenlast muss x2 größer als x1 sein.")
    return fehler


# ---------------------------------------------------------------------------
# Einzelne Rechenfunktionen (je Größe eine Funktion)
# ---------------------------------------------------------------------------
def berechne_streckenlast_resultierende(q, x1, x2):
    """Resultierende R = q·(x2 − x1) in kN."""
    return q * (x2 - x1)


def berechne_streckenlast_schwerpunkt(x1, x2):
    """Lage der Resultierenden x_s = (x1 + x2)/2 in m."""
    return (x1 + x2) / 2


def berechne_einspannkraft(F, q, x1, x2):
    """Vertikale Einspannkraft A_v (nach oben +) aus ΣF_z = 0."""
    return F + berechne_streckenlast_resultierende(q, x1, x2)


def berechne_einspannmoment(F, a, q, x1, x2, M0):
    """Einspannmoment M_A (gegen Uhrzeigersinn +) aus ΣM_A = 0."""
    R = berechne_streckenlast_resultierende(q, x1, x2)
    xs = berechne_streckenlast_schwerpunkt(x1, x2)
    return F * a + R * xs - M0


def querkraft(x, werte):
    """Querkraft Q(x) aus dem Gleichgewicht am rechten Teil."""
    Q = 0.0
    if werte["a"] > x:
        Q += werte["F"]
    if werte["q"] != 0:
        laenge_rechts = werte["x2"] - max(x, werte["x1"])
        if laenge_rechts > 0:
            Q += werte["q"] * laenge_rechts
    return Q


def biegemoment(x, werte):
    """Biegemoment M(x) aus dem Gleichgewicht am rechten Teil."""
    M = 0.0
    if werte["a"] > x:
        M -= werte["F"] * (werte["a"] - x)
    if werte["q"] != 0:
        anfang = max(x, werte["x1"])
        laenge_rechts = werte["x2"] - anfang
        if laenge_rechts > 0:
            R = werte["q"] * laenge_rechts
            hebelarm = anfang + laenge_rechts / 2 - x
            M -= R * hebelarm
    if werte["xm"] > x:
        M += werte["M0"]
    return M


def schnitt_rechts(x, werte):
    """Rechenweg-Text für einen Schnitt an der Stelle x (Gleichgewicht am rechten Teil).
    Gibt (formel_Q, eingesetzt_Q, formel_M, eingesetzt_M) zurück; nur Lasten rechts vom Schnitt."""
    f = formatiere
    qf, qe, mf, me = [], [], [], []
    if werte["a"] > x:
        qf.append("F")
        qe.append(f"{klammer(werte['F'])} kN")
        mf.append("− F · (a − x)")
        me.append(f"− {klammer(werte['F'])} kN · ({f(werte['a'])} m − {f(x)} m)")
    if werte["q"] != 0:
        anfang = max(x, werte["x1"])
        if werte["x2"] - anfang > 0:
            s_txt = "x" if anfang == x else "x1"
            qf.append(f"q · (x2 − {s_txt})")
            qe.append(f"{klammer(werte['q'])} kN/m · ({f(werte['x2'])} m − {f(anfang)} m)")
            mf.append(f"− q · (x2 − {s_txt}) · ((x2 + {s_txt}) / 2 − x)")
            me.append(f"− {klammer(werte['q'])} kN/m · ({f(werte['x2'])} m − {f(anfang)} m) · "
                      f"(({f(werte['x2'])} m + {f(anfang)} m) / 2 − {f(x)} m)")
    if werte["xm"] > x and werte["M0"] != 0:
        mf.append("+ M0")
        me.append(f"+ {klammer(werte['M0'])} kNm")
    if not qf:
        qf, qe = ["0"], ["0"]
    if not mf:
        mf, me = ["0"], ["0"]
    def verbinde(teile):
        text = " ".join(teile)
        if text.startswith("+ "):
            return text[2:]
        if text.startswith("− "):
            return "−" + text[2:]
        return text
    return " + ".join(qf), " + ".join(qe), verbinde(mf), verbinde(me)


def berechne_verlauf(werte, anzahl=200):
    """Liste von Punkten (x, Q, M). An Sprungstellen werden zwei Punkte erzeugt."""
    L = werte["L"]
    stellen = {L * i / anzahl for i in range(anzahl + 1)}
    sprungstellen = [werte["a"], werte["xm"]]
    if werte["q"] != 0:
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
    A_v = berechne_einspannkraft(werte["F"], werte["q"], werte["x1"], werte["x2"])
    M_A = berechne_einspannmoment(werte["F"], werte["a"], werte["q"],
                                  werte["x1"], werte["x2"], werte["M0"])
    M_max, x_max = berechne_max_moment(werte)
    return {
        "A_v": A_v,
        "A_h": 0.0,
        "M_A": M_A,
        "M_max": M_max,
        "x_max": x_max,
        "tabelle": [
            ("Einspannkraft vertikal A_v (nach oben +)", formatiere(A_v), "kN"),
            ("Einspannkraft horizontal A_h", formatiere(0.0), "kN"),
            ("Einspannmoment M_A (gegen Uhrzeigersinn +)", formatiere(M_A), "kNm"),
            ("Querkraft an der Einspannung Q(0)", formatiere(querkraft(0, werte)), "kN"),
            ("Biegemoment an der Einspannung M(0)", formatiere(biegemoment(0, werte)), "kNm"),
            ("Betragsgrößtes Biegemoment M_max", formatiere(M_max), "kNm"),
            ("Lage von M_max", formatiere(x_max), "m"),
        ],
        "grafik": {"typ": "kragtraeger", "werte": werte, "verlauf": berechne_verlauf(werte)},
    }


def ermittle_rechenweg(werte):
    """Rechenweg als Liste von Schritten (Titel, Formel, eingesetzt, Ergebnis)."""
    F, a, q, x1, x2, M0, L = (werte[k] for k in ("F", "a", "q", "x1", "x2", "M0", "L"))
    f = formatiere
    schritte = []
    if q != 0:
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
    else:
        R, xs = 0.0, 0.0
    A_v = berechne_einspannkraft(F, q, x1, x2)
    schritte.append({
        "titel": "Horizontales Gleichgewicht",
        "formel": "ΣF_x = 0:  A_h = 0",
        "eingesetzt": "Es wirken keine horizontalen Lasten.",
        "ergebnis": "A_h = 0,00 kN",
    })
    schritte.append({
        "titel": "Vertikales Gleichgewicht",
        "formel": "ΣF_z = 0:  A_v − F − R = 0  ⇒  A_v = F + R",
        "eingesetzt": f"A_v = {klammer(F)} kN + {klammer(R)} kN",
        "ergebnis": f"A_v = {f(A_v)} kN",
    })
    M_A = berechne_einspannmoment(F, a, q, x1, x2, M0)
    schritte.append({
        "titel": "Momentengleichgewicht um die Einspannung",
        "formel": "ΣM_A = 0:  M_A − F·a − R·x_s + M0 = 0  ⇒  M_A = F·a + R·x_s − M0",
        "eingesetzt": f"M_A = {klammer(F)} kN · {f(a)} m + {klammer(R)} kN · {f(xs)} m − {klammer(M0)} kNm",
        "ergebnis": f"M_A = {f(M_A)} kNm",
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
    qf, qe, mf, me = schnitt_rechts(x_max, werte)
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
