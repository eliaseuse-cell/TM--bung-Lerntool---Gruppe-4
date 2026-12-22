"""Sprachumschaltung Deutsch / Englisch.

Deutsch ist die Grundsprache: alle Texte stehen im Programm auf Deutsch.
Für Englisch sucht uebersetze() den deutschen Text im Wörterbuch EN.
Texte mit Zahlen darin (z. B. Aufgabentexte, Fehlermeldungen) werden über
Muster (MUSTER) übersetzt. Fehlt eine Übersetzung, bleibt der deutsche Text stehen.

Neue Übersetzung ergänzen: einfach eine Zeile "Deutscher Text": "English text" in EN eintragen.
"""

import re

SPRACHEN = [("de", "Deutsch"), ("en", "English")]

EN = {
    # ---------------- Musterbeispiele ----------------
    "Balkon-Kragplatte": "Balcony cantilever slab",
    "Kragträger 2 m mit Geländerlast am Ende und Eigengewicht als Streckenlast.":
        "2 m cantilever with railing load at the end and self-weight as distributed load.",
    "Vordach mit Moment": "Canopy with moment",
    "Einzellast in der Mitte, Streckenlast auf einem Teilstück und ein Einzelmoment.":
        "Point load in the middle, distributed load on part of the beam and a point moment.",
    "Parallelträger einer Halle": "Parallel chord truss of a hall",
    "Sechs Felder, gleiche Knotenlasten: Wo liegen die größten Gurtkräfte?":
        "Six panels, equal node loads: where are the largest chord forces?",
    "Dachbinder": "Roof truss",
    "Dreiecksbinder mit Zusatzlast an einem Untergurtknoten.": "Triangular truss with an extra load at a bottom chord node.",
    "Holzbalken unter Decke": "Timber beam under a floor",
    "Einfeldträger aus Nadelholz 10/20 cm mit Streckenlast.": "Simply supported softwood beam 10/20 cm with distributed load.",

    # ---------------- Kopf, Menü, Fuß ----------------
    "Themen": "Topics",
    "Themenübersicht": "Topic overview",
    "Alle Themen auf einen Blick": "All topics at a glance",
    "Üben": "Practice",
    "Wissens-Check": "Knowledge check",
    "Welches Niveau passt zu mir?": "Which level suits me?",
    "Übung leicht": "Easy exercise",
    "Übung mittel": "Medium exercise",
    "Übung schwer": "Hard exercise",
    "Einzellast am freien Ende": "Point load at the free end",
    "Mit Streckenlast": "With distributed load",
    "Teil-Streckenlast und Moment": "Partial distributed load and moment",
    "Hilfe": "Help",
    "Anleitung": "User guide",
    "So bedienst du das Tool": "How to use the tool",
    "Häufige Fragen (FAQ)": "Frequently asked questions (FAQ)",
    "Feedback geben": "Give feedback",
    "Fehler melden, Ideen vorschlagen": "Report bugs, suggest ideas",
    "Meine Projekte": "My projects",
    "Gespeicherte Eingaben in Ordnern": "Saved inputs in folders",
    "Dein Übungsniveau": "Your practice level",
    "Niveau": "Level",
    "Suchen, z. B. Querkraft": "Search, e.g. shear force",
    "Suchen": "Search",
    "Suche": "Search",
    "Hilfe-Center": "Help center",
    "Feedback": "Feedback",
    "Sprache": "Language",
    "leicht": "easy", "mittel": "medium", "schwer": "hard",
    "Leicht": "Easy", "Mittel": "Medium", "Schwer": "Hard",

    # ---------------- Startseite ----------------
    "Für das 1. und 2. Semester Bauingenieurwesen": "For 1st and 2nd semester civil engineering",
    "Technische Mechanik": "Engineering mechanics",
    "rechnen, verstehen, üben.": "calculate, understand, practise.",
    "Das TM-Lerntool rechnet Aufgaben aus der Technischen Mechanik, zeigt den Rechenweg Schritt für Schritt und stellt Übungsaufgaben mit sofortiger Rückmeldung. Ideal, um die eigene Handrechnung zu prüfen oder sich auf die Klausur vorzubereiten.":
        "The TM learning tool solves engineering mechanics problems, shows the solution step by step and sets "
        "practice exercises with instant feedback. Ideal for checking your own hand calculation or preparing for the exam.",
    "Zur Themenübersicht →": "Go to topics →",
    "Wissens-Check starten": "Start knowledge check",
    "Bildschirmfoto des Kragträger-Rechners": "Screenshot of the cantilever calculator",
    "Worum geht es? Kurze Einführung": "What is it about? A short introduction",
    "Statik": "Statics",
    "Ein Bauteil ist im Gleichgewicht, wenn sich alle Kräfte und Momente aufheben: ΣF_x = 0, ΣF_z = 0, ΣM = 0. Daraus folgen die Lagerkräfte.":
        "A structural member is in equilibrium when all forces and moments cancel out: ΣF_x = 0, ΣF_z = 0, ΣM = 0. "
        "The support reactions follow from this.",
    "Schnittgrößen": "Internal forces",
    "Schneidet man einen Balken gedanklich auf, wirken innen Querkraft Q und Biegemoment M. Ihre Verläufe zeigen, wo der Balken am stärksten beansprucht ist.":
        "If you imagine cutting a beam, the shear force Q and bending moment M act inside. Their diagrams show "
        "where the beam is stressed the most.",
    "Festigkeit": "Strength",
    "Aus dem Moment und dem Querschnitt folgen Biegespannung und Durchbiegung. Damit prüft man, ob ein Bauteil hält und nicht zu stark durchhängt.":
        "Bending stress and deflection follow from the moment and the cross-section. They tell you whether a member "
        "holds and does not sag too much.",
    "So funktioniert es": "How it works",
    "Thema wählen": "Choose a topic",
    "Kragträger, Fachwerk oder Biegung. Alle Themen sind gleich aufgebaut.":
        "Cantilever, truss or bending. All topics have the same layout.",
    "Werte eingeben oder schieben": "Type or slide values",
    "Ergebnis und Grafik passen sich bei jeder Änderung sofort an.": "Result and graphics update instantly with every change.",
    "Rechenweg verstehen und üben": "Understand the solution and practise",
    "Jeder Schritt mit Formel und Zahlen. Danach Zufallsaufgaben in drei Schwierigkeitsstufen.":
        "Every step with formula and numbers. Then random exercises at three difficulty levels.",
    "Hauptthema": "Main topic",
    "Musterbeispiele zum Ausprobieren": "Sample examples to try",
    "Ein Klick öffnet den Rechner mit fertigen Werten. Danach einfach Werte verändern und zusehen, was passiert.":
        "One click opens the calculator with ready-made values. Then change the values and watch what happens.",
    "Beispiel öffnen →": "Open example →",
    "Üben in drei Stufen": "Practise at three levels",
    "Schwierigkeit wählen": "Choose the difficulty",
    "Nicht sicher, wo du anfangen sollst?": "Not sure where to start?",
    "Der Wissens-Check (5 Fragen, 2 Minuten) empfiehlt dir ein Niveau und einen Lernweg.":
        "The knowledge check (5 questions, 2 minutes) recommends a level and a learning path.",
    "Zum Wissens-Check": "Go to knowledge check",
    "Wähle ein Thema. Jedes Thema hat einen Rechner mit Grafik und Rechenweg.":
        "Choose a topic. Each topic has a calculator with graphics and a step-by-step solution.",
    "Hauptthema mit Übungsmodus": "Main topic with practice mode",

    # ---------------- Rechner ----------------
    "← Zurück zur Themenübersicht": "← Back to topics",
    "★ Hauptthema": "★ Main topic",
    "⤓ Als PDF speichern": "⤓ Save as PDF",
    "✎ Übungsaufgabe starten": "✎ Start exercise",
    "Eingabe": "Input",
    "Ergebnis": "Result", "Formel": "Formula", "Werte einsetzen": "Insert values", "Einsetzen": "Insert values",
    "Berechnen": "Calculate",
    "Tipp: Tippen oder schieben, das Ergebnis passt sich sofort an. Komma oder Punkt sind erlaubt. Last nicht vorhanden? Einfach 0 eintragen.":
        "Tip: type or slide, the result updates instantly. Comma or point are both fine. No load? Just enter 0.",
    "Schieberegler": "Slider",
    "Eingaben": "Inputs",
    "Bitte die Eingabe prüfen:": "Please check your input:",
    "Grafik zum Ergebnis": "Graphic of the result",
    "💡 Wie kommt das Ergebnis zustande?": "💡 How is the result obtained?",
    "↓ Zum Rechenweg": "↓ To the solution",
    "Schritte": "steps",
    "Werte eingeben oder mit dem Schieberegler einstellen. Das Ergebnis erscheint sofort.":
        "Enter values or set them with the slider. The result appears instantly.",
    "Rechenweg": "Solution",
    "· Formel · eingesetzte Zahlen · Zwischenergebnis": "· formula · numbers inserted · intermediate result",
    "📖 Begriffe und Formeln": "📖 Terms and formulas",
    "Quelle": "Source",
    "Quellen": "Sources",
    "Team": "Team",
    "Entwickelt von": "Developed by",
    " und ": " and ",
    "(Gruppe 4) im Modul M05 Programmieren, BD1 Bauingenieurwesen digital, THWS, Wintersemester 2026/27.":
        "(Group 4) in the module M05 Programming, BD1 Digital Civil Engineering, THWS, winter semester 2026/27.",
    "Formeln nach": "Formulas according to",
    "Die Formeln und Begriffserklärungen im Tool stammen aus diesen Lehrbüchern. Die Quelle steht außerdem bei jedem Thema unter „Begriffe und Formeln“ und unter dem Rechenweg.":
        "The formulas and explanations of terms in this tool are taken from these textbooks. The source is also shown for each topic under “Terms and formulas” and below the worked solution.",
    "rechnet …": "calculating …",
    "✓ berechnet mit den Werten links": "✓ calculated with the values on the left",
    "✗ Eingabe prüfen": "✗ check input",
    "Live-Rechnung nicht möglich, bitte „Berechnen“ klicken": "Live calculation not possible, please click “Calculate”",
    "💾 Als Projekt speichern": "💾 Save as project",
    "Projektname": "Project name",
    "Ordner": "Folder",
    "Speichern": "Save",
    "z. B. Hausaufgabe 3": "e.g. Homework 3",
    "z. B. Klausur": "e.g. Exam",
    "Gespeichert! Zu finden unter „Meine Projekte“.": "Saved! You can find it under “My projects”.",
    "Bitte einen Projektnamen eingeben.": "Please enter a project name.",

    # ---------------- Themen: Titel, Felder, Ergebnisse ----------------
    "Kragträger": "Cantilever beam",
    "Einspannkraft, Einspannmoment, Querkraft- und Momentenverlauf":
        "Fixed-end force, fixed-end moment, shear force and bending moment diagrams",
    "Ebenes Fachwerk": "Plane truss",
    "Stabkräfte nach dem Knotenpunktverfahren, Zug-, Druck- und Nullstäbe":
        "Member forces by the method of joints, tension, compression and zero-force members",
    "Biegespannung und Durchbiegung": "Bending stress and deflection",
    "Größte Biegespannung und größte Durchbiegung am Einfeld- und Kragträger":
        "Maximum bending stress and deflection of simply supported and cantilever beams",
    "Länge L": "Length L",
    "Einzellast F (nach unten +)": "Point load F (downward +)",
    "Lage der Einzellast a": "Position of point load a",
    "Streckenlast q (nach unten +)": "Distributed load q (downward +)",
    "Streckenlast von x1": "Distributed load from x1",
    "Streckenlast bis x2": "Distributed load to x2",
    "Einzelmoment M0 (linksdrehend +)": "Point moment M0 (counter-clockwise +)",
    "Lage des Einzelmoments xm": "Position of point moment xm",
    "Fachwerktyp": "Truss type",
    "Parallelträger": "Parallel chord truss",
    "Dreiecksbinder": "Triangular roof truss",
    "Anzahl Felder n (2 bis 8)": "Number of panels n (2 to 8)",
    "Feldweite a": "Panel width a",
    "Höhe h (beim Dreiecksbinder: Firsthöhe)": "Height h (triangular truss: ridge height)",
    "Last je Obergurtknoten F (nach unten +)": "Load per top chord node F (downward +)",
    "Zusatzlast an Untergurtknoten Nr. k": "Extra load at bottom chord node no. k",
    "Zusatzlast Fx (nach rechts +)": "Extra load Fx (to the right +)",
    "Zusatzlast Fz (nach unten +)": "Extra load Fz (downward +)",
    "System": "System",
    "Einfeldträger": "Simply supported beam",
    "Lastfall": "Load case",
    "Einzellast F": "Point load F",
    "Gleichstreckenlast q": "Uniformly distributed load q",
    "Lage der Einzellast a (vom linken Auflager bzw. von der Einspannung)":
        "Position of point load a (from the left support or the fixed end)",
    "Streckenlast q": "Distributed load q",
    "Breite b": "Width b",
    "Höhe h": "Height h",
    "Elastizitätsmodul E (Stahl 210000, Nadelholz 11000)": "Modulus of elasticity E (steel 210000, softwood 11000)",
    "Einspannkraft vertikal A_v (nach oben +)": "Vertical fixed-end force A_v (upward +)",
    "Einspannkraft horizontal A_h": "Horizontal fixed-end force A_h",
    "Einspannmoment M_A (gegen Uhrzeigersinn +)": "Fixed-end moment M_A (counter-clockwise +)",
    "Querkraft an der Einspannung Q(0)": "Shear force at the fixed end Q(0)",
    "Biegemoment an der Einspannung M(0)": "Bending moment at the fixed end M(0)",
    "Betragsgrößtes Biegemoment M_max": "Largest bending moment (absolute) M_max",
    "Lage von M_max": "Position of M_max",
    "Flächenträgheitsmoment I": "Second moment of area I",
    "Widerstandsmoment W": "Section modulus W",
    "Größtes Biegemoment M_max": "Maximum bending moment M_max",
    "Größte Biegespannung σ_max": "Maximum bending stress σ_max",
    "Größte Durchbiegung w_max": "Maximum deflection w_max",
    # Rechenweg-Titel
    "Resultierende der Streckenlast": "Resultant of the distributed load",
    "Lage der Resultierenden": "Position of the resultant",
    "Horizontales Gleichgewicht": "Horizontal equilibrium",
    "Vertikales Gleichgewicht": "Vertical equilibrium",
    "Momentengleichgewicht um die Einspannung": "Moment equilibrium about the fixed end",
    "Schnittgrößen an der Einspannung (x = 0)": "Internal forces at the fixed end (x = 0)",
    "Schnittgrößen am freien Ende (x = L)": "Internal forces at the free end (x = L)",
    "Betragsgrößtes Biegemoment": "Largest bending moment (absolute)",
    "Statische Bestimmtheit prüfen": "Check static determinacy",
    "Lagerkraft B_z aus ΣM um U0": "Support force B_z from ΣM about U0",
    "Lagerkraft A_z aus ΣF_z = 0": "Support force A_z from ΣF_z = 0",
    "Lagerkraft A_x aus ΣF_x = 0": "Support force A_x from ΣF_x = 0",
    "Stabkräfte als Zug angesetzt; bekannte Kräfte in der Klammer":
        "Member forces assumed as tension; known forces in brackets",
    "Flächenträgheitsmoment": "Second moment of area",
    "Widerstandsmoment": "Section modulus",
    "Größtes Biegemoment": "Maximum bending moment",
    "Größte Biegespannung": "Maximum bending stress",
    "Größte Durchbiegung": "Maximum deflection",
    "Es wirken keine horizontalen Lasten.": "There are no horizontal loads.",
    "Rechts vom Schnitt liegen keine Lasten mehr.": "There are no loads to the right of the cut.",
    "M_max = max |M(x)| aus dem Momentenverlauf": "M_max = max |M(x)| from the bending moment diagram",
    "Q(L) = 0,   M(L) = 0  (rechts vom Schnitt liegen keine Lasten mehr)":
        "Q(L) = 0,   M(L) = 0  (there are no loads to the right of the cut)",
    "ΣF_x = 0,  ΣF_z = 0  (unbekannte Stabkräfte als Zug angesetzt; Zahlen = bekannte Kräfte am Knoten)":
        "ΣF_x = 0,  ΣF_z = 0  (unknown member forces assumed as tension; numbers = known forces at the node)",
    "A_z = ΣF_z,i − B_z  (Lasten nach unten +)": "A_z = ΣF_z,i − B_z  (loads downward +)",
    # Grafik
    "Systemskizze": "System sketch",
    "Querkraftverlauf Q(x) in kN": "Shear force diagram Q(x) in kN",
    "Momentenverlauf M(x) in kNm (positiv nach unten aufgetragen)": "Bending moment diagram M(x) in kNm (positive plotted downward)",
    "Zug": "Tension", "Druck": "Compression",
    "Stabkräfte in kN (Zug +, Druck −)": "Member forces in kN (tension +, compression −)",
    # Begriffe und Formeln
    "Ein Balken, der an einem Ende fest eingespannt und am anderen Ende frei ist. Die Einspannung kann eine vertikale Kraft, eine horizontale Kraft und ein Moment aufnehmen.":
        "A beam that is fixed at one end and free at the other. The fixed support can carry a vertical force, "
        "a horizontal force and a moment.",
    "Einspannkraft A_v": "Fixed-end force A_v",
    "Aus ΣF_z = 0: Die Einspannung trägt die Summe aller senkrechten Lasten. A_v = F + q·l_q mit l_q = x2 − x1.":
        "From ΣF_z = 0: the fixed support carries the sum of all vertical loads. A_v = F + q·l_q with l_q = x2 − x1.",
    "Einspannmoment M_A": "Fixed-end moment M_A",
    "Aus ΣM_A = 0 um die Einspannung: M_A = F·a + q·l_q·x_s − M0. x_s ist der Schwerpunkt der Streckenlast, x_s = (x1 + x2)/2.":
        "From ΣM_A = 0 about the fixed end: M_A = F·a + q·l_q·x_s − M0. x_s is the centroid of the distributed load, "
        "x_s = (x1 + x2)/2.",
    "Querkraft Q(x)": "Shear force Q(x)",
    "Schnitt an der Stelle x, Gleichgewicht am rechten Teil (dort liegen keine Lagerkräfte): Q(x) ist die Summe der Lasten rechts vom Schnitt. Bei einer Einzellast springt Q, unter einer Streckenlast verläuft Q linear.":
        "Cut at position x, equilibrium of the right part (no support forces there): Q(x) is the sum of the loads "
        "to the right of the cut. Q jumps at a point load and is linear under a distributed load.",
    "Biegemoment M(x)": "Bending moment M(x)",
    "Momentengleichgewicht am rechten Teil um die Schnittstelle: M(x) = −Σ F_i·(a_i − x) + Σ M0. Unter einer Streckenlast ist M eine Parabel, bei einem Einzelmoment springt M. Es gilt dM/dx = Q.":
        "Moment equilibrium of the right part about the cut: M(x) = −Σ F_i·(a_i − x) + Σ M0. Under a distributed "
        "load M is a parabola, at a point moment M jumps. dM/dx = Q holds.",
    "Größtes Moment": "Largest moment",
    "Beim Kragträger mit Lasten in eine Richtung liegt das betragsgrößte Moment an der Einspannung: |M_max| = |M_A|.":
        "For a cantilever with loads in one direction, the largest moment is at the fixed end: |M_max| = |M_A|.",
    "Ideales Fachwerk": "Ideal truss",
    "Gerade Stäbe, die in reibungsfreien Gelenken (Knoten) verbunden sind. Lasten greifen nur in den Knoten an, daher tragen die Stäbe nur Normalkräfte.":
        "Straight members connected by frictionless pins (nodes). Loads act only at the nodes, so the members "
        "carry axial forces only.",
    "Statische Bestimmtheit": "Static determinacy",
    "Ein ebenes Fachwerk mit k Knoten, s Stäben und r Lagerreaktionen ist statisch bestimmt, wenn 2k = s + r gilt.":
        "A plane truss with k nodes, s members and r support reactions is statically determinate if 2k = s + r.",
    "Knotenpunktverfahren": "Method of joints",
    "Jeder Knoten wird freigeschnitten. Für jeden Knoten gelten ΣF_x = 0 und ΣF_z = 0. Man beginnt an einem Knoten mit höchstens zwei unbekannten Stabkräften.":
        "Each node is cut free. ΣF_x = 0 and ΣF_z = 0 hold for every node. Start at a node with at most two "
        "unknown member forces.",
    "Zug und Druck": "Tension and compression",
    "Stabkräfte werden zunächst als Zug angesetzt (vom Knoten weg). Ein positives Ergebnis bedeutet Zug, ein negatives Druck.":
        "Member forces are first assumed as tension (pointing away from the node). A positive result means "
        "tension, a negative one compression.",
    "Nullstab": "Zero-force member",
    "Ein Stab ohne Kraft. Beispiel: Treffen sich an einem unbelasteten Knoten zwei Stäbe auf einer Linie und ein dritter Stab, so ist der dritte ein Nullstab.":
        "A member without force. Example: if two collinear members and a third member meet at an unloaded node, "
        "the third one is a zero-force member.",
    "Für ein Rechteck um die Schwerachse: I = b·h³/12.": "For a rectangle about the centroidal axis: I = b·h³/12.",
    "W = I / (h/2) = b·h²/6.": "W = I / (h/2) = b·h²/6.",  # nur Formel, gleich in beiden Sprachen
    "Biegespannung": "Bending stress",
    "Die größte Spannung tritt am Rand auf: σ_max = M_max / W.": "The largest stress occurs at the edge: σ_max = M_max / W.",
    "Durchbiegung": "Deflection",
    "Aus der Differentialgleichung der Biegelinie E·I·w'' = −M ergeben sich die Tabellenformeln für die größte Durchbiegung.":
        "The table formulas for the maximum deflection follow from the differential equation of the elastic "
        "curve E·I·w'' = −M.",

    # ---------------- Übung ----------------
    "← Zurück zum Rechner": "← Back to the calculator",
    "Übungsaufgabe": "Exercise",
    "Serie": "Streak",
    "richtig": "correct",
    "von": "of",
    "Trefferquote": "Success rate",
    "Schwierigkeit:": "Difficulty:",
    "Dein Ergebnis": "Your result",
    "Toleranz": "Tolerance",
    "Komma oder Punkt sind erlaubt.": "Comma or point are both fine.",
    "✓ Prüfen": "✓ Check",
    "Lösungsweg zeigen": "Show solution",
    "↻ Neue Aufgabe": "↻ New exercise",
    "Lösungsweg": "Solution",
    "Richtig! Gut gemacht.": "Correct! Well done.",
    "Bereit für die nächste Stufe?": "Ready for the next level?",
    "richtige Antworten in Folge!": "correct answers in a row!",
    "Stark,": "Great,",
    "Weiter mit": "Continue with",
    "Tag in Folge": "day in a row",
    "Tage in Folge": "days in a row",
    "Nur eine Einzellast am freien Ende. Gesucht ist die Einspannkraft oder das Moment.":
        "Only a point load at the free end. Find the fixed-end force or moment.",
    "Einzellast an beliebiger Stelle, oft zusätzlich eine Streckenlast über die ganze Länge.":
        "Point load anywhere, often with a distributed load over the full length.",
    "Einzellast, Streckenlast auf einem Teilstück und ein Einzelmoment.":
        "Point load, distributed load on part of the beam and a point moment.",
    "Wie groß ist die vertikale Einspannkraft A_v?": "What is the vertical fixed-end force A_v?",
    "Wie groß ist das Einspannmoment M_A (Betrag)?": "What is the fixed-end moment M_A (absolute value)?",
    "Leider nicht richtig.": "Unfortunately not correct.",
    "Tipp: Stellen Sie das Gleichgewicht um die Einspannung auf und ersetzen Sie die Streckenlast durch ihre Resultierende. Versuchen Sie es noch einmal oder lassen Sie sich den Lösungsweg zeigen.":
        "Tip: set up the equilibrium about the fixed end and replace the distributed load by its resultant. "
        "Try again or show the solution.",

    # ---------------- Wissens-Check ----------------
    "Fünf kurze Fragen. Danach empfiehlt dir das Tool ein Übungsniveau und einen Lernweg. Nichts wird gespeichert außer dem Niveau für diese Sitzung.":
        "Five short questions. Then the tool recommends a practice level and a learning path. Nothing is stored "
        "except the level for this session.",
    "Empfohlenes Niveau:": "Recommended level:",
    "richtig.": "correct.",
    "Richtig wäre:": "Correct answer:",
    "Jetzt üben": "Practise now",
    "Musterbeispiele ansehen": "View sample examples",
    "Check wiederholen": "Repeat the check",
    "Wofür möchtest du das Tool hauptsächlich nutzen?": "What do you mainly want to use the tool for?",
    "Auswerten": "Evaluate",
    "Welche Lagerreaktionen kann eine feste Einspannung in der Ebene aufnehmen?":
        "Which support reactions can a fixed support carry in the plane?",
    "Nur eine vertikale Kraft": "Only a vertical force",
    "Zwei Kräfte": "Two forces",
    "Zwei Kräfte und ein Moment": "Two forces and a moment",
    "Eine Streckenlast q = 4 kN/m wirkt auf 3 m Länge. Wie groß ist ihre Resultierende?":
        "A distributed load q = 4 kN/m acts over 3 m. How large is its resultant?",
    "Wo greift die Resultierende einer Gleichstreckenlast an?": "Where does the resultant of a uniform load act?",
    "Am Anfang der Last": "At the start of the load",
    "In der Mitte der Lastlänge": "In the middle of the loaded length",
    "Am Ende der Last": "At the end of the load",
    "Welcher Zusammenhang gilt zwischen Querkraft Q und Moment M?": "Which relation holds between shear force Q and moment M?",
    "M = Q · L immer": "M = Q · L always",
    "Ein Fachwerkstab hat eine negative Stabkraft. Was bedeutet das?": "A truss member has a negative force. What does that mean?",
    "Zugstab": "Tension member",
    "Druckstab": "Compression member",
    "Grundlagen lernen": "Learn the basics",
    "Hausaufgaben prüfen": "Check homework",
    "Auf die Klausur vorbereiten": "Prepare for the exam",
    "Starte mit den Musterbeispielen und lies die „Begriffe und Formeln“ in jedem Thema. Dann Übungen auf Niveau „Leicht“.":
        "Start with the sample examples and read the “Terms and formulas” in each topic. Then exercises at level “Easy”.",
    "Gib deine Werte im Rechner ein und vergleiche den Rechenweg Schritt für Schritt mit deiner Handrechnung.":
        "Enter your values in the calculator and compare the solution step by step with your hand calculation.",
    "Übe mit Zufallsaufgaben und steigere das Niveau, sobald du drei Aufgaben in Folge richtig hast.":
        "Practise with random exercises and raise the level as soon as you get three in a row right.",

    # ---------------- Hilfe ----------------
    "Hier findest du die Anleitung zur Bedienung und Antworten auf häufige Fragen. Etwas fehlt? Schreib uns über das":
        "Here you find the user guide and answers to frequently asked questions. Something missing? Write to us via the",
    "Feedback-Formular": "feedback form",
    "Anleitung zur Bedienung": "User guide",
    "Häufig gestellte Fragen": "Frequently asked questions",
    "Noch Fragen?": "More questions?",
    "Die Suchleiste oben findet Begriffe aus allen Themen.": "The search bar at the top finds terms from all topics.",
    "Werte eingeben": "Enter values",
    "Ergebnis ansehen": "View the result",
    "Rechenweg nachvollziehen": "Follow the solution",
    "Als PDF speichern": "Save as PDF",
    "Projekte speichern": "Save projects",
    "Über das Menü „Themen“ oben oder die Themenübersicht ein Thema öffnen. Alle Themen sind gleich aufgebaut: links die Eingabe, rechts das Ergebnis.":
        "Open a topic via the “Topics” menu at the top or the topic overview. All topics have the same layout: "
        "input on the left, result on the right.",
    "Zahlen direkt eintippen (Komma oder Punkt) oder mit dem Schieberegler unter dem Feld einstellen. Die Einheit steht rechts neben dem Feld.":
        "Type numbers directly (comma or point) or set them with the slider below the field. The unit is shown "
        "to the right of the field.",
    "Ergebnis und Grafik passen sich bei jeder Änderung sofort an. „Berechnen“ funktioniert auch ohne JavaScript.":
        "Result and graphics update instantly with every change. “Calculate” also works without JavaScript.",
    "Unter dem Ergebnis steht der Rechenweg Schritt für Schritt: Formel, eingesetzte Zahlen, Zwischenergebnis.":
        "Below the result you find the solution step by step: formula, numbers inserted, intermediate result.",
    "Auf einer Themenseite „Übungsaufgabe starten“ wählen (oder auf der Startseite Thema und Stufe), ein Niveau einstellen, Ergebnis eintippen und „Prüfen“ klicken. Nach drei richtigen Antworten in Folge schlägt das Tool das nächste Niveau vor.":
        "On a topic page choose “Start exercise” (or pick topic and level on the home page), choose a level, type your result and click “Check”. "
        "After three correct answers in a row the tool suggests the next level.",
    "„Als PDF speichern“ öffnet den Druckdialog. Dort als Drucker „Als PDF speichern“ bzw. „Microsoft Print to PDF“ wählen.":
        "“Save as PDF” opens the print dialog. Choose “Save as PDF” or “Microsoft Print to PDF” as the printer.",
    "Im Rechner „Als Projekt speichern“ klicken, Name und Ordner eingeben. Unter „Meine Projekte“ lassen sich alle Projekte wieder öffnen, umbenennen, löschen und als Datei sichern.":
        "In the calculator click “Save as project” and enter a name and folder. Under “My projects” you can "
        "reopen, rename, delete and back up all projects as a file.",
    "Die Suchleiste oben findet Begriffe (z. B. „Querkraft“, „Nullstab“) und führt zur passenden Seite.":
        "The search bar at the top finds terms (e.g. “shear force”, “zero-force member”) and takes you to the right page.",
    "Warum wird meine Eingabe rot markiert?": "Why is my input marked red?",
    "Das Feld ist leer, enthält keine Zahl oder liegt außerhalb der erlaubten Grenzen, z. B. eine Lastposition größer als die Trägerlänge. Die Meldung sagt genau, was zu ändern ist.":
        "The field is empty, contains no number or is outside the allowed limits, e.g. a load position larger "
        "than the beam length. The message tells you exactly what to change.",
    "Darf ich Komma oder Punkt verwenden?": "May I use a comma or a point?",
    "Beides geht: 2,5 und 2.5 werden gleich verstanden.": "Both work: 2,5 and 2.5 are understood the same way.",
    "Welche Vorzeichen gelten?": "Which sign conventions apply?",
    "Lasten nach unten sind positiv, Momente gegen den Uhrzeigersinn sind positiv. Lagerkräfte nach oben sind positiv. Die genaue Konvention steht unter „Begriffe und Formeln“ im jeweiligen Thema.":
        "Downward loads are positive, counter-clockwise moments are positive. Upward support forces are positive. "
        "The exact convention is under “Terms and formulas” in each topic.",
    "Wie genau muss meine Antwort im Übungsmodus sein?": "How accurate must my answer be in practice mode?",
    "Die Antwort darf um höchstens 2 % von der Lösung abweichen. Rundungen auf zwei Nachkommastellen sind also kein Problem.":
        "The answer may differ from the solution by at most 2 %. Rounding to two decimal places is no problem.",
    "Was ist ein Nullstab?": "What is a zero-force member?",
    "Ein Stab im Fachwerk, der bei der gegebenen Belastung keine Kraft überträgt (S = 0). Er ist trotzdem für die Stabilität wichtig.":
        "A truss member that carries no force under the given loading (S = 0). It is still important for stability.",
    "Was bedeuten Zug und Druck im Fachwerk?": "What do tension and compression mean in a truss?",
    "Positive Stabkraft = Zug (der Stab wird gedehnt), negative Stabkraft = Druck (der Stab wird gestaucht).":
        "Positive member force = tension (the member is stretched), negative = compression (it is squeezed).",
    "Kann ich das Ergebnis speichern?": "Can I save the result?",
    "Ja, mit „Als PDF speichern“ oder „Als Projekt speichern“. Projekte bleiben in diesem Browser gespeichert und lassen sich unter „Meine Projekte“ wieder öffnen.":
        "Yes, with “Save as PDF” or “Save as project”. Projects stay stored in this browser and can be reopened "
        "under “My projects”.",
    "Das Programm startet auf meinem Laptop nicht. Was tun?": "The program does not start on my laptop. What can I do?",
    "Python 3.11 bis 3.13 verwenden, im Projektordner „pip install -r requirements.txt“ ausführen und dann „python app.py“. Unter Windows kann Smart App Control neue Python-Versionen blockieren; dann die Version von python.org nehmen.":
        "Use Python 3.11 to 3.13, run “pip install -r requirements.txt” in the project folder and then "
        "“python app.py”. On Windows, Smart App Control may block new Python versions; then use the version from python.org.",
    "Wo kann ich einen Fehler melden oder eine Idee vorschlagen?": "Where can I report a bug or suggest an idea?",
    "Über die Seite „Feedback“ im Menü „Hilfe“. Jede Rückmeldung hilft, das Tool zu verbessern.":
        "Via the “Feedback” page in the “Help” menu. Every response helps to improve the tool.",
    "Kann ich die Sprache umstellen?": "Can I change the language?",
    "Ja, unten auf jeder Seite zwischen Deutsch und English wählen.": "Yes, choose between Deutsch and English at the bottom of every page.",

    # ---------------- Suche ----------------
    "z. B. Querkraft, Nullstab, Vorzeichen": "e.g. shear force, zero-force member, sign",
    "Treffer für": "results for",
    "Nichts gefunden. Versuche ein anderes Wort, z. B. „Moment“, „Fachwerk“ oder „PDF“, oder schau ins":
        "Nothing found. Try another word, e.g. “moment”, “truss” or “PDF”, or have a look at the",
    "Thema": "Topic", "Begriff": "Term", "FAQ": "FAQ", "Seite": "Page",
    "Häufig gestellte Fragen (FAQ)": "Frequently asked questions (FAQ)",
    "Antworten auf typische Fragen": "Answers to typical questions",
    "Schritt für Schritt erklärt, wie das Tool funktioniert": "Step-by-step explanation of how the tool works",
    "Wissens-Check / Einstufung": "Knowledge check / placement",
    "Kurzer Test, welches Übungsniveau passt": "Short test to find the right practice level",
    "Übungsaufgabe Kragträger": "Cantilever exercise",
    "Zufallsaufgaben mit Schwierigkeitslevel üben": "Practise random exercises with difficulty levels",
    "Gespeicherte Eingaben öffnen, umbenennen, löschen": "Open, rename and delete saved inputs",

    # ---------------- Feedback ----------------
    "Was gefällt dir, was fehlt, wo hakt es? Deine Rückmeldung hilft uns, das Tool zu verbessern.":
        "What do you like, what is missing, what does not work? Your feedback helps us improve the tool.",
    "Danke für dein Feedback!": "Thank you for your feedback!",
    "Es wurde gespeichert.": "It has been saved.",
    "Zur Startseite": "Go to the home page",
    "Bitte prüfen:": "Please check:",
    "Worum geht es?": "What is it about?",
    "Wie zufrieden bist du?": "How satisfied are you?",
    "Dein Feedback": "Your feedback",
    "Was sollen wir verbessern?": "What should we improve?",
    "Name (freiwillig)": "Name (optional)",
    "Absenden": "Send",
    "Das Feedback wird lokal in der Datei daten/feedback.csv gespeichert und nicht ins Internet gesendet.":
        "The feedback is stored locally in the file daten/feedback.csv and not sent to the internet.",
    "Allgemein": "General",
    "Übungsmodus": "Practice mode",
    "Bitte eine Bewertung von 1 bis 5 Sternen wählen.": "Please choose a rating from 1 to 5 stars.",
    "Bitte kurz beschreiben, was gut ist oder was fehlt.": "Please describe briefly what is good or what is missing.",
    "Der Text ist zu lang (höchstens 2000 Zeichen).": "The text is too long (at most 2000 characters).",

    # ---------------- Projekte ----------------
    "Hier liegen deine gespeicherten Eingaben, sortiert nach Ordnern. Sie werden nur in diesem Browser gespeichert (kein Konto nötig).":
        "Here are your saved inputs, sorted by folder. They are stored only in this browser (no account needed).",
    "Noch keine Projekte gespeichert. Öffne ein Thema, gib Werte ein und klicke auf „Als Projekt speichern“.":
        "No projects saved yet. Open a topic, enter values and click “Save as project”.",
    "Öffnen": "Open", "Umbenennen": "Rename", "Verschieben": "Move", "Löschen": "Delete",
    "Ohne Ordner": "No folder",
    "Projekt wirklich löschen?": "Really delete this project?",
    "Neuer Name:": "New name:",
    "Neuer Ordner:": "New folder:",
    "⤓ Alle als Datei sichern": "⤓ Back up all as a file",
    "⤒ Datei laden": "⤒ Load file",
    "Die Datei konnte nicht gelesen werden.": "The file could not be read.",
    "Projekte geladen.": "projects loaded.",
    "Neueste zuerst": "Newest first",
    "gespeichert am": "saved on",

    # ---------------- Tag-/Dunkelmodus, Lern-Serie, Fortschritt ----------------
    "Tag- oder Dunkelmodus": "Light or dark mode",
    "Zum Tagmodus wechseln": "Switch to light mode",
    "Zum Dunkelmodus wechseln": "Switch to dark mode",
    "Tag": "day",
    "Tage": "days",
    "in Folge": "in a row",
    "Lern-Serie: Tage am Stück, an denen du gelernt hast": "Learning streak: days in a row on which you studied",
    "Deine Serie läuft seit {n}. Heute hast du noch nichts gemacht. Eine kurze Übung reicht, damit sie weiterläuft.":
        "Your streak has been running for {n}. You have not studied yet today. One short exercise keeps it going.",
    "Willkommen zurück! Starte heute eine neue Lern-Serie.": "Welcome back! Start a new learning streak today.",
    "Starte deine erste Lern-Serie: Löse eine Übung oder rechne ein Beispiel durch.":
        "Start your first learning streak: solve an exercise or work through an example.",
    "Jetzt üben": "Practise now",
    "Später": "Later",
    "Heute geschafft! Deine Serie: {n}.": "Done for today! Your streak: {n}.",
    "Heute schon gelernt. Stark!": "Already studied today. Great!",
    "Heute noch nicht gelernt": "Not studied yet today",
    "Neu": "New",
    "Einsteiger": "Beginner",
    "Fortgeschritten": "Advanced",
    "Profi": "Pro",
    "Fast Meister": "Almost master",
    "Meister": "Master",
    "Gesamtfortschritt": "Overall progress",
    "Rekord": "Record",

    # ---------------- 3D-Ansicht ----------------
    "3D-Ansicht": "3D view",
    "Drehen, zoomen, Lasten ein- und ausschalten": "Rotate, zoom, switch loads on and off",
    "3D-Ansicht des Trägers. Pfeiltasten drehen, Plus und Minus zoomen.":
        "3D view of the beam. Arrow keys rotate, plus and minus zoom.",
    "Schräg": "Angled",
    "Von vorne": "Front",
    "Von oben": "Top",
    "Moment M0": "Moment M0",
    "Auflager": "Supports",
    "Maße": "Dimensions",
    "Ziehen zum Drehen, Mausrad zum Zoomen, Rechtsklick zum Verschieben. Klick auf ein Teil zeigt, was es ist.":
        "Drag to rotate, scroll to zoom, right-click to pan. Click a part to see what it is.",
    "Träger mit der Länge L = {L} m.": "Beam with length L = {L} m.",
    "Einspannung: hält den Träger fest. Sie nimmt senkrechte und waagerechte Kräfte und ein Moment auf.":
        "Fixed support: holds the beam. It takes vertical and horizontal forces and a moment.",
    "Festlager: nimmt senkrechte und waagerechte Kräfte auf, aber kein Moment.":
        "Pinned support: takes vertical and horizontal forces, but no moment.",
    "Loslager: kann seitlich rollen und nimmt deshalb nur senkrechte Kräfte auf.":
        "Roller support: can roll sideways and therefore only takes vertical forces.",
    "Einzellast F = {wert} kN bei x = {x} m, wirkt {richtung}.": "Point load F = {wert} kN at x = {x} m, acting {richtung}.",
    "Streckenlast q = {wert} kN/m von x = {x1} m bis x = {x2} m, wirkt {richtung}. Resultierende R = {R} kN.":
        "Distributed load q = {wert} kN/m from x = {x1} m to x = {x2} m, acting {richtung}. Resultant R = {R} kN.",
    "Einzelmoment M0 = {wert} kNm bei x = {x} m, dreht {drehsinn}.": "Point moment M0 = {wert} kNm at x = {x} m, turning {drehsinn}.",
    "nach unten": "downwards",
    "nach oben": "upwards",
    "linksherum (gegen den Uhrzeigersinn)": "anticlockwise",
    "rechtsherum (im Uhrzeigersinn)": "clockwise",
    # ---------------- Anzeige: sofort oder selbst rechnen ----------------
    "und Modell": "and model",
    "3D-Modell ein- oder ausblenden": "Show or hide the 3D model",
    "Modell": "Model",
    "Einklappen": "Collapse",
    "Aufklappen": "Expand",
    "✓ berechnet": "✓ calculated",
    "Ergebnis direkt unter der Eingabe zeigen": "Show the result right below the input",
    "Lösung erst unter dem Rechenweg und nur auf Wunsch zeigen": "Show the solution only below the steps and only on request",
    "Lösung zeigen": "Show solution",
    "Lösung verbergen": "Hide solution",
    "↓ Zum Ergebnis": "↓ To the result",
    "Die Lösung ist verborgen. Rechne zuerst selbst, der Rechenweg oben hilft dir dabei.":
        "The solution is hidden. Calculate yourself first, the steps above help you.",
    "Lösung anzeigen": "Show solution",
    "Wie sollen die Ergebnisse erscheinen?": "How should the results appear?",
    "Alle Ergebnisse sofort zeigen": "Show all results right away",
    "Ergebnisse erst verdecken, damit du selbst rechnen kannst": "Hide the results first so you can calculate yourself",
    "Sofort zeigen": "Show now",
    "Selbst rechnen": "Calculate myself",
    "Rechne selbst und klicke dann auf ein verdecktes Ergebnis, um es aufzudecken.":
        "Calculate yourself, then click a hidden result to reveal it.",
    "Alles aufdecken": "Reveal all",
    # ---------------- Ausbau Fachwerk und Biegung ----------------
    "1. I und W aus b und h. 2. M_max aus der Formel für System und Lastfall. 3. σ_max = M_max / W. 4. w_max aus der Tabellenformel mit E · I.":
        "1. I and W from b and h. 2. M_max from the formula for the system and load case. 3. σ_max = M_max / W. 4. w_max from the table formula with E · I.",
    "1. Prüfen, ob das Fachwerk statisch bestimmt ist. 2. Lagerkräfte aus ΣM = 0, ΣF_z = 0 und ΣF_x = 0. 3. Am Auflager beginnen und Knoten für Knoten freischneiden. 4. Vorzeichen deuten: plus = Zug, minus = Druck, null = Nullstab.":
        "1. Check that the truss is statically determinate. 2. Support forces from ΣM = 0, ΣF_z = 0 and ΣF_x = 0. 3. Start at a support and cut free node by node. 4. Read the sign: plus = tension, minus = compression, zero = zero-force member.",
    "Alle Gleichungen zum Nachlesen": "All equations to read through",
    "Am sichersten in N und mm rechnen: 1 kNm = 10⁶ Nmm, 1 cm³ = 10³ mm³, 1 cm⁴ = 10⁴ mm⁴, 1 kN/m = 1 N/mm. Dann kommt σ in N/mm² und w in mm heraus.":
        "Safest is to calculate in N and mm: 1 kNm = 10⁶ Nmm, 1 cm³ = 10³ mm³, 1 cm⁴ = 10⁴ mm⁴, 1 kN/m = 1 N/mm. Then σ comes out in N/mm² and w in mm.",
    "Das Fachwerk": "The truss",
    "Das Mikrofon ist im Browser gesperrt. Bitte oben in der Adresszeile erlauben.":
        "The microphone is blocked in the browser. Please allow it in the address bar.",
    "Die Biegespannung ist über die Höhe linear verteilt: oben Druck, unten Zug (bei durchhängendem Träger). In der Mitte, der neutralen Faser, ist sie null.":
        "The bending stress varies linearly over the height: compression at the top, tension at the bottom (for a sagging beam). In the middle, the neutral axis, it is zero.",
    "Eine Kraft ist null: Das ist ein Nullstab.": "One force is zero: that is a zero-force member.",
    "Einheiten": "Units",
    "Fachwerk": "Truss",
    "Fertig: alle Stabkräfte": "Done: all member forces",
    "Hier ist nur noch ein Stab unbekannt: {s}.": "Only one member is still unknown here: {s}.",
    "Hier sind genau zwei Stäbe unbekannt: {s1} und {s2}. Die zwei Gleichungen reichen, um beide zu berechnen.":
        "Exactly two members are unknown here: {s1} and {s2}. The two equations are enough to find both.",
    "Ich höre zu …": "Listening …",
    "Lagerkräfte berechnen": "Calculate support forces",
    "Nicht verstanden. Bitte noch einmal versuchen.": "Didn't catch that. Please try again.",
    "Rechner öffnen": "Open calculator",
    "Schritt für Schritt lösen": "Solve step by step",
    "Schritt wählen": "Choose step",
    "Schritt {i} von {n}": "Step {i} of {n}",
    "Spannungsverteilung": "Stress distribution",
    "Spracheingabe": "Voice input",
    "Spracheingabe: sprich deinen Suchbegriff": "Voice input: say your search term",
    "Tipp: Klicke auf einen Stab, um zu sehen, an welchem Knoten er berechnet wird. Pfeiltasten gehen auch.":
        "Tip: Click a member to see at which node it is calculated. Arrow keys work too.",
    "Vorgehen": "Procedure",
    "Vorgehen in vier Schritten": "Procedure in four steps",
    "Weiter ▶": "Next ▶",
    "Wo ist M_max?": "Where is M_max?",
    "Wo ist w_max?": "Where is w_max?",
    "Einfeldträger: unter der Einzellast bzw. in Feldmitte bei Streckenlast. Kragträger: immer an der Einspannung.":
        "Simply supported beam: under the point load, or at midspan for a distributed load. Cantilever: always at the fixed end.",
    "Einfeldträger: in Feldmitte bei Streckenlast, sonst etwas neben der Last zur Mitte hin. Kragträger: am freien Ende.":
        "Simply supported beam: at midspan for a distributed load, otherwise slightly beside the load towards the middle. Cantilever: at the free end.",
    "Wähle ein Thema. Jedes Thema hat einen Rechner mit Grafik, Rechenweg, Erklärung und Übungsaufgaben in drei Stufen.":
        "Choose a topic. Each topic has a calculator with graphics, solution steps, explanations and exercises on three levels.",
    "Zuerst das ganze Fachwerk betrachten: Aus ΣM = 0, ΣF_z = 0 und ΣF_x = 0 folgen die Lagerkräfte (lila).":
        "First look at the whole truss: ΣM = 0, ΣF_z = 0 and ΣF_x = 0 give the support forces (purple).",
    "gerade berechnet": "just calculated",
    "{k} Knoten und {s} Stäbe. Grün sind die Lasten. Gesucht sind alle Stabkräfte. Klicke auf „Weiter“ oder direkt auf einen Stab.":
        "{k} nodes and {s} members. Loads are green. We are looking for all member forces. Click “Next” or click a member directly.",
    "{z} Zugstäbe (blau), {d} Druckstäbe (rot) und {n} Nullstäbe (grau gestrichelt).":
        "{z} tension members (blue), {d} compression members (red) and {n} zero-force members (grey dashed).",
    "Übungsaufgaben gibt es auch für:": "Exercises are also available for:",
    "Übungsaufgaben: leicht, mittel, schwer": "Exercises: easy, medium, hard",
    "⏸ Anhalten": "⏸ Pause",
    "▶ Abspielen": "▶ Play",
    "◀ Zurück": "◀ Back",
    "✎ Üben": "✎ Practise",
    "Momentenverlauf M(x) in kNm (Betrag)": "Bending moment M(x) in kNm (magnitude)",
    "Biegelinie w(x) in mm (nach unten)": "Deflection curve w(x) in mm (downwards)",
    "Querschnitt und Spannung": "Cross-section and stress",
    "neutrale Faser": "neutral axis",
    "Parallelträger mit gleichen Knotenlasten. Gesucht ist eine Lagerkraft oder ein Stab am Auflager.":
        "Parallel chord truss with equal node loads. Find a support force or a member at the support.",
    "Parallelträger mit 4 oder 6 Feldern. Gesucht ist ein Gurtstab, Pfosten oder eine Diagonale.":
        "Parallel chord truss with 4 or 6 panels. Find a chord member, a post or a diagonal.",
    "Dreiecksbinder mit zusätzlicher Last am Untergurt. Auch Nullstäbe kommen vor.":
        "Triangular truss with an extra load on the bottom chord. Zero-force members can occur too.",
    "Querschnittswerte und größtes Biegemoment. Gesucht ist W oder M_max.":
        "Section properties and maximum bending moment. Find W or M_max.",
    "Einfeld- oder Kragträger, Einzellast oder Streckenlast. Gesucht ist die größte Biegespannung.":
        "Simply supported beam or cantilever, point load or distributed load. Find the maximum bending stress.",
    "Holz oder Stahl, beliebige Last. Gesucht ist die größte Durchbiegung.":
        "Timber or steel, any load. Find the maximum deflection.",
    "Wie groß ist die senkrechte Lagerkraft A_z am Festlager U0?": "What is the vertical support force A_z at the pinned support U0?",
    "Wie groß ist das Widerstandsmoment W des Querschnitts?": "What is the section modulus W of the cross-section?",
    "Wie groß ist das größte Biegemoment M_max (Betrag)?": "What is the maximum bending moment M_max (magnitude)?",
    "Wie groß ist die größte Biegespannung σ_max?": "What is the maximum bending stress σ_max?",
    "Wie groß ist die größte Durchbiegung w_max?": "What is the maximum deflection w_max?",
    "Tipp: Berechne zuerst die Lagerkräfte. Schneide dann einen Knoten mit höchstens zwei unbekannten Stäben frei und setze ΣF_x = 0 und ΣF_z = 0 an. Stabkräfte als Zug ansetzen.":
        "Tip: First calculate the support forces. Then cut free a node with at most two unknown members and set up ΣF_x = 0 and ΣF_z = 0. Assume member forces as tension.",
    "Tipp: Für ein Rechteck gilt W = b · h² / 6. Rechne in cm.": "Tip: For a rectangle W = b · h² / 6. Calculate in cm.",
    "Tipp: Nimm die Formel aus der Tabelle für dein System und deinen Lastfall.":
        "Tip: Use the table formula for your system and load case.",
    "Tipp: Erst W = b · h² / 6 und M_max bestimmen, dann σ = M / W. Achte auf die Einheiten (kNm in Nmm umrechnen: · 10⁶, cm³ in mm³: · 10³).":
        "Tip: First find W = b · h² / 6 and M_max, then σ = M / W. Watch the units (kNm to Nmm: · 10⁶, cm³ to mm³: · 10³).",
    "Tipp: I = b · h³ / 12 und dann die Tabellenformel. Am sichersten in N und mm rechnen.":
        "Tip: I = b · h³ / 12 and then the table formula. Safest is to calculate in N and mm.",

    # ---------------- Vorlesungsbeispiele und erweiterter Umfang ----------------
    "Alle Stäbe an diesem Knoten sind bekannt. Hier ergeben sich die Lagerkräfte.":
        "All members at this node are known. This gives the support forces.",
    "Auflagerkraft A_x (Festlager links, nach rechts +)":
        "Support force A_x (pinned support left, to the right +)",
    "Auflagerkraft A_x aus ΣF_x = 0": "Support force A_x from ΣF_x = 0",
    "Auflagerkraft A_z (Festlager links, nach oben +)": "Support force A_z (pinned support left, upward +)",
    "Auflagerkraft A_z aus ΣF_z = 0": "Support force A_z from ΣF_z = 0",
    "Auflagerkraft B (Loslager rechts, nach oben +)": "Support force B (roller support right, upward +)",
    "Auflagerkraft B aus ΣM um A": "Support force B from ΣM about A",
    "Einspannkraft A_z (nach oben +)": "Fixed-end force A_z (upward +)",
    "Auflagerkräfte": "Support forces",
    "Auflagerkräfte bei Trapezlast": "Support forces under a trapezoidal load",
    "Auflagerkräfte, Last im Viertelspunkt": "Support forces, load at the quarter point",
    "Auflagerkräfte, Last in Feldmitte": "Support forces, load at midspan",
    "Bagger: Seile und Ausleger": "Excavator: ropes and boom",
    "Balken an drei Stäben, schräge Last": "Beam on three rods, inclined load",
    "Biegemoment M an der Stelle x_s": "Bending moment M at position x_s",
    "B–C ist Seil 1, B–A Seil 2, A–D Seil 3, B–E der Ausleger.":
        "B–C is rope 1, B–A rope 2, A–D rope 3, B–E the boom.",
    "Dachsparren mit Mannlast": "Rafter with the load of a person",
    "Dachsparren, Lastfall Eigengewicht": "Rafter, load case self-weight",
    "Dachsparren, Lastfall Schnee": "Rafter, load case snow",
    "Dachsparren, Lastfall Wind": "Rafter, load case wind",
    "Das größte Moment (15,63 kNm) ist kleiner als die Summe der beiden Größtwerte (7,5 + 10 = 17,5 kNm).":
        "The largest moment (15.63 kNm) is smaller than the sum of the two maximum values (7.5 + 10 = 17.5 kNm).",
    "Die Folie rechnet allgemein mit F und l, hier F = 10 kN und l = 1 m.":
        "The slide uses general F and l, here F = 10 kN and l = 1 m.",
    "Die Folie rechnet mit β = 30° (im Text steht 20°).":
        "The slide calculates with β = 30° (the text says 20°).",
    "Die Mittelpunkte der Walzen sind die Knoten. U–V ist das Seil, die Kontaktkräfte sind Druckstäbe.":
        "The centres of the rollers are the nodes. U–V is the rope, the contact forces are compression members.",
    "Die Resultierende ist der Flächeninhalt der Last, sie wirkt im Schwerpunkt. Ein Trapez teilt man in ein Rechteck (Schwerpunkt bei l/2) und ein Dreieck (Schwerpunkt bei 2/3 · l, zur größeren Last hin).":
        "The resultant is the area of the load and acts at its centroid. A trapezoid is split into a rectangle (centroid at l/2) and a triangle (centroid at 2/3 · l, towards the larger load).",
    "Die Scheibe ist als Dreieck aus Stäben eingegeben, das Gewicht G = 20 kN liegt auf seiner Wirkungslinie im Knoten C.":
        "The plate is entered as a triangle of members, the weight G = 20 kN is placed on its line of action at node C.",
    "Dort, wo die Querkraft null ist oder ihr Vorzeichen wechselt. Einfeldträger: unter der Einzellast bzw. in Feldmitte bei Streckenlast. Kragträger: immer an der Einspannung.":
        "Where the shear force is zero or changes its sign. Simply supported beam: under the point load or at midspan for a distributed load. Cantilever: always at the fixed end.",
    "Drei Walzen mit Seil": "Three rollers with a rope",
    "Dreiecks- und Trapezlast": "Triangular and trapezoidal load",
    "Dreiecksbinder, Trapezträger oder Fachwerk an der Wand mit zusätzlicher Last. Auch Nullstäbe kommen vor.":
        "Triangular truss, trapezoidal truss or wall-mounted truss with an extra load. Zero-force members also occur.",
    "Dreieckscheibe an drei Stäben": "Triangular plate on three rods",
    "Ebenes Fachwerk mit Überstand": "Plane truss with overhang",
    "Eigenes Fachwerk": "Custom truss",
    "Einfach": "Basic",
    "Einfaches Fachwerk aus Dreiecken": "Simple truss made of triangles",
    "Einfeldträger mit Gleichstreckenlast": "Simply supported beam with uniform load",
    "Einzellast und Streckenlast": "Point load and distributed load",
    "Einzellast zerlegen": "Resolve the point load",
    "Ergebnis nach der Vorlesung zeigen": "Show the result from the lecture",
    "Erweitert (Trapezlast, Kraft H, Torsion)": "Extended (trapezoidal load, force H, torsion)",
    "Erweitert (Trapezlast, geneigter Träger, Schnitt)":
        "Extended (trapezoidal load, inclined beam, section)",
    "Fachwerk an der Wand": "Wall-mounted truss",
    "Fachwerk an der Wand (Knotenpunktverfahren)": "Wall-mounted truss (method of joints)",
    "Fachwerk aus zwei Teilen mit Gelenk": "Truss of two parts with a hinge",
    "Fachwerk nur aus Knoten mit drei Stäben": "Truss with only three-member nodes",
    "Festlager: hält waagerecht und senkrecht (2-wertig). Loslager: hält nur senkrecht (1-wertig). Rolle an der Wand: hält nur waagerecht (1-wertig).":
        "Pinned support: holds horizontally and vertically (2 reactions). Roller support: holds only vertically (1 reaction). Wall roller: holds only horizontally (1 reaction).",
    "Folie ohne Zahlen, Werte selbst gewählt": "slide without numbers, values chosen by us",
    "Gegenbeispiel: Knoten auf gerader Linie": "Counterexample: nodes on a straight line",
    "Gegenbeispiel: bewegliches Teilsystem": "Counterexample: movable subsystem",
    "Geneigter Träger": "Inclined beam",
    "Geneigter Träger mit Eigengewicht": "Inclined beam with self-weight",
    "Greift F seitlich versetzt an (Abstand e), verdreht die Last den Träger: M_T = F·e. Das ist der Sonderfall Trägerrost aus der Vorlesung.":
        "If F acts with a lateral offset (distance e), the load twists the beam: M_T = F·e. This is the special case of a grillage from the lecture.",
    "Hier hat jeder Knoten mehr als zwei unbekannte Stäbe. Deshalb werden die Gleichungen dieser Knoten zusammen als Gleichungssystem gelöst.":
        "Here every node has more than two unknown members. The equations of these nodes are therefore solved together as a system.",
    "Knoten {k} zusammen lösen": "Solve nodes {k} together",
    "Knoten: Name x z (in m, z nach oben)": "Nodes: name x z (in m, z upward)",
    "Kragträger mit Streckenlast": "Cantilever with distributed load",
    "Lage der Resultierenden x_s": "Position of the resultant x_s",
    "Lage der beiden Teilkräfte": "Position of the two partial forces",
    "Lage der gesamten Resultierenden": "Position of the total resultant",
    "Lager: Knoten und fest, los oder wand":
        "Supports: node and fest (pinned), los (roller) or wand (wall roller)",
    "Lagerarten": "Types of support",
    "Lagerkräfte zählen": "Count the support forces",
    "Lagerkräfte am ganzen Fachwerk": "Support forces on the whole truss",
    "Last F wirkt an": "Load F acts at",
    "Last in Richtung eines Stabes": "Load in the direction of a member",
    "Last je Gurtknoten F (nach unten +)": "Load per chord node F (downward +)",
    "Lasten: Knoten Fx Fz (in kN, rechts +, unten +)": "Loads: node Fx Fz (in kN, right +, down +)",
    "L–M ist Stab 3, M–N ist Stab 10 der Folie. Die Maße sind gewählt, die Folie nennt keine.":
        "L–M is member 3, M–N is member 10 of the slide. The dimensions are chosen by us, the slide gives none.",
    "Manchmal hat jeder Knoten mehr als zwei unbekannte Stäbe. Dann werden die Gleichungen aller übrigen Knoten zusammen als Gleichungssystem gelöst. Von Hand hilft hier der Ritterschnitt.":
        "Sometimes every node has more than two unknown members. Then the equations of all remaining nodes are solved together as a system. By hand, the method of sections helps here.",
    "Neigung des Trägers β": "Slope of the beam β",
    "Nicht einfache Fachwerke": "Non-simple trusses",
    "Nicht einfaches Fachwerk (Ritterschnitt)": "Non-simple truss (method of sections)",
    "Normalkraft N (im ganzen Träger, Zug +)": "Normal force N (in the whole beam, tension +)",
    "Normalkraft N an der Stelle x_s": "Normal force N at position x_s",
    "Normalkraftverlauf N(x) in kN (Zug +)": "Normal force diagram N(x) in kN (tension +)",
    "Nullstäbe am unbelasteten Knoten": "Zero-force members at an unloaded node",
    "Nur der Lastanteil quer zum Träger biegt. Eigengewicht g: q_quer = g · cos β. Schnee s: q_quer = s · cos² β. Wind w: q_quer = w. Der Anteil längs erzeugt Normalkraft.":
        "Only the load component perpendicular to the beam causes bending. Self-weight g: q_quer = g · cos β. Snow s: q_quer = s · cos² β. Wind w: q_quer = w. The component along the beam causes normal force.",
    "Obergurtknoten": "top chord nodes",
    "Parallelträger mit zwei Feldern": "Parallel chord truss with two panels",
    "Querkraft Q an der Stelle x_s": "Shear force Q at position x_s",
    "Resultierende der Dreieckslast": "Resultant of the triangular load",
    "Resultierende der Gleichstreckenlast": "Resultant of the uniform load",
    "Resultierende der Streckenlast R": "Resultant of the distributed load R",
    "Resultierende der Trapezlast": "Resultant of the trapezoidal load",
    "Richtung der Streckenlast": "Direction of the distributed load",
    "Schnittgrößen an der Stelle x_s": "Internal forces at position x_s",
    "Schnittgrößen in Feldmitte": "Internal forces at midspan",
    "Schnittgrößen unter der Einzellast": "Internal forces under the point load",
    "Seitlicher Versatz e der Einzellast (Torsion)": "Lateral offset e of the point load (torsion)",
    "Stelle des größten Moments": "Position of the largest moment",
    "Streckenlast am Ende q2 (bei x2; bei x1 gilt q)":
        "Distributed load at the end q2 (at x2; q applies at x1)",
    "Streckenlast am rechten Ende q2 (links gilt q)":
        "Distributed load at the right end q2 (q applies on the left)",
    "Streckenlast zerlegen": "Resolve the distributed load",
    "Stäbe: Knoten-Knoten": "Members: node-node",
    "Torsionsmoment M_T": "Torsional moment M_T",
    "Torsionsmoment M_T (von x = 0 bis a)": "Torsional moment M_T (from x = 0 to a)",
    "Torsionsmoment durch die versetzte Last": "Torsional moment due to the offset load",
    "Trapezförmiges Fachwerk": "Trapezoidal truss",
    "Trapezlast zerlegen: Rechteck und Dreieck": "Split the trapezoidal load: rectangle and triangle",
    "Trapezträger": "Trapezoidal truss",
    "Treppe: Last je m Grundfläche": "Staircase: load per m of ground plan",
    "Trägerrost: Last mit seitlichem Versatz": "Grillage: load with lateral offset",
    "Umfang": "Scope",
    "Untergurtknoten (ohne Lager)": "bottom chord nodes (without supports)",
    "Vordach mit zwei Stäben": "Canopy with two rods",
    "Waagerechte Kraft H am freien Ende (nach rechts +)":
        "Horizontal force H at the free end (to the right +)",
    "Waagerechte Länge der Treppe l = 4 m, Stablänge L = 5 m.":
        "Horizontal length of the staircase l = 4 m, member length L = 5 m.",
    "Wasserdruck auf die Rückhaltewand": "Water pressure on the retaining wall",
    "Winkel φ der Einzellast (90° = senkrecht)": "Angle φ of the point load (90° = vertical)",
    "Wirken mehrere Lasten, darf man ihre Momente an derselben Stelle addieren: M(x) = M1(x) + M2(x). Die beiden Größtwerte darf man nicht addieren, weil sie an verschiedenen Stellen liegen.":
        "If several loads act, their moments at the same position may be added: M(x) = M1(x) + M2(x). The two maximum values must not be added because they occur at different positions.",
    "Zustandslinien, Einzellast in Feldmitte": "Internal force diagrams, point load at midspan",
    "Zwei Seile an einem Ring": "Two ropes on a ring",
    "quer zum Träger (Wind)": "perpendicular to the beam (wind)",
    "senkrecht, je m Grundfläche (Schnee)": "vertical, per m of ground plan (snow)",
    "senkrecht, je m Trägerlänge (Eigengewicht)": "vertical, per m of beam length (self-weight)",
    "x zählt von der Sohle nach oben, 3 m Wassertiefe, 30 kN/m an der Sohle.":
        "x is measured upward from the base, 3 m water depth, 30 kN/m at the base.",
    "Überlagerung (Superposition)": "Superposition",
    "Überlagerung von Einzellast und Streckenlast": "Superposition of point load and distributed load",
    "📚 Beispiele aus der Vorlesung": "📚 Examples from the lecture",
    "Einfeldträger: links Festlager A (waagerecht und senkrecht), rechts Loslager B (nur senkrecht). B folgt aus ΣM um A, dann A_z aus ΣF_z = 0 und A_x aus ΣF_x = 0.":
        "Simply supported beam: pinned support A on the left (horizontal and vertical), roller support B on the right (vertical only). B follows from ΣM about A, then A_z from ΣF_z = 0 and A_x from ΣF_x = 0.",
    "Das Fachwerk ist beweglich": "The truss is movable",
    "Die Schnittstelle liegt außerhalb des Trägers: x_s darf nicht größer als L sein.":
        "The section lies outside the beam: x_s must not be greater than L.",
    "Die Einzellast zieht den Träger nach oben. Bitte φ und β so wählen, dass sie auf den Träger drückt.":
        "The point load pulls the beam upward. Please choose φ and β so that it presses on the beam.",
}

