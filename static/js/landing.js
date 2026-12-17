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

  // "Where we've been": on wide screens the section pins and scrolling down moves the cards
  // sideways. Without JavaScript, on phones, with reduced motion, or when the cards don't fit the
  // window's height, it stays an ordinary swipeable row.
  $$("[data-showcase]").forEach(function (section) {
    var pin = section.querySelector("[data-showcase-pin]");
    var track = section.querySelector("[data-showcase-track]");
    var bar = section.querySelector("[data-showcase-bar]");
    if (!pin || !track || !window.matchMedia) { return; }
    var wide = window.matchMedia("(min-width: 768px)");
    var still = window.matchMedia("(prefers-reduced-motion: reduce)");
    var distance = 0;
    var queued = false;

    function headerHeight() { return parseFloat(window.getComputedStyle(pin).top) || 0; }
    function move() {
      queued = false;
      if (!distance) { return; }
      var done = Math.min(Math.max(headerHeight() - section.getBoundingClientRect().top, 0), distance);
      track.style.transform = "translate3d(" + -done + "px,0,0)";
      if (bar) { bar.style.transform = "scaleX(" + done / distance + ")"; }
    }
    function measure() {
      section.classList.remove("is-pinned");
      section.style.height = "";
      track.style.transform = "";
      distance = 0;
      if (!wide.matches || still.matches) { return; }
      section.classList.add("is-pinned");
      var content = 0;
      $$(":scope > *", pin).forEach(function (el) {
        var style = window.getComputedStyle(el);
        content += el.offsetHeight + parseFloat(style.marginTop) + parseFloat(style.marginBottom);
      });
      var travel = track.scrollWidth - pin.clientWidth;
      if (travel < 1 || content > pin.clientHeight) { section.classList.remove("is-pinned"); return; }
      distance = travel;
      track.scrollLeft = 0;
      section.style.height = pin.offsetHeight + distance + "px";
      move();
    }
    window.addEventListener("scroll", function () {
      if (distance && !queued) { queued = true; window.requestAnimationFrame(move); }
    }, { passive: true });
    window.addEventListener("resize", measure);
    window.addEventListener("load", measure);
    [wide, still].forEach(function (query) {
      if (query.addEventListener) { query.addEventListener("change", measure); }
    });
    if (document.fonts && document.fonts.ready) { document.fonts.ready.then(measure); }
    // A link reached with the keyboard is scrolled into view by moving the page.
    track.addEventListener("focusin", function (e) {
      var card = e.target.closest(".show-card");
      if (!distance || !card) { return; }
      pin.scrollLeft = 0;
      var start = section.getBoundingClientRect().top + window.scrollY - headerHeight();
      var x = card.offsetLeft - parseFloat(window.getComputedStyle(track).paddingLeft);
      window.scrollTo(0, start + Math.min(Math.max(x, 0), distance));
    });
    measure();
  });

  var faqs = $$("[data-faq] details");
  faqs.forEach(function (d) {
    d.addEventListener("toggle", function () {
      if (d.open) { faqs.forEach(function (o) { if (o !== d) { o.open = false; } }); }
    });
  });
})();
