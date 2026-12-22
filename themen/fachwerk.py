# Rechenkern M05-BD1-2627
"""Thema 5: Ebenes Fachwerk, Stabkräfte nach dem Knotenpunktverfahren.

Vier Fachwerktypen mit wählbaren Abmessungen:
- "parallel": Parallelträger (Ober- und Untergurt, Pfosten, Diagonalen zur Mitte fallend)
- "dreieck":  Dreiecksbinder (Satteldach) mit Pfosten und Diagonalen
- "trapez":   Trapezträger ohne Pfosten (Obergurtknoten über den Feldmitten)
- "wand":     Fachwerk an der Wand (oben Festlager, unten Rolle an der Wand)
und als fünfte Möglichkeit
- "frei":     eigenes Fachwerk, Knoten, Stäbe, Lager und Lasten werden als Text eingegeben.

Lager: Festlager links unten (Knoten U0), Loslager rechts unten (Knoten Un);
beim Fachwerk an der Wand Festlager O0 und Wandrolle U0.
Lasten: senkrechte Knotenlast F an jedem Ober- oder Untergurtknoten und eine
zusätzliche Einzellast (Fx, Fz) an einem wählbaren Untergurtknoten.

Vorzeichen: Knotenlasten F und Fz positiv nach unten, Fx positiv nach rechts.
Stabkraft S positiv = Zug, negativ = Druck.
"""

import math
import random
import re

TITEL = "Ebenes Fachwerk"
KURZ = "Stabkräfte nach dem Knotenpunktverfahren, Zug-, Druck- und Nullstäbe"

VORLAGE = {"typ": ["parallel", "dreieck", "trapez", "wand"]}  # Felder nur für die fertigen Fachwerktypen
FREI = {"typ": ["frei"]}  # Felder nur für das eigene Fachwerk

EINGABEN = [
    {"name": "typ", "gruppe": "traeger", "label": "Fachwerktyp", "art": "auswahl", "standard": "parallel",
     "optionen": [("parallel", "Parallelträger"), ("dreieck", "Dreiecksbinder"), ("trapez", "Trapezträger"),
                  ("wand", "Fachwerk an der Wand"), ("frei", "Eigenes Fachwerk")]},
    {"name": "n", "nur": VORLAGE, "gruppe": "traeger", "label": "Anzahl Felder n (2 bis 8)", "art": "ganzzahl", "einheit": "–",
     "standard": "4", "min": 2, "max": 8, "regler": (2, 8, 1)},
    {"name": "a", "nur": VORLAGE, "gruppe": "traeger", "label": "Feldweite a", "einheit": "m", "standard": "2", "min": 0, "min_inklusiv": False,
     "regler": (0.5, 6, 0.5)},
    {"name": "h", "nur": VORLAGE, "gruppe": "traeger", "label": "Höhe h (beim Dreiecksbinder: Firsthöhe)", "einheit": "m", "standard": "2",
     "min": 0, "min_inklusiv": False, "regler": (0.5, 6, 0.5)},
    {"name": "gurt", "nur": VORLAGE, "gruppe": "einzellast", "label": "Last F wirkt an", "art": "auswahl", "standard": "obergurt",
     "optionen": [("obergurt", "Obergurtknoten"), ("untergurt", "Untergurtknoten (ohne Lager)")]},
    {"name": "F", "nur": VORLAGE, "gruppe": "einzellast", "label": "Last je Gurtknoten F (nach unten +)", "einheit": "kN", "standard": "10", "regler": (-50, 50, 1)},
    {"name": "k", "nur": VORLAGE, "gruppe": "streckenlast", "label": "Zusatzlast an Untergurtknoten Nr. k", "art": "ganzzahl", "einheit": "–",
     "standard": "1", "min": 0, "regler": (0, 8, 1)},
    {"name": "Fx", "nur": VORLAGE, "gruppe": "streckenlast", "label": "Zusatzlast Fx (nach rechts +)", "einheit": "kN", "standard": "0",
     "regler": (-50, 50, 1)},
    {"name": "Fz", "nur": VORLAGE, "gruppe": "streckenlast", "label": "Zusatzlast Fz (nach unten +)", "einheit": "kN", "standard": "0",
     "regler": (-50, 50, 1)},
    {"name": "knoten", "nur": FREI, "gruppe": "traeger", "label": "Knoten: Name x z (in m, z nach oben)", "art": "text",
     "standard": "A 0 0; B 4 0; C 2 2"},
    {"name": "staebe", "nur": FREI, "gruppe": "traeger", "label": "Stäbe: Knoten-Knoten", "art": "text",
     "standard": "A-B; A-C; B-C"},
    {"name": "lager", "nur": FREI, "gruppe": "moment", "label": "Lager: Knoten und fest, los oder wand", "art": "text",
     "standard": "A fest; B los"},
    {"name": "lasten", "nur": FREI, "leer_erlaubt": True, "gruppe": "einzellast", "label": "Lasten: Knoten Fx Fz (in kN, rechts +, unten +)", "art": "text",
     "standard": "C 0 10"},
]

