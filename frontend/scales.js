// Lady Justice in the page background: gold line art that matches the site.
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

  // A silhouette in the style of a classic Lady Justice emblem: a long gown, one arm raised with the scales, the other resting on a sword, standing in a pool.
  var fig =
    // the pool she stands in
    '<g class="sc-sil"><ellipse cx="105" cy="190" rx="52" ry="5"/>' +
    '<rect x="26" y="186" width="42" height="2.2" rx="1.1"/><rect x="132" y="187" width="52" height="2.2" rx="1.1"/>' +
    '<rect x="38" y="191" width="60" height="2.2" rx="1.1"/><rect x="112" y="192" width="64" height="2.2" rx="1.1"/>' +
    '<rect x="52" y="196" width="40" height="2" rx="1"/><rect x="120" y="197" width="36" height="2" rx="1"/></g>' +
    // the gown, the head and the hair knot
    '<path class="sc-sil" d="M93 49C96 42 105 41 112 43L120 48C122 60 120 80 117 97C118 115 129 135 138 158C145 168 149 180 146 190L62 190C60 178 68 160 84 140C94 124 98 108 100 95C98 80 94 62 93 49z"/>' +
    '<ellipse class="sc-sil" cx="108" cy="30" rx="9" ry="11.5"/><circle class="sc-sil" cx="115" cy="17.5" r="5.5"/>' +
    '<path class="sc-sil" d="M102 38L104 46 112 46 114 38z"/>' +
    // the raised arm and fist, with the ring the scales hang from
    '<path class="sc-sil sc-limb" d="M97 52C84 46 72 36 64 24"/><ellipse class="sc-sil" cx="60" cy="19" rx="5" ry="7" transform="rotate(-18 60 19)"/>' +
    '<ellipse class="sc-s" cx="60" cy="32" rx="3.4" ry="5.4"/>' +
    // the other arm, and the sword held point-down
    '<path class="sc-sil sc-limb" d="M118 52C132 66 144 84 150 104"/><circle class="sc-sil" cx="152" cy="106" r="3.6"/>' +
    '<path class="sc-sil" d="M150 110L155 112 135 186 129 186z"/><path class="sc-sil sc-limb2" d="M142 121L158 128"/>';

  var beam =
    '<g class="sc-beam"><g class="sc-beami">' +
    '<path class="sc-s sc-thin" d="M60 37V46"/><path class="sc-s sc-thick" d="M38 46H82"/><circle class="sc-dot" cx="40" cy="46" r="2.2"/><circle class="sc-dot" cx="80" cy="46" r="2.2"/><circle class="sc-dot" cx="60" cy="46" r="2.6"/>' +
    pan('l') + pan('r') + '</g></g>';

  var box = document.createElement('div');
  box.className = 'bgscale';
  box.setAttribute('aria-hidden', 'true');
  box.innerHTML = '<svg class="sc" viewBox="15 0 175 205" aria-hidden="true" focusable="false"><g class="sc-fig">' + fig + '</g>' + beam + '</svg>';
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
