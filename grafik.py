"""Grafiken für die Oberfläche (Matplotlib → PNG als Base64-Text).

Dieses Modul gehört zur Oberfläche, nicht zur Rechenlogik. Es bekommt die
fertig berechneten Daten aus dem Themenmodul (Schlüssel "grafik" im Ergebnis).
"""

import base64
import io
import math

import matplotlib

from sprachen import uebersetze

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Polygon, FancyArrowPatch, Arc  # noqa: E402

BLAU = "#1f5fa8"
ROT = "#d64545"
ORANGE = "#e8890c"  # Streckenlast (wie in den Mockups)
TUERKIS = "#0f8b8d"  # Momentenverlauf
LILA = "#7d3c98"  # Normalkraft
GRAU = "#888888"
DUNKEL = "#222222"


def _als_base64(fig):
    puffer = io.BytesIO()
    fig.savefig(puffer, format="png", dpi=110, bbox_inches="tight")
    plt.close(fig)
    return base64.b64encode(puffer.getvalue()).decode("ascii")


_SPRACHE = {"aktuell": "de"}


def _t(text):
    """Beschriftung in der gewählten Sprache."""
    return uebersetze(text, _SPRACHE["aktuell"])


def zeichne(grafik, sprache="de"):
    """Wählt die passende Zeichenfunktion. Gibt Base64-PNG oder None zurück."""
    _SPRACHE["aktuell"] = sprache
    if not grafik:
        return None
    funktionen = {"kragtraeger": zeichne_kragtraeger, "fachwerk": zeichne_fachwerk, "biegung": zeichne_biegung}
    funktion = funktionen.get(grafik["typ"])
    return funktion(grafik) if funktion else None


def _zahl(x):
    return f"{x:.2f}".replace(".", ",")


def _zeichne_streckenlast(ax, x1, x2, q1, q2, L, mittig=True):
    """Streckenlast mit linearem Verlauf. Nach unten wirkend steht sie über dem Träger, nach oben wirkend darunter."""
    groesste = max(abs(q1), abs(q2))
    # Höhe der Last an den Rändern (Vorzeichen = Seite des Trägers)
    h1, h2 = 0.5 * q1 / groesste, 0.5 * q2 / groesste
    ax.add_patch(Polygon([[x1, 0.05], [x2, 0.05], [x2, 0.05 + h2], [x1, 0.05 + h1]] if min(q1, q2) >= 0 else
                         [[x1, 0], [x2, 0], [x2, h2 - 0.05], [x1, h1 - 0.05]] if max(q1, q2) <= 0 else
                         [[x1, 0], [x2, 0], [x2, h2], [x1, h1]], closed=True, color=ORANGE, alpha=0.2))
    anzahl = max(2, int((x2 - x1) / L * 12) + 1)
    for i in range(anzahl):
        x = x1 + (x2 - x1) * i / (anzahl - 1)
        h = h1 + (h2 - h1) * i / (anzahl - 1)
        if abs(h) < 0.06:  # für einen Pfeil zu klein
            continue
        rand = 0.05 if h > 0 else -0.05
        ax.add_patch(FancyArrowPatch((x, h + rand), (x, rand), arrowstyle="-|>", mutation_scale=8, color=ORANGE, lw=1))
    if q1 == q2:
        ax.text(x1 + (x2 - x1) * (0.5 if mittig else 0.22), 0.62 if q1 > 0 else -0.62, f"q = {_zahl(abs(q1))} kN/m", ha="center",
                va="bottom" if q1 > 0 else "top", color=ORANGE)
        return
    for x, q, h, name, seite in ((x1, q1, h1, "q", "left"), (x2, q2, h2, "q2", "right")):
        ax.text(x, h + (0.12 if q >= 0 else -0.12), f"{name} = {_zahl(abs(q))} kN/m", ha=seite,
                va="bottom" if q >= 0 else "top", color=ORANGE)


