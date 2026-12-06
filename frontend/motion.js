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

  // Big law-themed pictures fill the background (scales, gavel, a court colonnade and drifting documents), so no page looks empty.
  // They are drawn with SVG, move only by transform, and stand still when motion is reduced.
  function bgArt() {
    var host = document.querySelector('.bg');
    if (!host || host.querySelector('.art')) return;
    var S = ' fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"';
    var doc = '<svg viewBox="0 0 200 260"' + S + '><path d="M20 10h120l40 40v200H20z" fill="currentColor" fill-opacity=".05"/><path d="M140 10v40h40"/><path d="M50 90h100M50 120h100M50 150h100M50 180h60"/><circle cx="140" cy="212" r="16"/><path d="M134 226l-6 22 12-7 12 7-6-22"/></svg>';
    var col = '';
    for (var i = 0; i < 9; i++) {
      var x = 150 + i * 160;
      col += '<path d="M' + x + ' 150h56v170h-56z" fill="currentColor" fill-opacity=".05"/><path d="M' + (x + 14) + ' 158v154M' + (x + 28) + ' 158v154M' + (x + 42) + ' 158v154"/><path d="M' + (x - 8) + ' 140h72v10h-72zM' + (x - 8) + ' 320h72v12h-72z"/>';
    }
    var html =
      '<div class="art" aria-hidden="true">' +
      '<div class="a-rays"></div>' +
      '<svg class="a-col" viewBox="0 0 1600 380" preserveAspectRatio="xMidYMax slice"' + S + '><path d="M90 120 800 14l710 106z" fill="currentColor" fill-opacity=".05"/><path d="M90 120h1420v22H90z"/><path d="M800 40v60M770 98h60"/>' + col + '<path d="M70 332h1460v16H70zM40 348h1520v16H40z"/></svg>' +
      '<svg class="a-scales" viewBox="0 0 470 520"' + S + '>' +
        '<path d="M165 500h140M185 500l12-30h76l12 30"/><path d="M235 470V104"/><circle cx="235" cy="82" r="14" fill="currentColor" fill-opacity=".08"/>' +
        '<g class="a-beam"><path d="M65 108h340"/><path d="M65 108c0-12 22-12 22 0M383 108c0-12 22-12 22 0"/>' +
          '<g class="a-pan a-l"><path d="M76 112 41 250M76 112l70 138"/><path d="M35 250h116c-4 40-26 58-58 58s-54-18-58-58z" fill="currentColor" fill-opacity=".06"/></g>' +
          '<g class="a-pan a-r"><path d="M394 112 359 250M394 112l70 138"/><path d="M353 250h116c-4 40-26 58-58 58s-54-18-58-58z" fill="currentColor" fill-opacity=".06"/></g>' +
        '</g></svg>' +
      '<svg class="a-gavel" viewBox="0 0 420 330"' + S + '><path d="M40 304h340v16H40zM90 304c0-22 20-34 40-34h160c20 0 40 12 40 34" fill="currentColor" fill-opacity=".05"/>' +
        '<g class="a-hit"><rect x="130" y="40" width="150" height="76" rx="16" fill="currentColor" fill-opacity=".07"/><path d="M164 40v76M246 40v76"/><rect x="190" y="116" width="30" height="170" rx="10"/></g></svg>' +
      '<div class="a-doc d1">' + doc + '</div><div class="a-doc d2">' + doc + '</div><div class="a-doc d3">' + doc + '</div><div class="a-doc d4">' + doc + '</div>' +
      '</div>';
    host.insertAdjacentHTML('beforeend', html);
  }

  bgArt();
  // Changing page is immediate: no fade-out delay and no page-to-page transition, so the menu never waits.
})();
