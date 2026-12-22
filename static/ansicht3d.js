// 3D-Ansicht für Balken (Kragträger, Einfeldträger) mit Lagern und Lasten.
// Eigene kleine Darstellung auf einem <canvas>, ohne fremde Bibliothek: läuft auch offline.
// Bedienung: ziehen = drehen, Mausrad = zoomen, Rechtsklick/Shift + ziehen = verschieben,
// Klick auf ein Teil = markieren und erklären, Doppelklick = Ansicht zurücksetzen.
(function () {
  "use strict";
  const behaelter = document.querySelectorAll(".ansicht3d");
  if (!behaelter.length) return;

  // ---------------- Vektoren ----------------
  const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
  const add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
  const mul = (a, s) => [a[0] * s, a[1] * s, a[2] * s];
  const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  const norm = (a) => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };

  // ---------------- Farben ----------------
  function cssFarbe(name, ersatz) {
    const v = getComputedStyle(document.documentElement).getPropertyValue(name).trim();
    return v || ersatz;
  }
  function rgb(farbe) {
    const c = document.createElement("canvas").getContext("2d");
    c.fillStyle = farbe;
    const h = c.fillStyle; // immer #rrggbb oder rgba(...)
    if (h[0] === "#") return [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)];
    const m = h.match(/[\d.]+/g) || [128, 128, 128];
    return [+m[0], +m[1], +m[2]];
  }
  const farbtext = (c, a) => a === undefined ? `rgb(${c[0] | 0},${c[1] | 0},${c[2] | 0})` : `rgba(${c[0] | 0},${c[1] | 0},${c[2] | 0},${a})`;
  const mische = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];

  function palette() {
    const dunkel = document.documentElement.getAttribute("data-thema") === "dunkel";
    return {
      dunkel: dunkel,
      hinter: rgb(cssFarbe("--flaeche", "#fff")),
      text: rgb(cssFarbe("--text", "#1b2232")),
      linie: rgb(cssFarbe("--linie", "#e3e8ef")),
      grau: rgb(cssFarbe("--grau", "#687386")),
      blau: rgb(cssFarbe("--blau", "#1f5fa8")),
      rot: rgb(cssFarbe("--rot", "#d64545")),
      orange: rgb(cssFarbe("--orange", "#ee8a10")),
      lila: rgb(cssFarbe("--lila", "#7a55d6")),
      lager: dunkel ? [120, 132, 150] : [150, 160, 175],
      markiert: [245, 194, 66],
    };
  }

  // ---------------- Modell aus Flächen, Linien und Beschriftungen ----------------
  function Modell() { this.flaechen = []; this.linien = []; this.texte = []; }
  Modell.prototype.flaeche = function (pkte, farbe, id, alpha) { this.flaechen.push({ p: pkte, f: farbe, id: id, a: alpha }); };
  Modell.prototype.linie = function (a, b, farbe, id, breite) { this.linien.push({ p: [a, b], f: farbe, id: id, b: breite || 1.5 }); };
  Modell.prototype.text = function (p, s, farbe, id) { this.texte.push({ p: p, s: s, f: farbe, id: id }); };

  function quader(m, x0, x1, y0, y1, z0, z1, farbe, id, alpha) {
    const P = (x, y, z) => [x, y, z];
    const ecken = [P(x0, y0, z0), P(x1, y0, z0), P(x1, y1, z0), P(x0, y1, z0), P(x0, y0, z1), P(x1, y0, z1), P(x1, y1, z1), P(x0, y1, z1)];
    [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [3, 2, 6, 7], [0, 3, 7, 4], [1, 2, 6, 5]].forEach(function (s) {
      m.flaeche(s.map((i) => ecken[i]), farbe, id, alpha);
    });
  }

  // Zylinder (n-eckig) von a nach b
  function basis(achse) {
    const hilf = Math.abs(achse[1]) < 0.9 ? [0, 1, 0] : [1, 0, 0];
    const u = norm(cross(achse, hilf));
    return [u, cross(achse, u)];
  }
  function ring(mitte, achse, r, n) {
    const [u, v] = basis(achse);
    const pkte = [];
    for (let i = 0; i < n; i++) {
      const w = (i / n) * Math.PI * 2;
      pkte.push(add(mitte, add(mul(u, Math.cos(w) * r), mul(v, Math.sin(w) * r))));
    }
    return pkte;
  }
  function zylinder(m, a, b, r, farbe, id, n) {
    n = n || 10;
    const achse = norm(sub(b, a));
    const ra = ring(a, achse, r, n), rb = ring(b, achse, r, n);
    for (let i = 0; i < n; i++) {
      const j = (i + 1) % n;
      m.flaeche([ra[i], ra[j], rb[j], rb[i]], farbe, id);
    }
    m.flaeche(ra, farbe, id);
    m.flaeche(rb, farbe, id);
  }
  function kegel(m, basisMitte, spitze, r, farbe, id, n) {
    n = n || 12;
    const achse = norm(sub(spitze, basisMitte));
    const rr = ring(basisMitte, achse, r, n);
    for (let i = 0; i < n; i++) m.flaeche([rr[i], rr[(i + 1) % n], spitze], farbe, id);
    m.flaeche(rr, farbe, id);
  }
  function pfeil(m, von, nach, r, farbe, id) {
    const laenge = Math.hypot(...sub(nach, von));
    const richtung = norm(sub(nach, von));
    const kopf = Math.min(laenge * 0.35, r * 5);
    const ansatz = sub(nach, mul(richtung, kopf));
    zylinder(m, von, ansatz, r, farbe, id, 8);
    kegel(m, ansatz, nach, r * 2.4, farbe, id, 12);
  }
  // Drehpfeil in der x-y-Ebene (für Momente); drehsinn +1 = gegen den Uhrzeiger (von vorne gesehen)
  function drehpfeil(m, mitte, radius, r, drehsinn, farbe, id) {
    const start = -0.35 * Math.PI, sweep = 1.45 * Math.PI, schritte = 22;
    const punkt = (w) => [mitte[0] + Math.cos(w) * radius, mitte[1] + Math.sin(w) * radius, mitte[2]];
    const winkel = [];
    for (let i = 0; i <= schritte; i++) winkel.push(start + (sweep * i) / schritte);
    if (drehsinn < 0) winkel.reverse();
    for (let i = 0; i < schritte - 2; i++) zylinder(m, punkt(winkel[i]), punkt(winkel[i + 1]), r, farbe, id, 7);
    const basisP = punkt(winkel[schritte - 2]);
    const spitzeP = punkt(winkel[schritte]);
    kegel(m, basisP, spitzeP, r * 2.6, farbe, id, 12);
  }

  // ---------------- Szene aus den Werten ----------------
  function zahl(v, sprache) {
    return Number(v).toLocaleString(sprache === "en" ? "en" : "de-DE", { maximumFractionDigits: 2 });
  }

  function baueSzene(b, sicht, pal, sprache) {
    const m = new Modell();
    const L = Math.max(b.L, 0.5);
    const H = 0.075 * L, B = Math.min(Math.max(H * (b.breiteZuHoehe || 0.7), 0.03 * L), 0.16 * L);
    const oben = H / 2, abstand = 0.03 * L;

    // Boden-Raster für das räumliche Gefühl
    const yBoden = -0.24 * L;
    const raster = mische(pal.hinter, pal.text, pal.dunkel ? 0.12 : 0.08);
    for (let i = -2; i <= 12; i++) {
      const x = -0.2 * L + (i * 1.4 * L) / 10;
      m.linie([x, yBoden, -0.45 * L], [x, yBoden, 0.45 * L], raster, null, 1);
    }
    for (let k = -4; k <= 4; k++) {
      const z = (k * 0.45 * L) / 4;
      m.linie([-0.48 * L, yBoden, z], [1.32 * L, yBoden, z], raster, null, 1);
    }

    // Träger
    quader(m, 0, L, -H / 2, H / 2, -B / 2, B / 2, pal.blau, "traeger");

    // Lager
    if (sicht.lager) {
      if (b.system === "krag") {
        const d = 0.05 * L, hw = 0.2 * L, tw = 0.16 * L;
        quader(m, -d, 0, -hw, hw, -tw, tw, pal.lager, "einspannung");
        for (let i = 0; i <= 8; i++) {
          const y = -hw + (i * 2 * hw) / 8;
          [-tw, tw].forEach(function (z) {
            m.linie([-d, y, z], [-d - 0.04 * L, y - 0.04 * L, z], pal.grau, "einspannung", 1.3);
          });
        }
      } else {
        lagerDreieck(m, 0, false);
        lagerDreieck(m, L, true);
      }
    }
    function lagerDreieck(m, x, los) {
      const id = los ? "loslager" : "festlager";
      const yo = -H / 2, h = 0.09 * L, w = 0.055 * L, t = 0.09 * L;
      const yu = yo - h;
      const v1 = [x, yo, -t], v2 = [x - w, yu, -t], v3 = [x + w, yu, -t];
      const h1 = [x, yo, t], h2 = [x - w, yu, t], h3 = [x + w, yu, t];
      m.flaeche([v1, v2, v3], pal.lager, id);
      m.flaeche([h1, h2, h3], pal.lager, id);
      m.flaeche([v1, v2, h2, h1], pal.lager, id);
      m.flaeche([v1, v3, h3, h1], pal.lager, id);
      m.flaeche([v2, v3, h3, h2], pal.lager, id);
      let yPlatte = yu;
      if (los) {
        const rr = 0.012 * L;
        [-0.6, 0, 0.6].forEach(function (f) {
          zylinder(m, [x + f * w, yu - rr, -t], [x + f * w, yu - rr, t], rr, pal.lager, id, 10);
        });
        yPlatte = yu - 2 * rr;
      }
      quader(m, x - 1.4 * w, x + 1.4 * w, yPlatte - 0.012 * L, yPlatte, -t * 1.2, t * 1.2, pal.lager, id);
      for (let i = 0; i <= 6; i++) {
        const xx = x - 1.4 * w + (i * 2.8 * w) / 6;
        m.linie([xx, yPlatte - 0.012 * L, t * 1.2], [xx - 0.03 * L, yPlatte - 0.045 * L, t * 1.2], pal.grau, id, 1.2);
      }
    }

    // Einzellast F: nach unten wirkend über dem Träger, nach oben wirkend darunter.
    // Der Pfeil zeigt immer auf den Träger.
    const F = b.lasten.F;
    if (F && F.wert && sicht.F) {
      const x = Math.min(Math.max(F.x, 0), L);
      const text = (F.name || "F") + " = " + zahl(Math.abs(F.wert), sprache) + " kN";
      if (F.wert > 0) {
        const len = 0.3 * L, spitze = [x, oben + abstand * 0.3, 0], ende = [x, oben + abstand * 0.3 + len, 0];
        pfeil(m, ende, spitze, 0.011 * L, pal.rot, "F");
        m.text([x, oben + len + 0.07 * L, 0], text, pal.rot, "F");
      } else {
        const len = 0.15 * L, spitze = [x, -oben - abstand * 0.3, 0], ende = [x, -oben - abstand * 0.3 - len, 0];
        pfeil(m, ende, spitze, 0.011 * L, pal.rot, "F");
        m.text([x, -oben - len - 0.04 * L, 0], text, pal.rot, "F");
      }
    }

    // Streckenlast q: genauso, nach oben wirkend unter dem Träger
    const q = b.lasten.q;
    if (q && (q.wert || q.wert2) && sicht.q) {
      const x1 = Math.max(0, Math.min(q.x1, L)), x2 = Math.max(0, Math.min(q.x2, L));
      if (x2 > x1) {
        const q1 = q.wert, q2 = q.wert2 === undefined ? q1 : q.wert2; // Trapezlast: q1 bei x1, q2 bei x2
        const groesste = Math.max(Math.abs(q1), Math.abs(q2));
        const nachUnten = q1 + q2 >= 0, tz = 0.09 * L;
        const len = nachUnten ? 0.17 * L : 0.12 * L;
        const y0 = nachUnten ? oben + abstand * 0.3 : -oben - abstand * 0.3; // Pfeilspitzen am Träger
        const y1 = nachUnten ? y0 + len : y0 - len;                          // Pfeilenden an der Lastplatte
        const anzahl = Math.max(2, Math.round(((x2 - x1) / L) * 12));
        for (let i = 0; i <= anzahl; i++) {
          const x = x1 + ((x2 - x1) * i) / anzahl;
          const anteil = (q1 + ((q2 - q1) * i) / anzahl) / groesste * (nachUnten ? 1 : -1); // Pfeillänge ~ Last
          if (anteil < 0.12) continue;
          [-tz, tz].forEach(function (z) { pfeil(m, [x, y0 + (y1 - y0) * anteil, z], [x, y0, z], 0.005 * L, pal.orange, "q"); });
        }
        const d = 0.012 * L;
        if (q1 !== q2) {
          // schräge Oberkante der Trapezlast
          const hoehe = function (wert) { return y0 + (y1 - y0) * Math.max(0, wert / groesste * (nachUnten ? 1 : -1)); };
          const o1 = hoehe(q1), o2 = hoehe(q2), b1 = tz * 1.25;
          m.flaeche([[x1, o1, -b1], [x2, o2, -b1], [x2, o2, b1], [x1, o1, b1]], pal.orange, "q", 0.55);
        } else if (nachUnten) quader(m, x1, x2, y1, y1 + d, -tz * 1.25, tz * 1.25, pal.orange, "q", 0.55);
        else quader(m, x1, x2, y1 - d, y1, -tz * 1.25, tz * 1.25, pal.orange, "q", 0.55);
        m.text([(x1 + x2) / 2, nachUnten ? y1 + 0.07 * L : y1 - 0.04 * L, 0],
          "q = " + zahl(Math.abs(q1), sprache) + (q1 !== q2 ? " … " + zahl(Math.abs(q2), sprache) : "") + " kN/m", pal.orange, "q");
      }
    }

    // Einzelmoment M0
    const M = b.lasten.M;
    if (M && M.wert && sicht.M) {
      const x = Math.min(Math.max(M.x, 0), L);
      drehpfeil(m, [x, 0, B / 2 + 0.02 * L], 0.1 * L, 0.008 * L, M.wert > 0 ? 1 : -1, pal.lila, "M");
      m.text([x + 0.02 * L, -0.17 * L, B / 2 + 0.02 * L], "M0 = " + zahl(Math.abs(M.wert), sprache) + " kNm", pal.lila, "M");
    }

    // Maße
    if (sicht.masse) {
      const y = yBoden + 0.001, z = 0.22 * L, f = pal.grau;
      m.linie([0, y, z], [L, y, z], f, "traeger", 1.5);
      m.linie([0, y, z - 0.03 * L], [0, y, z + 0.03 * L], f, "traeger", 1.5);
      m.linie([L, y, z - 0.03 * L], [L, y, z + 0.03 * L], f, "traeger", 1.5);
      m.linie([0, y, z], [0, -H / 2, B / 2], mische(f, pal.hinter, 0.5), null, 1);
      m.linie([L, y, z], [L, -H / 2, B / 2], mische(f, pal.hinter, 0.5), null, 1);
      m.text([L / 2, y, z + 0.06 * L], "L = " + zahl(L, sprache) + " m", pal.text, "traeger");
    }
    if (b.beta || (F && F.phi && F.phi !== 90)) neige(m, b, L);
    return m;
  }

  // Geneigter Träger und schräge Einzellast: Die waagerecht gebaute Szene wird Teil für Teil gedreht oder verschoben.
  function neige(m, b, L) {
    const beta = ((b.beta || 0) * Math.PI) / 180, F = b.lasten.F, q = b.lasten.q;
    const dreheUm = function (p, x0, winkel) { // um den Punkt x0 auf der Achse
      const dx = p[0] - x0, c = Math.cos(winkel), s = Math.sin(winkel);
      return [dx * c - p[1] * s, dx * s + p[1] * c, p[2]];
    };
    const verschiebe = function (p, x) { return [p[0] + x * Math.cos(beta), p[1] + x * Math.sin(beta), p[2]]; };
    const neu = function (p, id) {
      if (id === "festlager") return p;                                          // Lager stehen immer aufrecht
      if (id === "loslager") return verschiebe([p[0] - L, p[1], p[2]], L);
      if (id === "F" && F) return verschiebe(dreheUm(p, F.x, ((F.phi || 90) - 90) * Math.PI / 180), F.x);
      if (id === "q" && q && q.senkrecht) return [p[0] * Math.cos(beta), p[1] + p[0] * Math.sin(beta), p[2]]; // Pfeile bleiben senkrecht
      return dreheUm(p, 0, beta);
    };
    const boden = function (id, p) { return id === null && Math.abs(p[1] + 0.24 * L) < 1e-6 * L; }; // Bodenraster bleibt liegen
    m.flaechen.forEach(function (f) { f.p = f.p.map(function (p) { return neu(p, f.id); }); });
    m.linien.forEach(function (l) {
      if (boden(l.id, l.p[0]) && boden(l.id, l.p[1])) return;
      l.p = l.p.map(function (p) { return neu(p, l.id); });
    });
    m.texte.forEach(function (t) { t.p = neu(t.p, t.id); });
  }

  // ---------------- Werte je Thema ----------------
  function lies(w, k, ersatz) {
    const v = parseFloat(String(w[k] === undefined ? ersatz : w[k]).replace(",", "."));
    return isFinite(v) ? v : ersatz;
  }
  function beschreibung(thema, w) {
    if (thema === "biegung") {
      const L = lies(w, "L", 4);
      const lasten = {};
      const erweitert = w.umfang === "erweitert", geneigt = erweitert && w.system !== "krag";
      if (w.lastfall !== "einzellast") {
        lasten.q = { wert: lies(w, "q", 0), wert2: erweitert ? lies(w, "q2", 0) : undefined, x1: 0, x2: L,
                     senkrecht: w.bezug !== "quer" };
      }
      if (w.lastfall !== "strecke") lasten.F = { wert: lies(w, "F", 0), x: lies(w, "a", L / 2), phi: geneigt ? lies(w, "phi", 90) : 90 };
      return { beta: geneigt ? Math.min(Math.max(lies(w, "beta", 0), 0), 80) : 0,
                system: w.system === "krag" ? "krag" : "einfeld", L: L, lasten: lasten,
               breiteZuHoehe: lies(w, "b", 10) / Math.max(lies(w, "h", 20), 0.1) };
    }
    // Kragträger
    return {
      system: "krag", L: lies(w, "L", 4),
      lasten: {
        F: { wert: lies(w, "F", 0), x: lies(w, "a", 0) },
        q: { wert: lies(w, "q", 0), wert2: w.umfang === "erweitert" ? lies(w, "q2", 0) : undefined, x1: lies(w, "x1", 0), x2: lies(w, "x2", 0) },
        M: { wert: lies(w, "M0", 0), x: lies(w, "xm", 0) },
      },
    };
  }

  // ---------------- Eine Ansicht ----------------
  function Ansicht(el) {
    const self = this;
    this.el = el;
    this.thema = el.dataset.thema;
    this.sprache = document.documentElement.getAttribute("lang") || "de";
    this.texte = JSON.parse(el.querySelector(".ansicht3d-texte").textContent);
    this.canvas = el.querySelector("canvas");
    this.ctx = this.canvas.getContext("2d");
    this.info = el.querySelector(".ansicht3d-info");
    this.sicht = { F: true, q: true, M: true, lager: true, masse: true };
    this.auswahl = null;
    this.ueber = null;
    this.standard();
    this.formular = el.dataset.quelle ? document.getElementById(el.dataset.quelle) : null;
    this.festeWerte = el.dataset.werte ? JSON.parse(el.dataset.werte) : null;
    this.baueLeiste();
    this.aktualisiereWerte();

    if (this.formular) {
      this.formular.addEventListener("input", function () { self.aktualisiereWerte(); });
      this.formular.addEventListener("change", function () { self.aktualisiereWerte(); });
    }
    new MutationObserver(function () { self.neuBauen(); }).observe(document.documentElement, { attributes: true, attributeFilter: ["data-thema"] });
    if (window.ResizeObserver) new ResizeObserver(function () { self.zeichne(); }).observe(this.canvas);
    window.addEventListener("resize", function () { self.zeichne(); });
    this.bedienung();
    // kurze Einflug-Animation von vorne in die Schrägansicht (nicht bei "weniger Bewegung")
    if (!window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
      this.kamera.yaw = 0.0; this.kamera.pitch = 0.05;
      this.fliege(this.zielKamera("schraeg"), 900);
    }
  }

  Ansicht.prototype.zielKamera = function (art) {
    const L = this.b ? Math.max(this.b.L, 0.5) : 4;
    const h = this.b ? this.b.hoehe || 0 : 0; // Höhe des oberen Endes beim geneigten Träger
    const ziel = [L * 0.45, 0.03 * L + h / 2, 0.04 * L];
    const weit = 1 + (0.5 * h) / L;
    if (art === "vorne") return { yaw: 0, pitch: 0.02, dist: 1.45 * L * weit, ziel: ziel };
    if (art === "oben") return { yaw: 0, pitch: 1.45, dist: 1.5 * L * weit, ziel: ziel };
    return { yaw: -0.6, pitch: 0.38, dist: 1.42 * L * weit, ziel: ziel };
  };
  Ansicht.prototype.standard = function () {
    this.kamera = this.zielKamera("schraeg");
  };
  Ansicht.prototype.fliege = function (ziel, dauer) {
    const self = this, start = Object.assign({}, this.kamera), t0 = performance.now();
    start.ziel = this.kamera.ziel.slice();
    cancelAnimationFrame(this.flug);
    const schritt = function (t) {
      let s = Math.min((t - t0) / dauer, 1);
      s = s < 0.5 ? 2 * s * s : 1 - Math.pow(-2 * s + 2, 2) / 2;
      self.kamera.yaw = start.yaw + (ziel.yaw - start.yaw) * s;
      self.kamera.pitch = start.pitch + (ziel.pitch - start.pitch) * s;
      self.kamera.dist = start.dist + (ziel.dist - start.dist) * s;
      self.kamera.ziel = start.ziel.map((v, i) => v + (ziel.ziel[i] - v) * s);
      self.zeichne();
      if (s < 1) self.flug = requestAnimationFrame(schritt);
    };
    this.flug = requestAnimationFrame(schritt);
  };

  Ansicht.prototype.baueLeiste = function () {
    const self = this, T = this.texte;
    const leiste = this.el.querySelector(".ansicht3d-leiste");
    const ansichten = document.createElement("div");
    ansichten.className = "ansicht3d-gruppe";
    [["schraeg", T.schraeg], ["vorne", T.vorne], ["oben", T.oben]].forEach(function (a) {
      const k = document.createElement("button");
      k.type = "button"; k.className = "chip"; k.textContent = a[1];
      k.addEventListener("click", function () { self.fliege(self.zielKamera(a[0]), 600); });
      ansichten.append(k);
    });
    const schalter = document.createElement("div");
    schalter.className = "ansicht3d-gruppe";
    this.schalter = {};
    [["F", T.F, "rot"], ["q", T.q, "orange"], ["M", T.M, "lila"], ["lager", T.lager, "grau"], ["masse", T.masse, "grau"]].forEach(function (s) {
      const lab = document.createElement("label");
      lab.className = "chip schalter-chip";
      lab.style.setProperty("--c", "var(--" + s[2] + ")");
      const cb = document.createElement("input");
      cb.type = "checkbox"; cb.checked = true;
      cb.addEventListener("change", function () {
        self.sicht[s[0]] = cb.checked;
        if (!cb.checked && self.auswahl && self.gehoertZu(self.auswahl) === s[0]) self.waehle(null);
        self.neuBauen();
      });
      lab.append(cb, document.createTextNode(" " + s[1]));
      self.schalter[s[0]] = lab;
      schalter.append(lab);
    });
    leiste.append(ansichten, schalter);
  };
  Ansicht.prototype.gehoertZu = function (id) {
    if (id === "einspannung" || id === "festlager" || id === "loslager") return "lager";
    return id;
  };

  Ansicht.prototype.aktualisiereWerte = function () {
    let w = this.festeWerte;
    if (!w && this.formular) {
      w = {};
      new FormData(this.formular).forEach(function (v, k) { w[k] = v; });
    }
    const alteLaenge = this.b ? Math.max(this.b.L, 0.5) : null;
    const alteHoehe = this.b ? this.b.hoehe || 0 : 0;
    this.b = beschreibung(this.thema, w || {});
    this.b.L = Math.max(this.b.L, 0.5);
    this.b.hoehe = this.b.L * Math.sin(((this.b.beta || 0) * Math.PI) / 180);
    if (alteLaenge) {
      // Neue Trägerlänge: Kamera im gleichen Verhältnis mitnehmen, damit alles im Bild bleibt
      const f = Math.max(this.b.L, 0.5) / alteLaenge;
      this.kamera.dist *= f;
      this.kamera.ziel = mul(this.kamera.ziel, f);
      // Neue Neigung: Blickpunkt auf die Mitte des Trägers heben oder senken
      this.kamera.ziel[1] += (this.b.hoehe || 0) / 2 - (alteHoehe * f) / 2;
      this.kamera.dist *= (1 + 0.5 * (this.b.hoehe || 0) / this.b.L) / (1 + 0.5 * (alteHoehe * f) / this.b.L);
    }
    // Schalter nur für vorhandene Lasten zeigen
    const l = this.b.lasten;
    const da = { F: l.F && l.F.wert, q: l.q && (l.q.wert || l.q.wert2) && l.q.x2 > l.q.x1, M: l.M && l.M.wert, lager: true, masse: true };
    for (const k in this.schalter) this.schalter[k].hidden = !da[k];
    if (this.auswahl && !da[this.gehoertZu(this.auswahl)] && this.auswahl !== "traeger") this.waehle(null);
    else this.zeigeInfo();
    this.neuBauen();
  };

  Ansicht.prototype.neuBauen = function () {
    this.pal = palette();
    this.modell = baueSzene(this.b, this.sicht, this.pal, this.sprache);
    this.zeichne();
  };

  // ---------------- Kamera und Zeichnen ----------------
  Ansicht.prototype.kameraBasis = function () {
    const k = this.kamera;
    const pos = add(k.ziel, mul([Math.cos(k.pitch) * Math.sin(k.yaw), Math.sin(k.pitch), Math.cos(k.pitch) * Math.cos(k.yaw)], k.dist));
    const vor = norm(sub(k.ziel, pos));
    const rechts = norm(cross(vor, [0, 1, 0]));
    const hoch = cross(rechts, vor);
    return { pos: pos, vor: vor, rechts: rechts, hoch: hoch };
  };

  Ansicht.prototype.zeichne = function () {
    if (!this.modell) return;
    const c = this.canvas, ctx = this.ctx, pal = this.pal;
    const dpr = window.devicePixelRatio || 1;
    const bw = c.clientWidth, bh = c.clientHeight;
    if (!bw || !bh) return;
    if (c.width !== Math.round(bw * dpr) || c.height !== Math.round(bh * dpr)) {
      c.width = Math.round(bw * dpr); c.height = Math.round(bh * dpr);
    }
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, bw, bh);
    ctx.fillStyle = farbtext(pal.hinter);
    ctx.fillRect(0, 0, bw, bh);

    const kb = this.kameraBasis();
    // Brennweite nach der Höhe; bei schmaler Fläche nach der Breite, damit der Träger ganz hineinpasst
    const brenn = Math.min(bh, bw / 1.6) / (2 * Math.tan((40 * Math.PI) / 360));
    const licht = norm([0.35, 0.85, 0.55]);
    const proj = function (p) {
      const d = sub(p, kb.pos);
      const z = dot(d, kb.vor);
      if (z < 0.01) return null;
      return [bw / 2 + (dot(d, kb.rechts) * brenn) / z, bh / 2 - (dot(d, kb.hoch) * brenn) / z, z];
    };

    const teile = [];
    const sel = this.auswahl, hov = this.ueber;
    this.modell.flaechen.forEach(function (f) {
      const pp = f.p.map(proj);
      if (pp.some((p) => !p)) return;
      let n = norm(cross(sub(f.p[1], f.p[0]), sub(f.p[2], f.p[0])));
      const zurKamera = norm(sub(kb.pos, f.p[0]));
      if (dot(n, zurKamera) < 0) n = mul(n, -1);
      const hell = 0.58 + 0.42 * Math.max(0, dot(n, licht));
      let farbe = mul(f.f, hell);
      if (f.id && f.id === sel) farbe = mische(farbe, pal.markiert, 0.55);
      else if (f.id && f.id === hov) farbe = mische(farbe, [255, 255, 255], 0.22);
      const tiefe = pp.reduce((s, p) => s + p[2], 0) / pp.length;
      teile.push({ art: "f", pp: pp, farbe: farbe, a: f.a, id: f.id, tiefe: tiefe });
    });
    this.modell.linien.forEach(function (l) {
      const pp = l.p.map(proj);
      if (pp.some((p) => !p)) return;
      let farbe = l.f;
      if (l.id && l.id === sel) farbe = pal.markiert;
      teile.push({ art: "l", pp: pp, farbe: farbe, id: l.id, b: l.b, tiefe: (pp[0][2] + pp[1][2]) / 2 + (l.id ? 0 : 1e6) });
    });
    teile.sort((a, b) => b.tiefe - a.tiefe);
    const gedimmt = sel ? 0.45 : 1;

    teile.forEach(function (t) {
      const ausgewaehlt = t.id && t.id === sel;
      ctx.globalAlpha = (t.a || 1) * (sel && !ausgewaehlt && t.id && t.id !== "traeger" ? gedimmt : 1);
      ctx.beginPath();
      ctx.moveTo(t.pp[0][0], t.pp[0][1]);
      for (let i = 1; i < t.pp.length; i++) ctx.lineTo(t.pp[i][0], t.pp[i][1]);
      if (t.art === "f") {
        ctx.closePath();
        ctx.fillStyle = farbtext(t.farbe);
        ctx.fill();
        ctx.strokeStyle = farbtext(t.farbe);
        ctx.lineWidth = 0.7;
        ctx.stroke();
      } else {
        ctx.strokeStyle = farbtext(t.farbe);
        ctx.lineWidth = ausgewaehlt ? t.b + 1 : t.b;
        ctx.stroke();
      }
    });
    ctx.globalAlpha = 1;
    this.teile = teile;

    // Umriss des markierten Teils, damit es klar hervorsticht
    if (sel) {
      ctx.save();
      ctx.shadowColor = farbtext(pal.markiert, 0.9);
      ctx.shadowBlur = 12;
      ctx.strokeStyle = farbtext(pal.markiert);
      ctx.lineWidth = 1.2;
      teile.forEach(function (t) {
        if (t.id !== sel || t.art !== "f") return;
        ctx.beginPath();
        ctx.moveTo(t.pp[0][0], t.pp[0][1]);
        for (let i = 1; i < t.pp.length; i++) ctx.lineTo(t.pp[i][0], t.pp[i][1]);
        ctx.closePath();
        ctx.stroke();
      });
      ctx.restore();
    }

    // Beschriftungen
    const schilder = [];
    ctx.font = "600 13px 'Segoe UI', system-ui, sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    this.modell.texte.forEach(function (t) {
      const p = proj(t.p);
      if (!p) return;
      const w = ctx.measureText(t.s).width + 14, h = 22;
      const x = p[0] - w / 2, y = p[1] - h / 2;
      const markiert = t.id && t.id === sel;
      ctx.globalAlpha = sel && !markiert && t.id !== "traeger" ? 0.55 : 1;
      ctx.fillStyle = farbtext(markiert ? pal.markiert : pal.hinter, markiert ? 1 : 0.88);
      ctx.strokeStyle = farbtext(t.f);
      ctx.lineWidth = 1.2;
      ctx.beginPath();
      if (ctx.roundRect) ctx.roundRect(x, y, w, h, 11); else ctx.rect(x, y, w, h);
      ctx.fill(); ctx.stroke();
      ctx.fillStyle = markiert ? "#1b2232" : farbtext(t.f);
      ctx.fillText(t.s, p[0], p[1] + 0.5);
      schilder.push({ x: x, y: y, w: w, h: h, id: t.id });
    });
    ctx.globalAlpha = 1;
    this.schilder = schilder;
  };

  // ---------------- Anklicken ----------------
  function imPolygon(x, y, pp) {
    let drin = false;
    for (let i = 0, j = pp.length - 1; i < pp.length; j = i++) {
      const xi = pp[i][0], yi = pp[i][1], xj = pp[j][0], yj = pp[j][1];
      if ((yi > y) !== (yj > y) && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi) drin = !drin;
    }
    return drin;
  }
  Ansicht.prototype.treffer = function (x, y) {
    for (const s of this.schilder || []) {
      if (s.id && x >= s.x && x <= s.x + s.w && y >= s.y && y <= s.y + s.h) return s.id;
    }
    const teile = this.teile || [];
    for (let i = teile.length - 1; i >= 0; i--) {
      const t = teile[i];
      if (!t.id || t.art !== "f") continue;
      if (imPolygon(x, y, t.pp)) return t.id;
    }
    return null;
  };

  Ansicht.prototype.waehle = function (id) {
    this.auswahl = id;
    this.zeigeInfo();
    this.zeichne();
  };

  Ansicht.prototype.zeigeInfo = function () {
    const T = this.texte, b = this.b, s = this.sprache, id = this.auswahl;
    const z = (v) => zahl(Math.abs(v), s);
    let text = T.hinweis;
    const q = b.lasten.q, q2 = q && q.wert2 !== undefined ? q.wert2 : q && q.wert;
    if (id === "traeger") text = T.i_traeger.replace("{L}", z(b.L));
    else if (id === "einspannung") text = T.i_einspannung;
    else if (id === "festlager") text = T.i_festlager;
    else if (id === "loslager") text = T.i_loslager;
    else if (id === "F") text = T.i_F.replace("{wert}", z(b.lasten.F.wert)).replace("{x}", z(b.lasten.F.x))
      .replace("{richtung}", b.lasten.F.wert > 0 ? T.unten : T.oben_r);
    else if (id === "q") text = T.i_q.replace("{wert}", z(b.lasten.q.wert) + (q2 !== b.lasten.q.wert ? " … " + z(q2) : "")).replace("{x1}", z(b.lasten.q.x1))
      .replace("{x2}", z(b.lasten.q.x2)).replace("{richtung}", b.lasten.q.wert + q2 > 0 ? T.unten : T.oben_r)
      .replace("{R}", z((b.lasten.q.wert + q2) / 2 * (b.lasten.q.x2 - b.lasten.q.x1)));
    else if (id === "M") text = T.i_M.replace("{wert}", z(b.lasten.M.wert)).replace("{x}", z(b.lasten.M.x))
      .replace("{drehsinn}", b.lasten.M.wert > 0 ? T.links : T.rechts);
    this.info.textContent = text;
    this.info.classList.toggle("aktiv", !!id);
  };

  // ---------------- Maus und Touch ----------------
  Ansicht.prototype.bedienung = function () {
    const self = this, c = this.canvas;
    let zug = null, bewegt = false;
    const pos = (e) => { const r = c.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; };

    c.addEventListener("contextmenu", (e) => e.preventDefault());
    c.addEventListener("pointerdown", function (e) {
      cancelAnimationFrame(self.flug);
      zug = { x: e.clientX, y: e.clientY, verschieben: e.button === 2 || e.shiftKey };
      bewegt = false;
      c.setPointerCapture(e.pointerId);
      c.classList.add("zieht");
    });
    c.addEventListener("pointermove", function (e) {
      if (zug) {
        const dx = e.clientX - zug.x, dy = e.clientY - zug.y;
        if (Math.abs(dx) + Math.abs(dy) > 3) bewegt = true;
        zug.x = e.clientX; zug.y = e.clientY;
        const k = self.kamera;
        if (zug.verschieben) {
          const kb = self.kameraBasis(), f = k.dist / c.clientHeight;
          k.ziel = add(k.ziel, add(mul(kb.rechts, -dx * f), mul(kb.hoch, dy * f)));
        } else {
          k.yaw -= dx * 0.008;
          k.pitch = Math.max(-0.2, Math.min(1.5, k.pitch + dy * 0.006));
        }
        self.zeichne();
        return;
      }
      const p = pos(e), id = self.treffer(p[0], p[1]);
      if (id !== self.ueber) { self.ueber = id; c.style.cursor = id ? "pointer" : "grab"; self.zeichne(); }
    });
    const ende = function (e) {
      if (!zug) return;
      zug = null;
      c.classList.remove("zieht");
      if (!bewegt && e.type === "pointerup") {
        const p = pos(e), id = self.treffer(p[0], p[1]);
        self.waehle(id === self.auswahl ? null : id);
      }
    };
    c.addEventListener("pointerup", ende);
    c.addEventListener("pointercancel", ende);
    c.addEventListener("pointerleave", function () { if (self.ueber) { self.ueber = null; self.zeichne(); } });
    c.addEventListener("wheel", function (e) {
      e.preventDefault();
      const L = Math.max(self.b.L, 0.5);
      self.kamera.dist = Math.max(0.5 * L, Math.min(4 * L, self.kamera.dist * Math.exp(e.deltaY * 0.0012)));
      self.zeichne();
    }, { passive: false });
    c.addEventListener("dblclick", function () { self.fliege(self.zielKamera("schraeg"), 600); });
    // Tastatur: Pfeiltasten drehen, +/- zoomen
    c.addEventListener("keydown", function (e) {
      const k = self.kamera, L = Math.max(self.b.L, 0.5);
      if (e.key === "ArrowLeft") k.yaw += 0.12;
      else if (e.key === "ArrowRight") k.yaw -= 0.12;
      else if (e.key === "ArrowUp") k.pitch = Math.min(1.5, k.pitch + 0.1);
      else if (e.key === "ArrowDown") k.pitch = Math.max(-0.2, k.pitch - 0.1);
      else if (e.key === "+") k.dist = Math.max(0.5 * L, k.dist * 0.9);
      else if (e.key === "-") k.dist = Math.min(4 * L, k.dist * 1.1);
      else return;
      e.preventDefault();
      self.zeichne();
    });
  };

  // Ansicht erst bauen, wenn der Bereich aufgeklappt ist
  behaelter.forEach(function (el) {
    const klappe = el.closest("details");
    let fertig = false;
    const start = function () { if (!fertig && (!klappe || klappe.open)) { fertig = true; el.ansicht = new Ansicht(el); } };
    if (klappe) {
      klappe.addEventListener("toggle", function () {
        try { localStorage.setItem("tm-3d-offen", klappe.open ? "1" : "0"); } catch (e) { /* egal */ }
        start();
        if (el.ansicht) el.ansicht.zeichne();
      });
      let offen = null;
      try { offen = localStorage.getItem("tm-3d-offen"); } catch (e) { /* egal */ }
      if (offen === "0") klappe.open = false;
    }
    start();
  });
})();
