/*
 * Christmas seasonal theme: progressive enhancements (vanilla JS, no deps).
 * Loaded only when SEASONAL_THEME=christmas (see config.py).
 *
 * Press feedback: buttons and clickable tiles dip on pointer-down and spring
 * back on release. The spring is critically damped and interruptible: every
 * new target starts from the element's current value and velocity, so a
 * quick press/release never jumps. It drives the individual `scale` CSS
 * property, leaving any existing `transform` (e.g. tile hover lift) intact.
 */
(function () {
  "use strict";

  var root = document.documentElement;
  if (root.dataset.theme !== "christmas") return;

  var reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");

  /* ---- Spring engine ------------------------------------------------- */

  var PRESSABLE = ".btn:not(:disabled):not(.disabled), .tp-tile, .vertical-tile, .js-level";
  var PRESSED_SCALE = { btn: 0.97, tile: 0.985 };
  var RESPONSE_PRESS = 0.12;   // seconds: near-instant acknowledgement
  var RESPONSE_RELEASE = 0.35; // seconds: calm, critically damped return
  var STEP = 1 / 240;          // fixed integration step (stable at any fps)

  var states = new WeakMap();
  var active = new Set();
  var frame = 0;
  var lastTime = 0;

  function springTo(el, target, response) {
    var s = states.get(el);
    if (!s) {
      s = { x: 1, v: 0, target: 1, omega: 0 };
      states.set(el, s);
    }
    s.target = target;
    s.omega = (2 * Math.PI) / response;
    active.add(el);
    if (!frame) {
      lastTime = 0;
      frame = requestAnimationFrame(tick);
    }
  }

  function tick(now) {
    var elapsed = lastTime ? Math.min((now - lastTime) / 1000, 0.05) : STEP;
    lastTime = now;

    active.forEach(function (el) {
      var s = states.get(el);
      // Critically damped spring (damping ratio 1): no overshoot.
      for (var t = 0; t < elapsed; t += STEP) {
        var accel = -s.omega * s.omega * (s.x - s.target) - 2 * s.omega * s.v;
        s.v += accel * STEP;
        s.x += s.v * STEP;
      }
      if (Math.abs(s.x - s.target) < 1e-4 && Math.abs(s.v) < 1e-3) {
        s.x = s.target;
        s.v = 0;
        active.delete(el);
      }
      el.style.scale = s.x === 1 ? "" : String(s.x);
    });

    frame = active.size ? requestAnimationFrame(tick) : 0;
  }

  function pressedScale(el) {
    return el.classList.contains("btn") ? PRESSED_SCALE.btn : PRESSED_SCALE.tile;
  }

  /* ---- Press feedback ------------------------------------------------ */

  var pressed = null;

  function press(el) {
    if (reducedMotion.matches) return;
    if (pressed && pressed !== el) release(); // second pointer: never strand the first
    pressed = el;
    springTo(el, pressedScale(el), RESPONSE_PRESS);
  }

  function release() {
    if (!pressed) return;
    springTo(pressed, 1, RESPONSE_RELEASE);
    pressed = null;
  }

  document.addEventListener("pointerdown", function (e) {
    if (e.button !== 0) return;
    var el = e.target.closest(PRESSABLE);
    if (el) press(el);
  }, { passive: true });

  ["pointerup", "pointercancel", "dragstart"].forEach(function (type) {
    document.addEventListener(type, release, { passive: true });
  });
  window.addEventListener("blur", release);

  // Keyboard activation gets the same acknowledgement.
  document.addEventListener("keydown", function (e) {
    if (e.repeat || (e.key !== "Enter" && e.key !== " ")) return;
    var el = e.target.closest && e.target.closest(PRESSABLE);
    if (el && el === document.activeElement) press(el);
  });
  document.addEventListener("keyup", release);

  /* ---- Snowfall ------------------------------------------------------ */
  /*
   * A light canvas layer behind the content (cards and tables stay opaque
   * above it). Capped particle count, paused while the tab is hidden, never
   * started under reduced motion. The user's choice persists in localStorage.
   */

  var STORAGE_KEY = "seasonal-theme:snow";
  var MAX_FLAKES = 60;
  var AREA_PER_FLAKE = 26000; // px² of viewport per flake, before the cap

  var canvas = null;
  var ctx = null;
  var flakes = [];
  var snowFrame = 0;
  var snowLast = 0;
  var width = 0;
  var height = 0;
  var flakeColor = "rgba(112, 132, 148, .35)";
  var toggle = null;

  function readPreference() {
    try {
      return localStorage.getItem(STORAGE_KEY) !== "off";
    } catch (err) {
      return true;
    }
  }

  function writePreference(on) {
    try {
      localStorage.setItem(STORAGE_KEY, on ? "on" : "off");
    } catch (err) {
      /* storage unavailable: the choice lasts for this page only */
    }
  }

  function makeFlake(anywhere) {
    return {
      x: Math.random() * width,
      y: anywhere ? Math.random() * height : -6,
      r: 1 + Math.random() * 1.6,
      speed: 12 + Math.random() * 18,          // px per second
      sway: 4 + Math.random() * 6,             // px
      phase: Math.random() * Math.PI * 2,
      freq: 0.4 + Math.random() * 0.4          // rad per second
    };
  }

  function resize() {
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    width = window.innerWidth;
    height = window.innerHeight;
    canvas.width = Math.round(width * dpr);
    canvas.height = Math.round(height * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

    var target = Math.min(MAX_FLAKES, Math.round((width * height) / AREA_PER_FLAKE));
    while (flakes.length < target) flakes.push(makeFlake(true));
    flakes.length = target;
  }

  function drawSnow(now) {
    var dt = snowLast ? Math.min((now - snowLast) / 1000, 0.05) : 0;
    snowLast = now;
    var t = now / 1000;

    ctx.clearRect(0, 0, width, height);
    ctx.fillStyle = flakeColor;
    // Two depth layers: small flakes are fainter, so the field reads as
    // distance rather than uniform specks. Two fills per frame, no more.
    for (var layer = 0; layer < 2; layer++) {
      ctx.globalAlpha = layer === 0 ? 0.55 : 1;
      ctx.beginPath();
      for (var i = 0; i < flakes.length; i++) {
        var f = flakes[i];
        if ((f.r >= 1.8) !== (layer === 1)) continue;
        f.y += f.speed * dt;
        if (f.y - f.r > height) {
          flakes[i] = f = makeFlake(false);
        }
        var x = f.x + Math.sin(t * f.freq + f.phase) * f.sway;
        ctx.moveTo(x + f.r, f.y);
        ctx.arc(x, f.y, f.r, 0, Math.PI * 2);
      }
      ctx.fill();
    }
    ctx.globalAlpha = 1;

    snowFrame = requestAnimationFrame(drawSnow);
  }

  function startSnow() {
    if (snowFrame || document.hidden) return;
    if (!canvas) {
      canvas = document.createElement("canvas");
      canvas.className = "xmas-snow";
      canvas.setAttribute("aria-hidden", "true");
      document.body.appendChild(canvas);
      ctx = canvas.getContext("2d");
      var token = getComputedStyle(root).getPropertyValue("--xmas-snowflake").trim();
      if (token) flakeColor = token;
      resize();
    }
    canvas.hidden = false;
    snowLast = 0;
    snowFrame = requestAnimationFrame(drawSnow);
  }

  function stopSnow(clear) {
    if (snowFrame) cancelAnimationFrame(snowFrame);
    snowFrame = 0;
    if (clear && canvas) {
      ctx.clearRect(0, 0, width, height);
      canvas.hidden = true;
    }
  }

  function snowWanted() {
    return !reducedMotion.matches && readPreference();
  }

  function syncSnow() {
    if (snowWanted()) startSnow();
    else stopSnow(true);
    if (toggle) {
      toggle.parentElement.hidden = reducedMotion.matches; // hide the whole nav item
      var on = readPreference();
      toggle.setAttribute("aria-pressed", on ? "true" : "false");
      toggle.title = on ? "Désactiver la neige" : "Activer la neige";
    }
  }

  function buildToggle() {
    var navList = document.querySelector("#navbarMain .navbar-nav.ms-auto");
    if (!navList) return; // pages without the main navbar: preference still applies

    var item = document.createElement("li");
    item.className = "nav-item";
    toggle = document.createElement("button");
    toggle.type = "button";
    toggle.className = "xmas-snow-toggle";
    toggle.innerHTML =
      '<svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true" focusable="false">' +
      '<path d="M8 1.5v13M2.4 4.75l11.2 6.5M2.4 11.25l11.2-6.5M6.3 2.6 8 4.2l1.7-1.6M6.3 13.4 8 11.8l1.7 1.6" ' +
      'fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/></svg>' +
      "<span>Neige</span>";
    toggle.addEventListener("click", function () {
      writePreference(!readPreference());
      syncSnow();
    });
    item.appendChild(toggle);
    navList.insertBefore(item, navList.lastElementChild);
  }

  var resizeTimer = 0;
  window.addEventListener("resize", function () {
    if (!canvas) return;
    clearTimeout(resizeTimer);
    resizeTimer = setTimeout(resize, 150);
  });

  document.addEventListener("visibilitychange", function () {
    if (document.hidden) stopSnow(false);
    else if (snowWanted()) startSnow();
  });

  if (reducedMotion.addEventListener) {
    reducedMotion.addEventListener("change", syncSnow);
  }

  // Another tab changed the preference: follow it.
  window.addEventListener("storage", function (e) {
    if (e.key === STORAGE_KEY) syncSnow();
  });

  buildToggle();
  syncSnow();
})();
