// Live-Aktualisierung und Schieberegler für die Themenseiten.
// Ohne JavaScript funktioniert die Seite weiter über den Knopf „Berechnen“.
(function () {
  const formular = document.getElementById("eingabeformular");
  if (!formular) return;
  const ergebnis = document.getElementById("ergebnisbereich");
  const rechenweg = document.getElementById("rechenwegbereich");
  const status = document.getElementById("livestatus");
  let zeitgeber = null;
  let anfrageNr = 0;
  let vomNutzer = false; // erst eigene Eingaben zählen als Lernen, nicht das bloße Öffnen der Seite

  // Gefüllter Teil des Schiebereglers (--p in Prozent, gezeichnet in style.css)
  function fuelle(regler) {
    const von = parseFloat(regler.min), bis = parseFloat(regler.max);
    regler.style.setProperty("--p", (100 * (regler.value - von)) / (bis - von) + "%");
  }

  // Schieberegler → Textfeld (mit Komma, wie in Deutschland üblich)
  formular.querySelectorAll("input.regler").forEach(function (regler) {
    const feld = document.getElementById(regler.dataset.fuer);
    fuelle(regler);
    regler.addEventListener("input", function () {
      feld.value = String(regler.value).replace(".", ",");
      fuelle(regler);
      planeBerechnung();
    });
    // Textfeld → Schieberegler
    feld.addEventListener("input", function () {
      const zahl = parseFloat(feld.value.replace(",", "."));
      if (!isNaN(zahl)) regler.value = zahl;
      fuelle(regler);
    });
  });

  formular.querySelectorAll("input:not(.regler), select, textarea").forEach(function (el) {
    el.addEventListener("input", planeBerechnung);
    el.addEventListener("change", planeBerechnung);
  });

  // Zügig eintragen: Beim Hineingehen ist der alte Wert markiert, Enter springt ins nächste Feld.
  // Im letzten Feld rechnet Enter wie gewohnt.
  const felder = Array.from(formular.querySelectorAll("input:not(.regler), select, textarea"));
  felder.forEach(function (el, i) {
    if (el.tagName !== "INPUT") return;
    el.addEventListener("focus", function () { el.select(); });
    el.addEventListener("keydown", function (e) {
      const naechstes = felder.slice(i + 1).find(function (f) { return !f.closest("[hidden]"); });
      if (e.key !== "Enter" || !naechstes) return;
      e.preventDefault();
      naechstes.focus();
    });
  });

  // Felder, die nur bei bestimmten Auswahlen gelten (data-nur, siehe "nur" in EINGABEN), ein- und ausblenden
  function zeigeFelder() {
    formular.querySelectorAll("[data-nur]").forEach(function (zeile) {
      const nur = JSON.parse(zeile.dataset.nur);
      zeile.hidden = !Object.keys(nur).every(function (name) {
        return nur[name].indexOf(formular.elements[name].value) >= 0;
      });
    });
  }
  formular.addEventListener("change", zeigeFelder);
  zeigeFelder();

  function planeBerechnung() {
    vomNutzer = true;
    clearTimeout(zeitgeber);
    status.textContent = status.dataset.laedt;
    status.classList.add("laedt");
    zeitgeber = setTimeout(berechne, 300);
  }

  function berechne() {
    const nr = ++anfrageNr;
    ergebnis.classList.add("laedt");
    fetch(window.location.pathname, {
      method: "POST",
      body: new FormData(formular),
      headers: { "X-Live": "1" },
    })
      .then(function (antwort) { return antwort.json(); })
      .then(function (daten) {
        if (nr !== anfrageNr) return; // eine neuere Anfrage ist schon unterwegs
        ergebnis.innerHTML = daten.ergebnis;
        rechenweg.innerHTML = daten.rechenweg;
        formular.querySelectorAll("input:not(.regler), textarea").forEach(function (el) {
          el.classList.toggle("falsch", daten.fehlerfelder.indexOf(el.name) >= 0);
        });
        ergebnis.classList.remove("laedt");
        status.classList.remove("laedt");
        document.dispatchEvent(new Event("tm-aktualisiert")); // z. B. Fachwerk-Schritte neu zeichnen
        const falsch = daten.fehlerfelder.length > 0 || ergebnis.querySelector(".meldung.fehler") !== null;
        status.textContent = falsch ? status.dataset.falsch : status.dataset.ok;
        status.style.color = falsch ? "var(--rot)" : "";
        if (!falsch && vomNutzer && window.TMLernstand && formular.dataset.thema) {
          window.TMLernstand.rechnerBenutzt(formular.dataset.thema);
          vomNutzer = false;
        }
      })
      .catch(function () {
        ergebnis.classList.remove("laedt");
        status.textContent = status.dataset.fehler;
      });
  }

  // Beim ersten Öffnen gleich rechnen, wenn noch kein Ergebnis da ist
  if (!ergebnis.querySelector(".werte, .meldung")) berechne();
})();