ERKLAERUNG = [
    ("Ideales Fachwerk", "Gerade Stäbe, die in reibungsfreien Gelenken (Knoten) verbunden sind. "
     "Lasten greifen nur in den Knoten an, daher tragen die Stäbe nur Normalkräfte."),
    ("Statische Bestimmtheit", "Ein ebenes Fachwerk mit k Knoten, s Stäben und r Lagerreaktionen "
     "ist statisch bestimmt, wenn 2k = s + r gilt."),
    ("Knotenpunktverfahren", "Jeder Knoten wird freigeschnitten. Für jeden Knoten gelten ΣF_x = 0 und "
     "ΣF_z = 0. Man beginnt an einem Knoten mit höchstens zwei unbekannten Stabkräften."),
    ("Zug und Druck", "Stabkräfte werden zunächst als Zug angesetzt (vom Knoten weg). Ein positives "
     "Ergebnis bedeutet Zug, ein negatives Druck."),
    ("Nullstab", "Ein Stab ohne Kraft. Beispiel: Treffen sich an einem unbelasteten Knoten zwei Stäbe "
     "auf einer Linie und ein dritter Stab, so ist der dritte ein Nullstab."),
    ("Lagerarten", "Festlager: hält waagerecht und senkrecht (2-wertig). Loslager: hält nur senkrecht (1-wertig). "
     "Rolle an der Wand: hält nur waagerecht (1-wertig)."),
    ("Nicht einfache Fachwerke", "Manchmal hat jeder Knoten mehr als zwei unbekannte Stäbe. Dann werden die "
     "Gleichungen aller übrigen Knoten zusammen als Gleichungssystem gelöst. Von Hand hilft hier der Ritterschnitt."),
    ("Vorgehen in vier Schritten", "1. Prüfen, ob das Fachwerk statisch bestimmt ist. 2. Lagerkräfte aus "
     "ΣM = 0, ΣF_z = 0 und ΣF_x = 0. 3. Am Auflager beginnen und Knoten für Knoten freischneiden. "
     "4. Vorzeichen deuten: plus = Zug, minus = Druck, null = Nullstab."),
]
QUELLE = ("Gross, D.; Hauger, W.; Schröder, J.; Wall, W. A.: Technische Mechanik 1 – Statik, "
          "Kapitel „Fachwerke“. 15. Auflage. Berlin, Heidelberg: Springer Vieweg, 2024. "
          "ISBN 978-3-662-69442-8. "
          "Volz, M.: Technische Mechanik 1 – Statik starrer Körper. Vorlesungsbegleitende Unterlagen. THWS, Fakultät für Architektur und Bauingenieurwesen, Kapitel 3.1 „Das Lager oder Auflager“ und 3.2 „Statisch bestimmte Lagerung eines starren Körpers“ (Lagerkräfte), Kapitel 5.2 „Ideale Fachwerke“: statische Bestimmtheit S. 5-12/5-13, Knotenpunktverfahren S. 5-19, Nullstäbe S. 5-21/5-22 (Stand 21.11.2026).")

BEWEGLICH = "Das Fachwerk ist beweglich (kinematisch), obwohl die Anzahl der Stäbe und Lager passen kann."
NULL_GRENZE = 1e-6  # kN, darunter gilt ein Stab als Nullstab


def formatiere(zahl, stellen=2):
    """Zahl mit Komma als Dezimaltrennzeichen und fester Stellenzahl."""
    if abs(zahl) < 0.5 * 10 ** (-stellen):
        zahl = 0.0
    return f"{zahl:.{stellen}f}".replace(".", ",")


def pruefe_werte(werte):
    """Gibt eine Liste mit Fehlermeldungen zurück (leer = alles in Ordnung)."""
    if werte["typ"] == "frei":
        return lies_eigenes_fachwerk(werte)[4]
    fehler = []
    n = int(werte["n"])
    if werte["typ"] not in ("parallel", "dreieck", "trapez", "wand"):
        fehler.append("Unbekannter Fachwerktyp.")
    if werte["typ"] == "dreieck" and n % 2 != 0:
        fehler.append("Der Dreiecksbinder braucht eine gerade Anzahl Felder (2, 4, 6 oder 8).")
    if int(werte["k"]) > n:
        fehler.append(f"Den Untergurtknoten U{int(werte['k'])} gibt es nicht. Erlaubt ist k = 0 bis {n}.")
    return fehler


# ---------------------------------------------------------------------------
# Eigenes Fachwerk: Texteingabe lesen
# ---------------------------------------------------------------------------
LAGERARTEN = {"fest": [("x", 1.0, 0.0), ("z", 0.0, 1.0)], "los": [("z", 0.0, 1.0)], "wand": [("x", 1.0, 0.0)]}
LAGERNAMEN = {"fest": "Festlager", "los": "Loslager", "wand": "Wandrolle"}
MAX_KNOTEN = 30


def teile_eintraege(text):
    """Zerlegt „A 0 0; B 4 0“ in [["A", "0", "0"], ["B", "4", "0"]]. Trennung mit ; oder neuer Zeile."""
    return [eintrag.split() for eintrag in re.split(r"[;\n]", text) if eintrag.strip()]


def lies_zwei_zahlen(teile):
    """Liest zwei Zahlen (Komma oder Punkt) aus [Name, Zahl, Zahl]. Gibt None zurück, wenn es nicht passt."""
    if len(teile) != 3:
        return None
    try:
        zahlen = (float(teile[1].replace(",", ".")), float(teile[2].replace(",", ".")))
    except ValueError:
        return None
    return zahlen if all(math.isfinite(z) for z in zahlen) else None


