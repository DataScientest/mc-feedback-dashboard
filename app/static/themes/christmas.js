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
})();
