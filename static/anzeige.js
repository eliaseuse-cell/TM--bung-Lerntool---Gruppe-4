// Schalter „Lösung zeigen / Lösung verbergen“ auf den Themenseiten.
// Verbergen: Das Ergebnis rutscht unter den Rechenweg und bleibt zu, bis man „Lösung anzeigen“
// klickt. Im Rechenweg sind die Zwischenergebnisse unscharf; ein Klick deckt eins auf.
// Formeln und eingesetzte Zahlen bleiben sichtbar.
// Die Wahl merkt sich der Browser (localStorage „tm-anzeige“).
(function () {
  const wahl = document.querySelector(".anzeige-wahl");
  if (!wahl) return;
  const alleKnopf = document.getElementById("alleaufdecken");
  // Alles, was ein Ergebnis zeigt
  const ZIELE = ".wert .z, table.ergebnis td.zahl, img.grafik, .weg .zwischen, .fw-ergebnis, .fw-etikett";

  function lies() {
    try { return localStorage.getItem("tm-anzeige") === "ueben" ? "ueben" : "sofort"; } catch (e) { return "sofort"; }
  }

  // Das Verdecken selbst macht die CSS-Datei (body[data-anzeige="ueben"]). Hier wird nur zurückgesetzt:
  // neue Ergebnisse (z. B. nach der Live-Rechnung) sind wieder verdeckt.
  function markiere() {
    document.body.classList.remove("alles-offen");
    document.querySelectorAll(".aufgedeckt").forEach(function (el) { el.classList.remove("aufgedeckt"); });
  }

  function setze(modus) {
    document.body.dataset.anzeige = modus;
    wahl.querySelectorAll("button").forEach(function (b) {
      const aktiv = b.dataset.anzeige === modus;
      b.classList.toggle("aktiv", aktiv);
      b.setAttribute("aria-pressed", aktiv ? "true" : "false");
    });
    try { localStorage.setItem("tm-anzeige", modus); } catch (e) {}
  }

  wahl.addEventListener("click", function (e) {
    const b = e.target.closest("button");
    if (!b) return;
    markiere();
    setze(b.dataset.anzeige);
  });
  alleKnopf.addEventListener("click", function () {
    document.body.classList.add("alles-offen");
    document.getElementById("loesung").scrollIntoView({ block: "start" });
  });

  // Klick auf ein verdecktes Ergebnis deckt es auf (vor allen anderen Klick-Aktionen)
  document.addEventListener("click", function (e) {
    if (document.body.dataset.anzeige !== "ueben" || document.body.classList.contains("alles-offen")) return;
    const el = e.target.closest(ZIELE);
    if (el && !el.classList.contains("aufgedeckt")) {
      el.classList.add("aufgedeckt");
      e.preventDefault();
      e.stopPropagation();
    }
  }, true);

  markiere();
  setze(lies());
  document.addEventListener("tm-aktualisiert", markiere);
})();