def lies_eigenes_fachwerk(werte):
    """Liest die vier Textfelder. Gibt (knoten, staebe, lager, lasten, fehler) zurück."""
    knoten, staebe, lager, lasten, fehler = {}, [], [], {}, []
    for teile in teile_eintraege(werte["knoten"]):
        punkt = lies_zwei_zahlen(teile)
        if punkt is None or "-" in teile[0]:
            fehler.append(f"Knoten „{' '.join(teile)}“ ist nicht lesbar. Beispiel: A 0 2,5")
        elif teile[0] in knoten or punkt in knoten.values():
            fehler.append(f"Den Knoten {teile[0]} (oder seine Lage) gibt es doppelt.")
        else:
            knoten[teile[0]] = punkt
    if len(knoten) > MAX_KNOTEN:
        fehler.append(f"Es sind höchstens {MAX_KNOTEN} Knoten möglich.")
    for teile in teile_eintraege(werte["staebe"]):
        enden = tuple("".join(teile).replace("–", "-").split("-"))
        if len(enden) != 2 or enden[0] == enden[1] or enden[0] not in knoten or enden[1] not in knoten:
            fehler.append(f"Stab „{' '.join(teile)}“ passt nicht zu den Knoten. Beispiel: A-B")
        elif enden in staebe or enden[::-1] in staebe:
            fehler.append(f"Den Stab {stabname(enden)} gibt es doppelt.")
        else:
            staebe.append(enden)
    for teile in teile_eintraege(werte["lager"]):
        if len(teile) != 2 or teile[0] not in knoten or teile[1].lower() not in LAGERARTEN:
            fehler.append(f"Lager „{' '.join(teile)}“ ist nicht lesbar. Beispiel: A fest (oder los, wand)")
        elif teile[0] in [name for name, _ in lager]:
            fehler.append(f"Am Knoten {teile[0]} gibt es schon ein Lager.")
        else:
            lager.append((teile[0], teile[1].lower()))
    for teile in teile_eintraege(werte["lasten"]):
        kraft = lies_zwei_zahlen(teile)
        if kraft is None or teile[0] not in knoten:
            fehler.append(f"Last „{' '.join(teile)}“ ist nicht lesbar. Beispiel: A 0 10")
        else:
            fx, fz = lasten.get(teile[0], (0.0, 0.0))
            lasten[teile[0]] = (fx + kraft[0], fz - kraft[1])  # Eingabe nach unten +, intern nach oben +
    if not fehler:
        k, s, r = len(knoten), len(staebe), sum(len(LAGERARTEN[art]) for _, art in lager)
        if s + r > 2 * k:
            fehler.append(f"Statisch unbestimmt: s + r = {s} + {r} ist größer als 2·k = {2 * k}. Es gibt zu viele Stäbe oder Lager.")
        elif s + r < 2 * k:
            fehler.append(f"Beweglich: s + r = {s} + {r} ist kleiner als 2·k = {2 * k}. Es fehlen Stäbe oder Lager.")
    return knoten, staebe, lager, lasten, fehler


# ---------------------------------------------------------------------------
# Geometrie
# ---------------------------------------------------------------------------
def erzeuge_geometrie(typ, n, a, h):
    """Gibt (knoten, staebe) zurück.
    knoten: Dictionary Name -> (x, z) mit z nach oben
    staebe: Liste von (Knoten1, Knoten2)
    """
    knoten = {}
    staebe = []
    for i in range(n + 1):
        knoten[f"U{i}"] = (i * a, 0.0)
    for i in range(n):
        staebe.append((f"U{i}", f"U{i + 1}"))

    if typ in ("parallel", "wand"):
        for i in range(n + 1):
            knoten[f"O{i}"] = (i * a, h)
        for i in range(n):
            staebe.append((f"O{i}", f"O{i + 1}"))
        for i in range(n + 1):
            staebe.append((f"U{i}", f"O{i}"))
        for i in range(n):
            if typ == "parallel" and i < n / 2:
                staebe.append((f"O{i}", f"U{i + 1}"))
            else:
                staebe.append((f"U{i}", f"O{i + 1}"))
    elif typ == "trapez":  # Obergurtknoten O1 bis On über den Feldmitten
        for i in range(1, n + 1):
            knoten[f"O{i}"] = ((i - 0.5) * a, h)
        for i in range(1, n):
            staebe.append((f"O{i}", f"O{i + 1}"))
        for i in range(1, n + 1):
            staebe.append((f"U{i - 1}", f"O{i}"))
            staebe.append((f"O{i}", f"U{i}"))
    else:  # Dreiecksbinder
        L = n * a
        for i in range(1, n):
            x = i * a
            z = h * (1 - abs(x - L / 2) / (L / 2))
            knoten[f"O{i}"] = (x, z)
        obergurt = ["U0"] + [f"O{i}" for i in range(1, n)] + [f"U{n}"]
        for i in range(n):
            staebe.append((obergurt[i], obergurt[i + 1]))
        for i in range(1, n):
            staebe.append((f"U{i}", f"O{i}"))
        for i in range(1, n - 1):
            if i + 1 <= n / 2:
                staebe.append((f"U{i}", f"O{i + 1}"))
            else:
                staebe.append((f"O{i}", f"U{i + 1}"))
    return knoten, staebe


def stabname(stab):
    return f"{stab[0]}–{stab[1]}"


