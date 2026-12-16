// Fenster einklappen: Jeder Bereich mit data-klappbar="name" bekommt in seiner Kopfzeile
// (Kind mit der Klasse klapp-kopf) einen kleinen Pfeil-Knopf. Eingeklappt bleibt nur die
// Kopfzeile sichtbar. Der Browser merkt sich, was zu ist (localStorage „tm-zu“).
// Zusätzlich: Knopf „Modell“ blendet das 3D-Modell im Eingabefenster aus und ein.
(function () {
  const texte = JSON.parse((document.getElementById("klapptexte") || {}).textContent || "{}");

  function lies() {
    try { return JSON.parse(localStorage.getItem("tm-zu") || "[]"); } catch (e) { return []; }
  }
  function merke(name, zu) {
    const liste = lies().filter(function (n) { return n !== name; });
    if (zu) liste.push(name);
    try { localStorage.setItem("tm-zu", JSON.stringify(liste)); } catch (e) { /* egal */ }
  }

  function setze(bereich, zu) {
    bereich.classList.toggle("zu", zu);
    const knopf = bereich.querySelector(":scope > .klapp-kopf .klapp-knopf");
    if (knopf) {
      knopf.setAttribute("aria-expanded", zu ? "false" : "true");
      knopf.title = zu ? texte.auf : texte.zu;
      knopf.setAttribute("aria-label", knopf.title);
    }
    // Das 3D-Bild neu zeichnen, wenn es wieder sichtbar wird
    if (!zu) window.dispatchEvent(new Event("resize"));
  }

  function vorbereiten() {
    const zuListe = lies();
    document.querySelectorAll("[data-klappbar]").forEach(function (bereich) {
      const kopf = bereich.querySelector(":scope > .klapp-kopf");
      if (!kopf) return;
      let knopf = kopf.querySelector(".klapp-knopf");
      if (!knopf) {
        knopf = document.createElement("button");
        knopf.type = "button";
        knopf.className = "klapp-knopf kein-druck";
        knopf.innerHTML = '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M6 9l6 6 6-6" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>';
        kopf.appendChild(knopf);
        knopf.addEventListener("click", function (e) {
          e.stopPropagation();
          const zu = !bereich.classList.contains("zu");
          setze(bereich, zu);
          merke(bereich.dataset.klappbar, zu);
        });
        // Bei einfachen Überschriften reicht ein Klick auf die Überschrift
        if (kopf.tagName === "H2") kopf.addEventListener("click", function () { knopf.click(); });
      }
      setze(bereich, zuListe.indexOf(bereich.dataset.klappbar) >= 0);
    });
  }

  // „Zum Ergebnis“ öffnet das Ergebnis, falls es eingeklappt ist
  document.addEventListener("click", function (e) {
    const link = e.target.closest('a[href="#loesung"]');
    const loesung = document.getElementById("loesung");
    if (link && loesung && loesung.classList.contains("zu")) {
      setze(loesung, false);
      merke("ergebnis", false);
    }
  });

  // 3D-Modell ein- und ausblenden
  const modellKnopf = document.getElementById("modellknopf");
  const fenster = document.querySelector(".arbeitsfenster.mit-3d");
  if (modellKnopf && fenster) {
    const zeige = function (an) {
      fenster.classList.toggle("ohne-modell", !an);
      modellKnopf.setAttribute("aria-pressed", an ? "true" : "false");
      if (an) window.dispatchEvent(new Event("resize"));
    };
    zeige(lies().indexOf("modell") < 0);
    modellKnopf.addEventListener("click", function () {
      const an = fenster.classList.contains("ohne-modell");
      zeige(an);
      merke("modell", !an);
    });
  }

  vorbereiten();
  document.addEventListener("tm-aktualisiert", vorbereiten); // Rechenweg wird neu geladen
})();