def zeichne_kragtraeger(grafik):
    w = grafik["werte"]
    L = w["L"]
    verlauf = grafik["verlauf"]
    xs = [p[0] for p in verlauf]
    Qs = [p[1] for p in verlauf]
    Ms = [p[2] for p in verlauf]

    fig, (ax0, ax1, ax2) = plt.subplots(3, 1, figsize=(8, 7.5), sharex=True,
                                        gridspec_kw={"height_ratios": [1.2, 1, 1]})
    # --- Systemskizze ---
    ax0.set_title(_t("Systemskizze"), loc="left", fontsize=11)
    ax0.plot([0, L], [0, 0], color=DUNKEL, lw=4, solid_capstyle="butt")
    wand = L * 0.04
    ax0.add_patch(Polygon([[-wand, -0.6], [0, -0.6], [0, 0.6], [-wand, 0.6]], closed=True,
                          fill=False, hatch="////", edgecolor=DUNKEL))
    if w["F"] != 0:
        start, ende = (1.1, 0.05) if w["F"] > 0 else (-1.1, -0.05)
        ax0.add_patch(FancyArrowPatch((w["a"], start), (w["a"], ende),
                                      arrowstyle="-|>", mutation_scale=15, color=ROT, lw=2))
        ax0.text(w["a"], start + 0.1 * (1 if w["F"] > 0 else -1), f"F = {_zahl(abs(w['F']))} kN",
                 ha="center", va="bottom" if w["F"] > 0 else "top", color=ROT)
    if w["q"] != 0 or w["q2"] != 0:
        _zeichne_streckenlast(ax0, w["x1"], w["x2"], w["q"], w["q2"], L)
    if w["H"] != 0:
        von, nach = (L * 1.01, L * 1.12) if w["H"] > 0 else (L * 1.12, L * 1.01)
        ax0.add_patch(FancyArrowPatch((von, 0), (nach, 0), arrowstyle="-|>", mutation_scale=15, color=ROT, lw=2))
        ax0.text(L * 1.13, 0, f"H = {_zahl(abs(w['H']))} kN", ha="left", va="center", color=ROT)
    if w["e"] != 0:
        ax0.text(w["a"], -0.12, f"e = {_zahl(w['e'])} m", ha="right" if w["a"] > 0.5 * L else "left", va="top", color=ROT)
    if w["M0"] != 0:
        r = 0.35
        ax0.add_patch(Arc((w["xm"], 0), 2 * r * L / 4, 2 * r, theta1=200, theta2=340, color=LILA, lw=2))
        spitze = (w["xm"] + r * L / 4 * 0.94, -r * 0.34)
        ax0.annotate("", xy=(spitze[0] + 0.001 * L, spitze[1] + 0.12), xytext=spitze,
                     arrowprops={"arrowstyle": "-|>", "color": LILA, "lw": 2})
        ax0.text(w["xm"], -0.55, f"M0 = {_zahl(w['M0'])} kNm", ha="center", va="top", color=LILA)
    ax0.set_ylim(-1.3, 1.6)
    ax0.set_yticks([])
    for seite in ("left", "right", "top", "bottom"):
        ax0.spines[seite].set_visible(False)
    ax0.tick_params(axis="x", length=0)

    # --- Querkraft ---
    ax1.set_title(_t("Querkraftverlauf Q(x) in kN"), loc="left", fontsize=11)
    ax1.fill_between(xs, Qs, 0, color=BLAU, alpha=0.25, step=None)
    ax1.plot(xs, Qs, color=BLAU, lw=2)
    ax1.axhline(0, color=DUNKEL, lw=1)
    ax1.annotate(_zahl(Qs[0]), (0, Qs[0]), textcoords="offset points", xytext=(8, -14), color=BLAU)
    ax1.grid(alpha=0.3)

    # --- Moment ---
    ax2.set_title(_t("Momentenverlauf M(x) in kNm (positiv nach unten aufgetragen)"), loc="left", fontsize=11)
    ax2.fill_between(xs, Ms, 0, color=TUERKIS, alpha=0.25)
    ax2.plot(xs, Ms, color=TUERKIS, lw=2)
    ax2.axhline(0, color=DUNKEL, lw=1)
    ax2.invert_yaxis()
    i_max = max(range(len(Ms)), key=lambda i: abs(Ms[i]))
    ax2.plot([xs[i_max]], [Ms[i_max]], "o", color=TUERKIS)
    ax2.annotate(f"M_max = {_zahl(Ms[i_max])}", (xs[i_max], Ms[i_max]), textcoords="offset points",
                 xytext=(10, -16), color=TUERKIS)
    ax2.set_xlabel("x in m")
    ax2.grid(alpha=0.3)
    ax2.set_xlim(-L * 0.06, L * (1.3 if w["H"] != 0 else 1.05))
    fig.tight_layout()
    return _als_base64(fig)


