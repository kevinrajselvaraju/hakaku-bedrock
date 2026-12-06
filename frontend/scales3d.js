// Scales of justice in the background of every page: a metal 3D model that sways slowly, with the beam
// swinging like a real balance and the pans staying level. Decoration only: it is hidden from screen readers,
// does not take clicks, and stands still for visitors who ask for reduced motion. No third-party code, no sound.
(function () {
  'use strict';
  if (document.querySelector('.bg3d')) return;

  function metal(id) {
    return '<linearGradient id="' + id + '" x1="0" x2="1" y1="0" y2="0">' +
      '<stop offset="0" style="stop-color:var(--g4)"/><stop offset=".22" style="stop-color:var(--g2)"/>' +
      '<stop offset=".42" style="stop-color:var(--g1)"/><stop offset=".62" style="stop-color:var(--g2)"/>' +
      '<stop offset=".88" style="stop-color:var(--g3)"/><stop offset="1" style="stop-color:var(--g4)"/></linearGradient>';
  }
  function ball(id) {
    return '<radialGradient id="' + id + '" cx=".35" cy=".3" r=".8"><stop offset="0" style="stop-color:var(--g1)"/>' +
      '<stop offset=".45" style="stop-color:var(--g2)"/><stop offset="1" style="stop-color:var(--g4)"/></radialGradient>';
  }
  function dish(id) {
    return '<linearGradient id="' + id + '" x1="0" x2="0" y1="0" y2="1"><stop offset="0" style="stop-color:var(--g2)"/>' +
      '<stop offset=".55" style="stop-color:var(--g3)"/><stop offset="1" style="stop-color:var(--g4)"/></linearGradient>';
  }
  function layer(cls, inner) {
    return '<svg class="sc3-l ' + cls + '" viewBox="0 0 400 520" aria-hidden="true" focusable="false"><defs>' +
      metal('m' + cls) + ball('b' + cls) + dish('d' + cls) + '</defs>' + inner + '</svg>';
  }
  function pan(cx, cls) {
    var l = cx - 56, r = cx + 56;
    return '<g class="sc3-pan ' + cls + '" style="transform-origin:' + cx + 'px 97px">' +
      '<g class="sc3-chain"><path d="M' + cx + ' 97 L' + l + ' 292M' + cx + ' 97 L' + r + ' 292M' + cx + ' 97 L' + cx + ' 304"/></g>' +
      '<circle cx="' + cx + '" cy="97" r="5" fill="url(#bsc3-top)"/>' +
      '<path d="M' + (l - 4) + ' 292Q' + cx + ' 372 ' + (r + 4) + ' 292A60 12 0 0 1 ' + (l - 4) + ' 292Z" fill="url(#dsc3-top)"/>' +
      '<ellipse cx="' + cx + '" cy="292" rx="60" ry="12" fill="url(#msc3-top)"/>' +
      '<ellipse cx="' + cx + '" cy="293" rx="50" ry="8" style="fill:var(--g4)" opacity=".55"/>' +
      '<path d="M' + (l + 8) + ' 291Q' + cx + ' 283 ' + (r - 8) + ' 291" fill="none" style="stroke:var(--g1)" stroke-width="1.6" opacity=".7"/>' +
      '</g>';
  }

  var base = '<ellipse cx="200" cy="500" rx="150" ry="14" style="fill:var(--sh)"/>' +
    '<path d="M70 492h260l-14-20H84z" fill="url(#dsc3-base)"/>' +
    '<rect x="84" y="466" width="232" height="10" rx="3" fill="url(#msc3-base)"/>' +
    '<path d="M104 466h192l-10-22H114z" fill="url(#msc3-base)"/>' +
    '<ellipse cx="200" cy="444" rx="86" ry="6" fill="url(#msc3-base)"/>';
  var col = '<path d="M191 106h18l5 338h-28z" fill="url(#msc3-col)"/>' +
    '<rect x="183" y="404" width="34" height="14" rx="3" fill="url(#msc3-col)"/>' +
    '<rect x="180" y="426" width="40" height="14" rx="3" fill="url(#msc3-col)"/>' +
    '<path d="M196 112v320" style="stroke:var(--g1)" stroke-width="1.4" opacity=".45"/>';
  var top = '<circle cx="200" cy="64" r="11" fill="url(#bsc3-top)"/><path d="M200 36l5 20h-10z" fill="url(#msc3-top)"/>' +
    '<g class="sc3-beam" style="transform-origin:200px 92px">' +
    '<path d="M66 87L194 80h12L334 87v10l-128 5h-12L66 97z" fill="url(#msc3-top)"/>' +
    '<path d="M70 89l124-6" style="stroke:var(--g1)" stroke-width="1.4" opacity=".6" fill="none"/>' +
    '<circle cx="66" cy="92" r="9" fill="url(#bsc3-top)"/><circle cx="334" cy="92" r="9" fill="url(#bsc3-top)"/>' +
    pan(70, 'sc3-pl') + pan(330, 'sc3-pr') +
    '</g>' +
    '<circle cx="200" cy="92" r="17" fill="url(#bsc3-top)"/><circle cx="200" cy="92" r="6" style="fill:var(--g4)"/>';

  var box = document.createElement('div');
  box.className = 'bg3d';
  box.setAttribute('aria-hidden', 'true');
  box.innerHTML = '<div class="sc3"><div class="sc3-o">' + layer('sc3-base', base) + layer('sc3-col', col) + layer('sc3-top', top) + '</div></div>';
  document.body.insertBefore(box, document.body.firstChild);

  // The scales lean a little towards the pointer. Skipped for reduced motion and on touch screens.
  var calm = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (calm || !window.matchMedia || !matchMedia('(hover:hover)').matches) return;
  var sc = box.querySelector('.sc3'), want = null;
  window.addEventListener('pointermove', function (e) {
    if (want) return;
    want = requestAnimationFrame(function () {
      want = null;
      sc.style.setProperty('--px', (e.clientX / window.innerWidth - 0.5).toFixed(3));
      sc.style.setProperty('--py', (e.clientY / window.innerHeight - 0.5).toFixed(3));
    });
  }, { passive: true });
})();
