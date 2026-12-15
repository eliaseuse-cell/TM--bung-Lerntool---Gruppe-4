// Lernstand: Tag-/Dunkelmodus, Lern-Serie (Tage am Stück) und Fortschritt pro Thema.
// Alles wird nur in diesem Browser gespeichert (localStorage), ein Konto ist nicht nötig.
(function () {
  "use strict";

  // ---------------- Tag- und Dunkelmodus ----------------
  const html = document.documentElement;
  const schalter = document.getElementById("themaschalter");
  const texte = JSON.parse((document.getElementById("lerntexte") || {}).textContent || "{}");
  const links = JSON.parse((document.getElementById("lernlinks") || {}).textContent || "{}");

  function beschrifteSchalter() {
    if (!schalter) return;
    const dunkel = html.getAttribute("data-thema") === "dunkel";
    const text = dunkel ? texte.hell : texte.dunkel;
    schalter.title = text;
    schalter.setAttribute("aria-label", text);
  }
  if (schalter) {
    schalter.addEventListener("click", function () {
      const neu = html.getAttribute("data-thema") === "dunkel" ? "hell" : "dunkel";
      html.setAttribute("data-thema", neu);
      try { localStorage.setItem("tm-thema", neu); } catch (e) { /* privates Fenster */ }
      beschrifteSchalter();
    });
    beschrifteSchalter();
  }

  // ---------------- Speicher ----------------
  const SCHLUESSEL = "tm-lernstand";

  function datum(tageZurueck) {
    const d = new Date();
    d.setDate(d.getDate() - tageZurueck);
    return d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0");
  }

  function lade() {
    let stand;
    try { stand = JSON.parse(localStorage.getItem(SCHLUESSEL) || "null"); } catch (e) { stand = null; }
    if (!stand || typeof stand !== "object") stand = {};
    stand.tage = Array.isArray(stand.tage) ? stand.tage : [];
    stand.themen = stand.themen && typeof stand.themen === "object" ? stand.themen : {};
    stand.rekord = stand.rekord || 0;
    // alte Tages-Serie aus früheren Versionen übernehmen
    try {
      const alt = JSON.parse(localStorage.getItem("tm-serie") || "null");
      if (alt && alt.letzter && alt.tage > 0 && stand.tage.length === 0) {
        const letzter = new Date(alt.letzter + "T12:00:00");
        for (let i = 0; i < Math.min(alt.tage, 365); i++) {
          const d = new Date(letzter); d.setDate(d.getDate() - i);
          stand.tage.push(d.toISOString().slice(0, 10));
        }
      }
      localStorage.removeItem("tm-serie");
    } catch (e) { /* egal */ }
    return stand;
  }

  function speichere(stand) {
    stand.tage = Array.from(new Set(stand.tage)).sort().slice(-400);
    try { localStorage.setItem(SCHLUESSEL, JSON.stringify(stand)); } catch (e) { /* voll oder gesperrt */ }
  }

  function thema(stand, kurz) {
    const t = stand.themen[kurz] || {};
    t.leicht = t.leicht || 0; t.mittel = t.mittel || 0; t.schwer = t.schwer || 0;
    t.rechnerTage = Array.isArray(t.rechnerTage) ? t.rechnerTage : [];
    stand.themen[kurz] = t;
    return t;
  }

  function serie(stand) {
    const tage = new Set(stand.tage);
    const heute = tage.has(datum(0));
    let start = heute ? 0 : (tage.has(datum(1)) ? 1 : -1);
    let laenge = 0;
    if (start >= 0) while (tage.has(datum(start + laenge))) laenge++;
    return { laenge: laenge, heute: heute, jeGelernt: stand.tage.length > 0 };
  }

  // ---------------- Fortschritt in Prozent ----------------
  // Mit Übungsmodus: richtig gelöste Aufgaben zählen je nach Stufe (leicht 1, mittel 2, schwer 3 Punkte,
  // je Stufe höchstens 5 Aufgaben) plus bis zu 3 Tage, an denen der Rechner benutzt wurde. 33 Punkte = 100 %.
  // Ohne Übungsmodus: 5 Tage mit dem Rechner gearbeitet = 100 %.
  function prozent(stand, kurz, mitUebung) {
    const t = thema(stand, kurz);
    if (!mitUebung) return Math.round(100 * Math.min(t.rechnerTage.length, 5) / 5);
    const punkte = Math.min(t.rechnerTage.length, 3) + Math.min(t.leicht, 5) * 1 +
                   Math.min(t.mittel, 5) * 2 + Math.min(t.schwer, 5) * 3;
    return Math.round(100 * punkte / 33);
  }

  function stufe(p) {
    const s = texte.stufen || ["", "", "", "", "", ""];
    if (p <= 0) return s[0];
    if (p < 30) return s[1];
    if (p < 60) return s[2];
    if (p < 90) return s[3];
    if (p < 100) return s[4];
    return s[5];
  }

  function tageText(n) {
    return n + " " + (n === 1 ? texte.tag : texte.tage);
  }

  // ---------------- Lernen eintragen ----------------
  function lerntag(stand) {
    const vorher = serie(stand);
    stand.tage.push(datum(0));
    const nachher = serie(stand);
    stand.rekord = Math.max(stand.rekord, nachher.laenge);
    if (!vorher.heute) feiere(nachher.laenge);
  }

  const api = {
    rechnerBenutzt: function (kurz) {
      const stand = lade();
      const t = thema(stand, kurz);
      if (t.rechnerTage.indexOf(datum(0)) < 0) t.rechnerTage.push(datum(0));
      t.rechnerTage = t.rechnerTage.slice(-60);
      lerntag(stand);
      speichere(stand);
      zeigeAlles();
    },
    uebungGeloest: function (kurz, niveau) {
      const stand = lade();
      const t = thema(stand, kurz);
      if (niveau in t) t[niveau] += 1;
      lerntag(stand);
      speichere(stand);
      zeigeAlles();
    },
    geuebt: function () {
      const stand = lade();
      lerntag(stand);
      speichere(stand);
      zeigeAlles();
    },
  };
  window.TMLernstand = api;

  // ---------------- Anzeigen ----------------
  function feiere(laenge) {
    const toast = document.getElementById("toast");
    if (!toast || !texte.feier) return;
    toast.textContent = "🔥 " + texte.feier.replace("{n}", tageText(laenge));
    toast.hidden = false;
    toast.classList.remove("weg");
    setTimeout(function () { toast.classList.add("weg"); }, 3500);
    setTimeout(function () { toast.hidden = true; }, 4100);
  }

  function zeigeKopf(stand) {
    const el = document.getElementById("serieanzeige");
    if (!el) return;
    const s = serie(stand);
    el.hidden = false;
    el.textContent = "🔥 " + s.laenge;
    el.classList.toggle("aus", s.laenge === 0);
    el.classList.toggle("gefaehrdet", s.laenge > 0 && !s.heute);
    el.classList.toggle("erledigt", s.heute);
    el.title = texte.serie_titel + " · " + (s.heute ? texte.heute_ok : texte.heute_offen);
  }

  function zeigeErinnerung(stand) {
    const box = document.getElementById("erinnerung");
    if (!box) return;
    // In den Rechen- und Übungsseiten keine Erinnerung: dort soll man sich konzentrieren können.
    const fokus = document.body.getAttribute("data-fokus") === "1";
    const s = serie(stand);
    let weg = false;
    try { weg = sessionStorage.getItem("tm-erinnerung-weg") === datum(0); } catch (e) { /* egal */ }
    if (fokus || s.heute || weg) { box.hidden = true; return; }
    let text;
    if (s.laenge > 0) text = texte.offen.replace("{n}", tageText(s.laenge));
    else if (s.jeGelernt) text = texte.zurueck;
    else text = texte.start;
    box.innerHTML = "";
    const flamme = document.createElement("span");
    flamme.className = "flamme";
    flamme.textContent = "🔥";
    const p = document.createElement("p");
    p.textContent = text;
    const los = document.createElement("a");
    los.className = "knopf akzent";
    los.href = links.ueben || "/";
    los.textContent = texte.jetzt;
    const spaeter = document.createElement("button");
    spaeter.type = "button";
    spaeter.className = "knopf leise";
    spaeter.textContent = texte.spaeter;
    spaeter.addEventListener("click", function () {
      try { sessionStorage.setItem("tm-erinnerung-weg", datum(0)); } catch (e) { /* egal */ }
      box.hidden = true;
    });
    box.append(flamme, p, los, spaeter);
    box.classList.toggle("dringend", s.laenge > 0);
    box.hidden = false;
  }

  function zeigeBalken(stand) {
    document.querySelectorAll(".lernbalken[data-thema]").forEach(function (el) {
      const p = prozent(stand, el.dataset.thema, el.dataset.uebung === "1");
      el.innerHTML = "";
      const kopf = document.createElement("div");
      kopf.className = "lernbalken-kopf";
      const name = document.createElement("span");
      name.textContent = stufe(p);
      const zahl = document.createElement("strong");
      zahl.textContent = p + " %";
      kopf.append(name, zahl);
      const spur = document.createElement("div");
      spur.className = "lernbalken-spur";
      const fuell = document.createElement("div");
      fuell.style.width = p + "%";
      spur.append(fuell);
      el.append(kopf, spur);
      el.classList.toggle("meister", p >= 100);
      el.title = stufe(p) + ": " + p + " %";
    });
  }

  function zeigeLernstand(stand) {
    const box = document.getElementById("lernstand");
    if (!box) return;
    const s = serie(stand);
    box.querySelector("[data-feld=zahl]").textContent = s.laenge;
    box.querySelector("[data-feld=einheit]").textContent = (s.laenge === 1 ? texte.tag : texte.tage) + " " + texte.in_folge;
    box.querySelector("[data-feld=status]").textContent = s.heute ? texte.heute_ok : texte.heute_offen;
    box.querySelector("[data-feld=rekord]").textContent = texte.rekord + ": " + tageText(Math.max(stand.rekord, s.laenge));
    box.classList.toggle("heute", s.heute);
    // die letzten 7 Tage als Punkte
    const woche = box.querySelector("[data-feld=woche]");
    woche.innerHTML = "";
    const tage = new Set(stand.tage);
    const sprache = html.getAttribute("lang") || "de";
    for (let i = 6; i >= 0; i--) {
      const d = new Date(); d.setDate(d.getDate() - i);
      const punkt = document.createElement("span");
      punkt.className = "tagpunkt" + (tage.has(datum(i)) ? " gelernt" : "") + (i === 0 ? " heute" : "");
      punkt.textContent = d.toLocaleDateString(sprache, { weekday: "short" }).replace(".", "").slice(0, 2);
      woche.append(punkt);
    }
    // Gesamtfortschritt = Mittel aller Themen auf der Seite
    const balken = Array.from(document.querySelectorAll(".lernbalken[data-thema]"));
    const werte = balken.map(function (el) { return prozent(stand, el.dataset.thema, el.dataset.uebung === "1"); });
    const gesamt = werte.length ? Math.round(werte.reduce(function (a, b) { return a + b; }, 0) / werte.length) : 0;
    const ring = box.querySelector("[data-feld=ring]");
    ring.style.setProperty("--p", gesamt);
    box.querySelector("[data-feld=gesamt]").textContent = gesamt + " %";
    box.querySelector("[data-feld=gesamtstufe]").textContent = stufe(gesamt);
  }

  function zeigeAlles() {
    const stand = lade();
    zeigeKopf(stand);
    zeigeErinnerung(stand);
    zeigeBalken(stand);
    zeigeLernstand(stand);
  }

  // Übungsseite: Ergebnis der letzten Antwort eintragen (vom Server markiert)
  const gezaehlt = document.querySelector("[data-gezaehlt]");
  if (gezaehlt) {
    api.uebungGeloest(gezaehlt.dataset.thema, gezaehlt.dataset.gezaehlt);
  } else if (document.querySelector("[data-geuebt]")) {
    api.geuebt();
  } else {
    zeigeAlles();
  }
})();
