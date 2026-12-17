# Rechenkern M05-BD1-2627
"""Thema 5: Ebenes Fachwerk, Stabkräfte nach dem Knotenpunktverfahren.

Zwei Fachwerktypen mit wählbaren Abmessungen:
- "parallel": Parallelträger (Ober- und Untergurt, Pfosten, Diagonalen zur Mitte fallend)
- "dreieck":  Dreiecksbinder (Satteldach) mit Pfosten und Diagonalen

Lager: Festlager links unten (Knoten U0), Loslager rechts unten (Knoten Un).
Lasten: senkrechte Knotenlast F an jedem Obergurtknoten und eine zusätzliche
Einzellast (Fx, Fz) an einem wählbaren Untergurtknoten.

Vorzeichen: Knotenlasten F und Fz positiv nach unten, Fx positiv nach rechts.
Stabkraft S positiv = Zug, negativ = Druck.
"""

import math
import random

TITEL = "Ebenes Fachwerk"
KURZ = "Stabkräfte nach dem Knotenpunktverfahren, Zug-, Druck- und Nullstäbe"

EINGABEN = [
    {"name": "typ", "gruppe": "traeger", "label": "Fachwerktyp", "art": "auswahl", "standard": "parallel",
     "optionen": [("parallel", "Parallelträger"), ("dreieck", "Dreiecksbinder")]},
    {"name": "n", "gruppe": "traeger", "label": "Anzahl Felder n (2 bis 8)", "art": "ganzzahl", "einheit": "–",
     "standard": "4", "min": 2, "max": 8, "regler": (2, 8, 1)},
    {"name": "a", "gruppe": "traeger", "label": "Feldweite a", "einheit": "m", "standard": "2", "min": 0, "min_inklusiv": False,
     "regler": (0.5, 6, 0.5)},
    {"name": "h", "gruppe": "traeger", "label": "Höhe h (beim Dreiecksbinder: Firsthöhe)", "einheit": "m", "standard": "2",
     "min": 0, "min_inklusiv": False, "regler": (0.5, 6, 0.5)},
    {"name": "F", "gruppe": "einzellast", "label": "Last je Obergurtknoten F (nach unten +)", "einheit": "kN", "standard": "10", "regler": (-50, 50, 1)},
    {"name": "k", "gruppe": "streckenlast", "label": "Zusatzlast an Untergurtknoten Nr. k", "art": "ganzzahl", "einheit": "–",
     "standard": "1", "min": 0, "regler": (0, 8, 1)},
    {"name": "Fx", "gruppe": "streckenlast", "label": "Zusatzlast Fx (nach rechts +)", "einheit": "kN", "standard": "0",
     "regler": (-50, 50, 1)},
    {"name": "Fz", "gruppe": "streckenlast", "label": "Zusatzlast Fz (nach unten +)", "einheit": "kN", "standard": "0",
     "regler": (-50, 50, 1)},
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
    ("Vorgehen in vier Schritten", "1. Prüfen, ob das Fachwerk statisch bestimmt ist. 2. Lagerkräfte aus "
     "ΣM = 0, ΣF_z = 0 und ΣF_x = 0. 3. Am Auflager beginnen und Knoten für Knoten freischneiden. "
     "4. Vorzeichen deuten: plus = Zug, minus = Druck, null = Nullstab."),
]
QUELLE = ("Gross, D.; Hauger, W.; Schröder, J.; Wall, W. A.: Technische Mechanik 1 – Statik, "
          "Kapitel „Fachwerke“. 15. Auflage. Berlin, Heidelberg: Springer Vieweg, 2024. "
          "ISBN 978-3-662-69442-8. "
          "Volz, M.: Technische Mechanik 1 – Statik starrer Körper. Vorlesungsbegleitende Unterlagen. THWS, Fakultät für Architektur und Bauingenieurwesen, Kapitel 3.1 „Das Lager oder Auflager“ und 3.2 „Statisch bestimmte Lagerung eines starren Körpers“ (Lagerkräfte), Kapitel 5.2 „Ideale Fachwerke“: statische Bestimmtheit S. 5-12/5-13, Knotenpunktverfahren S. 5-19, Nullstäbe S. 5-21/5-22 (Stand 21.11.2026).")

NULL_GRENZE = 1e-6  # kN, darunter gilt ein Stab als Nullstab


def formatiere(zahl, stellen=2):
    """Zahl mit Komma als Dezimaltrennzeichen und fester Stellenzahl."""
    if abs(zahl) < 0.5 * 10 ** (-stellen):
        zahl = 0.0
    return f"{zahl:.{stellen}f}".replace(".", ",")


