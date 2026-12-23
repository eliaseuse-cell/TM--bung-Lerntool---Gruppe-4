# TM-Lerntool – Rechen- und Lerntool für die Technische Mechanik

Webanwendung (Python, Flask) zum Rechnen und Üben von Aufgaben der Technischen Mechanik.
Das Tool rechnet, zeigt den Rechenweg Schritt für Schritt und stellt in allen drei Themen
Übungsaufgaben mit Zufallswerten und Rückmeldung.

**Team:** Leonard Gerstner, Elias Eusemann
**Modul:** M05 Programmieren, BD1 Bauingenieurwesen digital, THWS, WS 2026/27

## Themen

| Nr. | Thema | Umfang |
|----|-------|--------|
| 4 | **Kragträger (Hauptthema)** | Einspannkraft und Einspannmoment, Q- und M-Verlauf für Einzellast, Streckenlast (gleichmäßig, Dreieck, Trapez), waagerechte Kraft und Einzelmoment; Torsion bei seitlich versetzter Last; Systemskizze und Diagramme; Erklärungen mit Quelle; Übungsmodus |
| 5 | Ebenes Fachwerk | Stabkräfte für Parallelträger, Dreiecksbinder, Trapezträger, Fachwerk an der Wand und eigene Fachwerke (Knoten, Stäbe, Lager und Lasten frei eingeben) nach dem Knotenpunktverfahren; Zug-, Druck- und Nullstäbe; Lösung Schritt für Schritt zum Durchklicken (Knoten für Knoten); Grafik; Erklärungen mit Quelle; Übungsmodus mit Skizze (Erweiterung C) |
| 9 | Biegespannung und Durchbiegung | Einfeld- und Kragträger mit Rechteckquerschnitt; Auflagerkräfte, σ_max und w_max für Einzellast, Streckenlast und beides zusammen; schräge Last, geneigter Träger (Dachsparren, Treppe); N-, Q- und M-Verlauf, Biegelinie und Spannungsverteilung; Erklärungen mit Quelle; Übungsmodus (Erweiterung C) |

## Installation und Start