def erzeuge_lager(typ, n):
    """Lager als Liste (Knoten, Art). Art: fest, los oder wand."""
    if typ == "wand":
        return [("O0", "fest"), ("U0", "wand")]
    return [("U0", "fest"), (f"U{n}", "los")]


def erzeuge_lasten(werte, knoten):
    """Knotenlasten als Dictionary Name -> (Fx, Fz), Fz nach oben positiv."""
    lasten = {}
    untergurt = werte.get("gurt") == "untergurt"
    lagerknoten = [name for name, _ in erzeuge_lager(werte["typ"], int(werte["n"]))]
    for name in knoten:
        if untergurt:
            belastet = name.startswith("U") and name not in lagerknoten
        else:
            belastet = name.startswith("O") and name not in lagerknoten
        if belastet and werte["F"] != 0:
            lasten[name] = (0.0, -werte["F"])
    k = f"U{int(werte['k'])}"
    if werte["Fx"] != 0 or werte["Fz"] != 0:
        fx, fz = lasten.get(k, (0.0, 0.0))
        lasten[k] = (fx + werte["Fx"], fz - werte["Fz"])
    return lasten


# ---------------------------------------------------------------------------
# Lagerkräfte und Stabkräfte
# ---------------------------------------------------------------------------
def erzeuge_reaktionen(lager):
    """Unbekannte Lagerkräfte als Liste (Name, Knoten, x-Richtung, z-Richtung), z. B. ("A_x", "U0", 1, 0)."""
    reaktionen = []
    for i, (knoten, art) in enumerate(lager):
        for achse, ex, ez in LAGERARTEN[art]:
            reaktionen.append((f"{chr(65 + i)}_{achse}", knoten, ex, ez))
    return reaktionen


def loese_gleichungssystem(A, b):
    """Lineares Gleichungssystem A·x = b nach Gauß (Zeilen dürfen überzählig sein).
    Ist die Lösung nicht eindeutig, ist das Tragwerk beweglich."""
    zeilen = [list(zeile) + [rechts] for zeile, rechts in zip(A, b)]
    n = len(A[0])
    for spalte in range(n):
        pivot = max(range(spalte, len(zeilen)), key=lambda z: abs(zeilen[z][spalte]), default=None)
        if pivot is None or abs(zeilen[pivot][spalte]) < 1e-9:
            raise ValueError(BEWEGLICH)
        zeilen[spalte], zeilen[pivot] = zeilen[pivot], zeilen[spalte]
        for z in range(len(zeilen)):
            if z != spalte:
                faktor = zeilen[z][spalte] / zeilen[spalte][spalte]
                zeilen[z] = [wert - faktor * p for wert, p in zip(zeilen[z], zeilen[spalte])]
    return [zeilen[i][n] / zeilen[i][i] for i in range(n)]


def berechne_lagerkraefte(knoten, lasten, reaktionen):
    """Lagerkräfte aus ΣF_x = 0, ΣF_z = 0 und ΣM = 0 am ganzen Fachwerk (nur bei drei Lagerkräften).
    Gibt ein Dictionary Name -> Kraft zurück (nach rechts bzw. nach oben positiv)."""
    x0, z0 = knoten[reaktionen[0][1]]  # Bezugspunkt für das Moment: erstes Lager
    A = [[ex for _, _, ex, _ in reaktionen],
         [ez for _, _, _, ez in reaktionen],
         [(knoten[k][0] - x0) * ez - (knoten[k][1] - z0) * ex for _, k, ex, ez in reaktionen]]
    b = [-sum(fx for fx, _ in lasten.values()),
         -sum(fz for _, fz in lasten.values()),
         -sum((knoten[k][0] - x0) * fz - (knoten[k][1] - z0) * fx for k, (fx, fz) in lasten.items())]
    return {name: kraft for (name, _, _, _), kraft in zip(reaktionen, loese_gleichungssystem(A, b))}


def richtung(knoten, von, nach):
    """Einheitsvektor vom Knoten 'von' zum Knoten 'nach'."""
    x1, z1 = knoten[von]
    x2, z2 = knoten[nach]
    laenge = math.hypot(x2 - x1, z2 - z1)
    return (x2 - x1) / laenge, (z2 - z1) / laenge


def gleichung_text(glieder, rest):
    """Baut eine Knotengleichung lesbar zusammen, z. B. „0,707·S(O0–U1) − 15,00 kN = 0“.
    glieder: Liste (Faktor, Name); Glieder mit Faktor 0 entfallen. rest: Summe der bekannten Kräfte."""
    text = ""
    for faktor, name in glieder:
        if abs(faktor) < 1e-9:
            continue
        betrag = "" if abs(abs(faktor) - 1) < 1e-9 else formatiere(abs(faktor), 3) + "·"
        zeichen = "−" if faktor < 0 else "+"
        text += (("−" if faktor < 0 else "") if not text else f" {zeichen} ") + betrag + name
    if abs(rest) >= 0.005:
        zeichen = "−" if rest < 0 else "+"
        text += (("−" if rest < 0 else "") if not text else f" {zeichen} ") + f"{formatiere(abs(rest))} kN"
    return (text or "0") + " = 0"


def groessenname(unbekannte):
    """Name einer Unbekannten: Stab (Knoten1, Knoten2) oder Lagerkraft wie "A_x"."""
    return unbekannte if isinstance(unbekannte, str) else f"S({stabname(unbekannte)})"


