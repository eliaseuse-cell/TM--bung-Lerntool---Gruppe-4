"""Texte für Startseite, Hilfe-Center, Wissens-Check und Suche.

Alles Inhaltliche steht hier an einer Stelle, damit app.py kurz bleibt.
Neue FAQ oder Musterbeispiele einfach in den Listen ergänzen.
"""

# ---------------------------------------------------------------------------
# Musterbeispiele (Showroom auf der Startseite)
# Jedes Beispiel öffnet den Rechner mit fertigen Werten und rechnet sofort.
# ---------------------------------------------------------------------------
MUSTERBEISPIELE = [
    {"thema": "kragtraeger", "titel": "Balkon-Kragplatte",
     "text": "Kragträger 2 m mit Geländerlast am Ende und Eigengewicht als Streckenlast.",
     "werte": {"L": "2", "F": "5", "a": "2", "q": "8", "x1": "0", "x2": "2", "M0": "0", "xm": "2"}},
    {"thema": "kragtraeger", "titel": "Vordach mit Moment",
     "text": "Einzellast in der Mitte, Streckenlast auf einem Teilstück und ein Einzelmoment.",
     "werte": {"L": "4", "F": "12", "a": "2", "q": "4", "x1": "1", "x2": "4", "M0": "6", "xm": "4"}},
    {"thema": "fachwerk", "titel": "Parallelträger einer Halle",
     "text": "Sechs Felder, gleiche Knotenlasten: Wo liegen die größten Gurtkräfte?",
     "werte": {"typ": "parallel", "n": "6", "a": "2", "h": "2", "F": "10", "k": "0", "Fx": "0", "Fz": "0"}},
    {"thema": "fachwerk", "titel": "Dachbinder",
     "text": "Dreiecksbinder mit Zusatzlast an einem Untergurtknoten.",
     "werte": {"typ": "dreieck", "n": "4", "a": "2,5", "h": "3", "F": "8", "k": "1", "Fx": "0", "Fz": "15"}},
    {"thema": "biegung", "titel": "Holzbalken unter Decke",
     "text": "Einfeldträger aus Nadelholz 10/20 cm mit Streckenlast.",
     "werte": {"system": "einfeld", "lastfall": "strecke", "L": "4", "F": "10", "a": "2", "q": "3",
               "b": "10", "h": "20", "E": "11000"}},
]

# ---------------------------------------------------------------------------
# Anleitung zur Bedienung
# ---------------------------------------------------------------------------
ANLEITUNG = [
    ("Thema wählen", "Über das Menü „Themen“ oben oder die Themenübersicht ein Thema öffnen. "
     "Alle Themen sind gleich aufgebaut: links die Eingabe, rechts das Ergebnis."),
    ("Werte eingeben", "Zahlen direkt eintippen (Komma oder Punkt) oder mit dem Schieberegler "
     "unter dem Feld einstellen. Die Einheit steht rechts neben dem Feld."),
    ("Ergebnis ansehen", "Ergebnis und Grafik passen sich bei jeder Änderung sofort an. "
     "„Berechnen“ funktioniert auch ohne JavaScript."),
    ("Rechenweg nachvollziehen", "Unter dem Ergebnis steht der Rechenweg Schritt für Schritt: "
     "Formel, eingesetzte Zahlen, Zwischenergebnis."),
    ("Üben", "Auf einer Themenseite „Übungsaufgabe starten“ wählen (oder auf der Startseite Thema und Stufe), ein Niveau einstellen, Ergebnis "
     "eintippen und „Prüfen“ klicken. Nach drei richtigen Antworten in Folge schlägt das Tool "
     "das nächste Niveau vor."),
    ("Als PDF speichern", "„Als PDF speichern“ öffnet den Druckdialog. Dort als Drucker "
     "„Als PDF speichern“ bzw. „Microsoft Print to PDF“ wählen."),
    ("Projekte speichern", "Im Rechner „Als Projekt speichern“ klicken, Name und Ordner eingeben. "
     "Unter „Meine Projekte“ lassen sich alle Projekte wieder öffnen, umbenennen, löschen und als Datei sichern."),
    ("Suchen", "Die Suchleiste oben findet Begriffe (z. B. „Querkraft“, „Nullstab“) und führt "
     "zur passenden Seite."),
]

