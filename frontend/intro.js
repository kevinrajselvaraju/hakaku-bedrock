// Scales of justice intro: once per session, skippable, about 2.4 seconds, silent, no third-party code.
// Only transform and opacity are animated. Reduced motion and low-end devices get a short fade instead.
(function () {
  'use strict';
  var KEY = 'hakaku_intro_seen';
  function uncover() { var c = document.getElementById('introcover'); if (c) c.remove(); }
  try {
    if (sessionStorage.getItem(KEY)) { uncover(); return; }
    sessionStorage.setItem(KEY, '1');
  } catch (e) { /* storage blocked: show it, it still ends by itself */ }

  var T = {
    en: { skip: 'Skip intro', label: 'HAK AKU intro', tag: 'Hak · Aduan · Kuatkuasa' },
    ms: { skip: 'Langkau pengenalan', label: 'Pengenalan HAK AKU', tag: 'Hak · Aduan · Kuatkuasa' },
    zh: { skip: '跳过片头', label: 'HAK AKU 片头', tag: 'Hak · Aduan · Kuatkuasa' },
    ta: { skip: 'அறிமுகத்தைத் தவிர்', label: 'HAK AKU அறிமுகம்', tag: 'Hak · Aduan · Kuatkuasa' }
  };
  var t = T[(document.documentElement.lang || 'en').slice(0, 2)] || T.en;
  var calm = (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches) ||
    (navigator.deviceMemory && navigator.deviceMemory <= 2) ||
    (navigator.connection && navigator.connection.saveData);
  var TOTAL = 2400;
  var timers = [], anims = [], done = false;

  var css = document.createElement('style');
  css.textContent =
    '#intro{position:fixed;inset:0;z-index:9999;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px;' +
    'background:radial-gradient(ellipse at 50% 38%,#16406f 0%,#0B1D33 62%,#050d18 100%);color:#fff;cursor:pointer;font-family:Ubuntu,system-ui,sans-serif}' +
    'html[data-theme=light] #intro{background:radial-gradient(ellipse at 50% 38%,#ffffff 0%,#e8eff8 70%,#d7e3f2 100%);color:#0B1D33}' +
    '#intro svg{width:min(46vw,210px);height:auto;overflow:visible}' +
    '#intro .in-line{fill:none;stroke:#E8C44A;stroke-width:4;stroke-linecap:round;stroke-linejoin:round}' +
    'html[data-theme=light] #intro .in-line{stroke:#9a7410}' +
    '#intro .in-pan{fill:rgba(232,196,74,.16)}' +
    '#intro .in-word{font-size:clamp(1.8rem,7vw,2.6rem);font-weight:700;letter-spacing:.06em;margin:0;opacity:0}' +
    '#intro .in-tag{font-size:.95rem;margin:0;opacity:0;color:#bccadb}' +
    'html[data-theme=light] #intro .in-tag{color:#43556b}' +
    '#intro .in-skip{position:absolute;right:16px;bottom:16px;min-height:44px;padding:0 18px;border-radius:999px;border:1px solid #E8C44A;background:transparent;color:inherit;font:inherit;font-weight:700;cursor:pointer}' +
    '#intro .in-skip:focus-visible{outline:3px solid #E8C44A;outline-offset:3px}';
  document.head.appendChild(css);

  var root = document.createElement('div');
  root.id = 'intro';
  root.setAttribute('role', 'dialog');
  root.setAttribute('aria-label', t.label);
  root.innerHTML =
    '<svg viewBox="0 0 200 200" aria-hidden="true" focusable="false">' +
    '<path class="in-line" d="M100 44V166M66 176h68M80 166h40"/><circle class="in-line" cx="100" cy="34" r="7"/>' +
    '<g class="in-beam" style="transform-origin:100px 44px"><path class="in-line" d="M36 44H164"/>' +
    '<g class="in-pan-l" style="transform-origin:36px 44px"><path class="in-line" d="M36 44 18 100M36 44l18 56"/><path class="in-line in-pan" d="M12 100h48a24 15 0 0 1-48 0z"/></g>' +
    '<g class="in-pan-r" style="transform-origin:164px 44px"><path class="in-line" d="M164 44l-18 56M164 44l18 56"/><path class="in-line in-pan" d="M140 100h48a24 15 0 0 1-48 0z"/></g>' +
    '</g></svg>' +
    '<p class="in-word">HAK AKU</p><p class="in-tag">' + t.tag + '</p>' +
    '<button type="button" class="in-skip">' + t.skip + '</button>';
  document.body.appendChild(root);
  uncover();

  function q(s) { return root.querySelector(s); }
  function go(el, frames, opts) {
    if (!el.animate) return null;
    var a = el.animate(frames, opts);
    anims.push(a);
    return a;
  }
  function at(ms, fn) { timers.push(setTimeout(fn, ms)); }

  function finish(fast) {
    if (done) return;
    done = true;
    timers.forEach(clearTimeout);
    anims.forEach(function (a) { try { a.cancel(); } catch (e) { /* already gone */ } });
    function end() {
      root.remove();
      document.removeEventListener('keydown', keys);
      document.dispatchEvent(new CustomEvent('hakaku:intro-done'));
      var h = document.querySelector('header .brand');
      if (h && h.focus) h.focus({ preventScroll: true });
    }
    var f = go(root, [{ opacity: 1 }, { opacity: 0 }], { duration: fast === false ? 300 : 160, fill: 'forwards' });
    if (f) f.onfinish = end; else end();
  }
  function keys(e) { if (e.key === 'Escape' || e.key === 'Enter' || e.key === ' ') { e.preventDefault(); finish(); } }
  document.addEventListener('keydown', keys);
  q('.in-skip').onclick = function (e) { e.stopPropagation(); finish(); };
  root.addEventListener('click', function () { finish(); });
  q('.in-skip').focus();

  q('.in-word').style.opacity = '1';
  q('.in-tag').style.opacity = '1';
  if (calm) { at(900, function () { finish(false); }); return; }

  // The beam swings from one side, overshoots and settles level; the pans stay hanging straight.
  var swing = { duration: 1500, easing: 'cubic-bezier(.3,.7,.3,1)', fill: 'forwards' };
  go(q('.in-beam'), [{ transform: 'rotate(-15deg)' }, { transform: 'rotate(8deg)', offset: .5 }, { transform: 'rotate(-3deg)', offset: .78 }, { transform: 'rotate(0deg)' }], swing);
  go(q('.in-pan-l'), [{ transform: 'rotate(15deg)' }, { transform: 'rotate(-8deg)', offset: .5 }, { transform: 'rotate(3deg)', offset: .78 }, { transform: 'rotate(0deg)' }], swing);
  go(q('.in-pan-r'), [{ transform: 'rotate(15deg)' }, { transform: 'rotate(-8deg)', offset: .5 }, { transform: 'rotate(3deg)', offset: .78 }, { transform: 'rotate(0deg)' }], swing);
  go(q('.in-word'), [{ opacity: 0, transform: 'translateY(10px)' }, { opacity: 1, transform: 'translateY(0)' }], { duration: 600, delay: 900, easing: 'ease-out', fill: 'backwards' });
  go(q('.in-tag'), [{ opacity: 0 }, { opacity: 1 }], { duration: 500, delay: 1200, fill: 'backwards' });
  at(TOTAL, function () { finish(false); });
})();