def loese_knotenpunktverfahren(knoten, staebe, aeussere_kraefte, reaktionen=(), reihenfolge=None):
    """Löst Knoten für Knoten. Gibt (ergebnisse, protokoll) zurück.
    reaktionen: Lagerkräfte, die noch unbekannt sind (nur bei mehr als drei Lagerkräften).
    ergebnisse: Dictionary Stab (oder Name der Lagerkraft) -> Kraft in kN
    protokoll: Liste mit (Knotenliste, Gleichungen als Text, Ergebnisse)"""
    ergebnisse = {}
    protokoll = []

    def unbekannte_am(name):
        """Unbekannte am Knoten mit ihrer Richtung: Liste (Unbekannte, x-Anteil, z-Anteil)."""
        liste = []
        for s in staebe:
            if name in s and s not in ergebnisse:
                liste.append((s, *richtung(knoten, name, s[1] if s[0] == name else s[0])))
        for r_name, r_knoten, ex, ez in reaktionen:
            if r_knoten == name and r_name not in ergebnisse:
                liste.append((r_name, ex, ez))
        return liste

    def bekannte_kraft(name):
        """Summe der bekannten Kräfte am Knoten: äußere Kräfte und schon berechnete Größen."""
        fx, fz = aeussere_kraefte.get(name, (0.0, 0.0))
        for s in staebe:
            if name in s and s in ergebnisse:
                ex, ez = richtung(knoten, name, s[1] if s[0] == name else s[0])
                fx += ergebnisse[s] * ex
                fz += ergebnisse[s] * ez
        for r_name, r_knoten, ex, ez in reaktionen:
            if r_knoten == name and r_name in ergebnisse:
                fx += ergebnisse[r_name] * ex
                fz += ergebnisse[r_name] * ez
        return fx, fz

    def gleichungen_am(name, unbekannt, fx, fz):
        return [f"ΣF_{achse} = 0:  " + gleichung_text([(u[i], groessenname(u[0])) for u in unbekannt], rest)
                for achse, rest, i in (("x", fx, 1), ("z", fz, 2))]

    # von links nach rechts (unten vor oben), damit die Lösung am Festlager beginnt und Schritt für Schritt wandert
    offen = reihenfolge or sorted(knoten, key=lambda k: (knoten[k][0], knoten[k][1]))
    offen = list(offen)
    while offen:
        fortschritt = False
        for name in offen:
            unbekannt = unbekannte_am(name)
            if len(unbekannt) > 2:
                continue
            fx, fz = bekannte_kraft(name)
            neu = {}
            if len(unbekannt) == 2:
                (u1, a11, a21), (u2, a12, a22) = unbekannt
                det = a11 * a22 - a12 * a21
                if abs(det) < 1e-9:
                    continue
                neu = {u1: (-fx * a22 + fz * a12) / det, u2: (-fz * a11 + fx * a21) / det}
            elif len(unbekannt) == 1:
                u, ex, ez = unbekannt[0]
                neu = {u: -fx / ex if abs(ex) > abs(ez) else -fz / ez}
            protokoll.append(([name], gleichungen_am(name, unbekannt, fx, fz), neu))
            ergebnisse.update(neu)
            offen.remove(name)
            fortschritt = True
            break
        if not fortschritt:
            # Kein Knoten mit höchstens zwei Unbekannten: alle übrigen Knoten zusammen lösen
            alle = list(dict.fromkeys(u[0] for name in offen for u in unbekannte_am(name)))
            A, b, texte = [], [], []
            for name in offen:
                am_knoten = unbekannte_am(name)
                fx, fz = bekannte_kraft(name)
                for i, rest in ((1, fx), (2, fz)):
                    A.append([sum(u[i] for u in am_knoten if u[0] == x) for x in alle])
                    b.append(-rest)
                texte += [f"{name}: {zeile}" for zeile in gleichungen_am(name, am_knoten, fx, fz)]
            neu = dict(zip(alle, loese_gleichungssystem(A, b)))
            protokoll.append((offen, texte, neu))
            ergebnisse.update(neu)
            offen = []

    # Kontrolle: Jeder Knoten muss im Gleichgewicht sein, sonst ist das Fachwerk beweglich.
    grenze = 1e-6 * (1 + max((abs(f) for kraft in aeussere_kraefte.values() for f in kraft), default=0))
    if any(math.hypot(*bekannte_kraft(name)) > grenze for name in knoten):
        raise ValueError(BEWEGLICH)
    return ergebnisse, protokoll


def einordnen(S):
    """Zug, Druck oder Nullstab."""
    if abs(S) < NULL_GRENZE:
        return "Nullstab"
    return "Zug" if S > 0 else "Druck"


def erzeuge_system(werte):
    """Gibt (knoten, staebe, lager, lasten) für alle Fachwerktypen zurück."""
    if werte["typ"] == "frei":
        return lies_eigenes_fachwerk(werte)[:4]
    n = int(werte["n"])
    knoten, staebe = erzeuge_geometrie(werte["typ"], n, werte["a"], werte["h"])
    return knoten, staebe, erzeuge_lager(werte["typ"], n), erzeuge_lasten(werte, knoten)


