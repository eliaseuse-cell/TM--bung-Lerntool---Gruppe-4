"""Grafiken für die Oberfläche (Matplotlib → PNG als Base64-Text).

Dieses Modul gehört zur Oberfläche, nicht zur Rechenlogik. Es bekommt die
fertig berechneten Daten aus dem Themenmodul (Schlüssel "grafik" im Ergebnis).
"""

import base64
import io

import matplotlib

from sprachen import uebersetze

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Polygon, FancyArrowPatch, Arc  # noqa: E402

BLAU = "#1f5fa8"
ROT = "#d64545"
ORANGE = "#e8890c"  # Streckenlast (wie in den Mockups)
TUERKIS = "#0f8b8d"  # Momentenverlauf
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
    funktionen = {"kragtraeger": zeichne_kragtraeger, "fachwerk": zeichne_fachwerk}
    funktion = funktionen.get(grafik["typ"])
    return funktion(grafik) if funktion else None


def _zahl(x):
    return f"{x:.2f}".replace(".", ",")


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
        ax0.text(w["a"], start + 0.1 * (1 if w["F"] > 0 else -1), f"F = {_zahl(w['F'])} kN",
                 ha="center", va="bottom" if w["F"] > 0 else "top", color=ROT)
    if w["q"] != 0:
        x1, x2 = w["x1"], w["x2"]
        ax0.add_patch(Polygon([[x1, 0.05], [x2, 0.05], [x2, 0.55], [x1, 0.55]], closed=True,
                              color=ORANGE, alpha=0.2))
        anzahl = max(2, int((x2 - x1) / L * 12) + 1)
        for i in range(anzahl):
            x = x1 + (x2 - x1) * i / (anzahl - 1)
            ax0.add_patch(FancyArrowPatch((x, 0.55), (x, 0.06), arrowstyle="-|>",
                                          mutation_scale=8, color=ORANGE, lw=1))
        ax0.text((x1 + x2) / 2, 0.62, f"q = {_zahl(w['q'])} kN/m", ha="center", va="bottom", color=ORANGE)
    if w["M0"] != 0:
        r = 0.35
        ax0.add_patch(Arc((w["xm"], 0), 2 * r * L / 4, 2 * r, theta1=200, theta2=340, color="#7d3c98", lw=2))
        spitze = (w["xm"] + r * L / 4 * 0.94, -r * 0.34)
        ax0.annotate("", xy=(spitze[0] + 0.001 * L, spitze[1] + 0.12), xytext=spitze,
                     arrowprops={"arrowstyle": "-|>", "color": "#7d3c98", "lw": 2})
        ax0.text(w["xm"], -0.55, f"M0 = {_zahl(w['M0'])} kNm", ha="center", va="top", color="#7d3c98")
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
    ax2.set_xlim(-L * 0.06, L * 1.05)
    fig.tight_layout()
    return _als_base64(fig)


def zeichne_fachwerk(grafik):
    knoten = grafik["knoten"]
    staebe = grafik["staebe"]
    kraefte = grafik["kraefte"]
    n = grafik["n"]
    xs = [p[0] for p in knoten.values()]
    zs = [p[1] for p in knoten.values()]
    breite = max(xs) - min(xs)
    hoehe = max(zs) - min(zs)
    fig, ax = plt.subplots(figsize=(9, 9 * (hoehe + breite * 0.35) / (breite * 1.15) + 0.8))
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
        ax.text(x, z + hoehe * 0.06, name, fontsize=9, ha="center", va="bottom", color=DUNKEL)
    s = breite * 0.03
    for name, fest in (("U0", True), (f"U{n}", False)):
        x, z = knoten[name]
        ax.add_patch(Polygon([[x, z], [x - s, z - 1.5 * s], [x + s, z - 1.5 * s]], closed=True,
                             fill=False, ec=DUNKEL, lw=1.5))
        if not fest:
            ax.plot([x - s, x + s], [z - 1.9 * s, z - 1.9 * s], color=DUNKEL, lw=1.5)
    pfeil = hoehe * 0.35 if hoehe > 0 else 1
    for name, (fx, fz) in grafik["lasten"].items():
        x, z = knoten[name]
        if fz != 0:
            von = z + pfeil if fz < 0 else z - pfeil
            ax.add_patch(FancyArrowPatch((x, von), (x, z), arrowstyle="-|>", mutation_scale=14, color="#2e7d32"))
        if fx != 0:
            von = x - pfeil if fx > 0 else x + pfeil
            ax.add_patch(FancyArrowPatch((von, z), (x, z), arrowstyle="-|>", mutation_scale=14, color="#2e7d32"))
    ax.plot([], [], color=BLAU, lw=3, label=_t("Zug"))
    ax.plot([], [], color=ROT, lw=3, label=_t("Druck"))
    ax.plot([], [], color=GRAU, lw=3, ls="--", label=_t("Nullstab"))
    ax.legend(loc="upper right", fontsize=9)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(_t("Stabkräfte in kN (Zug +, Druck −)"), loc="left")
    return _als_base64(fig)