def pruefe_werte(werte):
    """Gibt eine Liste mit Fehlermeldungen zurück (leer = alles in Ordnung)."""
    fehler = []
    n = int(werte["n"])
    if werte["typ"] not in ("parallel", "dreieck"):
        fehler.append("Unbekannter Fachwerktyp.")
    if werte["typ"] == "dreieck" and n % 2 != 0:
        fehler.append("Der Dreiecksbinder braucht eine gerade Anzahl Felder (2, 4, 6 oder 8).")
    if int(werte["k"]) > n:
        fehler.append(f"Den Untergurtknoten U{int(werte['k'])} gibt es nicht. Erlaubt ist k = 0 bis {n}.")
    return fehler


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

    if typ == "parallel":
        for i in range(n + 1):
            knoten[f"O{i}"] = (i * a, h)
        for i in range(n):
            staebe.append((f"O{i}", f"O{i + 1}"))
        for i in range(n + 1):
            staebe.append((f"U{i}", f"O{i}"))
        for i in range(n):
            if i < n / 2:
                staebe.append((f"O{i}", f"U{i + 1}"))
            else:
                staebe.append((f"U{i}", f"O{i + 1}"))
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


def erzeuge_lasten(werte, knoten):
    """Knotenlasten als Dictionary Name -> (Fx, Fz), Fz nach oben positiv."""
    lasten = {}
    for name in knoten:
        if name.startswith("O") and werte["F"] != 0:
            lasten[name] = (0.0, -werte["F"])
    k = f"U{int(werte['k'])}"
    if werte["Fx"] != 0 or werte["Fz"] != 0:
        fx, fz = lasten.get(k, (0.0, 0.0))
        lasten[k] = (fx + werte["Fx"], fz - werte["Fz"])
    return lasten


# ---------------------------------------------------------------------------
# Lagerkräfte und Stabkräfte
# ---------------------------------------------------------------------------
def berechne_lagerkraefte(knoten, lasten, n):
    """Lagerkräfte aus den drei Gleichgewichtsbedingungen.
    Festlager U0: A_x, A_z; Loslager Un: B_z (z nach oben +)."""
    L = knoten[f"U{n}"][0]
    summe_fx = sum(fx for fx, _ in lasten.values())
    summe_fz = sum(fz for _, fz in lasten.values())
    moment_um_a = sum(knoten[k][0] * fz - knoten[k][1] * fx for k, (fx, fz) in lasten.items())
    B_z = -moment_um_a / L
    A_z = -summe_fz - B_z
    A_x = -summe_fx
    return A_x, A_z, B_z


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


def loese_knotenpunktverfahren(knoten, staebe, aeussere_kraefte):
    """Löst Knoten für Knoten. Gibt (stabkraefte, protokoll) zurück.
    stabkraefte: Dictionary Stab -> S in kN
    protokoll: Liste mit (Knoten, Gleichungen als Text, Ergebnisse)"""
    stabkraefte = {}
    protokoll = []
    # von links nach rechts (unten vor oben), damit die Lösung am Festlager beginnt und Schritt für Schritt wandert
    offen = sorted(knoten, key=lambda k: (knoten[k][0], knoten[k][1]))
    while offen:
        fortschritt = False
        for name in offen:
            anliegend = [s for s in staebe if name in s]
            unbekannt = [s for s in anliegend if s not in stabkraefte]
            if len(unbekannt) > 2:
                continue
            # bekannte Kräfte am Knoten: äußere Kräfte + bekannte Stabkräfte
            fx, fz = aeussere_kraefte.get(name, (0.0, 0.0))
            for s in anliegend:
                if s in stabkraefte:
                    anderer = s[1] if s[0] == name else s[0]
                    ex, ez = richtung(knoten, name, anderer)
                    fx += stabkraefte[s] * ex
                    fz += stabkraefte[s] * ez
            koeff = []
            for s in unbekannt:
                anderer = s[1] if s[0] == name else s[0]
                koeff.append(richtung(knoten, name, anderer))
            ergebnis = {}
            if len(unbekannt) == 2:
                (a11, a21), (a12, a22) = koeff
                det = a11 * a22 - a12 * a21
                if abs(det) < 1e-12:
                    continue
                s1 = (-fx * a22 + fz * a12) / det
                s2 = (-fz * a11 + fx * a21) / det
                ergebnis = {unbekannt[0]: s1, unbekannt[1]: s2}
            elif len(unbekannt) == 1:
                ex, ez = koeff[0]
                ergebnis = {unbekannt[0]: -fx / ex if abs(ex) > abs(ez) else -fz / ez}
            stabkraefte.update(ergebnis)
            gleichungen = []
            for achse, rest, idx in (("x", fx, 0), ("z", fz, 1)):
                gleichungen.append(f"ΣF_{achse} = 0:  " + gleichung_text(
                    [(k[idx], f"S({stabname(s)})") for s, k in zip(unbekannt, koeff)], rest))
            protokoll.append((name, gleichungen, ergebnis))
            offen.remove(name)
            fortschritt = True
            break
        if not fortschritt:
            raise ValueError("Das Fachwerk lässt sich nicht Knoten für Knoten lösen.")
    return stabkraefte, protokoll