def _rechne(werte):
    """Gibt (knoten, staebe, lager, lasten, reaktionen, lagerkraefte, stabkraefte, protokoll) zurück."""
    knoten, staebe, lager, lasten = erzeuge_system(werte)
    reaktionen = erzeuge_reaktionen(lager)
    reihenfolge = None
    if werte["typ"] == "wand":  # am freien Ende beginnen
        reihenfolge = sorted(knoten, key=lambda k: (-knoten[k][0], knoten[k][1]))
    elif werte["typ"] == "frei":  # freie Knoten zuerst, Lagerknoten zuletzt
        lagerknoten = [name for name, _ in lager]
        reihenfolge = sorted(knoten, key=lambda k: (k in lagerknoten, knoten[k][0], knoten[k][1]))
    if len(reaktionen) == 3:
        lagerkraefte = berechne_lagerkraefte(knoten, lasten, reaktionen)
        kraefte = dict(lasten)
        for name, k, ex, ez in reaktionen:
            fx, fz = kraefte.get(k, (0.0, 0.0))
            kraefte[k] = (fx + lagerkraefte[name] * ex, fz + lagerkraefte[name] * ez)
        stabkraefte, protokoll = loese_knotenpunktverfahren(knoten, staebe, kraefte, (), reihenfolge)
    else:  # mehr als drei Lagerkräfte: sie ergeben sich erst an den Lagerknoten
        ergebnisse, protokoll = loese_knotenpunktverfahren(knoten, staebe, lasten, reaktionen, reihenfolge)
        lagerkraefte = {name: ergebnisse[name] for name, _, _, _ in reaktionen}
        stabkraefte = {s: ergebnisse[s] for s in staebe}
    return knoten, staebe, lager, lasten, reaktionen, lagerkraefte, stabkraefte, protokoll


# ---------------------------------------------------------------------------
# Gemeinsame Schnittstelle aller Themenmodule
# ---------------------------------------------------------------------------
def ermittle_ergebnis_bd1(werte):
    """Berechnet Lagerkräfte und alle Stabkräfte."""
    knoten, staebe, lager, lasten, reaktionen, lagerkraefte, stabkraefte, protokoll = _rechne(werte)
    arten = dict(lager)
    tabelle = []
    for name, k, ex, _ in reaktionen:
        nach = "nach rechts +" if ex else "nach oben +"
        tabelle.append((f"Lagerkraft {name} ({LAGERNAMEN[arten[k]]} {k}, {nach})", formatiere(lagerkraefte[name]), "kN"))
    for s in staebe:
        S = stabkraefte[s]
        tabelle.append((f"Stab {stabname(s)}  ({einordnen(S)})", formatiere(S), "kN"))
    return {
        **lagerkraefte,
        "stabkraefte": {stabname(s): stabkraefte[s] for s in staebe},
        "art": {stabname(s): einordnen(stabkraefte[s]) for s in staebe},
        "tabelle": tabelle,
        "grafik": {"typ": "fachwerk", "knoten": knoten, "staebe": staebe,
                   "kraefte": [stabkraefte[s] for s in staebe], "lasten": lasten, "lager": lager},
        "loesungsfolge": erzeuge_loesungsfolge(knoten, staebe, lager, lasten, reaktionen, lagerkraefte,
                                               stabkraefte, protokoll),
    }


def beschreibe_lager(lager):
    """Lager für die Zeichnung. „fest“ und „los“ nennen das erste bzw. zweite Lager, „liste“ alle mit ihrer Art."""
    return {"fest": lager[0][0], "los": lager[-1][0], "liste": [{"knoten": k, "art": art} for k, art in lager]}


def erzeuge_loesungsfolge(knoten, staebe, lager, lasten, reaktionen, lagerkraefte, stabkraefte, protokoll):
    """Daten für die Schritt-für-Schritt-Ansicht (static/fachwerk.js).
    Jeder Knoten-Schritt nennt den Knoten, die dort neu berechneten Stäbe und die Gleichungen."""
    schritte = []
    for namen, gleichungen, ergebnis in protokoll:
        if not ergebnis:
            continue
        schritte.append({
            "knoten": namen[0],
            "alle": namen,  # mehrere Knoten, wenn ein Gleichungssystem gelöst wird
            "neu": [stabname(u) for u in ergebnis if not isinstance(u, str)],
            "gleichungen": gleichungen,
            "ergebnisse": ergebnis_texte(ergebnis),
        })
    return {
        "knoten": {k: list(p) for k, p in knoten.items()},
        "staebe": [{"name": stabname(s), "von": s[0], "nach": s[1], "S": round(stabkraefte[s], 4),
                    "art": einordnen(stabkraefte[s])} for s in staebe],
        "lasten": {k: list(v) for k, v in lasten.items()},
        "lager": {**beschreibe_lager(lager), **{name: round(kraft, 4) for name, kraft in lagerkraefte.items()},
                  "spaeter": len(reaktionen) != 3,
                  "reaktionen": [{"name": name, "knoten": k, "achse": "x" if ex else "z",
                                  "wert": round(lagerkraefte[name], 4)} for name, k, ex, _ in reaktionen]},
        "schritte": schritte,
    }


def ergebnis_texte(ergebnis):
    """Ergebniszeilen eines Knotens, z. B. „S(U0–U1) = 5,00 kN (Zug)“."""
    return [f"{groessenname(u)} = {formatiere(wert)} kN" + ("" if isinstance(u, str) else f" ({einordnen(wert)})")
            for u, wert in ergebnis.items()]


