// Court-gavel intro: pure SVG, CSS and the Web Animations API. About 3 s, first visit in a session only.
// Skip with the button, Esc, Enter or a tap. Reduced motion, low memory or Save-Data get a 300 ms fade instead.
(function () {
  'use strict';
  var KEY = 'hakaku_intro_seen';
  // index.html puts a black cover over the page until this file has loaded; it is removed here, or after 5 s if this file never loads.
  function uncover() { var c = document.getElementById('introcover'); if (c) c.remove(); }
  try { if (sessionStorage.getItem(KEY)) return uncover(); sessionStorage.setItem(KEY, '1'); } catch (e) { /* private mode: play it once per page */ }
  if (!document.body || !document.body.animate) return uncover();

  var T = {
    en: { skip: 'Skip intro', on: 'Sound on', off: 'Sound off', label: 'HAK AKU intro', tag: 'Hak · Aduan · Kuatkuasa' },
    ms: { skip: 'Langkau pengenalan', on: 'Bunyi hidup', off: 'Bunyi mati', label: 'Pengenalan HAK AKU', tag: 'Hak · Aduan · Kuatkuasa' },
    zh: { skip: '跳过片头', on: '开启声音', off: '关闭声音', label: 'HAK AKU 片头', tag: 'Hak · Aduan · Kuatkuasa' },
    ta: { skip: 'அறிமுகத்தைத் தவிர்', on: 'ஒலி இயக்கு', off: 'ஒலி நிறுத்து', label: 'HAK AKU அறிமுகம்', tag: 'Hak · Aduan · Kuatkuasa' }
  };
  var lg = (document.documentElement.lang || navigator.language || 'en').slice(0, 2);
  var t = T[lg] || T.en;
  var calm = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var conn = navigator.connection || {};
  var simple = calm || (navigator.deviceMemory && navigator.deviceMemory < 4) || conn.saveData;

  var css = document.createElement('style');
  css.textContent =
    '#intro{position:fixed;inset:0;z-index:9999;overflow:hidden;font-family:Ubuntu,system-ui,sans-serif;color:#fff}' +
    '#intro .in-veil{position:absolute;inset:0;background:#000}' +
    '#intro .in-spot{position:absolute;inset:0;opacity:0;background:radial-gradient(60% 55% at 50% 46%,rgba(255,226,150,.28),rgba(40,70,120,.14) 45%,transparent 75%),radial-gradient(110% 90% at 50% 50%,transparent 45%,rgba(0,0,0,.85) 100%)}' +
    '#intro .in-stage{position:absolute;left:50%;top:50%;width:min(88vw,460px);aspect-ratio:1;transform:translate(-50%,-50%)}' +
    '#intro .in-stage>*{position:absolute}' +
    '#intro .in-mote{width:3px;height:3px;border-radius:50%;background:#ffe9a8;opacity:0}' +
    '#intro .in-blk{left:12%;top:77%;width:56%;height:9%;border-radius:10px 10px 6px 6px;opacity:0;' +
    'background:repeating-linear-gradient(92deg,rgba(0,0,0,.18) 0 2px,transparent 2px 7px),linear-gradient(180deg,#8a5a2b,#4a2c12);box-shadow:0 14px 30px rgba(0,0,0,.6),inset 0 2px 0 rgba(255,220,160,.35)}' +
    '#intro .in-gv{left:8%;top:22%;width:84%;transform-origin:80% 68%;opacity:0}' +
    '#intro .in-gv.in-ghost{opacity:0}' +
    '#intro .in-gv svg,#intro .in-hex svg{width:100%;height:auto;display:block;overflow:visible}' +
    '#intro canvas{left:-25%;top:-25%;width:150%;height:150%;pointer-events:none}' +
    '#intro .in-flash{inset:-50%;background:radial-gradient(circle at 31% 77%,#fff8dc,rgba(255,236,170,.6) 25%,transparent 60%);opacity:0}' +
    '#intro .in-ring{left:31%;top:77%;width:30%;aspect-ratio:1;margin:-15% 0 0 -15%;border-radius:50%;border:3px solid #E8C44A;opacity:0;box-shadow:0 0 24px rgba(232,196,74,.7)}' +
    '#intro .in-hex{left:50%;top:44%;width:46%;margin:-23% 0 0 -23%;opacity:0}' +
    '#intro .in-lg{left:50%;top:44%;width:30%;margin:-15% 0 0 -15%;opacity:0;will-change:transform}' +
    '#intro .in-lg img{width:100%;display:block}' +
    '#intro .in-sweep{position:absolute;inset:0;-webkit-mask:url(assets/logo.svg) center/contain no-repeat;mask:url(assets/logo.svg) center/contain no-repeat;overflow:hidden}' +
    '#intro .in-sweep i{position:absolute;inset:0;background:linear-gradient(105deg,transparent 35%,rgba(255,243,196,.95) 50%,transparent 65%);transform:translateX(-120%)}' +
    '#intro .in-word{left:0;right:0;top:66%;text-align:center;font-weight:700;font-size:clamp(1.6rem,7vw,2.4rem);letter-spacing:.22em;color:#E8C44A;min-height:1.3em}' +
    '#intro .in-tag{left:0;right:0;top:76%;text-align:center;font-size:clamp(.8rem,3.2vw,1rem);letter-spacing:.16em;color:#cfdbea;min-height:1.4em}' +
    '#intro .in-btns{position:absolute;right:14px;top:14px;display:flex;gap:8px}' +
    '#intro .in-btns button{min-height:48px;min-width:48px;padding:0 16px;border-radius:999px;border:1px solid rgba(232,196,74,.6);background:rgba(11,29,51,.7);color:#fff;font:inherit;font-weight:700;cursor:pointer}' +
    '#intro .in-btns button:focus-visible{outline:3px solid #E8C44A;outline-offset:2px}';
  document.head.appendChild(css);

  var root = document.createElement('div');
  root.id = 'intro';
  root.setAttribute('role', 'dialog');
  root.setAttribute('aria-label', t.label);
  var motes = '';
  for (var m = 0; m < 14; m++) motes += '<i class="in-mote" style="left:' + (8 + Math.random() * 84).toFixed(1) + '%;top:' + (12 + Math.random() * 66).toFixed(1) + '%"></i>';
  var gavel = '<svg viewBox="0 0 300 220" aria-hidden="true" focusable="false"><defs>' +
    '<linearGradient id="gw" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#5a3519"/><stop offset=".45" stop-color="#b57a3c"/><stop offset="1" stop-color="#4a2c12"/></linearGradient>' +
    '<linearGradient id="gh" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8d5a2a"/><stop offset=".5" stop-color="#c58a46"/><stop offset="1" stop-color="#5b3517"/></linearGradient>' +
    '<linearGradient id="gg" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#b8942c"/><stop offset=".5" stop-color="#ffe58a"/><stop offset="1" stop-color="#a47f1f"/></linearGradient></defs>' +
    '<rect x="96" y="143" width="150" height="14" rx="7" fill="url(#gw)"/>' +
    '<rect x="238" y="140" width="22" height="20" rx="8" fill="url(#gg)"/>' +
    '<rect x="56" y="106" width="52" height="92" rx="12" fill="url(#gh)"/>' +
    '<rect x="52" y="116" width="60" height="10" rx="4" fill="url(#gg)"/><rect x="52" y="178" width="60" height="10" rx="4" fill="url(#gg)"/>' +
    '<rect x="62" y="110" width="8" height="84" rx="4" fill="#fff" opacity=".18"/></svg>';
  var hex = '<svg viewBox="0 0 100 100" aria-hidden="true" focusable="false"><polygon points="50,4 90,27 90,73 50,96 10,73 10,27" fill="none" stroke="#E8C44A" stroke-width="2.5" stroke-linejoin="round"/></svg>';
  root.innerHTML =
    '<div class="in-veil"></div><div class="in-spot"></div>' +
    '<div class="in-stage">' + motes + '<div class="in-blk"></div>' +
    '<div class="in-gv in-ghost">' + gavel.replace(/id="g(w|h|g)"/g, 'id="x$1"').replace(/url\(#g(w|h|g)\)/g, 'url(#x$1)') + '</div>' +
    '<div class="in-gv">' + gavel + '</div>' +
    '<canvas></canvas><div class="in-flash"></div><div class="in-ring"></div><div class="in-hex">' + hex + '</div>' +
    '<div class="in-lg"><img src="assets/logo.svg" alt=""><div class="in-sweep"><i></i></div></div>' +
    '<div class="in-word" aria-hidden="true"></div><div class="in-tag" aria-hidden="true"></div></div>' +
    '<div class="in-btns"><button type="button" class="in-snd" aria-pressed="false">' + t.off + '</button><button type="button" class="in-skip">' + t.skip + '</button></div>';
  document.body.insertBefore(root, document.body.firstChild);
  uncover();

  function q(s) { return root.querySelector(s); }
  var stage = q('.in-stage'), veil = q('.in-veil'), lgEl = q('.in-lg'), anims = [], timers = [], done = false, sound = false, ac = null;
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
  q('.in-snd').onclick = function (e) {
    e.stopPropagation();
    sound = !sound;
    this.setAttribute('aria-pressed', String(sound));
    this.textContent = sound ? t.on : t.off;
    if (sound) knock();
  };
  q('.in-skip').focus();

  // A short synthesized knock. It plays only after the person has turned sound on.
  function knock() {
    try {
      ac = ac || new (window.AudioContext || window.webkitAudioContext)();
      var o = ac.createOscillator(), g = ac.createGain(), n = ac.currentTime;
      o.type = 'triangle'; o.frequency.setValueAtTime(190, n); o.frequency.exponentialRampToValueAtTime(70, n + .12);
      g.gain.setValueAtTime(.5, n); g.gain.exponentialRampToValueAtTime(.001, n + .22);
      o.connect(g); g.connect(ac.destination); o.start(n); o.stop(n + .25);
    } catch (e) { /* no audio: fine */ }
  }

  // Gold sparks from the point of impact.
  function burst() {
    var cv = q('canvas'), r = stage.getBoundingClientRect(), dpr = Math.min(window.devicePixelRatio || 1, 1.5);
    cv.width = r.width * 1.5 * dpr; cv.height = r.height * 1.5 * dpr;
    var c = cv.getContext('2d');
    if (!c) return;
    c.scale(dpr, dpr);
    var ps = [], i, ox = r.width * (.25 + .31), oy = r.height * (.25 + .77);
    for (i = 0; i < 36; i++) {
      var an = -Math.PI * Math.random(), v = 40 + Math.random() * 120;
      ps.push({ x: ox, y: oy, vx: Math.cos(an) * v, vy: Math.sin(an) * v - 20, r: 1 + Math.random() * 2.2 });
    }
    var t0 = null;
    (function tick(ts) {
      t0 = t0 || ts;
      var k = (ts - t0) / 650;
      c.clearRect(0, 0, r.width * 1.5, r.height * 1.5);
      if (k >= 1 || done) return;
      ps.forEach(function (p) {
        p.x += p.vx * .016; p.y += p.vy * .016; p.vy += 260 * .016;
        c.globalAlpha = 1 - k; c.fillStyle = '#ffd96a';
        c.beginPath(); c.arc(p.x, p.y, p.r, 0, 6.283); c.fill();
      });
      requestAnimationFrame(tick);
    })(performance.now());
  }

  function type(el, text, ms, from) {
    var i = 0, step = ms / text.length;
    function next() { if (done) return; el.textContent = text.slice(0, ++i); if (i < text.length) timers.push(setTimeout(next, step)); }
    at(from, next);
  }

  function fly() {
    var to = brand() && brandImg.getBoundingClientRect(), from = lgEl.getBoundingClientRect();
    if (to && to.width) {
      var dx = to.left + to.width / 2 - (from.left + from.width / 2), dy = to.top + to.height / 2 - (from.top + from.height / 2), sc = to.width / from.width;
      go(lgEl, [{ transform: 'none' }, { transform: 'translate(' + dx + 'px,' + dy + 'px) scale(' + sc + ')' }], { duration: 520, easing: 'cubic-bezier(.5,0,.2,1)' });
    }
    [q('.in-word'), q('.in-tag'), q('.in-hex'), q('.in-spot'), q('.in-btns')].forEach(function (e) { go(e, [{ opacity: 1 }, { opacity: 0 }], { duration: 300 }); });
    go(veil, [{ opacity: 1 }, { opacity: 0 }], { duration: 520 });
    at(560, function () { finish(false); });
  }

  if (simple) {
    // One 300 ms fade, no motion.
    lgEl.style.opacity = '1'; q('.in-word').textContent = 'HAK AKU';
    var f = go(root, [{ opacity: 1 }, { opacity: 0 }], { duration: 300, delay: 250, easing: 'linear' });
    f.onfinish = function () { finish(false); };
    return;
  }

  // 0.0 s: black to a courtroom: spotlight, sound block, dust.
  go(q('.in-spot'), [{ opacity: 0 }, { opacity: 1 }], { duration: 600 });
  go(q('.in-blk'), [{ opacity: 0 }, { opacity: 1 }], { duration: 500, delay: 100 });
  [].forEach.call(root.querySelectorAll('.in-mote'), function (mt) {
    var d = 2400 + Math.random() * 1600;
    go(mt, [{ opacity: 0, transform: 'translate(0,0)' }, { opacity: .8, offset: .3 }, { opacity: 0, transform: 'translate(' + (Math.random() * 30 - 15) + 'px,-' + (20 + Math.random() * 30) + 'px)' }], { duration: d, delay: Math.random() * 500, easing: 'ease-in-out' });
  });
  // 0.6 s: the gavel rises, then swings down; a ghost trails it for the motion blur.
  var gv = root.querySelectorAll('.in-gv'), ghost = gv[0], real = gv[1];
  go(real, [{ opacity: 0, transform: 'rotate(10deg) translateY(30px)' }, { opacity: 1, transform: 'rotate(40deg)' }], { duration: 450, delay: 600 });
  go(real, [{ transform: 'rotate(40deg)' }, { transform: 'rotate(44deg)', offset: .4 }, { transform: 'rotate(-2deg)' }], { duration: 300, delay: 1050, easing: 'cubic-bezier(.6,0,1,.6)', composite: 'replace' });
  go(ghost, [{ opacity: 0, transform: 'rotate(40deg)' }, { opacity: .35, transform: 'rotate(18deg)', offset: .5 }, { opacity: 0, transform: 'rotate(-2deg)' }], { duration: 300, delay: 1070, easing: 'linear' });
  // 1.3 s: impact.
  at(1330, function () {
    if (sound) knock();
    go(stage, [{ transform: 'translate(-50%,-50%)' }, { transform: 'translate(calc(-50% + 7px),calc(-50% + 4px))', offset: .25 }, { transform: 'translate(calc(-50% - 6px),calc(-50% - 3px))', offset: .6 }, { transform: 'translate(-50%,-50%)' }], { duration: 120, easing: 'linear', fill: 'none' });
    go(q('.in-flash'), [{ opacity: .95 }, { opacity: 0 }], { duration: 320, easing: 'ease-out' });
    go(q('.in-ring'), [{ opacity: 1, transform: 'scale(.1)' }, { opacity: 0, transform: 'scale(5)' }], { duration: 700, easing: 'cubic-bezier(.1,.7,.2,1)' });
    burst();
  });
  // 1.5 s: the gavel steps back; the ring becomes the hexagon and the logo builds with a gold sweep.
  at(1480, function () {
    go(real, [{ opacity: 1 }, { opacity: 0 }], { duration: 260, fill: 'forwards' });
    go(q('.in-blk'), [{ opacity: 1 }, { opacity: 0 }], { duration: 260 });
    go(q('.in-hex'), [{ opacity: 0, transform: 'scale(.6)' }, { opacity: 1, transform: 'scale(1)' }], { duration: 420 });
    go(lgEl, [{ opacity: 0, transform: 'scale(.7)' }, { opacity: 1, transform: 'scale(1)' }], { duration: 480, delay: 120 });
    go(q('.in-sweep i'), [{ transform: 'translateX(-120%)' }, { transform: 'translateX(120%)' }], { duration: 650, delay: 350, easing: 'ease-in-out' });
  });
  type(q('.in-word'), 'HAK AKU', 380, 1900);
  type(q('.in-tag'), t.tag, 450, 2050);
  // 2.5 s: the logo flies into the header while the intro dissolves.
  at(2500, fly);
})();
