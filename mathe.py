"""Formeln aus dem Rechenweg schön als HTML darstellen.

Die Themenmodule schreiben Formeln als einfachen Text, z. B. „x_s = (x1 + x2) / 2“.
Hier wird daraus HTML mit
  - echten Bruchstrichen (Zähler über Nenner),
  - tiefgestellten Indizes (A_v → A mit kleinem v, x1 → x mit kleiner 1),
  - richtigen Rechenzeichen (− statt -, · für mal),
  - leisen Einheiten (kN, m, …) und kurzen Erklärtexten in Grau.

Ein Bruch entsteht nur bei „ / “ mit Leerzeichen. „kN/m“ bleibt so stehen.
Zähler ist alles links vom Bruchstrich bis zum nächsten +, −, = usw.,
Nenner ist der nächste Faktor rechts davon (bis zum nächsten ·).
"""
import re

from markupsafe import Markup, escape

EINHEITEN = {"kN", "m", "kNm", "kN/m", "N", "mm", "cm", "cm³", "cm⁴", "mm³", "mm⁴", "mm²",
             "N/mm", "N/mm²", "Nmm", "kN·m"}
# Stabart im Fachwerk-Ergebnis, z. B. „(Zug)“ → farbiges Schild
STABART = {"Zug": "zug", "Tension": "zug", "Druck": "druck", "Compression": "druck",
           "Nullstab": "null", "Zero-force member": "null"}

# Zeichen, die einen Summanden beenden (dort endet ein Zähler oder Nenner)
TRENNER = {"+", "−", "=", "⇒", "≈", ":", ",", "<", ">", "≤", "≥", "neg"}
WORT = re.compile(r"(?<![\w_])[A-Za-zÄÖÜäöüß][a-zäöüß]{3,}(?![\w_(])")


# ---------------------------------------------------------------------------
# Zerlegen
# ---------------------------------------------------------------------------
def _zerlege(text):
    """Text → Liste von Stücken: ("op", z), ("auf", fn), ("zu", ""), ("wort", w), ("hoch", h)."""
    stuecke = []
    wort = ""
    i, n = 0, len(text)

    def schluss():
        nonlocal wort
        if wort:
            stuecke.append(("wort", wort))
            wort = ""

    while i < n:
        z = text[i]
        davor = text[i - 1] if i > 0 else " "
        danach = text[i + 1] if i + 1 < n else " "
        if z == " ":
            schluss()
        elif z in "·*":
            schluss()
            stuecke.append(("op", "·"))
        elif z == "/" and davor == " " and danach == " ":
            schluss()
            stuecke.append(("op", "/"))
        elif z in "+=⇒≈<>≤≥":
            schluss()
            stuecke.append(("op", z))
        elif z in "−-" and not (wort and wort[-1].isalnum() and z == "-" and danach.isalpha()):
            schluss()
            # mit Leerzeichen danach: Rechenzeichen, sonst Vorzeichen (−5, −M_A)
            stuecke.append(("op", "−" if danach == " " else "neg"))
        elif z in ":," and danach == " ":
            schluss()
            stuecke.append(("op", z))
        elif z == "(":
            fn = bool(wort) and davor != " "
            if fn:
                stuecke.append(("wort", wort))
                wort = ""
            stuecke.append(("auf", fn))
        elif z == ")":
            schluss()
            stuecke.append(("zu", ""))
        elif z == "^":
            schluss()
            j = i + 1
            while j < n and text[j] not in " )·":
                j += 1
            stuecke.append(("hoch", text[i + 1:j]))
            i = j - 1
        else:
            wort += z
        i += 1
    schluss()
    return stuecke