def _fachwerk_groesse(breite, hoehe):
    """Bildgröße passend zu den Maßen des Fachwerks (auch für sehr hohe oder flache Fachwerke)."""
    breite, hoehe = max(breite, 0.2 * hoehe), max(hoehe, 0.1 * breite)
    verhaeltnis = (hoehe + breite * 0.35) / (breite * 1.15)
    return 9, min(9 * verhaeltnis + 0.8, 10)


def zeichne_fachwerk(grafik):
    knoten = grafik["knoten"]
    staebe = grafik["staebe"]
    kraefte = grafik["kraefte"]
    xs = [p[0] for p in knoten.values()]
    zs = [p[1] for p in knoten.values()]
    breite = max(xs) - min(xs)
    hoehe = max(zs) - min(zs)
    fig, ax = plt.subplots(figsize=_fachwerk_groesse(breite, hoehe))
    for (k1, k2), S in zip(staebe, kraefte):
        (x1, z1), (x2, z2) = knoten[k1], knoten[k2]
        if abs(S) < 1e-6:
            farbe, stil, text = GRAU, "--", "0"
        elif S > 0:
            farbe, stil, text = BLAU, "-", _zahl(S)
        else:
            farbe, stil, text = ROT, "-", _zahl(S)
        ax.plot([x1, x2], [z1, z2], color=farbe, ls=stil, lw=3)
        ax.text((x1 + x2) / 2, (z1 + z2) / 2, text, fontsize=8, ha="center", va="center",
                bbox={"boxstyle": "round,pad=0.15", "fc": "white", "ec": farbe, "lw": 0.8})
    for name, (x, z) in knoten.items():
        ax.plot([x], [z], "o", color=DUNKEL, ms=6, zorder=5)
        ax.text(x, z + max(hoehe, breite * 0.3) * 0.06, name, fontsize=9, ha="center", va="bottom", color=DUNKEL)
    s = max(breite, hoehe) * 0.03
    for name, art in grafik["lager"]:
        x, z = knoten[name]
        if art == "wand":  # Rolle an der Wand: Dreieck liegt auf der Seite
            seite = -1 if x <= (min(xs) + max(xs)) / 2 else 1
            ecken = [[x, z], [x + seite * 1.5 * s, z - s], [x + seite * 1.5 * s, z + s]]
            linie = [x + seite * 1.9 * s] * 2, [z - s, z + s]
        else:
            ecken = [[x, z], [x - s, z - 1.5 * s], [x + s, z - 1.5 * s]]
            linie = [x - s, x + s], [z - 1.9 * s] * 2
        ax.add_patch(Polygon(ecken, closed=True, fill=False, ec=DUNKEL, lw=1.5))
        if art != "fest":
            ax.plot(*linie, color=DUNKEL, lw=1.5)
    pfeil = max(hoehe * 0.35, breite * 0.08)
    for name, (fx, fz) in grafik["lasten"].items():
        x, z = knoten[name]
        if fz != 0:
            von = z + pfeil if fz < 0 else z - pfeil
            nach = z
            if fz < 0 and z == min(zs) and hoehe > 0:  # am Untergurt hängt die Last unter dem Knoten
                von, nach = z, z - pfeil
            ax.add_patch(FancyArrowPatch((x, von), (x, nach), arrowstyle="-|>", mutation_scale=14, color="#2e7d32"))
        if fx != 0:
            von = x - pfeil if fx > 0 else x + pfeil
            ax.add_patch(FancyArrowPatch((von, z), (x, z), arrowstyle="-|>", mutation_scale=14, color="#2e7d32"))
    ax.plot([], [], color=BLAU, lw=3, label=_t("Zug"))
    ax.plot([], [], color=ROT, lw=3, label=_t("Druck"))
    ax.plot([], [], color=GRAU, lw=3, ls="--", label=_t("Nullstab"))
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.02), ncol=3, fontsize=9)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(_t("Stabkräfte in kN (Zug +, Druck −)"), loc="left", pad=16)
    return _als_base64(fig)