def rechenweg_lagerkraefte(knoten, lager, lasten, reaktionen, lagerkraefte):
    """Schritte für die Lagerkräfte, wenn es genau ein Festlager und ein weiteres einwertiges Lager gibt."""
    f = formatiere
    fest = next(k for k, art in lager if art == "fest")
    x0, z0 = knoten[fest]
    name, k, ex, _ = next(r for r in reaktionen if r[1] != fest)
    # Hebelarm der gesuchten Kraft um das Festlager (Drehsinn der Lasten: rechtsdrehend +)
    hebel = knoten[k][1] - z0 if ex else x0 - knoten[k][0]
    moment, glieder = 0.0, []
    for kn, (fx, fz) in lasten.items():
        for kraft, arm in ((-fz, knoten[kn][0] - x0), (fx, knoten[kn][1] - z0)):
            if abs(kraft) > 1e-9:
                moment += kraft * arm
                glieder.append(f"{klammer(kraft)} kN · {klammer(arm)} m")
    schritte = [{
        "titel": f"Lagerkraft {name} aus ΣM um {fest}",
        "formel": f"{name} · Hebelarm = Σ(F_z,i · x_i) + Σ(F_x,i · z_i)  (x, z ab {fest}, Lasten nach unten und nach rechts +)",
        "eingesetzt": f"{name} · {klammer(-hebel)} m = {' + '.join(glieder) or '0'}\n"
                      f"{name} · {klammer(-hebel)} m = {f(moment)} kNm",
        "ergebnis": f"{name} = {f(lagerkraefte[name])} kN",
    }]
    fest_x, fest_z = (r[0] for r in reaktionen if r[1] == fest)
    summe_x = sum(fx for fx, _ in lasten.values())
    summe_z = sum(-fz for _, fz in lasten.values())
    bx, bz = (lagerkraefte[name], 0.0) if ex else (0.0, lagerkraefte[name])
    schritte.append({
        "titel": f"Lagerkraft {fest_z} aus ΣF_z = 0",
        "formel": f"{fest_z} = ΣF_z,i" + ("" if ex else f" − {name}") + "  (Lasten nach unten +)",
        "eingesetzt": f"{fest_z} = {f(summe_z)} kN" + ("" if ex else f" − {klammer(bz)} kN"),
        "ergebnis": f"{fest_z} = {f(lagerkraefte[fest_z])} kN",
    })
    schritte.append({
        "titel": f"Lagerkraft {fest_x} aus ΣF_x = 0",
        "formel": f"{fest_x} = −ΣF_x,i" + (f" − {name}" if ex else ""),
        "eingesetzt": f"{fest_x} = −({f(summe_x)} kN)" + (f" − {klammer(bx)} kN" if ex else ""),
        "ergebnis": f"{fest_x} = {f(lagerkraefte[fest_x])} kN",
    })
    return schritte


def klammer(zahl, stellen=2):
    """Wie formatiere, aber negative Zahlen in Klammern."""
    text = formatiere(zahl, stellen)
    return f"({text})" if text.startswith("-") else text


def ermittle_rechenweg(werte):
    """Rechenweg: Abzählkriterium, Lagerkräfte, dann Knoten für Knoten."""
    knoten, staebe, lager, lasten, reaktionen, lagerkraefte, _, protokoll = _rechne(werte)
    r = len(reaktionen)
    schritte = [{
        "titel": "Statische Bestimmtheit prüfen",
        "formel": "2·k = s + r",
        "eingesetzt": f"2·{len(knoten)} = {len(staebe)} + {r}",
        "ergebnis": f"{2 * len(knoten)} = {len(staebe) + r}  ⇒ statisch bestimmt",
    }]
    if sorted(art for _, art in lager) in (["fest", "los"], ["fest", "wand"]):
        schritte += rechenweg_lagerkraefte(knoten, lager, lasten, reaktionen, lagerkraefte)
    elif r == 3:
        schritte.append({
            "titel": "Lagerkräfte am ganzen Fachwerk",
            "formel": "ΣF_x = 0,  ΣF_z = 0,  ΣM = 0",
            "eingesetzt": "Drei Gleichungen für drei Lagerkräfte",
            "ergebnis": ",   ".join(ergebnis_texte(lagerkraefte)),
        })
    else:
        schritte.append({
            "titel": "Lagerkräfte zählen",
            "formel": "ganzes Fachwerk: nur 3 Gleichungen",
            "eingesetzt": f"r = {r} Lagerkräfte",
            "ergebnis": "Die Lagerkräfte ergeben sich am Ende an den Lagerknoten.",
        })
    for namen, gleichungen, ergebnis in protokoll:
        if not ergebnis:
            continue
        gemeinsam = len(namen) > 1
        schritte.append({
            "titel": f"Knoten {', '.join(namen)} gemeinsam lösen" if gemeinsam else f"Knoten {namen[0]} freischneiden",
            "formel": ("Kein Knoten hat höchstens zwei Unbekannte: alle Gleichungen zusammen als Gleichungssystem lösen"
                       if gemeinsam else
                       "ΣF_x = 0,  ΣF_z = 0  (unbekannte Stabkräfte als Zug angesetzt; Zahlen = bekannte Kräfte am Knoten)"),
            "eingesetzt": "\n".join(gleichungen),
            "ergebnis": ",   ".join(ergebnis_texte(ergebnis)),
        })
    return schritte