Voraussetzung: Python 3.11 oder neuer (<https://www.python.org/downloads/>). Unter Windows bei der
Installation „Add python.exe to PATH“ ankreuzen. Beim Installieren der Bibliotheken wird Internet gebraucht.

1. Repository herunterladen und in den Ordner wechseln:
   ```
   git clone https://github.com/eliaseuse-cell/TM--bung-Lerntool---Gruppe-4.git tm-lerntool
   cd tm-lerntool
   ```
   Ohne Git: auf der GitHub-Seite **Code → Download ZIP** wählen, entpacken und die Eingabeaufforderung
   in dem Ordner öffnen, in dem `app.py` liegt.
2. Virtuelle Umgebung anlegen und aktivieren.

   Windows (Eingabeaufforderung oder PowerShell):
   ```
   python -m venv venv
   venv\Scripts\activate
   ```
   macOS/Linux:
   ```
   python3 -m venv venv
   source venv/bin/activate
   ```
   Danach steht `(venv)` am Anfang der Zeile.
3. Bibliotheken installieren:
   ```
   python -m pip install -r requirements.txt
   ```
   (dasselbe wie `pip install -r requirements.txt`, funktioniert aber auch, wenn Windows `pip.exe` blockiert)
4. Starten:
   ```
   python app.py
   ```
5. Im Browser öffnen: <http://127.0.0.1:5000>. Beenden mit `Strg + C`.

**Falls etwas nicht klappt (Windows)**

- `python` wird nicht gefunden: `py -m venv venv` verwenden. Nach dem Aktivieren funktioniert `python`.
- PowerShell meldet, dass die Ausführung von Skripts deaktiviert ist: erst
  `Set-ExecutionPolicy -Scope Process RemoteSigned` eingeben (gilt nur für dieses Fenster) und noch einmal
  aktivieren, oder die Eingabeaufforderung (cmd) benutzen.

**Kurzweg unter Windows:** Doppelklick auf `TM-Lerntool starten.bat`. Die Datei richtet beim ersten Start alles
ein und öffnet den Browser.

### Tests

Alle Tests: `python -m unittest`

Einzeln:

- Rechenlogik: `python -m unittest test_themen.py -v`
- Weboberfläche: `python -m unittest test_app.py -v`
- Beispiele der Vorlesung nachrechnen: `python -m unittest test_vorlesung.py -v`
- Darstellung der Formeln: `python -m unittest test_mathe.py -v`

## Funktionen der Oberfläche

- Farben und Hover-Effekte nach den Mockups (`docs/mockups`)
- Beispiele aus der Vorlesung (Technische Mechanik 1, Prof. Volz) mit einem Klick laden und mit dem Ergebnis der Folie vergleichen (`vorlesung.py`)
- Schieberegler unter jedem Zahlenfeld; Ergebnis, Grafik und Rechenweg passen sich bei jeder Änderung sofort an (`static/live.js`)
- Startseite mit Einführung, Musterbeispielen (Showroom) und den drei Übungsstufen
- Dropdown-Menü (Themen, Üben, Hilfe) und Suchleiste (`suche.py`)
- Wissens-Check mit Empfehlung für das Übungsniveau (`/einstufung`)
- Übungsaufgaben in drei Schwierigkeitsstufen; nach drei richtigen Antworten in Folge wird die nächste Stufe vorgeschlagen; Tages-Serie im Browser
- Hilfe-Center mit Anleitung und FAQ (`/hilfe`), Texte in `inhalte.py`
- „Als PDF speichern“ über den Druckdialog des Browsers
- Feedback-Formular (`/feedback`), gespeichert in `daten/feedback.csv`
- Projekte speichern: Eingaben mit Name und Ordner im Browser ablegen, unter „Meine Projekte“ öffnen, umbenennen, verschieben, löschen und als Datei sichern/laden (`static/projekte.js`, `/projekte`)
- Sprache Deutsch/Englisch (Umschalter oben rechts und unten auf jeder Seite). Alle Texte stehen auf Deutsch im Programm; die englischen Übersetzungen stehen in `sprachen.py`

## Verwendete Bibliotheken

- **Flask** – Weboberfläche
- **Matplotlib** – Systemskizze, Querkraft- und Momentenverlauf, Fachwerkgrafik, Biegelinie und Spannungsverteilung

Alles andere (math, random, importlib, unittest) gehört zur Python-Standardbibliothek.

## Bedienung

**Rechnen**

1. Auf der Startseite auf **Zur Themenübersicht** klicken und ein Thema wählen (oder oben im Menü **Themen**).
2. Werte in den angegebenen Einheiten eintippen (Komma oder Punkt) oder mit den Schiebereglern einstellen.
   Ergebnis und Grafik passen sich sofort an, **Berechnen** rechnet auf Knopfdruck.
3. Unter der Eingabe stehen das Ergebnis mit Grafik und der Rechenweg. Fehlerhafte Eingaben werden gemeldet.
4. Mit **Lösung verbergen** zuerst selbst rechnen, mit **Lösung zeigen** das Ergebnis wieder einblenden.

![Bildschirmfoto: Rechner Kragträger mit Modell, Eingabe und Ergebnis](static/screenshot.png)

**Üben**

1. In einem der drei Themen auf **Übungsaufgabe starten** klicken (oder oben im Menü **Üben**).
2. Schwierigkeit wählen: **Leicht**, **Mittel** oder **Schwer**.
3. Ergebnis eintragen und **Prüfen** klicken (Toleranz ± 2 %).
4. Bei Bedarf **Lösungsweg zeigen** oder mit **Neue Aufgabe** weitermachen.

![Bildschirmfoto: Übungsaufgabe Fachwerk](docs/bilder/uebung.png)

## Aufbau

```
app.py              Start, Routen der Weboberfläche (Flask)
themen_register.py  Die eine Stelle, an der alle Themen eingetragen sind
eingabe.py          Einlesen und Prüfen der Eingaben (Komma/Punkt, leer, keine Zahl, Grenzen)
grafik.py           Grafiken mit Matplotlib (Oberfläche)
inhalte.py          Texte: FAQ, Anleitung, Musterbeispiele, Wissens-Check
vorlesung.py        Beispiele aus den Vorlesungsfolien mit Werten und Ergebnis der Folie
suche.py            Suche über Themen, Begriffe, FAQ und Hilfeseiten
mathe.py            Formeln im Rechenweg schön darstellen (echte Bruchstriche, Indizes, Farben)
sprachen.py         Englische Übersetzungen (Wörterbuch Deutsch → Englisch)
themen/             Rechenlogik, ein Modul je Thema, ohne Oberflächencode
  kragtraeger.py    Thema 4 (Hauptthema, zusätzlich erzeuge_uebung)
  fachwerk.py       Thema 5
  biegung.py        Thema 9
templates/          HTML-Vorlagen (eine gemeinsame Vorlage thema.html für alle Themen)
static/             CSS, live.js (Schieberegler, Live-Grafik), projekte.js (Projekte speichern) und Bildschirmfoto
test_themen.py      Testfälle zur Validierung
test_app.py         Tests der Weboberfläche
test_vorlesung.py   Rechnet jedes Vorlesungsbeispiel nach (ein Test je Beispiel)
test_mathe.py       Tests der Formeldarstellung
TM-Lerntool starten.bat  Start per Doppelklick unter Windows
docs/               Dokumentation, Wireframes
```

Jedes Themenmodul hat denselben Aufbau:

| Name | Aufgabe |
|------|---------|
| `TITEL`, `KURZ` | Name und Kurzbeschreibung für Übersicht und Navigation |
| `EINGABEN` | Liste der Eingabefelder (Name, Beschriftung, Einheit, Standardwert, Grenzen; optional `regler` = (min, max, Schritt) für den Schieberegler und `gruppe` für die Farbe; `nur` = Feld erscheint nur bei bestimmten Auswahlen; `art` = `auswahl`, `ganzzahl` oder `text`) |
| `ERKLAERUNG`, `QUELLE` | Begriffe und Formeln mit Quelle |
| `pruefe_werte(werte)` | fachliche Prüfung, gibt Liste von Fehlermeldungen zurück |
| `ermittle_ergebnis_bd1(werte)` | Berechnung, gibt Dictionary mit Ergebnissen zurück |
| `ermittle_rechenweg(werte)` | Rechenweg als Liste von Schritten (Formel, eingesetzt, Ergebnis) |
| `erzeuge_uebung(zufall, niveau)` | alle drei Themen: Übungsaufgabe mit Zufallswerten, Niveau leicht/mittel/schwer |

## Weiteres Thema ergänzen

1. Im Ordner `themen` eine neue Datei anlegen, z. B. `themen/schwerpunkt.py`.
   Erste Zeile: `# Rechenkern M05-BD1-2627`.
2. Darin dieselben Namen wie in den anderen Modulen anlegen: `TITEL`, `KURZ`, `EINGABEN`,
   `ERKLAERUNG`, `QUELLE`, `pruefe_werte`, `ermittle_ergebnis_bd1`, `ermittle_rechenweg`.
   Am einfachsten eine vorhandene Datei kopieren und anpassen.
   Mit `erzeuge_uebung` (freiwillig) bekommt das Thema auch einen Übungsmodus.
3. In `themen_register.py` eine Zeile im Dictionary `THEMEN` ergänzen:
   `"schwerpunkt": "themen.schwerpunkt",`
4. Testfälle in `test_themen.py` ergänzen und `python -m unittest test_themen.py` ausführen.
5. Für die englische Version die neuen Texte (Titel, Beschriftungen, Erklärungen) in `sprachen.py` ergänzen.
   Der Test `test_app.py` meldet fehlende Übersetzungen.
6. App neu starten. Das Thema erscheint automatisch in der Themenübersicht und in der Navigation.
   Die vorhandenen Themenmodule bleiben unverändert.
