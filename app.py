"""Startdatei der Webanwendung „TM-Lerntool“ (Flask).

Start:  python app.py   →   http://127.0.0.1:5000
"""

import random

from flask import Flask, abort, redirect, render_template, request, session, url_for

import grafik
from eingabe import lies_zahl, pruefe_alles
from themen_register import HAUPTTHEMA, alle_themen, lade_thema

app = Flask(__name__)
app.secret_key = "m05-bd1-tm-lerntool"  # nur für die Sitzung im Übungsmodus

TEAM = ["Elias Eusemann", "Teammitglied 2"]


@app.context_processor
def gemeinsame_daten():
    """Steht in allen Vorlagen zur Verfügung (Navigation aus dem Register)."""
    return {"themen": alle_themen(), "hauptthema": HAUPTTHEMA, "team": TEAM}


@app.route("/")
def landingpage():
    return render_template("landing.html")


@app.route("/themen")
def uebersicht():
    return render_template("uebersicht.html")


@app.route("/thema/<kurzname>", methods=["GET", "POST"])
def thema(kurzname):
    modul = lade_thema(kurzname)
    if modul is None:
        abort(404)
    formular = {f["name"]: f["standard"] for f in modul.EINGABEN}
    fehler, ergebnis, rechenweg, bild = [], None, None, None
    if request.method == "POST":
        formular = {f["name"]: request.form.get(f["name"], "") for f in modul.EINGABEN}
        werte, fehler = pruefe_alles(modul, formular)
        if not fehler:
            try:
                ergebnis = modul.ermittle_ergebnis_bd1(werte)
                rechenweg = modul.ermittle_rechenweg(werte)
                if kurzname == HAUPTTHEMA or request.form.get("grafik") != "aus":
                    bild = grafik.zeichne(ergebnis.get("grafik"))
            except (ValueError, ZeroDivisionError) as e:
                fehler = [f"Die Berechnung ist nicht möglich: {e}"]
                ergebnis = None
    return render_template("thema.html", kurzname=kurzname, modul=modul, formular=formular,
                           fehler=fehler, ergebnis=ergebnis, rechenweg=rechenweg, bild=bild)


@app.route("/thema/<kurzname>/uebung", methods=["GET", "POST"])
def uebung(kurzname):
    modul = lade_thema(kurzname)
    if modul is None or not hasattr(modul, "erzeuge_uebung"):
        abort(404)
    if request.method == "GET" or "neu" in request.form or "aufgabe" not in session:
        aufgabe = modul.erzeuge_uebung(random.Random())
        session["aufgabe"] = aufgabe
        return render_template("uebung.html", kurzname=kurzname, modul=modul, aufgabe=aufgabe,
                               rueckmeldung=None, rechenweg=None, antwort="")
    aufgabe = session["aufgabe"]
    antwort_text = request.form.get("antwort", "")
    rueckmeldung, rechenweg = None, None
    if "loesung" in request.form:
        rechenweg = modul.ermittle_rechenweg(aufgabe["werte"])
    else:
        zahl, meldung = lies_zahl(antwort_text, "Ihre Antwort")
        if meldung:
            rueckmeldung = {"richtig": False, "text": meldung}
        elif modul.pruefe_antwort(abs(zahl), aufgabe["loesung"], aufgabe["toleranz"]):
            rueckmeldung = {"richtig": True, "text": "Richtig! Gut gemacht."}
        else:
            rueckmeldung = {"richtig": False,
                            "text": "Leider nicht richtig. " + aufgabe["tipp"]}
    return render_template("uebung.html", kurzname=kurzname, modul=modul, aufgabe=aufgabe,
                           rueckmeldung=rueckmeldung, rechenweg=rechenweg, antwort=antwort_text)


if __name__ == "__main__":
    app.run(debug=True)