def einordnen(S):
    """Zug, Druck oder Nullstab."""
    if abs(S) < NULL_GRENZE:
        return "Nullstab"
    return "Zug" if S > 0 else "Druck"


def _rechne(werte):
    n = int(werte["n"])
    knoten, staebe = erzeuge_geometrie(werte["typ"], n, werte["a"], werte["h"])
    lasten = erzeuge_lasten(werte, knoten)
    A_x, A_z, B_z = berechne_lagerkraefte(knoten, lasten, n)
    kraefte = dict(lasten)
    fx, fz = kraefte.get("U0", (0.0, 0.0))
    kraefte["U0"] = (fx + A_x, fz + A_z)
    fx, fz = kraefte.get(f"U{n}", (0.0, 0.0))
    kraefte[f"U{n}"] = (fx, fz + B_z)
    stabkraefte, protokoll = loese_knotenpunktverfahren(knoten, staebe, kraefte)
    return knoten, staebe, lasten, (A_x, A_z, B_z), stabkraefte, protokoll


# ---------------------------------------------------------------------------
# Gemeinsame Schnittstelle aller Themenmodule
# ---------------------------------------------------------------------------
def ermittle_ergebnis_bd1(werte):
    """Berechnet Lagerkräfte und alle Stabkräfte."""
    knoten, staebe, lasten, (A_x, A_z, B_z), stabkraefte, protokoll = _rechne(werte)
    n = int(werte["n"])
    tabelle = [
        ("Lagerkraft A_x (Festlager U0, nach rechts +)", formatiere(A_x), "kN"),
        ("Lagerkraft A_z (Festlager U0, nach oben +)", formatiere(A_z), "kN"),
        (f"Lagerkraft B_z (Loslager U{n}, nach oben +)", formatiere(B_z), "kN"),
    ]
    for s in staebe:
        S = stabkraefte[s]
        tabelle.append((f"Stab {stabname(s)}  ({einordnen(S)})", formatiere(S), "kN"))
    return {
        "A_x": A_x, "A_z": A_z, "B_z": B_z,
        "stabkraefte": {stabname(s): stabkraefte[s] for s in staebe},
        "art": {stabname(s): einordnen(stabkraefte[s]) for s in staebe},
        "tabelle": tabelle,
        "grafik": {"typ": "fachwerk", "knoten": knoten, "staebe": staebe,
                   "kraefte": [stabkraefte[s] for s in staebe], "lasten": lasten, "n": n},
        "loesungsfolge": erzeuge_loesungsfolge(knoten, staebe, lasten, (A_x, A_z, B_z),
                                               stabkraefte, protokoll, n),
    }


def erzeuge_loesungsfolge(knoten, staebe, lasten, lagerkraefte, stabkraefte, protokoll, n):
    """Daten für die Schritt-für-Schritt-Ansicht (static/fachwerk.js).
    Jeder Knoten-Schritt nennt den Knoten, die dort neu berechneten Stäbe und die Gleichungen."""
    A_x, A_z, B_z = lagerkraefte
    schritte = []
    for name, gleichungen, ergebnis in protokoll:
        if not ergebnis:
            continue
        schritte.append({
            "knoten": name,
            "neu": [stabname(s) for s in ergebnis],
            "gleichungen": gleichungen,
            "ergebnisse": [f"S({stabname(s)}) = {formatiere(S)} kN ({einordnen(S)})" for s, S in ergebnis.items()],
        })
    return {
        "knoten": {k: list(p) for k, p in knoten.items()},
        "staebe": [{"name": stabname(s), "von": s[0], "nach": s[1], "S": round(stabkraefte[s], 4),
                    "art": einordnen(stabkraefte[s])} for s in staebe],
        "lasten": {k: list(v) for k, v in lasten.items()},
        "lager": {"fest": "U0", "los": f"U{n}", "A_x": round(A_x, 4), "A_z": round(A_z, 4), "B_z": round(B_z, 4)},
        "schritte": schritte,
    }