# Texte mit Zahlen oder Namen darin: (Muster, Ersatz)
MUSTER = [
    (r"^Ein Kragträger der Länge L = (.+?) m ist links eingespannt\. ",
     r"A cantilever of length L = \1 m is clamped at the left end. "),
    (r"Eine Einzellast F = (.+?) kN wirkt bei a = (.+?) m nach unten\. ",
     r"A point load F = \1 kN acts downward at a = \2 m. "),
    (r"Zusätzlich wirkt über die ganze Länge eine Streckenlast q = (.+?) kN/m\. ",
     r"In addition, a distributed load q = \1 kN/m acts over the full length. "),
    (r"Zusätzlich wirkt von x1 = (.+?) m bis x2 = (.+?) m eine Streckenlast q = (.+?) kN/m\. ",
     r"In addition, a distributed load q = \3 kN/m acts from x1 = \1 m to x2 = \2 m. "),
    (r"Am freien Ende greift ein linksdrehendes Einzelmoment M0 = (.+?) kNm an\. ",
     r"A counter-clockwise point moment M0 = \1 kNm acts at the free end. "),
    (r"^Knoten (\S+) freischneiden$", r"Free body of node \1"),
    # Übungsaufgaben Fachwerk
    (r"^Ein Parallelträger mit n = (\d+) Feldern \(Feldweite a = (.+?) m, Höhe h = (.+?) m\) liegt links auf einem "
     r"Festlager \(U0\) und rechts auf einem Loslager \((U\d+)\)\. ",
     r"A parallel chord truss with n = \1 panels (panel width a = \2 m, height h = \3 m) rests on a pinned support (U0) "
     r"on the left and a roller support (\4) on the right. "),
    (r"^Ein Dreiecksbinder mit n = (\d+) Feldern \(Feldweite a = (.+?) m, Firsthöhe h = (.+?) m\) liegt links auf einem "
     r"Festlager \(U0\) und rechts auf einem Loslager \((U\d+)\)\. ",
     r"A triangular truss with n = \1 panels (panel width a = \2 m, ridge height h = \3 m) rests on a pinned support (U0) "
     r"on the left and a roller support (\4) on the right. "),
    (r"An jedem Obergurtknoten wirkt eine Last F = (.+?) kN nach unten\. ",
     r"A load F = \1 kN acts downward at every top chord node. "),
    (r"Zusätzlich hängt am Untergurtknoten (U\d+) eine Last von (.+?) kN\. ",
     r"In addition, a load of \2 kN hangs at bottom chord node \1. "),
    (r"Die Knotennamen stehen in der Skizze\.$", "The node names are shown in the sketch."),
    (r"^Wie groß ist die Stabkraft im Stab (\S+) \(Betrag\)\? Ob Zug oder Druck, zeigt dir der Lösungsweg\.$",
     r"What is the force in member \1 (magnitude)? The solution shows whether it is tension or compression."),
    # Übungsaufgaben Biegung
    (r"^Ein Einfeldträger \(links und rechts gelenkig gelagert\) hat die Länge L = (.+?) m\. ",
     r"A simply supported beam (pinned at both ends) has length L = \1 m. "),
    (r"^Ein Kragträger \(links eingespannt\) hat die Länge L = (.+?) m\. ",
     r"A cantilever (clamped at the left end) has length L = \1 m. "),
    (r"Eine Einzellast F = (.+?) kN wirkt im Abstand a = (.+?) m vom linken Auflager\. ",
     r"A point load F = \1 kN acts at a distance a = \2 m from the left support. "),
    (r"Eine Einzellast F = (.+?) kN wirkt im Abstand a = (.+?) m von der Einspannung\. ",
     r"A point load F = \1 kN acts at a distance a = \2 m from the fixed end. "),
    (r"Über die ganze Länge wirkt eine Gleichstreckenlast q = (.+?) kN/m\. ",
     r"A uniformly distributed load q = \1 kN/m acts over the full length. "),
    (r"Der Querschnitt ist ein Rechteck mit b = (.+?) cm und h = (.+?) cm",
     r"The cross-section is a rectangle with b = \1 cm and h = \2 cm"),
    (r", E = (.+?) N/mm² \(Stahl\)\.$", r", E = \1 N/mm² (steel)."),
    (r", E = (.+?) N/mm² \(Nadelholz\)\.$", r", E = \1 N/mm² (softwood)."),
    # Fachwerk: weitere Typen und eigenes Fachwerk
    (r"^Ein Trapezträger mit n = (\d+) Feldern \(Feldweite a = (.+?) m, Höhe h = (.+?) m\) liegt links auf einem "
     r"Festlager \(U0\) und rechts auf einem Loslager \((U\d+)\)\. ",
     r"A trapezoidal truss with n = \1 panels (panel width a = \2 m, height h = \3 m) rests on a pinned support (U0) "
     r"on the left and a roller support (\4) on the right. "),
    (r"^Ein Fachwerk an der Wand mit n = (\d+) Feldern \(Feldweite a = (.+?) m, Höhe h = (.+?) m\) ist oben an einem "
     r"Festlager \(O0\) und unten an einer Rolle an der Wand \(U0\) gelagert\. ",
     r"A wall-mounted truss with n = \1 panels (panel width a = \2 m, height h = \3 m) is held by a pinned support (O0) "
     r"at the top and a wall roller (U0) at the bottom. "),
    (r"An jedem freien Obergurtknoten wirkt eine Last F = (.+?) kN nach unten\. ",
     r"A load F = \1 kN acts downward at every free top chord node. "),
    (r"^Lagerkraft (\S+) \(Festlager (\S+), nach rechts \+\)$", r"Support force \1 (pinned support \2, to the right +)"),
    (r"^Lagerkraft (\S+) \(Festlager (\S+), nach oben \+\)$", r"Support force \1 (pinned support \2, upward +)"),
    (r"^Lagerkraft (\S+) \(Loslager (\S+), nach oben \+\)$", r"Support force \1 (roller support \2, upward +)"),
    (r"^Lagerkraft (\S+) \(Wandrolle (\S+), nach rechts \+\)$", r"Support force \1 (wall roller \2, to the right +)"),
    (r"^Lagerkraft (\S+) aus (.+) um (\S+)$", r"Support force \1 from \2 about \3"),
    (r"^Lagerkraft (\S+) aus (.+)$", r"Support force \1 from \2"),
    (r"^Knoten (.+) gemeinsam lösen$", r"Solve nodes \1 together"),
    (r"^Knoten „(.*)“ ist nicht lesbar\. Beispiel: A 0 2,5$", r"Node “\1” cannot be read. Example: A 0 2.5"),
    (r"^Den Knoten (.+) \(oder seine Lage\) gibt es doppelt\.$", r"Node \1 (or its position) exists twice."),
    (r"^Es sind höchstens (\d+) Knoten möglich\.$", r"At most \1 nodes are possible."),
    (r"^Stab „(.*)“ passt nicht zu den Knoten\. Beispiel: A-B$", r"Member “\1” does not match the nodes. Example: A-B"),
    (r"^Den Stab (.+) gibt es doppelt\.$", r"Member \1 exists twice."),
    (r"^Lager „(.*)“ ist nicht lesbar\. Beispiel: A fest \(oder los, wand\)$",
     r"Support “\1” cannot be read. Example: A fest (pinned), los (roller) or wand (wall roller)"),
    (r"^Am Knoten (.+) gibt es schon ein Lager\.$", r"Node \1 already has a support."),
    (r"^Last „(.*)“ ist nicht lesbar\. Beispiel: A 0 10$", r"Load “\1” cannot be read. Example: A 0 10"),
    (r"^Statisch unbestimmt: (.+) ist größer als (.+)\. Es gibt zu viele Stäbe oder Lager\.$",
     r"Statically indeterminate: \1 is greater than \2. There are too many members or supports."),
    (r"^Beweglich: (.+) ist kleiner als (.+)\. Es fehlen Stäbe oder Lager\.$",
     r"Movable: \1 is smaller than \2. Members or supports are missing."),
    (r"Das Fachwerk ist beweglich \(kinematisch\), obwohl die Anzahl der Stäbe und Lager passen kann\.",
     "The truss is movable (a mechanism), although the number of members and supports may fit."),
    (r": Das Feld ist leer\. Bitte ausfüllen\.$", ": The field is empty. Please fill it in."),
    (r": Der Text ist zu lang \(höchstens 2000 Zeichen\)\.$", ": The text is too long (at most 2000 characters)."),
    # Vorlesungsbeispiele: Fundstellen
    (r"^Kapitel (\d.*)$", r"Chapter \1"),
    (r"^Aufgabe (\d.*)$", r"Exercise \1"),
    (r"(^| )S\. (\d-\d+)", r"\1p. \2"),
    (r"(p\. \d-\d+) bis (\d-\d+)$", r"\1 to \2"),
    (r"(p\. \d-\d+|^Chapter [\d.]+) und (p\. )?(\d-\d+)$", r"\1 and \2\3"),
    (r"(^Chapter [\d.]+|^p\. \d-\d+), Beispiel (\d)$", r"\1, example \2"),
    (r" \(rechts der Last\) = ", " (right of the load) = "),
    (r"^Stab (\S+)\s+\((Zug|Druck|Nullstab)\)$", r"Member \1  (\2)"),
    (r": Das Feld ist leer\. Bitte eine Zahl eingeben\.$", ": The field is empty. Please enter a number."),
    (r": „(.*)“ ist keine Zahl\. Beispiel für eine gültige Eingabe: 2,5$", r": “\1” is not a number. Example of a valid input: 2.5"),
    (r": Bitte eine endliche Zahl eingeben\.$", ": Please enter a finite number."),
    (r": Bitte einen Eintrag aus der Liste wählen\.$", ": Please choose an entry from the list."),
    (r": Bitte eine ganze Zahl eingeben\.$", ": Please enter a whole number."),
    (r": Der Wert darf nicht kleiner als (.+) sein\.$", r": The value must not be smaller than \1."),
    (r": Der Wert muss größer als (.+) sein\.$", r": The value must be greater than \1."),
    (r": Der Wert darf nicht größer als (.+) sein\.$", r": The value must not be greater than \1."),
    (r"^Die Einzellast liegt außerhalb des Trägers: a darf nicht größer als L sein\.$",
     "The point load lies outside the beam: a must not be greater than L."),
    (r"^Das Einzelmoment liegt außerhalb des Trägers: xm darf nicht größer als L sein\.$",
     "The point moment lies outside the beam: xm must not be greater than L."),
    (r"^Die Streckenlast endet außerhalb des Trägers: x2 darf nicht größer als L sein\.$",
     "The distributed load ends outside the beam: x2 must not be greater than L."),
    (r"^Bei der Streckenlast muss x2 größer als x1 sein\.$", "For the distributed load, x2 must be greater than x1."),
    (r"^Beim Einfeldträger muss die Last zwischen den Auflagern liegen \(0 < a < L\)\.$",
     "For a simply supported beam the load must lie between the supports (0 < a < L)."),
    (r"^Der Dreiecksbinder braucht eine gerade Anzahl Felder \(2, 4, 6 oder 8\)\.$",
     "The triangular truss needs an even number of panels (2, 4, 6 or 8)."),
    (r"^Den Untergurtknoten (U\d+) gibt es nicht\. Erlaubt ist k = 0 bis (\d+)\.$",
     r"Bottom chord node \1 does not exist. Allowed is k = 0 to \2."),
    (r"^Stelle x = ", "Position x = "),
    (r"^Schnitt an der Stelle x, Gleichgewicht am rechten Teil:", "Cut at position x, equilibrium of the right part:"),
    (r"^Größtes \|M\(x\)\| im Momentenverlauf bei x = ", "Largest |M(x)| in the bending moment diagram at x = "),
    (r"\(bei x = ", "(at x = "),
    (r"^Die Berechnung ist nicht möglich: ", "The calculation is not possible: "),
    (r"^Ihre Antwort: ", "Your answer: "),
]
# Einzelne Wörter, die auch mitten in Texten vorkommen (z. B. im Rechenweg)
WOERTER = [("(Zug)", "(tension)"), ("(Druck)", "(compression)"), ("(Nullstab)", "(zero-force member)"),
           ("⇒ statisch bestimmt", "⇒ statically determinate"), ("Leider nicht richtig. ", "Unfortunately not correct. ")]


def uebersetze(text, sprache):
    """Gibt den Text in der gewählten Sprache zurück (Deutsch = unverändert)."""
    if sprache != "en" or not isinstance(text, str) or not text:
        return text
    if text in EN:
        return EN[text]
    neu = text
    for muster, ersatz in MUSTER:
        neu = re.sub(muster, ersatz, neu)
    # Labels in Fehlermeldungen ("Länge L: ...") ebenfalls übersetzen
    if ": " in neu:
        vorne, rest = neu.split(": ", 1)
        if vorne in EN:
            neu = EN[vorne] + ": " + rest
    for alt, ersatz_wort in WOERTER:
        neu = neu.replace(alt, ersatz_wort)
    if neu.startswith("Unfortunately not correct. ") and neu[27:] in EN:
        neu = "Unfortunately not correct. " + EN[neu[27:]]
    return neu
