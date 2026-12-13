// Projekte speichern: Eingaben eines Rechners mit Name und Ordner im Browser ablegen.
// Gespeichert wird im localStorage des Browsers (kein Konto, keine Datenbank nötig).
(function () {
  const SCHLUESSEL = "tm-projekte";

  function lade() {
    try { return JSON.parse(localStorage.getItem(SCHLUESSEL) || "[]"); }
    catch (e) { return []; }
  }
  function sichere(liste) { localStorage.setItem(SCHLUESSEL, JSON.stringify(liste)); }
  function ordnerVon(liste) {
    return Array.from(new Set(liste.map(function (p) { return p.ordner; }).filter(Boolean))).sort();
  }

  // ---------------- Auf der Themenseite: speichern ----------------
  const kasten = document.getElementById("projektspeichern");
  if (kasten) {
    const liste = document.getElementById("ordnerliste");
    ordnerVon(lade()).forEach(function (o) {
      const opt = document.createElement("option"); opt.value = o; liste.appendChild(opt);
    });
    document.getElementById("projektknopf").addEventListener("click", function () {
      const name = document.getElementById("projektname").value.trim();
      const ordner = document.getElementById("projektordner").value.trim();
      const meldung = document.getElementById("projektmeldung");
      if (!name) { meldung.textContent = kasten.dataset.leer; meldung.style.color = "var(--rot)"; return; }
      const werte = {};
      new FormData(document.getElementById("eingabeformular")).forEach(function (wert, schluessel) {
        werte[schluessel] = wert;
      });
      const projekte = lade();
      projekte.push({ id: Date.now().toString(36), name: name, ordner: ordner, thema: kasten.dataset.thema,
                      titel: kasten.dataset.titel, werte: werte, zeit: new Date().toISOString() });
      sichere(projekte);
      meldung.textContent = kasten.dataset.ok; meldung.style.color = "var(--gruen)";
    });
  }

  // ---------------- Auf der Seite „Meine Projekte“: anzeigen ----------------
  const ablage = document.getElementById("projektablage");
  if (!ablage) return;
  const T = JSON.parse(ablage.dataset.texte);

  function zeige() {
    const projekte = lade();
    ablage.innerHTML = "";
    if (!projekte.length) {
      ablage.innerHTML = '<div class="meldung info"></div>';
      ablage.firstChild.textContent = T.leer;
      return;
    }
    const gruppen = {};
    projekte.forEach(function (p) { (gruppen[p.ordner || ""] = gruppen[p.ordner || ""] || []).push(p); });
    Object.keys(gruppen).sort(function (a, b) { return (a === "") - (b === "") || a.localeCompare(b); })
      .forEach(function (ordner) {
        const block = document.createElement("section");
        block.className = "ordner";
        const kopf = document.createElement("h2");
        kopf.textContent = "📁 " + (ordner || T.ohneOrdner) + " (" + gruppen[ordner].length + ")";
        block.appendChild(kopf);
        const raster = document.createElement("div");
        raster.className = "karten";
        gruppen[ordner].sort(function (a, b) { return b.zeit.localeCompare(a.zeit); }).forEach(function (p) {
          raster.appendChild(karte(p));
        });
        block.appendChild(raster);
        ablage.appendChild(block);
      });
  }

  function karte(p) {
    const k = document.createElement("div");
    k.className = "karte hover projektkarte";
    const art = document.createElement("span"); art.className = "art"; art.textContent = T.titel[p.thema] || p.titel;
    const name = document.createElement("strong"); name.textContent = p.name;
    const zeit = document.createElement("small");
    zeit.textContent = T.gespeichert + " " + new Date(p.zeit).toLocaleString(document.documentElement.lang);
    const werte = document.createElement("p");
    werte.textContent = Object.keys(p.werte).map(function (n) { return n + " = " + p.werte[n]; }).join(" · ");
    const knoepfe = document.createElement("div");
    knoepfe.className = "projektknoepfe";
    const oeffnen = document.createElement("a");
    oeffnen.className = "knopf"; oeffnen.textContent = T.oeffnen;
    oeffnen.href = ablage.dataset.basis.replace("THEMA", encodeURIComponent(p.thema)) + "?" + new URLSearchParams(p.werte);
    knoepfe.appendChild(oeffnen);
    [[T.umbenennen, function () {
      const neu = prompt(T.neuerName, p.name); if (neu && neu.trim()) aendere(p.id, { name: neu.trim() });
    }], [T.verschieben, function () {
      const neu = prompt(T.neuerOrdner, p.ordner); if (neu !== null) aendere(p.id, { ordner: neu.trim() });
    }], [T.loeschen, function () {
      if (confirm(T.wirklich)) { sichere(lade().filter(function (x) { return x.id !== p.id; })); zeige(); }
    }]].forEach(function (paar) {
      const b = document.createElement("button");
      b.type = "button"; b.className = "knopf leise"; b.textContent = paar[0];
      b.addEventListener("click", paar[1]);
      knoepfe.appendChild(b);
    });
    [art, name, zeit, werte, knoepfe].forEach(function (el) { k.appendChild(el); });
    return k;
  }

  function aendere(id, felder) {
    sichere(lade().map(function (p) { return p.id === id ? Object.assign(p, felder) : p; }));
    zeige();
  }

  // Sicherung als Datei (zum Mitnehmen auf einen anderen Rechner)
  document.getElementById("projektexport").addEventListener("click", function () {
    const blob = new Blob([JSON.stringify(lade(), null, 2)], { type: "application/json" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob); a.download = "tm-projekte.json"; a.click();
    URL.revokeObjectURL(a.href);
  });
  document.getElementById("projektimport").addEventListener("change", function (ereignis) {
    const datei = ereignis.target.files[0];
    if (!datei) return;
    datei.text().then(function (text) {
      const neu = JSON.parse(text);
      if (!Array.isArray(neu)) throw new Error();
      const vorhanden = lade();
      const ids = new Set(vorhanden.map(function (p) { return p.id; }));
      const gueltig = neu.filter(function (p) { return p && p.id && p.name && p.thema && p.werte && !ids.has(p.id); });
      sichere(vorhanden.concat(gueltig));
      zeige();
      alert(gueltig.length + " " + T.geladen);
    }).catch(function () { alert(T.dateifehler); });
    ereignis.target.value = "";
  });

  zeige();
})();