def _skizze_waagerecht(ax, w, last):
    """Waagerechter Träger mit senkrechten Lasten."""
    L = w["L"]
    ax.plot([0, L], [0, 0], color=DUNKEL, lw=4, solid_capstyle="butt")
    s = L * 0.03
    if w["system"] == "einfeld":
        for x, los in ((0, False), (L, True)):
            ax.add_patch(Polygon([[x, 0], [x - s, -0.35], [x + s, -0.35]], closed=True, fill=False, ec=DUNKEL, lw=1.5))
            if los:
                ax.plot([x - s * 1.3, x + s * 1.3], [-0.45, -0.45], color=DUNKEL, lw=1.5)
    else:
        ax.add_patch(Polygon([[-L * 0.04, -0.6], [0, -0.6], [0, 0.6], [-L * 0.04, 0.6]], closed=True,
                             fill=False, hatch="////", edgecolor=DUNKEL))
    if last["q1"] or last["q2"]:
        _zeichne_streckenlast(ax, 0, L, last["q1"], last["q2"], L, mittig=not last["F"])
    if last["F"]:
        ax.add_patch(FancyArrowPatch((w["a"], 1.1), (w["a"], 0.05), arrowstyle="-|>", mutation_scale=15, color=ROT, lw=2))
        ax.text(w["a"], 1.2, f"F = {_zahl(last['F'])} kN", ha="center", va="bottom", color=ROT)
    ax.set_ylim(-1.0, 1.7)
    ax.set_yticks([])
    for seite in ("left", "right", "top", "bottom"):
        ax.spines[seite].set_visible(False)
    ax.tick_params(axis="x", length=0, labelbottom=False)


def _skizze_geneigt(ax, w, last):
    """Geneigter Träger oder schräge Einzellast, maßstäblich gezeichnet."""
    L, beta = w["L"], math.radians(last["beta"])
    cos, sin = math.cos(beta), math.sin(beta)
    ax.plot([0, L * cos], [0, L * sin], color=DUNKEL, lw=4)
    s = L * 0.03
    for x, z, los in ((0, 0, False), (L * cos, L * sin, True)):
        ax.add_patch(Polygon([[x, z], [x - s, z - 1.6 * s], [x + s, z - 1.6 * s]], closed=True, fill=False, ec=DUNKEL, lw=1.5))
        if los:
            ax.plot([x - 1.3 * s, x + 1.3 * s], [z - 2 * s] * 2, color=DUNKEL, lw=1.5)
    mit_q = w["lastfall"] in ("strecke", "beides") and (w["q"] or w["q2"])
    # Richtung, aus der die Streckenlast kommt: quer zum Träger oder senkrecht von oben
    rx, rz = (-sin, cos) if last["bezug"] == "quer" else (0.0, 1.0)
    if mit_q:
        groesste = max(w["q"], w["q2"])
        for i in range(11):
            x = L * i / 10
            hoehe = 0.14 * L * (w["q"] + (w["q2"] - w["q"]) * i / 10) / groesste
            if hoehe > 0.02 * L:
                fuss = (x * cos + 0.01 * L * rx, x * sin + 0.01 * L * rz)
                ax.add_patch(FancyArrowPatch((fuss[0] + hoehe * rx, fuss[1] + hoehe * rz), fuss, arrowstyle="-|>",
                                             mutation_scale=8, color=ORANGE, lw=1, shrinkA=0, shrinkB=0))
        name = f"q = {_zahl(w['q'])}" + (f", q2 = {_zahl(w['q2'])}" if w["q"] != w["q2"] else "") + " kN/m"
        ax.text(0.3 * L * cos + 0.2 * L * rx, 0.3 * L * sin + 0.2 * L * rz, name, ha="right" if beta else "center",
                va="bottom", color=ORANGE)
    if last["F"]:
        phi = math.radians(last["phi"])
        spitze = (w["a"] * cos, w["a"] * sin)
        start = (spitze[0] + 0.3 * L * math.cos(phi), spitze[1] + 0.3 * L * math.sin(phi))
        ax.add_patch(FancyArrowPatch(start, spitze, arrowstyle="-|>", mutation_scale=15, color=ROT, lw=2, shrinkA=0, shrinkB=0))
        ax.text(start[0], start[1] + 0.02 * L, f"F = {_zahl(w['F'])} kN", ha="center", va="bottom", color=ROT)
    ax.set_xlim(-0.25 * L, L * cos + 0.25 * L)
    ax.set_ylim(-0.1 * L, L * sin + 0.42 * L)
    ax.set_aspect("equal")
    ax.axis("off")


