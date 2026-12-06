// Courtroom intro: a wooden gavel strikes its sound block under one warm lamp, then the HAK AKU logo settles into the header.
// Pure SVG, CSS and the Web Animations API. About 3 s, first visit in a session only. No sparks, no glow, no particles.
// No sound: one strike, then the logo.
// Skip with the button, Esc, Enter or a tap. Reduced motion, low memory or Save-Data get a 300 ms fade instead.
(function () {
  'use strict';
  var KEY = 'hakaku_intro_seen';
  // index.html puts a black cover over the page until this file has loaded; it is removed here, or after 5 s if this file never loads.
  function uncover() { var c = document.getElementById('introcover'); if (c) c.remove(); }
  try { if (sessionStorage.getItem(KEY)) return uncover(); sessionStorage.setItem(KEY, '1'); } catch (e) { /* private mode: play it once per page */ }
  if (!document.body || !document.body.animate) return uncover();

  var T = {
    en: { skip: 'Skip intro', label: 'HAK AKU intro', tag: 'Hak · Aduan · Kuatkuasa' },
    ms: { skip: 'Langkau pengenalan', label: 'Pengenalan HAK AKU', tag: 'Hak · Aduan · Kuatkuasa' },
    zh: { skip: '跳过片头', label: 'HAK AKU 片头', tag: 'Hak · Aduan · Kuatkuasa' },
    ta: { skip: 'அறிமுகத்தைத் தவிர்', label: 'HAK AKU அறிமுகம்', tag: 'Hak · Aduan · Kuatkuasa' }
  };
  var lg = (document.documentElement.lang || navigator.language || 'en').slice(0, 2);
  var t = T[lg] || T.en;
  var calm = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var conn = navigator.connection || {};
  var simple = calm || (navigator.deviceMemory && navigator.deviceMemory < 4) || conn.saveData;

  var css = document.createElement('style');
  css.textContent =
    '#intro{position:fixed;inset:0;z-index:9999;overflow:hidden;font-family:Ubuntu,system-ui,sans-serif;color:#fff;background:#0a0604}' +
    '#intro .in-scene{position:absolute;inset:0;opacity:0}' +
    '#intro .in-desk{position:absolute;left:0;right:0;bottom:0;height:46%;background:linear-gradient(180deg,#2b1a0e 0%,#1a0f07 55%,#0d0703 100%);box-shadow:inset 0 1px 0 rgba(255,222,176,.14)}' +
    '#intro .in-lamp{position:absolute;inset:0;background:radial-gradient(ellipse 50% 42% at 40% 44%,rgba(255,206,140,.2),rgba(255,206,140,.05) 55%,transparent 75%)}' +
    '#intro .in-vig{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 46%,transparent 38%,rgba(0,0,0,.82) 100%)}' +
    '#intro .in-stage{position:absolute;left:50%;top:47%;width:min(92vw,460px);aspect-ratio:420/320;transform:translate(-50%,-50%)}' +
    '#intro .in-stage>*{position:absolute;inset:0}' +
    '#intro .in-stage svg{width:100%;height:100%;display:block;overflow:visible}' +
    '#intro .in-gv{transform-origin:74% 12.5%;opacity:0}' +
    '#intro .in-lg{position:absolute;left:50%;top:44%;width:min(30vw,130px);margin:calc(min(30vw,130px) / -2) 0 0 calc(min(30vw,130px) / -2);opacity:0;will-change:transform}' +
    '#intro .in-lg img{width:100%;display:block}' +
    '#intro .in-word{position:absolute;left:0;right:0;top:61%;text-align:center;font-weight:700;font-size:clamp(1.6rem,7vw,2.3rem);letter-spacing:.24em;color:#f3efe6;opacity:0}' +
    '#intro .in-tag{position:absolute;left:0;right:0;top:69%;text-align:center;font-size:clamp(.78rem,3.2vw,.95rem);letter-spacing:.18em;color:#b9aa93;opacity:0}' +
    '#intro .in-btns{position:absolute;right:14px;top:14px;display:flex;gap:8px}' +
    '#intro .in-btns button{min-height:48px;min-width:48px;padding:0 16px;border-radius:999px;border:1px solid rgba(232,196,74,.55);background:rgba(10,6,4,.6);color:#fff;font:inherit;font-weight:700;cursor:pointer}' +
    '#intro .in-btns button:focus-visible{outline:3px solid #E8C44A;outline-offset:2px}';
  document.head.appendChild(css);

  var root = document.createElement('div');
  root.id = 'intro';
  root.setAttribute('role', 'dialog');
  root.setAttribute('aria-label', t.label);

  // Side view, 420 x 320. The block's top is at y = 244; the gavel head rests on it. The gavel turns about the hand, at the top right.
  var defs = '<defs>' +
    '<linearGradient id="hd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7a4a22"/><stop offset=".28" stop-color="#c58b4d"/><stop offset=".5" stop-color="#a86f36"/><stop offset="1" stop-color="#3e230f"/></linearGradient>' +
    '<linearGradient id="hn" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#3d2210"/><stop offset=".4" stop-color="#9a6330"/><stop offset="1" stop-color="#4a2a12"/></linearGradient>' +
    '<linearGradient id="bl" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#4b2c15"/><stop offset=".35" stop-color="#8f5d2f"/><stop offset=".7" stop-color="#6c4421"/><stop offset="1" stop-color="#3a2210"/></linearGradient>' +
    '<radialGradient id="bt" cx=".4" cy=".35" r=".8"><stop offset="0" stop-color="#b9824a"/><stop offset="1" stop-color="#6b4220"/></radialGradient>' +
    '<filter id="sb" x="-30%" y="-100%" width="160%" height="300%"><feGaussianBlur stdDeviation="7"/></filter></defs>';
  var shadow = '<svg viewBox="0 0 420 320" aria-hidden="true" focusable="false">' + defs + '<ellipse cx="150" cy="284" rx="140" ry="16" fill="#000" opacity=".55" filter="url(#sb)"/></svg>';
  var block = '<svg viewBox="0 0 420 320" aria-hidden="true" focusable="false">' +
    '<path d="M56 244v34a94 15 0 0 0 188 0v-34z" fill="url(#bl)"/>' +
    '<ellipse cx="150" cy="244" rx="94" ry="15" fill="url(#bt)"/>' +
    '<ellipse cx="150" cy="244" rx="94" ry="15" fill="none" stroke="#2c1a0b" stroke-width="1" opacity=".5"/>' +
    '<path d="M72 254v22M104 260v22M150 262v22M196 260v22M228 254v22" stroke="#2c1a0b" stroke-width="1" opacity=".18"/></svg>';
  var gavel = '<svg viewBox="0 0 420 320" aria-hidden="true" focusable="false">' +
    '<path d="M148 194L296 46l12 12-148 148z" fill="url(#hn)"/>' +
    '<path d="M300 40l16 16-14 14-16-16z" fill="#2f1a0b"/>' +
    '<path d="M152 196L298 50" stroke="#e0b078" stroke-width="1.4" opacity=".35"/>' +
    '<rect x="98" y="192" width="104" height="50" rx="9" fill="url(#hd)"/>' +
    '<rect x="116" y="192" width="8" height="50" fill="#2d1a0b" opacity=".55"/><rect x="176" y="192" width="8" height="50" fill="#2d1a0b" opacity=".55"/>' +
    '<rect x="104" y="198" width="92" height="6" rx="3" fill="#f4d29d" opacity=".32"/>' +
    '<rect x="98" y="192" width="104" height="50" rx="9" fill="none" stroke="#25140a" stroke-width="1.2" opacity=".6"/></svg>';

  root.innerHTML =
    '<div class="in-scene"><div class="in-desk"></div><div class="in-lamp"></div>' +
    '<div class="in-stage"><div class="in-shd">' + shadow + '</div><div class="in-blk">' + block + '</div><div class="in-gv">' + gavel + '</div></div>' +
    '<div class="in-vig"></div></div>' +
    '<div class="in-lg"><img src="assets/logo.svg" alt=""></div>' +
    '<div class="in-word" aria-hidden="true">HAK AKU</div><div class="in-tag" aria-hidden="true">' + t.tag + '</div>' +
    '<div class="in-btns"><button type="button" class="in-skip">' + t.skip + '</button></div>';
  document.body.insertBefore(root, document.body.firstChild);
  uncover();

  function q(s) { return root.querySelector(s); }
  var lgEl = q('.in-lg'), scene = q('.in-scene'), anims = [], timers = [], done = false;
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
  q('.in-skip').onclick = function (e) { e.stopPropagation(); finish(); };
  root.addEventListener('click', function () { finish(); });
  q('.in-skip').focus();

  function fly() {
    var to = brand() && brandImg.getBoundingClientRect(), from = lgEl.getBoundingClientRect();
    if (to && to.width) {
      var dx = to.left + to.width / 2 - (from.left + from.width / 2), dy = to.top + to.height / 2 - (from.top + from.height / 2), sc = to.width / from.width;
      go(lgEl, [{ transform: 'none' }, { transform: 'translate(' + dx + 'px,' + dy + 'px) scale(' + sc + ')' }], { duration: 520, easing: 'cubic-bezier(.5,0,.2,1)' });
    }
    [q('.in-word'), q('.in-tag'), q('.in-btns')].forEach(function (e) { go(e, [{ opacity: 1 }, { opacity: 0 }], { duration: 300 }); });
    go(root, [{ opacity: 1 }, { opacity: 0 }], { duration: 480, delay: 60, easing: 'ease-in' });
    at(540, function () { finish(false); });
  }

  if (simple) {
    // One 300 ms fade, no motion.
    lgEl.style.opacity = '1'; q('.in-word').style.opacity = '1';
    var f = go(root, [{ opacity: 1 }, { opacity: 0 }], { duration: 300, delay: 250, easing: 'linear' });
    f.onfinish = function () { finish(false); };
    return;
  }

  var gv = q('.in-gv'), blk = q('.in-blk'), shd = q('.in-shd');
  // 0.0 s: the room fades up and the camera creeps in very slowly.
  go(scene, [{ opacity: 0 }, { opacity: 1 }], { duration: 650, easing: 'ease-out' });
  go(q('.in-stage'), [{ transform: 'translate(-50%,-50%) scale(1)' }, { transform: 'translate(-50%,-50%) scale(1.045)' }], { duration: 2600, easing: 'linear' });
  // 0.35 s: the gavel is lifted, a hair of overshoot, and held.
  go(gv, [{ transform: 'rotate(34deg)', opacity: 0 }, { transform: 'rotate(50deg)', opacity: 1, offset: 0.55 }, { transform: 'rotate(47deg)', opacity: 1 }], { duration: 650, delay: 350, easing: 'cubic-bezier(.3,.6,.3,1)' });
  // One strike at 1.0 s: the gavel is raised, comes down fast, rests a moment on the block and settles back with a small rebound.
  go(gv, [
    { transform: 'rotate(47deg)', easing: 'cubic-bezier(.55,0,.9,.55)' },
    { transform: 'rotate(0deg)', offset: 0.36, easing: 'ease-out' },
    { transform: 'rotate(5deg)', offset: 0.55, easing: 'ease-in' },
    { transform: 'rotate(0deg)', offset: 0.72, easing: 'ease-out' },
    { transform: 'rotate(0deg)' }
  ], { duration: 520, delay: 1000, easing: 'linear', composite: 'replace' });
  // The wood takes the blow: the block sinks a hair, the shadow tightens.
  go(blk, [{ transform: 'translateY(0)' }, { transform: 'translateY(2.5px)', offset: 0.3 }, { transform: 'translateY(0)' }], { duration: 160, delay: 1155, easing: 'ease-out', fill: 'none' });
  go(shd, [{ transform: 'scaleX(1)', opacity: 1 }, { transform: 'scaleX(.93)', opacity: 0.8, offset: 0.3 }, { transform: 'scaleX(1)', opacity: 1 }], { duration: 240, delay: 1155, easing: 'ease-out', fill: 'none' });
  // 1.9 s: the room falls dark and the logo comes up.
  go(scene, [{ opacity: 1 }, { opacity: 0 }], { duration: 450, delay: 1900, easing: 'ease-in', composite: 'replace' });
  go(lgEl, [{ opacity: 0, transform: 'translateY(10px)' }, { opacity: 1, transform: 'translateY(0)' }], { duration: 420, delay: 1950, easing: 'cubic-bezier(.2,.7,.2,1)' });
  go(q('.in-word'), [{ opacity: 0, transform: 'translateY(8px)' }, { opacity: 1, transform: 'translateY(0)' }], { duration: 380, delay: 2050 });
  go(q('.in-tag'), [{ opacity: 0 }, { opacity: 1 }], { duration: 360, delay: 2150 });
  // 2.4 s: the logo moves into the header while the rest dissolves.
  at(2400, fly);
})();
