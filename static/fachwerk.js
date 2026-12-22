// Fachwerk Schritt für Schritt: zeichnet das Fachwerk als SVG und geht das
// Knotenpunktverfahren Knoten für Knoten durch. Die Daten kommen aus
// themen/fachwerk.py (erzeuge_loesungsfolge bzw. erzeuge_skizze).
// Zwei Arten:  data-modus="loesung"  (Rechner, mit Schritten)
//              data-modus="aufgabe"  (Übung, nur Skizze, gesuchter Stab markiert)
(function () {
  const SVG = "http://www.w3.org/2000/svg";

  function el(name, attr, eltern) {
    const e = document.createElementNS(SVG, name);
    for (const k in attr) e.setAttribute(k, attr[k]);
    if (eltern) eltern.appendChild(e);
    return e;
  }

  function zahl(x) {
    if (Math.abs(x) < 0.005) x = 0;
    return x.toFixed(2).replace(".", ",");
  }

  function lies(box, klasse) {
    const s = box.querySelector("script." + klasse);
    return s ? JSON.parse(s.textContent) : null;
  }

  // -------------------------------------------------------------------------
  // Zeichnen
  // -------------------------------------------------------------------------
  function zeichne(box, daten, texte) {
    const xs = Object.values(daten.knoten).map(function (p) { return p[0]; });
    const zs = Object.values(daten.knoten).map(function (p) { return p[1]; });
    const xmin = Math.min.apply(null, xs), xmax = Math.max.apply(null, xs);
    const zmin = Math.min.apply(null, zs), zmax = Math.max.apply(null, zs);
    const breite = xmax - xmin, hoehe = zmax - zmin;
    const u = Math.max(breite, hoehe * 2) / 28; // Grundmaß für Schrift, Pfeile, Lager
    const wandrolle = daten.lager.liste.some(function (l) { return l.art === "wand"; });
    const laenge = Math.max(hoehe * 0.42, 2.6 * u); // Länge der Lastpfeile
    const rand = wandrolle ? 3.4 * u + laenge : 4.2 * u; // Platz für die Lagerkräfte neben der Wand
    const oben = zmax + laenge + 1.6 * u;
    const unten = -zmin + 2.2 * u + 0.75 * laenge + 1.6 * u;
    const svg = el("svg", {
      viewBox: [xmin - rand, -oben, breite + 2 * rand, oben + unten].join(" "),
      class: "fw-svg", role: "img", "aria-label": texte.titel || "Fachwerk",
    });
    svg.style.setProperty("--u", u);
    const P = function (name) { const p = daten.knoten[name]; return [p[0], -p[1]]; };

    // Lager
    const lager = el("g", { class: "fw-lager" }, svg);
    daten.lager.liste.forEach(function (l) {
      const p = P(l.knoten), s = 1.1 * u;
      // Rolle an der Wand: dasselbe Zeichen, um 90° gedreht (links bzw. rechts vom Knoten)
      const drehung = l.art !== "wand" ? 0 : (p[0] <= (xmin + xmax) / 2 ? 90 : -90);
      const g = el("g", { transform: "translate(" + p[0] + " " + p[1] + ") rotate(" + drehung + ")" }, lager);
      const rolle = l.art !== "fest";
      el("polygon", { points: [0, 0, -s, 1.6 * s, s, 1.6 * s].join(" ") }, g);
      const y = 1.6 * s + (rolle ? 0.45 * s : 0);
      if (rolle) el("line", { x1: -1.3 * s, x2: 1.3 * s, y1: y, y2: y }, g);
      el("line", { x1: -1.5 * s, x2: 1.5 * s, y1: y + 0.25 * s, y2: y + 0.25 * s, class: "fw-boden" }, g);
    });

    // Stäbe
    const stabGruppe = el("g", { class: "fw-staebe" }, svg);
    const staebe = {};
    daten.staebe.forEach(function (s) {
      const a = P(s.von), b = P(s.nach);
      const g = el("g", { class: "fw-stab", "data-name": s.name, tabindex: "0" }, stabGruppe);
      el("line", { x1: a[0], y1: a[1], x2: b[0], y2: b[1], class: "fw-treffer" }, g); // breite Klickfläche
      el("line", { x1: a[0], y1: a[1], x2: b[0], y2: b[1], class: "fw-linie" }, g);
      const mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2;
      const etikett = el("g", { class: "fw-etikett", transform: "translate(" + mx + " " + my + ")" }, g);
      el("rect", { x: -1.6 * u, y: -0.55 * u, width: 3.2 * u, height: 1.1 * u, rx: 0.3 * u }, etikett);
      const t = el("text", { "text-anchor": "middle", "dominant-baseline": "central", "font-size": 0.75 * u }, etikett);
      const titel = el("title", {}, g);
      staebe[s.name] = { g: g, text: t, titel: titel, daten: s };
    });

    // Lasten (grün)
    const lastGruppe = el("g", { class: "fw-lasten" }, svg);
    for (const name in daten.lasten) {
      const p = P(name), f = daten.lasten[name];
      // z nach oben positiv: f[1] < 0 heißt „nach unten“, im SVG also +y
      if (f[1] !== 0) {
        // Last am Untergurt nach unten: Pfeil hängt unter dem Knoten (sonst liegt er auf dem Pfosten)
        const unten = Math.abs(daten.knoten[name][1] - zmin) < 1e-9 && f[1] < 0;
        const spitze = unten ? [p[0], p[1] + laenge] : p;
        pfeil(lastGruppe, spitze, [0, f[1] < 0 ? 1 : -1], unten ? laenge - 0.4 * u : laenge, u, zahl(Math.abs(f[1])) + " kN");
      }
      if (f[0] !== 0) pfeil(lastGruppe, p, [f[0] > 0 ? 1 : -1, 0], laenge, u, zahl(Math.abs(f[0])) + " kN");
    }

    // Lagerkräfte (lila), erst ab Schritt „Lagerkräfte“ sichtbar. Pfeile stehen unter bzw. neben dem Lager.
    const reaktion = el("g", { class: "fw-reaktion" }, svg);
    const artAm = {}; // Lagerart je Knoten
    daten.lager.liste.forEach(function (l) { artAm[l.knoten] = l.art; });
    (daten.lager.reaktionen || []).forEach(function (r) {
      if (Math.abs(r.wert) < 1e-6) return;
      const p = P(r.knoten), l = laenge * 0.75, plus = r.wert > 0, text = r.name + " = " + zahl(r.wert) + " kN";
      if (r.achse === "z") {
        // nach oben: Spitze direkt unter dem Lager; nach unten: Spitze eine Pfeillänge tiefer
        const y = p[1] + 2.2 * u + (plus ? 0 : l);
        const amRand = p[0] > (xmin + xmax) / 2; // Beschriftung nach innen, sonst ragt sie über den Rand
        pfeil(reaktion, [p[0], y], [0, plus ? -1 : 1], l, u, text, amRand);
      } else {
        // waagerecht: neben dem Lager, auf der Außenseite
        const links = p[0] <= (xmin + xmax) / 2, wand = artAm[r.knoten] === "wand";
        const abstand = (wand ? 2.6 : 1.6) * u, y = p[1] + (wand ? 0 : 1.2 * u);
        const nah = p[0] + (links ? -abstand : abstand), fern = nah + (links ? -l : l);
        pfeil(reaktion, [plus === links ? nah : fern, y], [plus ? 1 : -1, 0], l, u, text);
      }
    });

    // Knoten
    const knotenGruppe = el("g", { class: "fw-knotenpunkte" }, svg);
    const knoten = {};
    for (const name in daten.knoten) {
      const p = P(name);
      const g = el("g", { class: "fw-knoten", "data-name": name }, knotenGruppe);
      el("circle", { cx: p[0], cy: p[1], r: 1.15 * u, class: "fw-ring" }, g);
      el("circle", { cx: p[0], cy: p[1], r: 0.32 * u, class: "fw-punkt" }, g);
      // Name links neben den Knoten, damit Lastpfeile und Lager frei bleiben
      const obenLiegend = name.charAt(0) === "O" || p[1] < -0.5 * u;
      const amLager = name in artAm;
      const t = el("text", { x: p[0] - (amLager ? 1.5 : 0.55) * u, y: p[1] + (obenLiegend ? -0.55 * u : 1.25 * u),
        "text-anchor": "end", "font-size": 0.8 * u, class: "fw-knotenname" }, g);
      t.textContent = name;
      knoten[name] = g;
    }
    return { svg: svg, staebe: staebe, knoten: knoten, reaktion: reaktion };
  }

  // Pfeil mit der Spitze im Punkt spitze. r = Richtung der Kraft (SVG: y nach unten).
  function pfeil(gruppe, spitze, r, laenge, u, text, textLinks) {
    const g = el("g", { class: "fw-pfeil" }, gruppe);
    const start = [spitze[0] - r[0] * laenge, spitze[1] - r[1] * laenge];
    const dx = spitze[0] - start[0], dy = spitze[1] - start[1], l = Math.hypot(dx, dy) || 1;
    const ex = dx / l, ey = dy / l, k = 0.75 * u;
    el("line", { x1: start[0], y1: start[1], x2: spitze[0] - ex * k * 0.8, y2: spitze[1] - ey * k * 0.8 }, g);
    el("polygon", { points: [spitze[0], spitze[1], spitze[0] - ex * k - ey * k * 0.45, spitze[1] - ey * k + ex * k * 0.45,
      spitze[0] - ex * k + ey * k * 0.45, spitze[1] - ey * k - ex * k * 0.45].join(" ") }, g);
    const t = el("text", { "font-size": 0.75 * u, "text-anchor": r[0] !== 0 ? "middle" : (textLinks ? "end" : "start"),
      x: r[0] !== 0 ? (start[0] + spitze[0]) / 2 : start[0] + (textLinks ? -0.4 : 0.4) * u,
      y: r[0] !== 0 ? start[1] - 0.5 * u : (start[1] + spitze[1]) / 2 }, g);
    t.textContent = text;
    return g;
  }

  // -------------------------------------------------------------------------
  // Zustand eines Schritts anzeigen
  // -------------------------------------------------------------------------
  function bekannteBis(daten, schritt) {
    // Stäbe, die bis einschließlich des Knoten-Schritts schritt (0-basiert) berechnet sind
    const bekannt = {};
    for (let i = 0; i <= schritt && i < daten.schritte.length; i++) {
      daten.schritte[i].neu.forEach(function (n) { bekannt[n] = i; });
    }
    return bekannt;
  }

  function stabZeigen(st, zustand, texte) {
    const s = st.daten;
    st.g.setAttribute("class", "fw-stab " + zustand + (zustand === "fertig" || zustand === "neu" ? " " + artKlasse(s.art) : ""));
    if (zustand === "fertig" || zustand === "neu") {
      st.text.textContent = Math.abs(s.S) < 1e-6 ? "0" : zahl(s.S);
      st.titel.textContent = s.name + ": " + zahl(s.S) + " kN (" + (texte.arten[s.art] || s.art) + ")";
    } else {
      st.text.textContent = "?";
      st.titel.textContent = s.name;
    }
  }

  function artKlasse(art) {
    return art === "Zug" ? "zug" : art === "Druck" ? "druck" : "null";
  }

  function starteLoesung(box) {
    const daten = lies(box, "fw-daten");
    const texte = lies(box, "fw-texte") || {};
    if (!daten) return;
    const flaeche = box.querySelector(".fw-flaeche");
    flaeche.innerHTML = "";
    const bild = zeichne(box, daten, texte);
    flaeche.appendChild(bild.svg);

    // Liste aller Schritte: System, Lagerkräfte, je Knoten einer, Ergebnis
    // Bei mehr als drei Lagerkräften ergeben sich diese erst an den Lagerknoten, der Schritt „Lagerkräfte“ entfällt.
    const folge = daten.lager.spaeter ? [{ art: "system" }] : [{ art: "system" }, { art: "lager" }];
    const vorspann = folge.length;
    daten.schritte.forEach(function (s, i) { folge.push({ art: "knoten", i: i }); });
    folge.push({ art: "fertig" });

    const titel = box.querySelector(".fw-titel");
    const text = box.querySelector(".fw-text");
    const zaehler = box.querySelector(".fw-zaehler");
    const regler = box.querySelector(".fw-regler");
    const zurueck = box.querySelector(".fw-zurueck");
    const weiter = box.querySelector(".fw-weiter");
    const abspielen = box.querySelector(".fw-abspielen");
    regler.max = folge.length - 1;
    let aktuell = 0, uhr = null;

    function zeige(nr) {
      aktuell = Math.max(0, Math.min(folge.length - 1, nr));
      const s = folge[aktuell];
      regler.value = aktuell;
      zaehler.textContent = texte.schritt.replace("{i}", aktuell + 1).replace("{n}", folge.length);
      zurueck.disabled = aktuell === 0;
      weiter.disabled = aktuell === folge.length - 1;
      bild.svg.classList.toggle("mit-reaktion", s.art === "fertig" || (s.art !== "system" && !daten.lager.spaeter));
      for (const k in bild.knoten) bild.knoten[k].classList.remove("aktiv", "erledigt");
      let bekannt = {};
      if (s.art === "knoten") bekannt = bekannteBis(daten, s.i);
      if (s.art === "fertig") bekannt = bekannteBis(daten, daten.schritte.length);
      for (const name in bild.staebe) {
        let zustand = "offen";
        if (name in bekannt) zustand = s.art === "knoten" && bekannt[name] === s.i ? "neu" : "fertig";
        if (s.art === "knoten" && zustand === "offen") {
          const am = daten.schritte[s.i].alle, st = bild.staebe[name].daten;
          if (am.indexOf(st.von) >= 0 || am.indexOf(st.nach) >= 0) zustand = "offen nah";
        }
        stabZeigen(bild.staebe[name], zustand, texte);
      }
      text.innerHTML = "";
      if (s.art === "system") {
        titel.textContent = texte.system_titel;
        absatz(text, texte.system_text.replace("{k}", Object.keys(daten.knoten).length).replace("{s}", daten.staebe.length));
      } else if (s.art === "lager") {
        titel.textContent = texte.lager_titel;
        absatz(text, texte.lager_text);
        zeilen(text, daten.lager.reaktionen.map(function (r) { return r.name + " = " + zahl(r.wert) + " kN"; }), "fw-ergebnis");
      } else if (s.art === "knoten") {
        const k = daten.schritte[s.i];
        for (let j = 0; j < s.i; j++) daten.schritte[j].alle.forEach(function (n) { bild.knoten[n].classList.add("erledigt"); });
        k.alle.forEach(function (n) { bild.knoten[n].classList.add("aktiv"); });
        titel.textContent = (k.alle.length > 1 ? texte.system_loesen_titel : texte.knoten_titel).replace("{k}", k.alle.join(", "));
        if (k.alle.length > 1) absatz(text, texte.system_loesen_text);
        else if (k.neu.length === 0) absatz(text, texte.knoten_lager);
        else if (k.neu.length === 1) absatz(text, texte.knoten_eins.replace("{s}", k.neu[0]));
        else absatz(text, texte.knoten_zwei.replace("{s1}", k.neu[0]).replace("{s2}", k.neu[1]));
        zeilen(text, k.gleichungen, "fw-gleichung");
        zeilen(text, k.ergebnisse, "fw-ergebnis");
        if (k.ergebnisse.some(function (e) { return e.indexOf("Nullstab") >= 0; })) absatz(text, texte.nullstab);
      } else {
        titel.textContent = texte.fertig_titel;
        let zug = 0, druck = 0, nul = 0;
        daten.staebe.forEach(function (st) { if (st.art === "Zug") zug++; else if (st.art === "Druck") druck++; else nul++; });
        absatz(text, texte.fertig_text.replace("{z}", zug).replace("{d}", druck).replace("{n}", nul));
      }
    }

    function absatz(ziel, inhalt) { const p = document.createElement("p"); p.textContent = inhalt; ziel.appendChild(p); }
    function zeilen(ziel, liste, klasse) {
      const d = document.createElement("div"); d.className = klasse;
      liste.forEach(function (z) { const l = document.createElement("div"); l.textContent = z; d.appendChild(l); });
      ziel.appendChild(d);
    }
    function stopp() { clearInterval(uhr); uhr = null; abspielen.textContent = texte.abspielen; }

    zurueck.onclick = function () { stopp(); zeige(aktuell - 1); };
    weiter.onclick = function () { stopp(); zeige(aktuell + 1); };
    regler.oninput = function () { stopp(); zeige(parseInt(regler.value, 10)); };
    abspielen.onclick = function () {
      if (uhr) { stopp(); return; }
      if (aktuell === folge.length - 1) zeige(0);
      abspielen.textContent = texte.pause;
      uhr = setInterval(function () {
        if (aktuell >= folge.length - 1) { stopp(); return; }
        zeige(aktuell + 1);
      }, 2200);
    };
    box.onkeydown = function (e) {
      if (e.target.tagName === "INPUT") return;
      if (e.key === "ArrowRight") { stopp(); zeige(aktuell + 1); e.preventDefault(); }
      if (e.key === "ArrowLeft") { stopp(); zeige(aktuell - 1); e.preventDefault(); }
    };
    // Klick auf einen Stab: zu dem Knoten springen, an dem er berechnet wird
    for (const name in bild.staebe) {
      const springe = function () {
        const i = daten.schritte.findIndex(function (k) { return k.neu.indexOf(name) >= 0; });
        if (i >= 0) { stopp(); zeige(i + vorspann); }
      };
      bild.staebe[name].g.addEventListener("click", springe);
      bild.staebe[name].g.addEventListener("keydown", function (e) { if (e.key === "Enter") springe(); });
    }
    zeige(0);
  }

  function starteAufgabe(box) {
    // Neben der Eingabe im Rechner (data-quelle) kommen die Daten aus dem gerade berechneten Rechenweg.
    // Bei einer ungültigen Eingabe gibt es keinen Rechenweg: dann bleibt die letzte Skizze stehen.
    const quelle = box.dataset.quelle ? document.getElementById(box.dataset.quelle) : box;
    const daten = quelle && lies(quelle, "fw-daten");
    const texte = (quelle && lies(quelle, "fw-texte")) || {};
    if (!daten) return;
    const flaeche = box.querySelector(".fw-flaeche");
    flaeche.innerHTML = "";
    const bild = zeichne(box, daten, texte);
    flaeche.appendChild(bild.svg);
    for (const name in bild.staebe) {
      const st = bild.staebe[name];
      const gesucht = name === daten.markiert;
      st.g.setAttribute("class", "fw-stab " + (gesucht ? "gesucht" : "offen"));
      st.text.textContent = gesucht ? "?" : "";
      st.titel.textContent = name;
      if (!gesucht) st.g.querySelector(".fw-etikett").style.display = "none";
    }
  }

  function alleStarten() {
    document.querySelectorAll(".fw-ansicht").forEach(function (box) {
      if (box.dataset.modus === "aufgabe") starteAufgabe(box); else starteLoesung(box);
    });
  }

  alleStarten();
  // Nach der Live-Aktualisierung (static/live.js) neu zeichnen
  document.addEventListener("tm-aktualisiert", alleStarten);
})();
