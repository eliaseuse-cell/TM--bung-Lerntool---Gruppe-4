"""Einlesen und Prüfen der Benutzereingaben (ohne eval)."""

import math


def lies_zahl(text, label):
    """Wandelt einen Text in eine Zahl um. Komma und Punkt sind erlaubt.
    Gibt (zahl, fehlermeldung) zurück; genau eines davon ist None."""
    text = (text or "").strip().replace(" ", "")
    if text == "":
        return None, f"{label}: Das Feld ist leer. Bitte eine Zahl eingeben."
    text = text.replace(",", ".")
    try:
        zahl = float(text)
    except ValueError:
        return None, f"{label}: „{text}“ ist keine Zahl. Beispiel für eine gültige Eingabe: 2,5"
    if math.isnan(zahl) or math.isinf(zahl):
        return None, f"{label}: Bitte eine endliche Zahl eingeben."
    return zahl, None


def ist_sichtbar(feld, formular):
    """Manche Felder gelten nur bei bestimmten Auswahlen, z. B. "nur": {"typ": ["frei"]}."""
    return all(formular.get(name) in erlaubt for name, erlaubt in feld.get("nur", {}).items())


def lies_formular(eingaben, formular):
    """Liest alle Felder eines Themas.
    eingaben: EINGABEN-Liste des Moduls; formular: Dictionary mit Texten.
    Gibt (werte, fehler) zurück."""
    werte, fehler = {}, []
    for feld in eingaben:
        name, label = feld["name"], feld["label"]
        art = feld.get("art", "zahl")
        # Ausgeblendete Felder spielen keine Rolle: Standardwert statt Fehlermeldung zu einem unsichtbaren Feld
        roh = formular.get(name, "") if ist_sichtbar(feld, formular) else feld["standard"]
        if art == "text":
            werte[name] = str(roh).strip()
            if not werte[name] and not feld.get("leer_erlaubt"):
                fehler.append(f"{label}: Das Feld ist leer. Bitte ausfüllen.")
            elif len(werte[name]) > 2000:
                fehler.append(f"{label}: Der Text ist zu lang (höchstens 2000 Zeichen).")
            continue
        if art == "auswahl":
            erlaubt = [o[0] for o in feld["optionen"]]
            if roh not in erlaubt:
                fehler.append(f"{label}: Bitte einen Eintrag aus der Liste wählen.")
            werte[name] = roh
            continue
        zahl, meldung = lies_zahl(roh, label)
        if meldung:
            fehler.append(meldung)
            continue
        if art == "ganzzahl":
            if zahl != int(zahl):
                fehler.append(f"{label}: Bitte eine ganze Zahl eingeben.")
                continue
            zahl = int(zahl)
        if "min" in feld:
            if feld.get("min_inklusiv", True):
                if zahl < feld["min"]:
                    fehler.append(f"{label}: Der Wert darf nicht kleiner als {feld['min']} sein.")
            elif zahl <= feld["min"]:
                fehler.append(f"{label}: Der Wert muss größer als {feld['min']} sein.")
        if "max" in feld and zahl > feld["max"]:
            fehler.append(f"{label}: Der Wert darf nicht größer als {feld['max']} sein.")
        werte[name] = zahl
    return werte, fehler


def pruefe_alles(modul, formular):
    """Formularprüfung plus fachliche Prüfung des Themenmoduls."""
    werte, fehler = lies_formular(modul.EINGABEN, formular)
    if not fehler:
        fehler = modul.pruefe_werte(werte)
    return werte, fehler