def _zeichne_verlauf(ax, xs, werte, titel, farbe):
    """Verlauf einer Schnittgröße als gefüllte Fläche."""
    ax.set_title(_t(titel), loc="left", fontsize=11)
    ax.fill_between(xs, werte, 0, color=farbe, alpha=0.25)
    ax.plot(xs, werte, color=farbe, lw=2)
    ax.axhline(0, color=DUNKEL, lw=1)
    ax.grid(alpha=0.3)
    ax.tick_params(labelbottom=False)
    ax.margins(y=0.2)


def zeichne_biegung(grafik):
    """Systemskizze, Schnittgrößen, Biegelinie und Spannungsverteilung im Querschnitt."""
    w = grafik["werte"]
    last = grafik["last"]
    L = w["L"]
    xs, Ms, ws, Qs, Ns = zip(*grafik["verlauf"])
    einfeld = w["system"] == "einfeld"
    mit_N = max(abs(N) for N in Ns) > 1e-9  # Normalkraft nur zeigen, wenn es eine gibt
    geneigt = last["beta"] != 0 or last["phi"] != 90

    zeilen = 5 if mit_N else 4
    fig = plt.figure(figsize=(9.5, 1.85 * zeilen + (1.6 if geneigt else 0)))
    raster = fig.add_gridspec(zeilen, 2, width_ratios=[2.7, 1.3], hspace=0.4, wspace=0.2,
                              height_ratios=[2.0 if geneigt else 1.1] + [1] * (zeilen - 1))
    ax0 = fig.add_subplot(raster[0, 0])
    ax2 = fig.add_subplot(raster[zeilen - 1, 0])  # Biegelinie, ihre x-Achse gilt für alle Verläufe
    ax1 = fig.add_subplot(raster[zeilen - 2, 0], sharex=ax2)
    ax_q = fig.add_subplot(raster[1, 0], sharex=ax2)
    ax3 = fig.add_subplot(raster[:, 1])

    # --- Systemskizze ---
    ax0.set_title(_t("Systemskizze"), loc="left", fontsize=11)
    if geneigt:
        _skizze_geneigt(ax0, w, last)
    else:
        _skizze_waagerecht(ax0, w, last)
        ax0.set_xlim(-L * 0.06, L * 1.05)

    # --- Querkraft und Normalkraft ---
    _zeichne_verlauf(ax_q, xs, Qs, "Querkraftverlauf Q(x) in kN", BLAU)
    ax_q.annotate(_zahl(Qs[0]), (0, Qs[0]), textcoords="offset points", xytext=(6, -12), color=BLAU)
    ax_q.annotate(_zahl(Qs[-1]), (L, Qs[-1]), textcoords="offset points", xytext=(-6, 5), ha="right", color=BLAU)
    if mit_N:
        ax_n = fig.add_subplot(raster[2, 0], sharex=ax2)
        _zeichne_verlauf(ax_n, xs, Ns, "Normalkraftverlauf N(x) in kN (Zug +)", LILA)
        ax_n.annotate(_zahl(Ns[0]), (0, Ns[0]), textcoords="offset points", xytext=(6, -12), color=LILA)
        ax_n.annotate(_zahl(Ns[-1]), (L, Ns[-1]), textcoords="offset points", xytext=(-6, 5), ha="right", color=LILA)

    # --- Momentenverlauf ---
    _zeichne_verlauf(ax1, xs, Ms, "Momentenverlauf M(x) in kNm (Betrag)", TUERKIS)
    ax1.invert_yaxis()
    ax1.plot([grafik["x_M"]], [grafik["M_max"]], "o", color=TUERKIS)
    ax1.annotate(f"M_max = {_zahl(grafik['M_max'])}", (grafik["x_M"], grafik["M_max"]), textcoords="offset points",
                 xytext=(-10 if grafik["x_M"] > 0.7 * L else 10, 8), ha="right" if grafik["x_M"] > 0.7 * L else "left", color=TUERKIS)

    # --- Biegelinie ---
    ax2.set_title(_t("Biegelinie w(x) in mm (nach unten)"), loc="left", fontsize=11)
    ax2.plot(xs, ws, color=BLAU, lw=2.5)
    ax2.plot([0, L], [0, 0], color=GRAU, lw=1, ls="--")
    ax2.invert_yaxis()
    i_w = max(range(len(ws)), key=lambda i: ws[i])
    ax2.plot([xs[i_w]], [ws[i_w]], "o", color=BLAU)
    ax2.annotate(f"w_max = {_zahl(grafik['w_max'])}", (xs[i_w], ws[i_w]), textcoords="offset points",
                 xytext=(-40 if xs[i_w] > 0.7 * L else 8, 6), color=BLAU)
    ax2.set_xlabel("x in m")
    ax2.grid(alpha=0.3)
    ax2.set_xlim(-L * 0.06, L * 1.05)
    ax2.set_ylim(max(ws) * 1.35 if max(ws) > 0 else 1, -max(ws) * 0.15 if max(ws) > 0 else -0.1)

    # --- Querschnitt mit Spannungsverteilung ---
    b, h = w["b"], w["h"]
    sigma = grafik["sigma_max"]
    ax3.set_title(_t("Querschnitt und Spannung"), loc="left", fontsize=11)
    ax3.add_patch(Polygon([[-b / 2, -h / 2], [b / 2, -h / 2], [b / 2, h / 2], [-b / 2, h / 2]], closed=True,
                          fc="#dbe6f5", ec=BLAU, lw=1.5))
    ax3.plot([-b / 2 - 1, b / 2 + 1], [0, 0], color=GRAU, lw=1, ls="-.")
    ax3.text(0, -h / 2 - 1, f"b = {_zahl(b)} cm", ha="center", va="top", fontsize=9)
    ax3.text(-b / 2 - 1.2, 0, f"h = {_zahl(h)} cm", ha="right", va="center", rotation=90, fontsize=9)
    # Spannungsdreiecke rechts neben dem Querschnitt.
    # Einfeldträger hängt durch: oben Druck, unten Zug. Kragträger: oben Zug, unten Druck.
    breite = max(b * 0.9, 6)
    x0 = b / 2 + 4 + breite  # Nulllinie der Spannung, rechts neben dem Querschnitt
    oben_farbe, unten_farbe = (ROT, BLAU) if einfeld else (BLAU, ROT)
    oben_text = f"σ = −{_zahl(sigma)} N/mm²\n" + _t("Druck") if einfeld else f"σ = +{_zahl(sigma)} N/mm²\n" + _t("Zug")
    unten_text = f"σ = +{_zahl(sigma)} N/mm²\n" + _t("Zug") if einfeld else f"σ = −{_zahl(sigma)} N/mm²\n" + _t("Druck")
    ax3.add_patch(Polygon([[x0, 0], [x0, h / 2], [x0 - breite, h / 2]], closed=True, fc=oben_farbe, alpha=0.3, ec=oben_farbe))
    ax3.add_patch(Polygon([[x0, 0], [x0, -h / 2], [x0 + breite, -h / 2]], closed=True, fc=unten_farbe, alpha=0.3, ec=unten_farbe))
    ax3.plot([x0, x0], [-h / 2, h / 2], color=DUNKEL, lw=1)
    ax3.text(x0, h / 2 + 0.6, oben_text, ha="center", va="bottom", color=oben_farbe, fontsize=9)
    ax3.text(x0 + breite * 0.6, -h / 2 - 0.6, unten_text, ha="center", va="top", color=unten_farbe, fontsize=9)
    ax3.text(x0 + 0.5, 0.4, _t("neutrale Faser"), fontsize=8, color=GRAU, va="bottom")
    ax3.set_aspect("equal")
    ax3.set_xlim(-b / 2 - 4, x0 + breite + 3)
    ax3.set_ylim(-h / 2 - h * 0.55, h / 2 + h * 0.4)
    ax3.axis("off")
    return _als_base64(fig)