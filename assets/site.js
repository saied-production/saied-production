(function () {
  var WA_NUMBER = "4915209607425";
  var MAIL = "umransaied@gmail.com";

  // Showreel: Ton an/aus, reduzierte Bewegung respektieren
  var hero = document.getElementById("heroVideo");
  var snd = document.getElementById("sndBtn");
  if (hero && snd) {
    snd.addEventListener("click", function () {
      hero.muted = !hero.muted;
      if (!hero.muted && hero.paused) hero.play();
      snd.textContent = hero.muted ? "🔊 Ton an" : "🔇 Ton aus";
      snd.setAttribute("aria-pressed", String(!hero.muted));
    });
    if (window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches) {
      hero.removeAttribute("autoplay"); hero.pause(); hero.controls = true; snd.hidden = true;
    }
  }

  // Mobiles Menü nach Klick schließen
  var menu = document.querySelector(".menu");
  if (menu) {
    menu.addEventListener("click", function (e) { if (e.target.tagName === "A") menu.removeAttribute("open"); });
    document.addEventListener("click", function (e) { if (!menu.contains(e.target)) menu.removeAttribute("open"); });
  }

  // Fester WhatsApp-Button: erscheint nach dem Hero, verschwindet im Kontaktbereich
  var fab = document.getElementById("fab");
  var top = document.getElementById("top");
  var contact = document.getElementById("kontakt");
  if (fab && top && contact && "IntersectionObserver" in window) {
    var heroVisible = true, contactVisible = false;
    var update = function () { fab.classList.toggle("show", !heroVisible && !contactVisible); };
    new IntersectionObserver(function (en) { heroVisible = en[0].isIntersecting; update(); }).observe(top);
    new IntersectionObserver(function (en) { contactVisible = en[0].isIntersecting; update(); }, { threshold: 0.15 }).observe(contact);
  } else if (fab) { fab.classList.add("show"); }

  // Video-Dialog für Arbeitsproben mit eigener Videodatei
  var dlg = document.getElementById("vdlg");
  var dv = document.getElementById("dlgVideo");
  var heroWasPlaying = false;
  if (dlg && dv) {
    var closeIt = function () { dv.pause(); if (dlg.close) dlg.close(); else dlg.removeAttribute("open"); };
    document.querySelectorAll("[data-video]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        if (hero && !hero.paused) { heroWasPlaying = true; hero.pause(); }
        var src = btn.getAttribute("data-video");
        if (dv.getAttribute("src") !== src) { dv.poster = btn.getAttribute("data-poster") || ""; dv.src = src; }
        dlg.setAttribute("aria-label", btn.getAttribute("data-title") || "Video");
        if (dlg.showModal) dlg.showModal(); else dlg.setAttribute("open", "");
        var p = dv.play(); if (p && p.catch) p.catch(function () {});
      });
    });
    dlg.querySelector(".x").addEventListener("click", closeIt);
    dlg.addEventListener("click", function (e) { if (e.target === dlg) closeIt(); });
    dlg.addEventListener("close", function () {
      dv.pause();
      if (hero && heroWasPlaying) { heroWasPlaying = false; var p = hero.play(); if (p && p.catch) p.catch(function () {}); }
    });
  }

  // Anfrage-Formular: bereitet Nachricht in WhatsApp oder E-Mail vor (keine Speicherung auf dem Server)
  var form = document.getElementById("anfrage");
  if (form) {
    var err = document.getElementById("f-err");
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var via = (e.submitter && e.submitter.value) || "wa";
      var v = function (n) { return (form.elements[n].value || "").trim(); };
      if (!v("name")) { err.textContent = "Bitte geben Sie Ihren Namen an."; form.elements.name.focus(); return; }
      err.textContent = "";
      var lines = ["Hallo Umran,", "", "ich interessiere mich für ein kostenloses Erstgespräch.", ""];
      lines.push("Name: " + v("name"));
      if (v("firma")) lines.push("Betrieb/Marke: " + v("firma"));
      if (v("branche")) lines.push("Branche: " + v("branche"));
      if (v("ziel")) lines.push("Ziel: " + v("ziel"));
      var text = lines.join("\n");
      if (via === "mail") {
        location.href = "mailto:" + MAIL + "?subject=" + encodeURIComponent("Anfrage Erstgespräch" + (v("firma") ? " – " + v("firma") : "")) + "&body=" + encodeURIComponent(text);
      } else {
        window.open("https://wa.me/" + WA_NUMBER + "?text=" + encodeURIComponent(text), "_blank", "noopener");
      }
    });
  }
})();
