/* Landing page: the stage tabs, the first-response check tabs and "one FAQ open at a time".
   Every panel is already in the page (server-rendered, translated); this only shows one at a time.
   No inline script and no HTML written from strings (CSP-safe). Without JavaScript, only the first panel shows, so the
   page still reads (the other panels are `hidden` until a tab is chosen). */
(function () {
  "use strict";
  var $$ = function (sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); };

  $$("[data-tabs]").forEach(function (group) {
    var tabs = $$("[data-tab]", group);
    var panels = $$("[data-panel]", group);
    var links = $$(".stage-link", group);
    function select(index) {
      tabs.forEach(function (tab, j) {
        tab.setAttribute("aria-selected", String(j === index));
        tab.tabIndex = j === index ? 0 : -1;
        tab.classList.toggle("is-done", tab.classList.contains("stage") && j < index);
      });
      panels.forEach(function (panel, j) { panel.hidden = j !== index; });
      links.forEach(function (link, j) { link.classList.toggle("is-lit", j < index); });
    }
    tabs.forEach(function (tab, index) {
      tab.addEventListener("click", function () { select(index); });
      tab.addEventListener("keydown", function (e) {
        var step = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[e.key];
        var target = null;
        if (step) { target = (index + step + tabs.length) % tabs.length; }
        else if (e.key === "Home") { target = 0; }
        else if (e.key === "End") { target = tabs.length - 1; }
        if (target === null) { return; }
        e.preventDefault();
        select(target);
        tabs[target].focus();
      });
    });
  });

  // Learners so far: count up once from 0, slowing at the end. The real number is already in
  // the page, so without JavaScript, or with reduced motion, it simply shows.
  $$("[data-count-to]").forEach(function (el) {
    var target = parseInt(el.getAttribute("data-count-to"), 10);
    var still = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (!target || still || !window.requestAnimationFrame) { return; }
    var duration = 1600;
    var start = null;
    el.style.display = "inline-block";
    el.style.minWidth = el.offsetWidth + "px";  // no jump in width while the digits change
    function frame(now) {
      if (start === null) { start = now; }
      var t = Math.min((now - start) / duration, 1);
      var eased = 1 - Math.pow(1 - t, 3);
      el.textContent = Math.round(target * eased) + "+";
      if (t < 1) { window.requestAnimationFrame(frame); }
    }
    el.textContent = "0+";
    window.requestAnimationFrame(frame);
  });

  var faqs = $$("[data-faq] details");
  faqs.forEach(function (d) {
    d.addEventListener("toggle", function () {
      if (d.open) { faqs.forEach(function (o) { if (o !== d) { o.open = false; } }); }
    });
  });
})();
