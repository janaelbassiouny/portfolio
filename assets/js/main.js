/* Page behavior: motion preference, optional introduction, scroll reveal,
   and switching figures on only while they are on screen.
   The page is complete without this file. */
(function () {
  "use strict";

  var root = document.documentElement;
  var params = new URLSearchParams(window.location.search);
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)");

  var store = {
    get: function (key) { try { return window.sessionStorage.getItem(key); } catch (e) { return null; } },
    set: function (key, value) { try { window.sessionStorage.setItem(key, value); } catch (e) { /* private mode */ } }
  };

  /* ---- motion preference: system setting first, then the visitor's choice */
  function wantsMotion() {
    if (params.get("motion") === "0") { return false; }
    var saved = store.get("je-motion");
    if (saved === "on") { return true; }
    if (saved === "off") { return false; }
    return !reduce.matches;
  }

  var motion = wantsMotion();
  var watchers = [];
  var toggle = document.getElementById("motion-toggle");

  function applyMotion() {
    root.classList.toggle("motion", motion);
    if (toggle) {
      toggle.setAttribute("aria-pressed", String(motion));
      toggle.textContent = motion ? "Motion on" : "Motion off";
    }
    watchers.forEach(function (fn) { fn(motion); });
  }

  window.JE = {
    motion: function () { return motion; },
    onMotion: function (fn) { watchers.push(fn); }
  };

  if (toggle) {
    toggle.hidden = false;
    toggle.addEventListener("click", function () {
      motion = !motion;
      store.set("je-motion", motion ? "on" : "off");
      applyMotion();
    });
  }
  reduce.addEventListener("change", function () {
    if (!store.get("je-motion")) { motion = !reduce.matches; applyMotion(); }
  });
  applyMotion();

  /* ---- optional introduction: short, skippable, once per session */
  var intro = document.getElementById("intro");
  var introTimer = null;

  function endIntro() {
    if (!intro || intro.dataset.done) { return; }
    intro.dataset.done = "1";
    window.clearTimeout(introTimer);
    intro.classList.add("out");
    store.set("je-intro", "1");
    ["keydown", "wheel", "touchmove"].forEach(function (type) { window.removeEventListener(type, onIntroInput); });
    if (intro.contains(document.activeElement)) { document.activeElement.blur(); }
    window.setTimeout(function () { intro.hidden = true; }, 700);
  }
  function onIntroInput(event) {
    if (event.type === "keydown" && ["Escape", "Enter", " ", "Tab", "ArrowDown", "PageDown"].indexOf(event.key) === -1) { return; }
    endIntro();
  }

  if (intro && motion && params.get("intro") !== "0" && !store.get("je-intro") && !window.location.hash) {
    intro.hidden = false;
    introTimer = window.setTimeout(endIntro, 2900);
    intro.addEventListener("click", endIntro);
    ["keydown", "wheel", "touchmove"].forEach(function (type) {
      window.addEventListener(type, onIntroInput, { passive: true });
    });
    var skip = document.getElementById("intro-skip");
    if (skip) { skip.focus({ preventScroll: true }); }
  }

  /* ---- scroll reveal and on-screen figures */
  var reveals = Array.prototype.slice.call(document.querySelectorAll(".reveal"));
  var figures = Array.prototype.slice.call(document.querySelectorAll("[data-live]"));

  if ("IntersectionObserver" in window) {
    var revealer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) { entry.target.classList.add("in"); revealer.unobserve(entry.target); }
      });
    }, { rootMargin: "0px 0px -6% 0px", threshold: 0 });
    reveals.forEach(function (el) { revealer.observe(el); });

    var live = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) { entry.target.classList.toggle("live", entry.isIntersecting); });
    }, { rootMargin: "0px", threshold: 0.12 });
    figures.forEach(function (el) { live.observe(el); });
  } else {
    reveals.forEach(function (el) { el.classList.add("in"); });
    figures.forEach(function (el) { el.classList.add("live"); });
  }
  /* Anything already scrolled past is shown at once, so a fast jump never leaves content hidden. */
  var passTimer = null;
  function showPassed() {
    reveals.forEach(function (el) {
      if (!el.classList.contains("in") && el.getBoundingClientRect().bottom < window.innerHeight) { el.classList.add("in"); }
    });
  }
  window.addEventListener("scroll", function () {
    if (passTimer) { return; }
    passTimer = window.setTimeout(function () { passTimer = null; showPassed(); }, 200);
  }, { passive: true });

  /* A link that points at a section (for example from a resume) should land on it even after fonts settle. */
  if (window.location.hash.length > 1) {
    var touched = false;
    ["wheel", "touchstart", "keydown", "mousedown"].forEach(function (type) {
      window.addEventListener(type, function () { touched = true; }, { passive: true, once: true });
    });
    var realign = function () {
      var target = null;
      try { target = document.getElementById(decodeURIComponent(window.location.hash.slice(1))); } catch (e) { target = null; }
      if (target && !touched) {
        root.style.scrollBehavior = "auto";
        target.scrollIntoView();
        root.style.scrollBehavior = "";
        showPassed();
      }
    };
    window.addEventListener("load", function () {
      realign();
      if (document.fonts && document.fonts.ready) { document.fonts.ready.then(realign); }
    });
  }

  window.addEventListener("beforeprint", function () {
    reveals.forEach(function (el) { el.classList.add("in"); });
  });

  /* ---- wide diagrams scroll sideways on small screens: make them focusable and say so */
  var scrollers = Array.prototype.slice.call(document.querySelectorAll(".scroll-x"));
  function syncScrollers() {
    scrollers.forEach(function (box) {
      var scrolls = box.scrollWidth > box.clientWidth + 2;
      var hint = box.previousElementSibling;
      var hasHint = hint && hint.classList.contains("scroll-hint");
      if (scrolls) {
        box.setAttribute("tabindex", "0");
        if (!hasHint) {
          hint = document.createElement("p");
          hint.className = "scroll-hint";
          hint.textContent = "Swipe sideways to see the full diagram \u2192";
          box.parentNode.insertBefore(hint, box);
        }
      } else {
        box.removeAttribute("tabindex");
        if (hasHint) { hint.parentNode.removeChild(hint); }
      }
    });
  }
  var resizeTimer = null;
  window.addEventListener("resize", function () {
    window.clearTimeout(resizeTimer);
    resizeTimer = window.setTimeout(syncScrollers, 150);
  });
  window.addEventListener("load", syncScrollers);
  syncScrollers();

  /* ---- on small screens the hero figure is decoration; a plain list carries the links */
  var narrow = window.matchMedia("(max-width: 46rem)");
  var heroFigure = document.querySelector(".hero-figure");
  function syncHero() {
    if (!heroFigure) { return; }
    var links = heroFigure.querySelectorAll("a.hx");
    Array.prototype.forEach.call(links, function (link) {
      if (narrow.matches) { link.setAttribute("tabindex", "-1"); } else { link.removeAttribute("tabindex"); }
    });
    if (narrow.matches) { heroFigure.setAttribute("aria-hidden", "true"); } else { heroFigure.removeAttribute("aria-hidden"); }
  }
  narrow.addEventListener("change", syncHero);
  syncHero();
})();