# ---------------------------------------------------------------------------
# Häufig gestellte Fragen
# ---------------------------------------------------------------------------
FAQ = [
    ("Warum wird meine Eingabe rot markiert?",
     "Das Feld ist leer, enthält keine Zahl oder liegt außerhalb der erlaubten Grenzen, z. B. "
     "eine Lastposition größer als die Trägerlänge. Die Meldung sagt genau, was zu ändern ist."),
    ("Darf ich Komma oder Punkt verwenden?",
     "Beides geht: 2,5 und 2.5 werden gleich verstanden."),
    ("Welche Vorzeichen gelten?",
     "Lasten nach unten sind positiv, Momente gegen den Uhrzeigersinn sind positiv. "
     "Lagerkräfte nach oben sind positiv. Die genaue Konvention steht unter „Begriffe und Formeln“ "
     "im jeweiligen Thema."),
    ("Wie genau muss meine Antwort im Übungsmodus sein?",
     "Die Antwort darf um höchstens 2 % von der Lösung abweichen. Rundungen auf zwei "
     "Nachkommastellen sind also kein Problem."),
    ("Was ist ein Nullstab?",
     "Ein Stab im Fachwerk, der bei der gegebenen Belastung keine Kraft überträgt (S = 0). "
     "Er ist trotzdem für die Stabilität wichtig."),
    ("Was bedeuten Zug und Druck im Fachwerk?",
     "Positive Stabkraft = Zug (der Stab wird gedehnt), negative Stabkraft = Druck "
     "(der Stab wird gestaucht)."),
    ("Kann ich das Ergebnis speichern?",
     "Ja, mit „Als PDF speichern“ oder „Als Projekt speichern“. Projekte bleiben in diesem Browser "
     "gespeichert und lassen sich unter „Meine Projekte“ wieder öffnen."),
    ("Kann ich die Sprache umstellen?",
     "Ja, unten auf jeder Seite zwischen Deutsch und English wählen."),
    ("Das Programm startet auf meinem Laptop nicht. Was tun?",
     "Python 3.11 bis 3.13 verwenden, im Projektordner „pip install -r requirements.txt“ "
     "ausführen und dann „python app.py“. Unter Windows kann Smart App Control neue Python-"
     "Versionen blockieren; dann die Version von python.org nehmen."),
    ("Wo kann ich einen Fehler melden oder eine Idee vorschlagen?",
     "Über die Seite „Feedback“ im Menü „Hilfe“. Jede Rückmeldung hilft, das Tool zu verbessern."),
]

# ---------------------------------------------------------------------------
# Wissens-Check zur Einstufung
# (Frage, Antwortmöglichkeiten, Index der richtigen Antwort)
# ---------------------------------------------------------------------------
EINSTUFUNG = [
    ("Welche Lagerreaktionen kann eine feste Einspannung in der Ebene aufnehmen?",
     ["Nur eine vertikale Kraft", "Zwei Kräfte", "Zwei Kräfte und ein Moment"], 2),
    ("Eine Streckenlast q = 4 kN/m wirkt auf 3 m Länge. Wie groß ist ihre Resultierende?",
     ["1,33 kN", "12 kN", "7 kN"], 1),
    ("Wo greift die Resultierende einer Gleichstreckenlast an?",
     ["Am Anfang der Last", "In der Mitte der Lastlänge", "Am Ende der Last"], 1),
    ("Welcher Zusammenhang gilt zwischen Querkraft Q und Moment M?",
     ["dM/dx = Q", "dQ/dx = M", "M = Q · L immer"], 0),
    ("Ein Fachwerkstab hat eine negative Stabkraft. Was bedeutet das?",
     ["Zugstab", "Druckstab", "Nullstab"], 1),
]

ZWECKE = [
    ("grundlagen", "Grundlagen lernen", "Starte mit den Musterbeispielen und lies die „Begriffe und "
     "Formeln“ in jedem Thema. Dann Übungen auf Niveau „Leicht“."),
    ("hausaufgabe", "Hausaufgaben prüfen", "Gib deine Werte im Rechner ein und vergleiche den Rechenweg "
     "Schritt für Schritt mit deiner Handrechnung."),
    ("klausur", "Auf die Klausur vorbereiten", "Übe mit Zufallsaufgaben und steigere das Niveau, "
     "sobald du drei Aufgaben in Folge richtig hast."),
]


def niveau_aus_punkten(punkte):
    """Empfohlenes Übungsniveau aus der Anzahl richtiger Antworten im Wissens-Check."""
    if punkte <= 2:
        return "leicht"
    if punkte <= 4:
        return "mittel"
    return "schwer"