def _baue(stuecke):
    """Stücke → Baum. Knoten: ("op", z), ("wort", w), ("hoch", h), ("gruppe", kinder, fn)."""
    stapel = [[]]
    fns = []
    for art, wert in stuecke:
        if art == "auf":
            stapel.append([])
            fns.append(wert)
        elif art == "zu":
            if len(stapel) == 1:  # überzählige Klammer: als Text stehen lassen
                stapel[-1].append(("wort", ")"))
                continue
            kinder = stapel.pop()
            stapel[-1].append(("gruppe", kinder, fns.pop()))
        else:
            stapel[-1].append((art, wert))
    while len(stapel) > 1:  # nicht geschlossene Klammer
        kinder = stapel.pop()
        stapel[-1].append(("wort", "("))
        stapel[-1].extend(kinder)
        fns.pop()
    return _brueche(stapel[0])


def _ohne_klammer(teile):
    """(a + b) als Zähler oder Nenner: die äußere Klammer fällt weg, der Bruchstrich ersetzt sie."""
    if len(teile) == 1 and teile[0][0] == "gruppe" and not teile[0][2]:
        return teile[0][1]
    return teile


def _brueche(knoten):
    """Fasst „Zähler / Nenner“ zu einem Bruch-Knoten zusammen (auch in Klammern)."""
    knoten = [("gruppe", _brueche(k[1]), k[2]) if k[0] == "gruppe" else k for k in knoten]
    while True:
        pos = next((i for i, k in enumerate(knoten) if k == ("op", "/")), None)
        if pos is None:
            return knoten
        start = pos
        while start > 0 and not (knoten[start - 1][0] == "op" and knoten[start - 1][1] in TRENNER):
            start -= 1
        ende = pos + 1
        while ende < len(knoten) and not (knoten[ende][0] == "op" and (knoten[ende][1] in TRENNER or knoten[ende][1] in "·/")):
            ende += 1
        zaehler, nenner = knoten[start:pos], knoten[pos + 1:ende]
        if not zaehler or not nenner:  # kein sinnvoller Bruch: Schrägstrich lassen
            knoten[pos] = ("wort", "/")
            continue
        knoten[start:ende] = [("bruch", _ohne_klammer(zaehler), _ohne_klammer(nenner))]


# ---------------------------------------------------------------------------
# HTML
# ---------------------------------------------------------------------------
def _wort_html(w, formel):
    if w in EINHEITEN:
        return f'<span class="m-einheit">{escape(w)}</span>'
    if w.startswith("-"):
        w = "−" + w[1:]
    m = re.fullmatch(r"(.*?[A-Za-zΣσΔτ])_(.+)", w)
    if m:
        basis, index = m.group(1), m.group(2)
    else:
        m = re.fullmatch(r"([A-Za-z])(\d)", w)
        basis, index = (m.group(1), m.group(2)) if m else (w, "")
    html = str(escape(basis))
    # Größen (ein einzelner Buchstabe) in der Formel kursiv, wie an der Tafel
    m = re.fullmatch(r"(Σ?)([A-Za-zσ])([²³⁴]?)", basis)
    if formel and m:
        html = f"{m.group(1)}<i>{escape(m.group(2))}</i>{m.group(3)}"
    if index:
        html += f"<sub>{escape(index)}</sub>"
    return html


