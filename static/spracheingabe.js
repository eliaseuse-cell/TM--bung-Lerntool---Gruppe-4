// Spracheingabe für die Suchleiste oben.
// Nutzt die Spracherkennung des Browsers (Web Speech API). Die gibt es in Chrome und Edge,
// nicht in Firefox. Wo sie fehlt, bleibt der Mikrofon-Knopf einfach versteckt.
(function () {
  const Erkennung = window.SpeechRecognition || window.webkitSpeechRecognition;
  const knopf = document.getElementById("mikroknopf");
  if (!Erkennung || !knopf) return;
  const formular = knopf.closest("form");
  const feld = formular.querySelector("input[name=q]");
  const platzhalter = feld.placeholder;
  knopf.hidden = false;

  let erkennung = null;

  function fertig(meldung) {
    knopf.classList.remove("hoert");
    erkennung = null;
    if (meldung) {
      feld.value = "";
      feld.placeholder = meldung;
      setTimeout(function () { feld.placeholder = platzhalter; }, 4000);
    } else if (feld.placeholder === knopf.dataset.hoert) {
      feld.placeholder = platzhalter;
    }
  }

  knopf.addEventListener("click", function () {
    if (erkennung) { erkennung.stop(); return; } // zweiter Klick beendet das Zuhören
    erkennung = new Erkennung();
    erkennung.lang = document.documentElement.lang === "en" ? "en-US" : "de-DE";
    erkennung.interimResults = true; // Text erscheint schon beim Sprechen
    erkennung.maxAlternatives = 1;
    knopf.classList.add("hoert");
    feld.value = "";
    feld.placeholder = knopf.dataset.hoert;

    erkennung.onresult = function (ereignis) {
      let text = "";
      for (let i = 0; i < ereignis.results.length; i++) text += ereignis.results[i][0].transcript;
      feld.value = text.replace(/[.!?]+$/, "").trim();
      const letztes = ereignis.results[ereignis.results.length - 1];
      if (letztes.isFinal && feld.value) {
        fertig();
        formular.submit(); // gleich suchen
      }
    };
    erkennung.onerror = function (ereignis) {
      const gesperrt = ereignis.error === "not-allowed" || ereignis.error === "service-not-allowed";
      fertig(gesperrt ? knopf.dataset.verboten : knopf.dataset.fehler);
    };
    erkennung.onend = function () { if (erkennung) fertig(); };
    erkennung.start();
  });
})();
