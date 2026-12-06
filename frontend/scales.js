// Scales of justice in the page background: gold line art that matches the site.
// Only her scales move: the beam leans towards your pointer and follows how far you have scrolled, with a slow idle sway; the pans stay level.
// The figure itself is still. Decoration only: hidden from screen readers, ignores clicks, still for reduced motion. No third-party code, no sound.
(function () {
  'use strict';
  if (document.querySelector('.bgscale')) return;

  function pan(side) {
    var l = side === 'l', cx = l ? 40 : 80;
    return '<g class="sc-pan sc-p' + side + '"><g class="sc-pani">' +
      '<path class="sc-s sc-thin sc-chain" d="M' + cx + ' 46L' + (cx - 10) + ' 81M' + cx + ' 46L' + (cx + 10) + ' 81"/>' +
      '<path class="sc-sil" d="M' + (cx - 11) + ' 81h22a11 5.5 0 0 1-22 0z"/></g></g>';
  }

  // Classic scales of justice on a column and a stepped base: gold line art, no figure.
  var fig =
    '<path class="sc-s" d="M60 46V150"/><circle class="sc-s" cx="60" cy="32" r="4"/>' +
    '<path class="sc-s" d="M48 150h24M40 156h40M32 162h56"/>' +
    '<path class="sc-s sc-thin" d="M60 56h0M56 70h8M56 100h8M56 130h8"/>';

  var beam =
    '<g class="sc-beam"><g class="sc-beami">' +
    '<path class="sc-s sc-thin" d="M60 36V46"/><path class="sc-s sc-thick" d="M38 46H82"/><circle class="sc-dot" cx="40" cy="46" r="2.2"/><circle class="sc-dot" cx="80" cy="46" r="2.2"/><circle class="sc-dot" cx="60" cy="46" r="2.6"/>' +
    pan('l') + pan('r') + '</g></g>';

  var box = document.createElement('div');
  box.className = 'bgscale';
  box.setAttribute('aria-hidden', 'true');
  box.innerHTML = '<svg class="sc" viewBox="0 18 120 150" aria-hidden="true" focusable="false"><g class="sc-fig">' + fig + '</g>' + beam + '</svg>';
  document.body.insertBefore(box, document.body.firstChild);

  var calm = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (calm) return;
  var beamEl = box.querySelector('.sc-beam'), pans = box.querySelectorAll('.sc-pan');
  var cur = 0, want = 0, px = 0, sy = 0, running = false;

  function aim() { want = Math.max(-18, Math.min(18, px * 22 + sy * 10)); }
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