def _html(knoten, formel):
    teile = []
    for k in knoten:
        art = k[0]
        if art == "wort" and all(z in "⁰¹²³⁴⁵⁶⁷⁸⁹" for z in k[1]):
            teile.append(("h", k[1]))  # Hochzahl direkt nach der Klammer: (20 cm)³
        elif art == "wort":
            # Wort direkt nach Zahl ohne Rechenzeichen (z. B. „10,00 kN“): kleiner Abstand reicht
            teile.append(("w", _wort_html(k[1], formel)))
        elif art == "hoch":
            teile.append(("h", f"<sup>{escape(k[1])}</sup>"))
        elif art == "op":
            z = k[1]
            if z == "neg":
                teile.append(("v", "−"))
            elif z in ":,":
                teile.append(("s", f'<span class="m-sep">{z}</span>'))
            elif z == "·":
                teile.append(("o", '<span class="m-op m-mal">·</span>'))
            else:
                teile.append(("o", f'<span class="m-op">{escape(z)}</span>'))
        elif art == "bruch":
            teile.append(("b", f'<span class="m-bruch"><span class="m-zaehler">{_html(k[1], formel)}</span>'
                                f'<span class="m-nenner">{_html(k[2], formel)}</span></span>'))
        elif art == "gruppe":
            kinder = k[1]
            if len(kinder) == 1 and kinder[0][0] == "wort" and kinder[0][1] in STABART:
                teile.append(("w", f'<span class="m-schild {STABART[kinder[0][1]]}">{escape(kinder[0][1])}</span>'))
                continue
            hoch = any(kk[0] == "bruch" for kk in kinder)
            kl = "m-kl hoch" if hoch else "m-kl"
            # Klammer bleibt beim Zeilenumbruch zusammen
            teile.append(("w" if not k[2] else "f",
                          f'<span class="m-gruppe"><span class="{kl}">(</span>{_html(kinder, formel)}'
                          f'<span class="{kl}">)</span></span>'))
    # Abstände: zwischen zwei Wörtern/Zahlen ein schmaler Abstand, sonst regeln die Rechenzeichen den Abstand
    html = ""
    vorher = None
    for art, stueck in teile:
        if vorher in ("w", "b", "h", "f") and art in ("w", "b"):
            html += "\u00a0"  # nicht umbrechendes Leerzeichen: „8,00 m“ bleibt zusammen
        html += stueck
        vorher = art
    return html


def indizes(text):
    """Für Überschriften und Erklärtexte: nur A_v → A mit tiefgestelltem v, sonst normaler Text."""
    teile = re.split(r"(?<=[A-Za-zΣσ])_([A-Za-z0-9]+(?:,[a-z])?)", str(text))
    html = str(escape(teile[0]))
    for i in range(1, len(teile), 2):
        html += f"<sub>{escape(teile[i])}</sub>{escape(teile[i + 1])}"
    return Markup(html)


GROESSE = re.compile(r"(?<![\w])([A-Za-z]\w{0,3} = [−-]?\d+(?:[.,]\d+)?(?: (?:"
                     + "|".join(sorted(map(re.escape, EINHEITEN), key=len, reverse=True)) + r")(?![\w/]))?)")


def groessen(text):
    """Für Aufgabentexte: gegebene Größen wie „F = 5,00 kN“ hervorheben (und nie umbrechen)."""
    teile = GROESSE.split(str(text))
    return Markup("".join(f'<strong class="groesse">{indizes(s)}</strong>' if i % 2 else str(indizes(s))
                          for i, s in enumerate(teile)))


def ist_text(abschnitt):
    """True, wenn ein Abschnitt Erklärtext ist (enthält ein richtiges Wort) und keine Formel."""
    for wort in STABART:  # „(Zug)“, „(Druck)“ gehören zur Formel
        abschnitt = abschnitt.replace(f"({wort})", "")
    return bool(WORT.search(abschnitt))


def zeile_html(zeile, formel=False):
    """Eine Zeile: Abschnitte (getrennt durch 2+ Leerzeichen) als Formel oder als grauer Text."""
    stuecke = []
    for abschnitt in re.split(r"\s{2,}", zeile.strip()):
        if not abschnitt:
            continue
        if ist_text(abschnitt):
            # Erklärtext vorne (z. B. „Schnitt an der Stelle x …:“) steht als eigene kleine Zeile darüber
            art = "m-text oben" if not stuecke else "m-text"
            stuecke.append(f'<span class="{art}">{indizes(abschnitt.strip("()"))}</span>')
        else:
            stuecke.append(f'<span class="m-ausdruck">{_html(_baue(_zerlege(abschnitt)), formel)}</span>')
    html = ""
    for i, stueck in enumerate(stuecke):
        if i and 'class="m-text oben"' not in stuecke[i - 1]:
            html += '<span class="m-abstand"></span>'
        html += stueck
    return html


def mathe(text, formel=False):
    """Jinja-Filter: mehrzeiliger Text → HTML (eine Zeile pro Block)."""
    if not text:
        return Markup("")
    zeilen = [z for z in str(text).split("\n") if z.strip()]
    return Markup("".join(f'<span class="m-zeile">{zeile_html(z, formel)}</span>' for z in zeilen))
