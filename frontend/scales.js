// Lady Justice in the page background: gold line art that matches the site.
// Only her scales move: the beam leans towards your pointer and follows how far you have scrolled, with a slow idle sway; the pans stay level.
// The figure itself is still. Decoration only: hidden from screen readers, ignores clicks, still for reduced motion. No third-party code, no sound.
(function () {
  'use strict';
  if (document.querySelector('.bgscale')) return;

  function pan(side) {
    var l = side === 'l', cx = l ? 22 : 98, ex = l ? 20 : 100;
    return '<g class="sc-pan sc-p' + side + '"><g class="sc-pani">' +
      '<path class="sc-s sc-thin sc-chain" d="M' + ex + ' 88L' + (cx - 22) + ' 178M' + ex + ' 88L' + (cx + 22) + ' 178M' + ex + ' 88V176"/>' +
      '<path class="sc-s sc-fill" d="M' + (cx - 24) + ' 178h48a24 12 0 0 1-48 0z"/></g></g>';
  }

  // A stone statue on a plinth: soft gradients and fold shading in one colour, so it looks lit from the left instead of flat.
  var fig =
    '<defs>' +
    '<linearGradient id="scBody" x1="0" y1="0" x2="1" y2="0"><stop offset="0" style="stop-color:var(--v-scale);stop-opacity:.05"/><stop offset=".28" style="stop-color:var(--v-scale);stop-opacity:.36"/><stop offset=".52" style="stop-color:var(--v-scale);stop-opacity:.14"/><stop offset=".84" style="stop-color:var(--v-scale);stop-opacity:.32"/><stop offset="1" style="stop-color:var(--v-scale);stop-opacity:.06"/></linearGradient>' +
    '<radialGradient id="scFace" cx=".38" cy=".4" r=".7"><stop offset="0" style="stop-color:var(--v-scale);stop-opacity:.34"/><stop offset="1" style="stop-color:var(--v-scale);stop-opacity:.1"/></radialGradient>' +
    '<linearGradient id="scStone" x1="0" y1="0" x2="0" y2="1"><stop offset="0" style="stop-color:var(--v-scale);stop-opacity:.3"/><stop offset="1" style="stop-color:var(--v-scale);stop-opacity:.08"/></linearGradient></defs>' +
    // plinth
    '<path class="sc-s sc-stone" d="M84 586h152l14 10v36H70v-36z"/><path class="sc-s sc-thin" d="M70 596h180M84 586l-14 10"/>' +
    // robe body first, so the lines sit on top of it
    '<path class="sc-s sc-body" d="M152 112C140 150 134 200 130 260 126 340 118 460 108 560 150 580 230 582 264 560 268 460 270 340 266 260 262 200 262 160 252 120L216 104 204 150 192 108z"/>' +
    '<path class="sc-sh" d="M150 258C146 340 140 460 134 572L154 574C160 470 164 340 168 264zM194 268C196 372 196 480 196 586L214 586C214 480 212 372 214 268zM240 256C248 352 252 460 252 568L264 562C266 460 264 350 260 252z"/>' +
    '<path class="sc-sh sc-sh2" d="M138 232C170 252 230 252 266 226L266 242C232 266 170 266 136 248zM170 122c14 24 34 36 66 32L230 164C196 168 176 150 160 128z"/>' +
    // cloak that falls from the raised arm
    '<path class="sc-s sc-body" d="M160 156C140 190 104 236 100 330c-2 40 4 70 10 82 8-40 14-70 20-110 4-30 10-70 30-146z"/>' +
    '<path class="sc-s sc-thin" d="M124 240c-12 34-16 84-8 130M142 200c-12 40-14 70-12 100"/>' +
    '<path class="sc-sh" d="M142 200c-12 40-14 70-12 100L140 300c0-30 2-60 12-96zM124 240c-12 34-16 84-8 130l8-4c-4-40 0-80 10-122z"/>' +
    // head, hair and bun, blindfold with its tail, neck
    '<path class="sc-s" d="M192 90v18M216 90v14"/>' +
    '<path class="sc-s sc-face" d="M176 54c0-24 12-38 28-38s26 14 26 38c0 22-12 38-26 38s-28-16-28-38z"/>' +
    '<path class="sc-s sc-hair" d="M175 48c-5-26 10-44 30-44 20 0 32 16 26 44-6-14-20-22-28-22s-22 8-28 22z"/>' +
    '<path class="sc-s" d="M196 8c4-10 18-10 22 0"/>' +
    '<path class="sc-s sc-band" d="M175 44c12 5 44 5 56 0l2 12c-14 5-46 5-60 0z"/>' +
    '<path class="sc-s sc-thin" d="M233 46c10 2 16 10 14 24M204 58c-2 8-3 12 1 14M198 78c4 3 10 3 14 0"/>' +
    // raised arm, sleeve and fist; the hanger the scales swing from
    '<path class="sc-s" d="M152 112C128 92 96 76 78 62M160 156C132 128 100 100 76 80"/>' +
    '<path class="sc-sh" d="M160 156C132 128 100 100 76 80L84 70C106 92 134 114 156 126z"/>' +
    '<path class="sc-s sc-face" d="M50 50c-2-12 6-20 16-20s16 8 14 20l-2 22c-6 6-20 6-26 0z"/>' +
    '<path class="sc-s sc-thin" d="M56 46h20M56 56h20M62 74L60 88"/>' +
    // feet, neckline, chest drape, belt, skirt folds
    '<path class="sc-s" d="M170 576c-6 16 6 22 16 18M214 580c4 16 18 18 26 10"/>' +
    '<path class="sc-s" d="M192 108L204 150 228 106M170 122c14 24 34 36 66 32M184 116c8 20 20 30 40 34"/>' +
    '<path class="sc-s" d="M138 232C170 252 230 252 266 226M136 246C170 264 232 264 268 240"/>' +
    '<path class="sc-s sc-thin" d="M150 258C146 340 140 460 134 570M172 266C170 360 168 470 166 582M194 268C196 372 196 480 196 584M216 266C222 372 226 482 228 582M240 256C248 352 252 460 252 566M160 300c-4 40 0 80-6 120M206 310c4 40 0 90 4 130M228 320c6 50 2 100 8 150"/>' +
    '<path class="sc-s sc-hi" d="M158 270C154 340 150 420 146 500M180 276C178 350 176 420 176 490"/>' +
    // right arm hanging down and the sword
    '<path class="sc-s sc-body" d="M246 122C262 160 272 220 280 280L262 262C256 222 248 172 236 132z"/>' +
    '<path class="sc-s sc-face" d="M262 262c0 14 4 28 14 30 9 1 13-10 11-22z"/>' +
    '<path class="sc-s sc-stone" d="M268 296L224 424 238 420 286 296z"/><path class="sc-s" d="M258 296l36-6"/>';

  var beam =
    '<g class="sc-beam"><g class="sc-beami">' +
    '<path class="sc-s sc-thick" d="M20 88H100"/><circle class="sc-dot" cx="20" cy="88" r="4"/><circle class="sc-dot" cx="100" cy="88" r="4"/>' +
    '<circle class="sc-s sc-hub" cx="60" cy="88" r="7"/><circle class="sc-dot" cx="60" cy="88" r="2.5"/>' +
    pan('l') + pan('r') + '</g></g>';

  var box = document.createElement('div');
  box.className = 'bgscale';
  box.setAttribute('aria-hidden', 'true');
  box.innerHTML = '<svg class="sc" viewBox="0 0 320 640" aria-hidden="true" focusable="false"><g class="sc-fig">' + fig + '</g>' + beam + '</svg>';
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
