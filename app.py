"""Startdatei der Webanwendung „TM-Lerntool“ (Flask).

Start:  python app.py   →   http://127.0.0.1:5000
"""

import csv
import os
import random
from datetime import datetime

from flask import Flask, abort, jsonify, redirect, render_template, request, session, url_for

import grafik
import inhalte
from eingabe import ist_sichtbar, lies_zahl, pruefe_alles
from mathe import groessen, indizes, mathe
from sprachen import SPRACHEN, uebersetze
from suche import suche
from themen_register import HAUPTTHEMA, alle_themen, lade_thema
from vorlesung import beispiele_fuer

app = Flask(__name__)
app.jinja_env.filters["mathe"] = mathe  # Formeln mit Bruchstrichen und Indizes (mathe.py)
app.jinja_env.filters["indizes"] = indizes
app.jinja_env.filters["groessen"] = groessen
app.secret_key = "m05-bd1-tm-lerntool"  # nur für die Sitzung im Übungsmodus

TEAM = ["Leonard Gerstner", "Elias Eusemann"]
ORDNER = os.path.dirname(os.path.abspath(__file__))
FEEDBACK_DATEI = os.path.join(ORDNER, "daten", "feedback.csv")
SERIE_FUER_AUFSTIEG = 3  # so viele richtige Antworten in Folge → nächstes Niveau vorschlagen


@app.context_processor
def gemeinsame_daten():
    """Steht in allen Vorlagen zur Verfügung (Navigation aus dem Register)."""
    sprache = session.get("sprache", "de")
    return {"themen": alle_themen(), "hauptthema": HAUPTTHEMA, "team": TEAM,
            "niveau": session.get("niveau"), "sprache": sprache, "sprachen": SPRACHEN,
            "t": lambda text: uebersetze(text, sprache)}


@app.route("/sprache/<code>")
def sprache_wechseln(code):
    """Speichert die gewählte Sprache und kehrt zur vorherigen Seite zurück."""
    if code in dict(SPRACHEN):
        session["sprache"] = code
        session.permanent = True  # Sprache bleibt auch nach dem Schließen des Browsers
    ziel = request.referrer or ""
    if not ziel.startswith(request.host_url):
        ziel = url_for("landingpage")
    return redirect(ziel)


# ---------------------------------------------------------------------------
# Startseite, Übersicht, Hilfe
# ---------------------------------------------------------------------------
@app.route("/")
def landingpage():
    return render_template("landing.html", beispiele=inhalte.MUSTERBEISPIELE)


@app.route("/themen")
def uebersicht():
    return render_template("uebersicht.html")


@app.route("/hilfe")
def hilfe():
    return render_template("hilfe.html", anleitung=inhalte.ANLEITUNG, faq=inhalte.FAQ)


@app.route("/projekte")
def projekte():
    """Die Projekte selbst liegen im Browser (localStorage), siehe static/projekte.js."""
    return render_template("projekte.html")


@app.route("/suche")
def suchseite():
    anfrage = request.args.get("q", "").strip()
    return render_template("suche.html", anfrage=anfrage, treffer=suche(anfrage) if anfrage else [])


# ---------------------------------------------------------------------------
# Rechner je Thema
# ---------------------------------------------------------------------------
def berechne(kurzname, modul, formular):
    """Prüft und rechnet. Gibt (fehler, ergebnis, rechenweg, bild) zurück."""
    werte, fehler = pruefe_alles(modul, formular)
    if fehler:
        return fehler, None, None, None
    try:
        ergebnis = modul.ermittle_ergebnis_bd1(werte)
        rechenweg = modul.ermittle_rechenweg(werte)
        bild = grafik.zeichne(ergebnis.get("grafik"), session.get("sprache", "de"))
    except (ValueError, ZeroDivisionError) as e:
        return [f"Die Berechnung ist nicht möglich: {e}"], None, None, None
    return [], ergebnis, rechenweg, bild


def _fehlerfelder(modul, fehler):
    """Namen der Felder, deren Beschriftung in einer Fehlermeldung vorkommt (rot markieren)."""
    return [f["name"] for f in modul.EINGABEN if any(m.startswith(f["label"] + ":") for m in fehler)]


