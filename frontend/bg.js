// Living background: soft aurora blobs and a particle field on one fixed canvas, with a little parallax, plus a few twinkling glitter dots.
// 30 fps at most, paused when the tab is hidden, one still frame when motion is reduced. The page works without it.
(function () {
  'use strict';
  var host = document.querySelector('.bg');
  if (!host || !document.createElement('canvas').getContext) return;
  var calm = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var conn = navigator.connection || {};
  var lowEnd = (navigator.deviceMemory && navigator.deviceMemory < 4) || conn.saveData;
  var phone = Math.min(innerWidth, innerHeight) < 768;
  var cv = document.createElement('canvas');
  cv.className = 'bgcv';
  cv.setAttribute('aria-hidden', 'true');
  host.insertBefore(cv, host.firstChild);
  host.classList.add('live');
  // Glitter: a handful of tiny sparkles that fade in and out, each on its own rhythm. CSS does the animating, so this costs nothing per frame.
  for (var g = 0; g < (lowEnd ? 10 : phone ? 14 : 22); g++) {
    var sp = document.createElement('i');
    sp.className = 'gl';
    sp.style.cssText = '--x:' + (Math.random() * 100).toFixed(1) + '%;--y:' + (Math.random() * 100).toFixed(1) + '%;--s:' + (1.5 + Math.random() * 1.8).toFixed(1) + 'px;--d:' + (3 + Math.random() * 4).toFixed(1) + 's;--w:-' + (Math.random() * 7).toFixed(1) + 's';
    host.appendChild(sp);
  }
  // Constellation: the scales of justice drawn as a star map. Its joints sit on the corners of the gold triangle pattern, so it lines up with the background.
  var NS = 'http://www.w3.org/2000/svg';
  var cons = document.createElement('div');
  cons.className = 'cons';
  cons.setAttribute('aria-hidden', 'true');
  var st = [[168, 0], [168, 56], [168, 224], [112, 224], [224, 224], [56, 56], [280, 56], [0, 168], [112, 168], [224, 168], [336, 168]];
  var dots = st.map(function (p, i) { return '<circle class="cn' + (i % 3) + '" cx="' + p[0] + '" cy="' + p[1] + '" r="' + (i < 2 ? 3 : 2.2) + '"/>'; }).join('');
  var pan = function (x) {
    return '<g class="cpan" style="transform-origin:' + x + 'px 56px"><path d="M' + x + ' 56L' + (x - 56) + ' 168M' + x + ' 56L' + (x + 56) + ' 168M' + (x - 56) + ' 168Q' + x + ' 224 ' + (x + 56) + ' 168"/>'
      + '<circle class="cn1" cx="' + (x - 56) + '" cy="168" r="2.2"/><circle class="cn2" cx="' + (x + 56) + '" cy="168" r="2.2"/></g>';
  };
  cons.innerHTML = '<svg viewBox="0 0 336 280" xmlns="' + NS + '"><g class="cfix"><path d="M168 0V224M112 224H224"/><circle class="cn0" cx="168" cy="0" r="3"/><circle class="cn1" cx="168" cy="224" r="2.2"/><circle class="cn2" cx="112" cy="224" r="2.2"/><circle class="cn0" cx="224" cy="224" r="2.2"/></g>'
    + '<g class="cbeam"><path d="M56 56H280"/><circle class="cn0" cx="168" cy="56" r="3"/>' + pan(56) + pan(280) + '</g>'
    + '<circle class="cn2" cx="24" cy="24" r="1.4"/><circle class="cn1" cx="300" cy="12" r="1.4"/><circle class="cn0" cx="318" cy="250" r="1.4"/></svg>';
  host.appendChild(cons);
  var ctx = cv.getContext('2d');
  // The blobs are soft, so a quarter of the pixels is enough and keeps the page light (device pixel ratio never above 1.5).
  var dpr = Math.min(window.devicePixelRatio || 1, 1.5) * 0.5;
  var W = 0, H = 0;
  var COLORS = ['rgba(40,110,190,', 'rgba(232,196,74,', 'rgba(30,150,170,', 'rgba(90,70,170,'];
  var blobs = [], dots = [], px = 0, py = 0, tx = 0, ty = 0, raf = 0, last = 0, running = false;
  var nBlobs = lowEnd ? 3 : 4, nDots = lowEnd ? 16 : phone ? 26 : 44;

  function rnd(a, b) { return a + Math.random() * (b - a); }
  function size() {
    W = innerWidth; H = innerHeight;
    cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr);
    cv.style.width = W + 'px'; cv.style.height = H + 'px';
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  }
  function seed() {
    blobs = []; dots = [];
    for (var i = 0; i < nBlobs; i++) blobs.push({ c: COLORS[i], x: rnd(.1, .9), y: rnd(.1, .9), r: rnd(.35, .6), a: i === 1 ? .1 : .2, sx: rnd(.04, .09), sy: rnd(.04, .09), p: rnd(0, 6.28), q: rnd(0, 6.28) });
    for (var j = 0; j < nDots; j++) dots.push({ x: Math.random(), y: Math.random(), z: rnd(.3, 1), s: rnd(.6, 1.8), v: rnd(.004, .012), p: rnd(0, 6.28) });
  }
  function draw(t) {
    ctx.clearRect(0, 0, W, H);
    ctx.globalCompositeOperation = 'lighter';
    var R = Math.max(W, H);
    blobs.forEach(function (b) {
      var x = (b.x + Math.sin(t * b.sx + b.p) * .12) * W + px * 14, y = (b.y + Math.cos(t * b.sy + b.q) * .12) * H + py * 14;
      var g = ctx.createRadialGradient(x, y, 0, x, y, b.r * R);
      g.addColorStop(0, b.c + b.a + ')'); g.addColorStop(1, b.c + '0)');
      ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    });
    ctx.globalCompositeOperation = 'source-over';
    dots.forEach(function (d) {
      var y = ((d.y - t * d.v * .6) % 1 + 1) % 1;
      var x = d.x * W + px * 26 * d.z, yy = y * H + py * 26 * d.z;
      ctx.globalAlpha = .12 + .4 * d.z * (.6 + .4 * Math.sin(t * .8 + d.p));
      ctx.fillStyle = '#E8C44A';
      ctx.beginPath(); ctx.arc(x, yy, d.s * d.z, 0, 6.283); ctx.fill();
    });
    ctx.globalAlpha = 1;
  }
  function frame(ts) {
    raf = 0;
    if (!running) return;
    raf = requestAnimationFrame(frame);
    if (ts - last < 33) return; // about 30 fps
    last = ts;
    px += (tx - px) * .06; py += (ty - py) * .06;
    draw(ts / 1000);
  }
  function start() { if (calm || running) return; running = true; last = 0; raf = requestAnimationFrame(frame); }
  function stop() { running = false; if (raf) cancelAnimationFrame(raf); raf = 0; }

  size(); seed(); draw(0);
  if (calm) {
    addEventListener('resize', function () { size(); draw(0); });
    return;
  }
  document.addEventListener('visibilitychange', function () { document.hidden ? stop() : start(); });
  addEventListener('resize', function () { size(); seed(); });
  addEventListener('pagehide', stop);
  addEventListener('pageshow', function () { if (!document.hidden) start(); });
  // Parallax: the mouse on a desktop, the tilt of the phone after the first touch (some phones ask permission).
  addEventListener('pointermove', function (e) {
    if (e.pointerType === 'touch') return;
    tx = e.clientX / W - .5; ty = e.clientY / H - .5;
  }, { passive: true });
  function tilt(e) {
    if (e.gamma == null) return;
    tx = Math.max(-.5, Math.min(.5, e.gamma / 60)); ty = Math.max(-.5, Math.min(.5, (e.beta - 45) / 90));
  }
  if (phone && 'DeviceOrientationEvent' in window) {
    var ask = function () {
      removeEventListener('pointerdown', ask);
      var D = window.DeviceOrientationEvent;
      if (D && typeof D.requestPermission === 'function') {
        D.requestPermission().then(function (s) { if (s === 'granted') addEventListener('deviceorientation', tilt); }).catch(function () {});
      } else addEventListener('deviceorientation', tilt);
    };
    addEventListener('pointerdown', ask);
  }
  // Wait for the intro to finish so the first paint is not competing with the canvas.
  if (document.getElementById('intro')) document.addEventListener('hakaku:intro-done', start, { once: true });
  else start();
})();
