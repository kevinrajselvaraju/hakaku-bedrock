// Courtroom intro: a wooden gavel strikes its sound block under one warm lamp, then the HAK AKU logo settles into the header.
// Pure SVG, CSS and the Web Animations API. About 3 s, first visit in a session only. No sparks, no glow, no particles.
// The sound is a synthesized wooden knock. Browsers keep sound blocked until the visitor has touched the page, so on a first visit it may stay silent; the button turns it on or off.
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
  var shadow = '<svg viewBox="0 0 420 320" aria-hidden="true" focusable="false">' + defs + '<ellipse cx="150" cy="284" rx="112" ry="14" fill="#000" opacity=".55" filter="url(#sb)"/></svg>';
  var block = '<svg viewBox="0 0 420 320" aria-hidden="true" focusable="false">' +
    '<path d="M82 244v34a68 12 0 0 0 136 0v-34z" fill="url(#bl)"/>' +
    '<ellipse cx="150" cy="244" rx="68" ry="12" fill="url(#bt)"/>' +
    '<ellipse cx="150" cy="244" rx="68" ry="12" fill="none" stroke="#2c1a0b" stroke-width="1" opacity=".5"/>' +
    '<path d="M92 252v22M120 258v22M150 260v22M180 258v22M208 252v22" stroke="#2c1a0b" stroke-width="1" opacity=".18"/></svg>';
  var gavel = '<svg viewBox="0 0 420 320" aria-hidden="true" focusable="false">' +
    '<path d="M148 194L296 46l12 12-148 148z" fill="url(#hn)"/>' +
    '<path d="M300 40l16 16-14 14-16-16z" fill="#2f1a0b"/>' +
    '<path d="M152 196L298 50" stroke="#e0b078" stroke-width="1.4" opacity=".35"/>' +
    '<rect x="84" y="190" width="132" height="52" rx="9" fill="url(#hd)"/>' +
    '<rect x="108" y="190" width="9" height="52" fill="#2d1a0b" opacity=".55"/><rect x="183" y="190" width="9" height="52" fill="#2d1a0b" opacity=".55"/>' +
    '<rect x="90" y="196" width="120" height="6" rx="3" fill="#f4d29d" opacity=".32"/>' +
    '<rect x="84" y="190" width="132" height="52" rx="9" fill="none" stroke="#25140a" stroke-width="1.2" opacity=".6"/></svg>';

  root.innerHTML =
    '<div class="in-scene"><div class="in-desk"></div><div class="in-lamp"></div>' +
    '<div class="in-stage"><div class="in-shd">' + shadow + '</div><div class="in-blk">' + block + '</div><div class="in-gv">' + gavel + '</div></div>' +
    '<div class="in-vig"></div></div>' +
    '<div class="in-lg"><img src="assets/logo.svg" alt=""></div>' +
    '<div class="in-word" aria-hidden="true">HAK AKU</div><div class="in-tag" aria-hidden="true">' + t.tag + '</div>' +
    '<div class="in-btns"><button type="button" class="in-snd" aria-pressed="true">' + t.on + '</button><button type="button" class="in-skip">' + t.skip + '</button></div>';
  document.body.insertBefore(root, document.body.firstChild);
  uncover();

  function q(s) { return root.querySelector(s); }
  var lgEl = q('.in-lg'), scene = q('.in-scene'), anims = [], timers = [], done = false, sound = true, ac = null;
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

  // A dull wooden knock: a short burst of filtered noise for the crack, a low thump for the body and a brief resonance of the block.
  function knock() {
    try {
      ac = ac || new (window.AudioContext || window.webkitAudioContext)();
      if (ac.state === 'suspended') ac.resume();
      if (ac.state !== 'running') return;
      var n = ac.currentTime, len = Math.floor(ac.sampleRate * 0.12), buf = ac.createBuffer(1, len, ac.sampleRate), d = buf.getChannelData(0), i;
      for (i = 0; i < len; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / len, 4);
      var src = ac.createBufferSource(), bp = ac.createBiquadFilter(), g1 = ac.createGain();
      src.buffer = buf; bp.type = 'bandpass'; bp.frequency.value = 1500; bp.Q.value = 0.7; g1.gain.value = 0.8;
      src.connect(bp); bp.connect(g1); g1.connect(ac.destination); src.start(n);
      var o = ac.createOscillator(), g2 = ac.createGain();
      o.type = 'sine'; o.frequency.setValueAtTime(190, n); o.frequency.exponentialRampToValueAtTime(62, n + 0.16);
      g2.gain.setValueAtTime(0.9, n); g2.gain.exponentialRampToValueAtTime(0.001, n + 0.3);
      o.connect(g2); g2.connect(ac.destination); o.start(n); o.stop(n + 0.32);
      var r = ac.createOscillator(), g3 = ac.createGain();
      r.type = 'triangle'; r.frequency.value = 420;
      g3.gain.setValueAtTime(0.22, n); g3.gain.exponentialRampToValueAtTime(0.001, n + 0.09);
      r.connect(g3); g3.connect(ac.destination); r.start(n); r.stop(n + 0.1);
    } catch (e) { /* no audio: fine */ }
  }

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
  // Three strikes, like a judge calling a court to order: 0.85 s, 1.28 s and 1.71 s. Each one speeds up all the way down, hits, and rebounds a little.
  [850, 1280, 1710].forEach(function (d, k) {
    var from = k ? 36 : 47, lift = k < 2 ? 36 : 0;
    go(gv, [
      { transform: 'rotate(' + from + 'deg)', easing: 'cubic-bezier(.55,0,.9,.55)' },
      { transform: 'rotate(0deg)', offset: 0.36, easing: 'ease-out' },
      { transform: 'rotate(7deg)', offset: 0.52, easing: 'ease-in' },
      { transform: 'rotate(0deg)', offset: 0.64, easing: 'ease-out' },
      { transform: 'rotate(' + lift + 'deg)' }
    ], { duration: 430, delay: d, easing: 'linear', composite: 'replace' });
    // The wood takes the blow: the block sinks a hair, the shadow tightens.
    go(blk, [{ transform: 'translateY(0)' }, { transform: 'translateY(2.5px)', offset: 0.3 }, { transform: 'translateY(0)' }], { duration: 160, delay: d + 155, easing: 'ease-out', fill: 'none' });
    go(shd, [{ transform: 'scaleX(1)', opacity: 1 }, { transform: 'scaleX(.93)', opacity: 0.8, offset: 0.3 }, { transform: 'scaleX(1)', opacity: 1 }], { duration: 240, delay: d + 155, easing: 'ease-out', fill: 'none' });
    at(d + 155, function () { if (sound) knock(); });
  });
  // 2.1 s: the room falls dark and the logo comes up.
  go(scene, [{ opacity: 1 }, { opacity: 0 }], { duration: 450, delay: 2100, easing: 'ease-in', composite: 'replace' });
  go(lgEl, [{ opacity: 0, transform: 'translateY(10px)' }, { opacity: 1, transform: 'translateY(0)' }], { duration: 420, delay: 2150, easing: 'cubic-bezier(.2,.7,.2,1)' });
  go(q('.in-word'), [{ opacity: 0, transform: 'translateY(8px)' }, { opacity: 1, transform: 'translateY(0)' }], { duration: 380, delay: 2250 });
  go(q('.in-tag'), [{ opacity: 0 }, { opacity: 1 }], { duration: 360, delay: 2350 });
  // 2.6 s: the logo moves into the header while the rest dissolves.
  at(2600, fly);
})();
