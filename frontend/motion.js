// Text and number motion shared by every page. Nothing here changes what the page says; it only changes when words appear.
// Everything is skipped when the visitor asks for reduced motion.
(function () {
  'use strict';
  var calm = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var CJK = /[㐀-鿿豈-﫿]/;

  // Words fade up one after another. Chinese has no spaces, so it goes character by character.
  function split(el) {
    var walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT, null), nodes = [], n, i = 0;
    while ((n = walker.nextNode())) if (n.nodeValue.trim()) nodes.push(n);
    nodes.forEach(function (t) {
      var frag = document.createDocumentFragment();
      t.nodeValue.split(/(\s+)/).forEach(function (token) {
        if (!token) return;
        if (/^\s+$/.test(token)) { frag.appendChild(document.createTextNode(token)); return; }
        (CJK.test(token) ? Array.from(token) : [token]).forEach(function (piece) {
          var s = document.createElement('span');
          s.className = 'w';
          s.style.setProperty('--w', Math.min(i++, 26));
          s.textContent = piece;
          frag.appendChild(s);
        });
      });
      t.parentNode.replaceChild(frag, t);
    });
  }
  function reveal(el) {
    if (calm || !el) return;
    var again = el.classList.contains('wplay');
    if (!el.querySelector('.w')) split(el);
    if (again) { el.classList.remove('wplay'); void el.offsetWidth; }
    el.classList.add('wplay');
  }

  // Lines of an answer appear top to bottom.
  function lines(list) {
    if (calm) return;
    var k = 0;
    [].forEach.call(list, function (el) {
      if (el.classList.contains('ln')) { el.classList.remove('ln'); void el.offsetWidth; }
      el.style.setProperty('--l', Math.min(k++, 14));
      el.classList.add('ln');
    });
  }

  // A number counts up to its value and ends on exactly the text it was given.
  function count(el) {
    if (calm) return;
    var text = el.textContent, m = /-?\d[\d,]*\.?\d*/.exec(text);
    if (!m) return;
    var raw = m[0], to = parseFloat(raw.replace(/,/g, '')), dec = (raw.split('.')[1] || '').length, comma = raw.indexOf(',') >= 0;
    if (!isFinite(to) || to === 0) return;
    var pre = text.slice(0, m.index), post = text.slice(m.index + raw.length), t0 = null;
    el.__last = text;
    el.__busy = true;
    function fmt(v) {
      var s = v.toFixed(dec);
      if (comma) s = Number(s).toLocaleString('en-US', { minimumFractionDigits: dec, maximumFractionDigits: dec });
      return pre + s + post;
    }
    (function tick(ts) {
      t0 = t0 || ts;
      var k = Math.min(1, (ts - t0) / 800);
      if (k < 1) { el.textContent = fmt(to * (1 - Math.pow(1 - k, 3))); requestAnimationFrame(tick); }
      else { el.textContent = text; el.__busy = false; }
    })(performance.now());
  }
  function watchCounts() {
    if (calm || !window.MutationObserver) return;
    [].forEach.call(document.querySelectorAll('[data-count]'), function (el) {
      new MutationObserver(function () {
        if (el.__busy || el.textContent === el.__last) return;
        count(el);
      }).observe(el, { childList: true, characterData: true, subtree: true });
      if (el.textContent.trim()) count(el);
    });
  }

  // Blocks of a page rise into place as they scroll into view.
  var RV = 'main.wrap>p.small:has(+.cta),main.wrap>.cta,main.wrap section';
  function scrollReveal() {
    if (calm || !('IntersectionObserver' in window)) return;
    var io = new IntersectionObserver(function (entries) {
      entries.filter(function (e) { return e.isIntersecting; })
        .sort(function (a, b) { return a.boundingClientRect.top - b.boundingClientRect.top || a.boundingClientRect.left - b.boundingClientRect.left; })
        .forEach(function (e, i) {
          var el = e.target;
          el.style.transitionDelay = Math.min(i, 8) * 70 + 'ms';
          el.classList.add('in');
          io.unobserve(el);
          setTimeout(function () { el.classList.remove('rv', 'in'); el.style.transitionDelay = ''; }, 1600);
        });
    }, { rootMargin: '0px 0px -6% 0px', threshold: 0.05 });
    [].forEach.call(document.querySelectorAll(RV), function (el) { el.classList.add('rv'); io.observe(el); });
  }

  // The gold highlight in the "Learn your rights" menu glides between topics: on hover or focus,
  // and from the topic you left to the topic you opened when the next page loads.
  function sidePill() {
    var nav = document.querySelector('nav.side');
    if (!nav) return;
    var pill = document.createElement('span'), now = null;
    pill.className = 'sidepill';
    pill.setAttribute('aria-hidden', 'true');
    nav.appendChild(pill);
    nav.classList.add('has-pill');
    function cur() { return nav.querySelector('a[aria-current=page]'); }
    function key(a) { return a.getAttribute('href').replace(/^.*\//, '').replace(/#.*$/, ''); }
    function find(k) { return [].filter.call(nav.querySelectorAll('a'), function (a) { return key(a) === k; })[0]; }
    function put(a) {
      [].forEach.call(nav.querySelectorAll('a.on'), function (x) { x.classList.remove('on'); });
      if (!a) { pill.style.opacity = '0'; now = null; return; }
      a.classList.add('on');
      pill.style.transform = 'translate(' + a.offsetLeft + 'px,' + a.offsetTop + 'px)';
      pill.style.width = a.offsetWidth + 'px';
      pill.style.height = a.offsetHeight + 'px';
      pill.style.opacity = '1';
      now = a;
    }
    function rest() { put(cur()); }
    var c = cur(), from = null;
    try { from = sessionStorage.getItem('hakaku-side'); } catch (e) {}
    var start = c && from && from !== key(c) && !calm ? find(from) : null;
    if (start) {
      pill.style.transition = 'none';
      put(start);
      void pill.offsetWidth;
      pill.style.transition = '';
    }
    put(c);
    nav.addEventListener('click', function (e) {
      var a = e.target.closest && e.target.closest('a');
      if (a) { try { sessionStorage.setItem('hakaku-side', key(a)); } catch (x) {} }
    });
    nav.addEventListener('mouseover', function (e) { var a = e.target.closest && e.target.closest('a'); if (a && a !== now) put(a); });
    nav.addEventListener('focusin', function (e) { var a = e.target.closest && e.target.closest('a'); if (a && a !== now) put(a); });
    nav.addEventListener('mouseleave', rest);
    nav.addEventListener('focusout', function (e) { if (!nav.contains(e.relatedTarget)) rest(); });
    window.addEventListener('resize', function () { pill.style.transition = 'none'; put(now); void pill.offsetWidth; pill.style.transition = ''; });
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { pill.style.transition = 'none'; put(now); void pill.offsetWidth; pill.style.transition = ''; });
  }

  // The background carries one still picture: a neoclassical courthouse, built from exact symmetric measurements about x = 800 and shaded like lit stone (light from the upper left). Only the window light breathes, and not at all when motion is reduced.
  function bgArt() {
    var host = document.querySelector('.bg');
    if (!host || host.querySelector('.art')) return;
    var o = '', C = 800;
    function f(n) { return Math.round(n * 10) / 10; }
    function el(tag, a, cls) { var s = '<' + tag; for (var k in a) s += ' ' + k + '="' + f2(a[k]) + '"'; o += s + (cls ? ' class="' + cls + '"' : '') + '/>'; }
    function f2(v) { return typeof v === 'number' ? f(v) : v; }
    function r(x, y, w, h, cls) { el('rect', { x: x, y: y, width: w, height: h }, cls); }
    function p(d, cls) { el('path', { d: d }, cls); }
    function mir(x) { return 2 * C - x; }
    var i, k, x;

    // ground glow behind the building and the stone steps (five, centred)
    o += '<ellipse cx="800" cy="470" rx="760" ry="250" fill="url(#ag)"/>';
    var L = 391, R = 1209;            // outer edges of the portico wall
    for (i = 0; i < 5; i++) r(L - 20 - i * 24, 452 + i * 12, (R - L) + 40 + i * 48, 12, 'st');

    // wings: wall with stone courses, blocking course, cornice, arched windows
    function wing(cx, dir) {
      var x0 = cx - 130.5;
      r(x0, 236, 261, 216, 'wl'); for (k = 258; k < 452; k += 22) p('M' + x0 + ' ' + k + 'h261', 'cs');
      r(x0 + 6, 212, 249, 12, 'st'); r(x0 - 4, 224, 269, 12, 'st'); p('M' + (x0 - 4) + ' 236h269', 'ln');
      for (k = 0; k < 3; k++) {
        var wx = cx + (k - 1) * 76;
        p('M' + (wx - 19) + ' 408v-76a19 19 0 0 1 38 0v76z', 'w');
        p('M' + wx + ' 313v95M' + (wx - 19) + ' 360h38', 'ln');
        r(wx - 24, 408, 48, 6, 'st'); p('M' + (wx - 4) + ' 306h8l-4 -9z', 'ln');
      }
      r(x0 - 6, 452, 273, 10, 'st');
    }
    wing(L - 130.5, -1); wing(R + 130.5, 1);

    // portico wall behind the columns, with coursing, tall windows and the doorway
    r(L, 196, R - L, 256, 'wl'); for (k = 218; k < 452; k += 22) p('M' + L + ' ' + k + 'h' + (R - L), 'cs');
    var cols = [], bay = 104;
    for (i = 0; i < 8; i++) cols.push(C + (i - 3.5) * bay);
    for (i = 0; i < 7; i++) {
      if (i === 3) continue;
      var b = (cols[i] + cols[i + 1]) / 2;
      r(b - 17, 296, 34, 108, 'w'); p('M' + b + ' 296v108M' + (b - 17) + ' 350h34', 'ln');
      r(b - 23, 286, 46, 10, 'st'); r(b - 22, 404, 44, 6, 'st');
    }
    // doorway: panelled door, architrave and a small cornice
    r(C - 40, 330, 80, 122, 'st'); r(C - 30, 340, 60, 112, 'w'); p('M' + C + ' 340v112M' + (C - 30) + ' 372h60M' + (C - 30) + ' 410h60', 'ln');
    r(C - 48, 318, 96, 12, 'st'); p('M' + (C - 52) + ' 318h104l-6 -8h-92z', 'st');

    // eight fluted columns: curved shaft (slight swelling), flutes, base and Ionic capital
    for (i = 0; i < 8; i++) {
      var c = cols[i];
      p('M' + (c - 25) + ' 442Q' + (c - 26.5) + ' 330 ' + (c - 21) + ' 212H' + (c + 21) + 'Q' + (c + 26.5) + ' 330 ' + (c + 25) + ' 442z', 'col');
      for (k = -4; k <= 4; k += 2) p('M' + (c + k * 5.6) + ' 440L' + (c + k * 4.5) + ' 216', 'fl');
      r(c - 31, 442, 62, 6, 'st'); r(c - 34, 448, 68, 6, 'st'); r(c - 36, 454, 72, 4, 'st');
      r(c - 33, 196, 66, 7, 'st');
      p('M' + (c - 24) + ' 203q24 9 48 0v9h-48z', 'st');
      el('circle', { cx: c - 26, cy: 207, r: 6 }, 'vo'); el('circle', { cx: c + 26, cy: 207, r: 6 }, 'vo');
      el('circle', { cx: c - 26, cy: 207, r: 2.2 }, 'ln'); el('circle', { cx: c + 26, cy: 207, r: 2.2 }, 'ln');
    }

    // entablature: architrave (three fasciae), frieze, dentils and the projecting cornice
    r(L - 2, 168, R - L + 4, 28, 'st'); p('M' + (L - 2) + ' 177h' + (R - L + 4) + 'M' + (L - 2) + ' 186h' + (R - L + 4), 'ln');
    r(L - 2, 140, R - L + 4, 28, 'st');
    var nd = 63, step = (R - L + 4) / nd; for (k = 0; k < nd; k++) r(L - 2 + k * step + 1.5, 128, step - 3, 10, 'dn');
    r(L - 16, 114, R - L + 32, 14, 'st'); p('M' + (L - 16) + ' 128h' + (R - L + 32), 'ln');
    r(L - 16, 140, R - L + 32, 14, 'sh');

    // pediment: raking cornice and tympanum, the scales of justice in the middle, acroteria on the corners and apex
    var PL = L - 16, PR = R + 16, PY = 114, PA = 34;
    p('M' + (PL - 8) + ' ' + PY + 'L' + C + ' ' + PA + 'L' + (PR + 8) + ' ' + PY + 'z', 'st');
    p('M' + (PL + 30) + ' ' + (PY - 6) + 'L' + C + ' ' + (PA + 20) + 'L' + (PR - 30) + ' ' + (PY - 6) + 'z', 'tm');
    p('M' + C + ' 70v34M' + (C - 22) + ' 104h44M' + C + ' 76h-28M' + C + ' 76h28M' + (C - 28) + ' 76l-9 18h18zM' + (C + 28) + ' 76l-9 18h18z', 'sc');
    el('circle', { cx: C, cy: 68, r: 3.5 }, 'sc');
    p('M' + C + ' ' + (PA - 14) + 'q-9 7 -9 14h18q0 -7 -9 -14z', 'st');
    p('M' + (PL - 8) + ' ' + (PY - 10) + 'q-8 4 -6 12h16z', 'st'); p('M' + (PR + 8) + ' ' + (PY - 10) + 'q8 4 6 12h-16z', 'st');

    var defs = '<defs>' +
      '<linearGradient id="as" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="currentColor" stop-opacity=".30"/><stop offset="1" stop-color="currentColor" stop-opacity=".12"/></linearGradient>' +
      '<linearGradient id="aw" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="currentColor" stop-opacity=".16"/><stop offset="1" stop-color="currentColor" stop-opacity=".05"/></linearGradient>' +
      '<linearGradient id="ac" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="currentColor" stop-opacity=".06"/><stop offset=".22" stop-color="currentColor" stop-opacity=".42"/><stop offset=".5" stop-color="currentColor" stop-opacity=".22"/><stop offset=".82" stop-color="currentColor" stop-opacity=".08"/><stop offset="1" stop-color="currentColor" stop-opacity=".02"/></linearGradient>' +
      '<linearGradient id="ash" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#020a14" stop-opacity=".55"/><stop offset="1" stop-color="#020a14" stop-opacity="0"/></linearGradient>' +
      '<radialGradient id="ag"><stop offset="0" stop-color="currentColor" stop-opacity=".16"/><stop offset="1" stop-color="currentColor" stop-opacity="0"/></radialGradient>' +
      '</defs>';
    var s = '<div class="art" aria-hidden="true"><svg class="a-court" viewBox="0 0 1600 560" preserveAspectRatio="xMidYMax slice" fill="none" stroke-linecap="round" stroke-linejoin="round">' + defs + o + '</svg></div>';
    host.insertAdjacentHTML('beforeend', s);
    // On a narrow screen show the whole portico, centred, instead of cropping it.
    var svg = host.querySelector('.a-court');
    function fit() { var n = window.innerWidth < 760; svg.setAttribute('viewBox', n ? '340 0 920 560' : '0 0 1600 560'); svg.setAttribute('preserveAspectRatio', n ? 'xMidYMax meet' : 'xMidYMax slice'); }
    fit(); window.addEventListener('resize', fit);
  }

  bgArt();
  // Changing page is immediate: no fade-out delay and no page-to-page transition, so the menu never waits.
})();