@app.route("/thema/<kurzname>", methods=["GET", "POST"])
def thema(kurzname):
    modul = lade_thema(kurzname)
    if modul is None:
        abort(404)
    formular = {f["name"]: f["standard"] for f in modul.EINGABEN}
    fehler, ergebnis, rechenweg, bild = [], None, None, None
    # Werte aus dem Formular (POST) oder aus dem Link (Musterbeispiele, GET mit Parametern)
    quelle = request.form if request.method == "POST" else request.args
    if request.method == "POST" or any(f["name"] in request.args for f in modul.EINGABEN):
        formular.update({f["name"]: quelle.get(f["name"], formular[f["name"]]) for f in modul.EINGABEN})
        fehler, ergebnis, rechenweg, bild = berechne(kurzname, modul, formular)
    skizze = None
    if fehler and hasattr(modul, "erzeuge_skizze"):
        werte, ungueltig = pruefe_alles(modul, formular)
        if not ungueltig:  # Eingabe lesbar, aber nicht rechenbar (z. B. bewegliches Fachwerk): trotzdem zeichnen
            skizze = modul.erzeuge_skizze({"werte": werte, "gesucht": None})
    daten = dict(skizze=skizze, kurzname=kurzname, modul=modul, formular=formular, fehler=fehler,
                 ergebnis=ergebnis, rechenweg=rechenweg, bild=bild, ist_sichtbar=ist_sichtbar,
                 vorlesung=beispiele_fuer(kurzname), gewaehlt=request.args.get("beispiel", ""))
    if request.headers.get("X-Live") == "1":
        # Live-Aktualisierung (static/live.js): nur Ergebnis und Rechenweg zurückgeben
        return jsonify(ergebnis=render_template("_ergebnis.html", **daten),
                       rechenweg=render_template("_rechenweg.html", **daten),
                       fehlerfelder=_fehlerfelder(modul, fehler))
    return render_template("thema.html", **daten)


# ---------------------------------------------------------------------------
# Übungsmodus mit Schwierigkeitslevel und Fortschritt
# ---------------------------------------------------------------------------
def _naechstes_niveau(niveau, niveaus):
    namen = [n[0] for n in niveaus]
    i = namen.index(niveau) if niveau in namen else 1
    return namen[i + 1] if i + 1 < len(namen) else None


@app.route("/thema/<kurzname>/uebung", methods=["GET", "POST"])
def uebung(kurzname):
    modul = lade_thema(kurzname)
    if modul is None or not hasattr(modul, "erzeuge_uebung"):
        abort(404)
    niveaus = getattr(modul, "NIVEAUS", [("mittel", "Mittel", "")])
    erlaubt = [n[0] for n in niveaus]
    gewaehlt = request.values.get("niveau")
    if gewaehlt in erlaubt and gewaehlt != session.get("niveau"):
        session["niveau"] = gewaehlt
        session["serie"] = 0
    niveau = session.get("niveau") if session.get("niveau") in erlaubt else "mittel"
    fortschritt = session.setdefault("fortschritt", {"richtig": 0, "versuche": 0})
    daten = dict(kurzname=kurzname, modul=modul, niveaus=niveaus, niveau=niveau,
                 rueckmeldung=None, rechenweg=None, antwort="", aufstieg=None, gezaehlt=False)

    if request.method == "GET" or "neu" in request.form or "aufgabe" not in session \
            or session["aufgabe"].get("niveau") != niveau or session["aufgabe"].get("thema") != kurzname:
        aufgabe = modul.erzeuge_uebung(random.Random(), niveau)
        aufgabe["thema"] = kurzname  # die Aufgabe gehört zu diesem Thema
        session["aufgabe"], session["geloest"] = aufgabe, False
        return render_template("uebung.html", aufgabe=aufgabe, fortschritt=fortschritt,
                               serie=session.get("serie", 0), **daten)

    aufgabe = session["aufgabe"]
    antwort_text = request.form.get("antwort", "")
    daten["antwort"] = antwort_text
    if "loesung" in request.form:
        daten["rechenweg"] = modul.ermittle_rechenweg(aufgabe["werte"])
        if not session.get("geloest"):
            session["serie"], session["geloest"] = 0, True  # Lösung angesehen: Serie beginnt neu
    else:
        zahl, meldung = lies_zahl(antwort_text, "Ihre Antwort")
        if meldung:
            daten["rueckmeldung"] = {"richtig": False, "text": meldung}
        elif modul.pruefe_antwort(abs(zahl), aufgabe["loesung"], aufgabe["toleranz"]):
            daten["rueckmeldung"] = {"richtig": True, "text": "Richtig! Gut gemacht."}
            if not session.get("geloest"):
                fortschritt["richtig"] += 1
                fortschritt["versuche"] += 1
                session["serie"] = session.get("serie", 0) + 1
                session["geloest"] = True
                daten["gezaehlt"] = True  # zählt für den Lernfortschritt (static/lernstand.js)
            if session.get("serie", 0) >= SERIE_FUER_AUFSTIEG:
                daten["aufstieg"] = _naechstes_niveau(niveau, niveaus)
        else:
            daten["rueckmeldung"] = {"richtig": False, "text": "Leider nicht richtig. " + aufgabe["tipp"]}
            if not session.get("geloest"):
                fortschritt["versuche"] += 1
                session["serie"] = 0
    session["fortschritt"] = fortschritt
    return render_template("uebung.html", aufgabe=aufgabe, fortschritt=fortschritt,
                           serie=session.get("serie", 0), **daten)


