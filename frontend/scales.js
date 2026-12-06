// Scales of justice in the page background: clean gold line art that matches the site.
// The beam leans towards your pointer and follows how far you have scrolled, with a slow idle sway; the pans always stay level.
// Decoration only: hidden from screen readers, ignores clicks, still for reduced motion. No third-party code, no sound.
(function () {
  'use strict';
  if (document.querySelector('.bgscale')) return;

  function pan(side) {
    var cx = side === 'l' ? 70 : 330;
    return '<div class="sc-pan sc-p' + side + '"><div class="sc-pani"><svg class="sc-l" viewBox="0 0 400 520" aria-hidden="true" focusable="false">' +
      '<path class="sc-s sc-thin" d="M' + cx + ' 97 L' + (cx - 56) + ' 288M' + cx + ' 97 L' + (cx + 56) + ' 288M' + cx + ' 97 V300"/>' +
      '<path class="sc-s sc-fill" d="M' + (cx - 62) + ' 288h124a62 38 0 0 1-124 0z"/>' +
      '<circle class="sc-dot" cx="' + cx + '" cy="97" r="5"/></svg></div></div>';
  }

  var base =
    '<svg class="sc-l sc-base" viewBox="0 0 400 520" aria-hidden="true" focusable="false">' +
    '<polygon class="sc-s sc-thin sc-hex" points="200,40 366,136 366,328 200,424 34,328 34,136"/>' +
    '<path class="sc-s" d="M200 108V444M146 448h108M112 474h176M200 444v4"/>' +
    '<circle class="sc-s" cx="200" cy="64" r="10"/><path class="sc-s sc-thin" d="M200 54V38"/></svg>';
  var beam =
    '<div class="sc-beam"><div class="sc-beami"><svg class="sc-l" viewBox="0 0 400 520" aria-hidden="true" focusable="false">' +
    '<path class="sc-s sc-thick" d="M66 92H334"/><circle class="sc-dot" cx="66" cy="92" r="6"/><circle class="sc-dot" cx="334" cy="92" r="6"/>' +
    '<circle class="sc-s sc-hub" cx="200" cy="92" r="15"/><circle class="sc-dot" cx="200" cy="92" r="5"/></svg>' +
    pan('l') + pan('r') + '</div></div>';

  var box = document.createElement('div');
  box.className = 'bgscale';
  box.setAttribute('aria-hidden', 'true');
  box.innerHTML = '<div class="sc">' + base + beam + '</div>';
  document.body.insertBefore(box, document.body.firstChild);

  var calm = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (calm) return;
  var beamEl = box.querySelector('.sc-beam'), pans = box.querySelectorAll('.sc-pan');
  var cur = 0, want = 0, px = 0, sy = 0, running = false;

  function aim() { want = px * 7 + sy * 4; }
  function frame() {
    cur += (want - cur) * 0.08;
    var v = cur.toFixed(2);
    beamEl.style.setProperty('--a', v);
    for (var i = 0; i < pans.length; i++) pans[i].style.setProperty('--a', v);
    if (Math.abs(want - cur) > 0.02) requestAnimationFrame(frame); else running = false;
  }
  function go() { aim(); if (!running) { running = true; requestAnimationFrame(frame); } }

  if (matchMedia('(hover:hover)').matches) {
    window.addEventListener('pointermove', function (e) { px = e.clientX / window.innerWidth - 0.5; go(); }, { passive: true });
  }
  function scrolled() {
    var h = document.documentElement.scrollHeight - window.innerHeight;
    sy = h > 0 ? window.scrollY / h - 0.5 : 0;
    go();
  }
  window.addEventListener('scroll', scrolled, { passive: true });
  scrolled();
})();