# ---------------------------------------------------------------------------
# Übungsmodus
# ---------------------------------------------------------------------------
NIVEAUS = [
    ("leicht", "Leicht", "Parallelträger mit gleichen Knotenlasten. Gesucht ist eine Lagerkraft oder ein Stab am Auflager."),
    ("mittel", "Mittel", "Parallelträger mit 4 oder 6 Feldern. Gesucht ist ein Gurtstab, Pfosten oder eine Diagonale."),
    ("schwer", "Schwer", "Dreiecksbinder, Trapezträger oder Fachwerk an der Wand mit zusätzlicher Last. Auch Nullstäbe kommen vor."),
]


def erzeuge_uebung(zufall=None, niveau="mittel"):
    """Erzeugt eine Übungsaufgabe: gesucht ist eine Lagerkraft oder eine Stabkraft (Betrag)."""
    zufall = zufall or random.Random()
    a = zufall.choice([1.5, 2.0, 2.5, 3.0])
    h = zufall.choice([1.5, 2.0, 2.5, 3.0])
    F = float(zufall.randrange(5, 21, 5))
    werte = {"typ": "parallel", "n": 4, "a": a, "h": h, "F": F, "k": 0, "Fx": 0.0, "Fz": 0.0}
    if niveau == "leicht":
        werte["n"] = zufall.choice([2, 4])
    elif niveau == "schwer":
        werte["typ"] = zufall.choice(["dreieck", "trapez", "wand"])
        werte["n"] = zufall.choice([4, 6]) if werte["typ"] == "dreieck" else zufall.choice([2, 3])
        werte["k"] = zufall.randrange(1, werte["n"])
        werte["Fz"] = float(zufall.randrange(10, 31, 5))
    else:
        werte["n"] = zufall.choice([4, 6])
    ergebnis = ermittle_ergebnis_bd1(werte)
    kraefte = ergebnis["stabkraefte"]
    n = werte["n"]

    if niveau == "leicht":
        kandidaten = ["A_z", "U0–U1", "U0–O0"]
    elif niveau == "mittel":
        kandidaten = [s for s, S in kraefte.items() if abs(S) > NULL_GRENZE]
    else:
        kandidaten = list(kraefte)
    gesucht = zufall.choice(kandidaten)

    f = formatiere
    namen = {"parallel": ("Parallelträger", "Höhe"), "dreieck": ("Dreiecksbinder", "Firsthöhe"),
             "trapez": ("Trapezträger", "Höhe"), "wand": ("Fachwerk an der Wand", "Höhe")}
    name, hoehe = namen[werte["typ"]]
    text = f"Ein {name} mit n = {n} Feldern (Feldweite a = {f(a)} m, {hoehe} h = {f(h)} m) "
    if werte["typ"] == "wand":
        text += "ist oben an einem Festlager (O0) und unten an einer Rolle an der Wand (U0) gelagert. "
    else:
        text += f"liegt links auf einem Festlager (U0) und rechts auf einem Loslager (U{n}). "
    text += f"An jedem {'freien ' if werte['typ'] == 'wand' else ''}Obergurtknoten wirkt eine Last F = {f(F)} kN nach unten. "
    if werte["Fz"]:
        text += f"Zusätzlich hängt am Untergurtknoten U{werte['k']} eine Last von {f(werte['Fz'])} kN. "
    text += "Die Knotennamen stehen in der Skizze."
    if gesucht == "A_z":
        frage, loesung = "Wie groß ist die senkrechte Lagerkraft A_z am Festlager U0?", ergebnis["A_z"]
    else:
        frage = (f"Wie groß ist die Stabkraft im Stab {gesucht} (Betrag)? "
                 "Ob Zug oder Druck, zeigt dir der Lösungsweg.")
        loesung = kraefte[gesucht]
    return {
        "text": text,
        "frage": frage,
        "gesucht": gesucht,
        "einheit": "kN",
        "niveau": niveau,
        "loesung": abs(loesung),
        "toleranz": 0.02,
        "tipp": ("Tipp: Berechne zuerst die Lagerkräfte. Schneide dann einen Knoten mit höchstens zwei "
                 "unbekannten Stäben frei und setze ΣF_x = 0 und ΣF_z = 0 an. Stabkräfte als Zug ansetzen."),
        "werte": werte,
    }


def erzeuge_skizze(aufgabe):
    """Skizze zur Übungsaufgabe ohne Ergebnisse: Knoten, Stäbe, Lasten, gesuchter Stab markiert."""
    knoten, staebe, lager, lasten = erzeuge_system(aufgabe["werte"])
    return {
        "knoten": {k: list(p) for k, p in knoten.items()},
        "staebe": [{"name": stabname(s), "von": s[0], "nach": s[1]} for s in staebe],
        "lasten": {k: list(v) for k, v in lasten.items()},
        "lager": beschreibe_lager(lager),
        "markiert": aufgabe["gesucht"],
    }


def pruefe_antwort(antwort, loesung, toleranz=0.02):
    """True, wenn die Antwort höchstens um die relative Toleranz abweicht."""
    if abs(loesung) < 0.005:
        return abs(antwort) < 0.01
    return abs(antwort - loesung) <= toleranz * abs(loesung)
