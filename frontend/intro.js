// Logo intro: on the site's dark navy a gold line draws across the middle, the HAK AKU mark builds itself (hexagon drawn, then the gavel and base),
// the name rises letter by letter, then the dark screen splits open along the line to reveal the website while the mark lands in the header.
// Pure SVG, CSS and the Web Animations API. About 3 s, first visit in a session only. No sound, no buttons: a tap, Esc or Enter ends it early.
// Reduced motion, low memory or Save-Data get a 300 ms fade instead.
(function () {
  'use strict';
  var KEY = 'hakaku_intro_seen';
  // index.html puts a navy cover over the page until this file has loaded; it is removed here, or after 5 s if this file never loads.
  function uncover() { var c = document.getElementById('introcover'); if (c) c.remove(); }
  try { if (sessionStorage.getItem(KEY)) return uncover(); sessionStorage.setItem(KEY, '1'); } catch (e) { /* private mode: play it once per page */ }
  if (!document.body || !document.body.animate) return uncover();

  var T = {
    en: { label: 'HAK AKU intro', tag: 'Hak · Aduan · Kuatkuasa' },
    ms: { label: 'Pengenalan HAK AKU', tag: 'Hak · Aduan · Kuatkuasa' },
    zh: { label: 'HAK AKU 片头', tag: 'Hak · Aduan · Kuatkuasa' },
    ta: { label: 'HAK AKU அறிமுகம்', tag: 'Hak · Aduan · Kuatkuasa' }
  };
  var lg = (document.documentElement.lang || navigator.language || 'en').slice(0, 2);
  var t = T[lg] || T.en;
  var calm = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var conn = navigator.connection || {};
  var simple = calm || (navigator.deviceMemory && navigator.deviceMemory < 4) || conn.saveData;

  var css = document.createElement('style');
  css.textContent =
    '#intro{position:fixed;inset:0;z-index:9999;overflow:hidden;font-family:Ubuntu,system-ui,sans-serif;color:#fff}' +
    '#intro .in-top,#intro .in-bot{position:absolute;left:0;right:0;height:50.2%;background:#07121f}' +
    '#intro .in-top{top:0}#intro .in-bot{bottom:0}' +
    '#intro .in-rule{position:absolute;left:8%;right:8%;top:calc(50% - 1px);height:2px;background:#E8C44A;transform:scaleX(0);transform-origin:50% 50%}' +
    '#intro .in-lg{position:absolute;left:50%;top:calc(50% - 28px - min(34vw,150px));width:min(34vw,150px);margin:0 0 0 calc(min(34vw,150px) / -2);will-change:transform}' +
    '#intro .in-lg svg{width:100%;height:auto;display:block;overflow:visible}' +
    '#intro .in-lg svg *{transform-box:fill-box}' +
    '#intro .in-word{position:absolute;left:0;right:0;top:calc(50% + 26px);text-align:center;font-weight:700;font-size:clamp(1.7rem,7.4vw,2.5rem);letter-spacing:.24em;padding-left:.24em;color:#f3efe6;line-height:1.2;white-space:nowrap}' +
    '#intro .in-word span{display:inline-block;overflow:hidden;vertical-align:top;padding-bottom:.12em}' +
    '#intro .in-word i{display:inline-block;font-style:normal}' +
    '#intro .in-tag{position:absolute;left:0;right:0;top:calc(50% + 26px + 2.9rem);text-align:center;font-size:clamp(.78rem,3.2vw,.95rem);letter-spacing:.18em;color:#9fb0c6;opacity:0}';
  document.head.appendChild(css);

  var root = document.createElement('div');
  root.id = 'intro';
  root.setAttribute('role', 'dialog');
  root.setAttribute('aria-label', t.label);

  // The same mark as assets/logo.svg, in pieces so it can build itself.
  var mark = '<svg viewBox="0 0 64 64" aria-hidden="true" focusable="false">' +
    '<polygon class="m-hex" points="32,2 58,17 58,47 32,62 6,47 6,17" fill="none" stroke="#E8C44A" stroke-width="3" stroke-linejoin="round" stroke-dasharray="182" stroke-dashoffset="182"/>' +
    '<polygon class="m-head" points="31.3,12.7 38.3,19.7 22.7,35.3 15.7,28.3" fill="#E8C44A" opacity="0"/>' +
    '<polygon class="m-hdl" points="32.3,25.7 45.8,39.2 42.2,42.8 28.7,29.3" fill="#FFFFFF" opacity="0"/>' +
    '<polygon class="m-b1" points="19,42 37,42 37,46 19,46" fill="#FFFFFF" opacity="0"/>' +
    '<polygon class="m-b2" points="16,46 40,46 40,50 16,50" fill="#FFFFFF" opacity="0"/></svg>';
  var word = 'HAK AKU'.split('').map(function (c) { return c === ' ' ? '<span style="width:.5em"></span>' : '<span><i>' + c + '</i></span>'; }).join('');

  root.innerHTML =
    '<div class="in-top"></div><div class="in-bot"></div><div class="in-rule"></div>' +
    '<div class="in-lg">' + mark + '</div>' +
    '<div class="in-word" aria-hidden="true">' + word + '</div><div class="in-tag" aria-hidden="true">' + t.tag + '</div>';
  document.body.insertBefore(root, document.body.firstChild);
  uncover();

  function q(s) { return root.querySelector(s); }
  var lgEl = q('.in-lg'), anims = [], timers = [], done = false;
  var brandImg = null;
  function brand() { return brandImg || (brandImg = document.querySelector('header .brand img')); }
  function hideBrand() { if (brand()) brandImg.style.visibility = 'hidden'; }
  hideBrand();
  document.addEventListener('DOMContentLoaded', hideBrand);

  function go(el, frames, opts) {
    var a = el.animate(frames, Object.assign({ fill: 'forwards', easing: 'cubic-bezier(.2,.8,.2,1)' }, opts));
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
      if (brand()) brandImg.style.visibility = '';
      root.remove();
      css.remove();
      document.removeEventListener('keydown', keys, true);
      document.dispatchEvent(new CustomEvent('hakaku:intro-done'));
    }
    if (fast === false) return end();
    var a = root.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 160, fill: 'forwards' });
    a.onfinish = end;
  }
  function keys(e) {
    if (e.key === 'Escape' || e.key === 'Enter') { e.preventDefault(); finish(); }
  }
  document.addEventListener('keydown', keys, true);
  root.addEventListener('click', function () { finish(); });

  // The dark screen splits along the line; the mark lands in the header; the website is already there underneath.
  function fly() {
    var to = brand() && brandImg.getBoundingClientRect(), from = lgEl.getBoundingClientRect();
    if (to && to.width) {
      var dx = to.left + to.width / 2 - (from.left + from.width / 2), dy = to.top + to.height / 2 - (from.top + from.height / 2), sc = to.width / from.width;
      go(lgEl, [{ transform: 'none' }, { transform: 'translate(' + dx + 'px,' + dy + 'px) scale(' + sc + ')' }], { duration: 600, easing: 'cubic-bezier(.6,0,.2,1)' });
    }
    go(q('.in-top'), [{ transform: 'translateY(0)' }, { transform: 'translateY(-101%)' }], { duration: 700, easing: 'cubic-bezier(.7,0,.2,1)' });
    go(q('.in-bot'), [{ transform: 'translateY(0)' }, { transform: 'translateY(101%)' }], { duration: 700, easing: 'cubic-bezier(.7,0,.2,1)' });
    go(q('.in-rule'), [{ opacity: 1 }, { opacity: 0 }], { duration: 260 });
    [q('.in-word'), q('.in-tag')].forEach(function (e) { go(e, [{ opacity: 1 }, { opacity: 0 }], { duration: 260 }); });
    at(540, function () { finish(false); });
  }

  if (simple) {
    // One 300 ms fade, no motion.
    root.querySelector('.m-hex').setAttribute('stroke-dashoffset', '0');
    ['.m-head', '.m-hdl', '.m-b1', '.m-b2'].forEach(function (s) { q(s).setAttribute('opacity', '1'); });
    q('.in-tag').style.opacity = '1';
    var f = go(root, [{ opacity: 1 }, { opacity: 0 }], { duration: 300, delay: 250, easing: 'linear' });
    f.onfinish = function () { finish(false); };
    return;
  }

  // 0.0 s: a gold line draws out from the middle.
  go(q('.in-rule'), [{ transform: 'scaleX(0)' }, { transform: 'scaleX(1)' }], { duration: 650, easing: 'cubic-bezier(.7,0,.2,1)' });
  // 0.3 s: the hexagon draws itself.
  go(q('.m-hex'), [{ strokeDashoffset: 182 }, { strokeDashoffset: 0 }], { duration: 900, delay: 300, easing: 'cubic-bezier(.5,0,.2,1)' });
  // 0.9 s: the gavel head drops in at an angle, the handle and the two base bars follow.
  go(q('.m-head'), [{ opacity: 0, transform: 'translate(-6px,-8px) rotate(-14deg)' }, { opacity: 1, transform: 'none' }], { duration: 480, delay: 900 });
  go(q('.m-hdl'), [{ opacity: 0, transform: 'translate(6px,6px)' }, { opacity: 1, transform: 'none' }], { duration: 420, delay: 1020 });
  go(q('.m-b1'), [{ opacity: 0, transform: 'translateY(6px)' }, { opacity: 1, transform: 'none' }], { duration: 360, delay: 1160 });
  go(q('.m-b2'), [{ opacity: 0, transform: 'translateY(6px)' }, { opacity: 1, transform: 'none' }], { duration: 360, delay: 1240 });
  // 1.3 s: the name rises letter by letter out of the line; then the tagline.
  [].forEach.call(root.querySelectorAll('.in-word i'), function (c, i) {
    go(c, [{ transform: 'translateY(110%)', opacity: 0 }, { transform: 'translateY(0)', opacity: 1 }], { duration: 520, delay: 1300 + i * 70 });
  });
  go(q('.in-tag'), [{ opacity: 0, transform: 'translateY(6px)' }, { opacity: 1, transform: 'none' }], { duration: 500, delay: 1950 });
  // 2.4 s: the screen splits open along the line and the mark moves into the header.
  at(2400, fly);
})();