def ermittle_rechenweg(werte):
    """Rechenweg: Abzählkriterium, Lagerkräfte, dann Knoten für Knoten."""
    knoten, staebe, lasten, (A_x, A_z, B_z), stabkraefte, protokoll = _rechne(werte)
    n = int(werte["n"])
    f = formatiere
    L = n * werte["a"]
    schritte = [{
        "titel": "Statische Bestimmtheit prüfen",
        "formel": "2·k = s + r",
        "eingesetzt": f"2·{len(knoten)} = {len(staebe)} + 3",
        "ergebnis": f"{2 * len(knoten)} = {len(staebe) + 3}  ⇒ statisch bestimmt",
    }]
    summe_fz = sum(-fz for _, fz in lasten.values())
    moment = sum(knoten[k][0] * (-fz) + knoten[k][1] * fx for k, (fx, fz) in lasten.items())
    glieder = []
    for k, (fx, fz) in lasten.items():
        if abs(fz) > 1e-9:
            glieder.append(f"{f(-fz)} kN · {f(knoten[k][0])} m")
        if abs(fx) > 1e-9:
            glieder.append(f"{f(fx)} kN · {f(knoten[k][1])} m")
    momenten_glieder = " + ".join(glieder).replace("+ -", "− ") or "0"
    schritte.append({
        "titel": "Lagerkraft B_z aus ΣM um U0",
        "formel": "B_z · L − Σ(F_z,i · x_i) − Σ(F_x,i · z_i) = 0",
        "eingesetzt": f"B_z · {f(L)} m − ({momenten_glieder}) = 0\nB_z · {f(L)} m − {f(moment)} kNm = 0",
        "ergebnis": f"B_z = {f(B_z)} kN",
    })
    schritte.append({
        "titel": "Lagerkraft A_z aus ΣF_z = 0",
        "formel": "A_z = ΣF_z,i − B_z  (Lasten nach unten +)",
        "eingesetzt": f"A_z = {f(summe_fz)} kN − {f(B_z)} kN",
        "ergebnis": f"A_z = {f(A_z)} kN",
    })
    schritte.append({
        "titel": "Lagerkraft A_x aus ΣF_x = 0",
        "formel": "A_x = −ΣF_x,i",
        "eingesetzt": f"A_x = −({f(-A_x)} kN)",
        "ergebnis": f"A_x = {f(A_x)} kN",
    })
    for name, gleichungen, ergebnis in protokoll:
        if not ergebnis:
            continue
        schritte.append({
            "titel": f"Knoten {name} freischneiden",
            "formel": "ΣF_x = 0,  ΣF_z = 0  (unbekannte Stabkräfte als Zug angesetzt; Zahlen = bekannte Kräfte am Knoten)",
            "eingesetzt": "\n".join(gleichungen),
            "ergebnis": ",   ".join(f"S({stabname(s)}) = {f(S)} kN ({einordnen(S)})"
                                    for s, S in ergebnis.items()),
        })
    return schritte


# ---------------------------------------------------------------------------
# Übungsmodus
# ---------------------------------------------------------------------------
NIVEAUS = [
    ("leicht", "Leicht", "Parallelträger mit gleichen Knotenlasten. Gesucht ist eine Lagerkraft oder ein Stab am Auflager."),
    ("mittel", "Mittel", "Parallelträger mit 4 oder 6 Feldern. Gesucht ist ein Gurtstab, Pfosten oder eine Diagonale."),
    ("schwer", "Schwer", "Dreiecksbinder mit zusätzlicher Last am Untergurt. Auch Nullstäbe kommen vor."),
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
        werte["typ"] = "dreieck"
        werte["n"] = zufall.choice([4, 6])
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
    if werte["typ"] == "parallel":
        text = (f"Ein Parallelträger mit n = {n} Feldern (Feldweite a = {f(a)} m, Höhe h = {f(h)} m) "
                f"liegt links auf einem Festlager (U0) und rechts auf einem Loslager (U{n}). ")
    else:
        text = (f"Ein Dreiecksbinder mit n = {n} Feldern (Feldweite a = {f(a)} m, Firsthöhe h = {f(h)} m) "
                f"liegt links auf einem Festlager (U0) und rechts auf einem Loslager (U{n}). ")
    text += f"An jedem Obergurtknoten wirkt eine Last F = {f(F)} kN nach unten. "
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
    werte = aufgabe["werte"]
    n = int(werte["n"])
    knoten, staebe = erzeuge_geometrie(werte["typ"], n, werte["a"], werte["h"])
    lasten = erzeuge_lasten(werte, knoten)
    return {
        "knoten": {k: list(p) for k, p in knoten.items()},
        "staebe": [{"name": stabname(s), "von": s[0], "nach": s[1]} for s in staebe],
        "lasten": {k: list(v) for k, v in lasten.items()},
        "lager": {"fest": "U0", "los": f"U{n}"},
        "markiert": aufgabe["gesucht"],
    }


def pruefe_antwort(antwort, loesung, toleranz=0.02):
    """True, wenn die Antwort höchstens um die relative Toleranz abweicht."""
    if abs(loesung) < 0.005:
        return abs(antwort) < 0.01
    return abs(antwort - loesung) <= toleranz * abs(loesung)