# ---------------------------------------------------------------------------
# Wissens-Check (Einstufung)
# ---------------------------------------------------------------------------
@app.route("/einstufung", methods=["GET", "POST"])
def einstufung():
    auswertung = None
    if request.method == "POST":
        punkte = 0
        details = []
        for i, (frage, antworten, richtig) in enumerate(inhalte.EINSTUFUNG):
            gewaehlt = request.form.get(f"frage{i}")
            ok = gewaehlt == str(richtig)
            punkte += ok
            details.append({"frage": frage, "ok": ok, "loesung": antworten[richtig]})
        niveau = inhalte.niveau_aus_punkten(punkte)
        session["niveau"], session["serie"] = niveau, 0
        zweck = next((z for z in inhalte.ZWECKE if z[0] == request.form.get("zweck")), None)
        auswertung = {"punkte": punkte, "von": len(inhalte.EINSTUFUNG), "niveau": niveau,
                      "details": details, "zweck": zweck}
    return render_template("einstufung.html", fragen=inhalte.EINSTUFUNG, zwecke=inhalte.ZWECKE,
                           auswertung=auswertung)


# ---------------------------------------------------------------------------
# Feedback
# ---------------------------------------------------------------------------
@app.route("/feedback", methods=["GET", "POST"])
def feedback():
    fehler, danke = [], False
    eingabe = {"seite": request.args.get("seite", "allgemein"), "bewertung": "", "text": "", "name": ""}
    if request.method == "POST":
        eingabe = {k: request.form.get(k, "").strip() for k in eingabe}
        if eingabe["bewertung"] not in {"1", "2", "3", "4", "5"}:
            fehler.append("Bitte eine Bewertung von 1 bis 5 Sternen wählen.")
        if len(eingabe["text"]) < 3:
            fehler.append("Bitte kurz beschreiben, was gut ist oder was fehlt.")
        if len(eingabe["text"]) > 2000:
            fehler.append("Der Text ist zu lang (höchstens 2000 Zeichen).")
        if not fehler:
            os.makedirs(os.path.dirname(FEEDBACK_DATEI), exist_ok=True)
            neu = not os.path.exists(FEEDBACK_DATEI)
            with open(FEEDBACK_DATEI, "a", newline="", encoding="utf-8") as datei:
                schreiber = csv.writer(datei, delimiter=";")
                if neu:
                    schreiber.writerow(["Zeit", "Seite", "Bewertung", "Text", "Name"])
                schreiber.writerow([datetime.now().strftime("%Y-%m-%d %H:%M"), eingabe["seite"],
                                    eingabe["bewertung"], eingabe["text"], eingabe["name"]])
            danke = True
    seiten = [("allgemein", "Allgemein")] + [(k, m.TITEL) for k, m in alle_themen()] + \
             [("uebung", "Übungsmodus"), ("hilfe", "Hilfe-Center")]
    return render_template("feedback.html", fehler=fehler, danke=danke, eingabe=eingabe, seiten=seiten)


if __name__ == "__main__":
    app.run(debug=True)
