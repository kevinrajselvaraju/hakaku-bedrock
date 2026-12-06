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

  // The background carries one still picture: a neoclassical courthouse. It is drawn in SVG; only the window light breathes, and not at all when motion is reduced.
  function bgArt() {
    var host = document.querySelector('.bg');
    if (!host || host.querySelector('.art')) return;
    var o = '';
    function p(d, f) { o += '<path d="' + d + '"' + (f ? ' class="' + f + '"' : '') + '/>'; }
    var i, x;
    // steps and base
    for (i = 0; i < 6; i++) p('M' + (350 - i * 30) + ' ' + (470 + i * 13) + 'h' + (900 + i * 60) + 'v13h-' + (900 + i * 60) + 'z', 'f');
    p('M330 456h940v14H330z', 'f');
    // pediment: raking cornice, tympanum and the scales of justice
    p('M290 108 800 12l510 96z', 'f'); p('M330 100 800 34l470 66z');
    p('M800 52v36M780 88h40M800 60h-34M800 60h34M766 60l-12 22h24zM834 60l-12 22h24z');
    p('M800 6l-8 10h16zM288 112l-10 6h22zM1312 112l10 6h-22z');
    // entablature: cornice, dentils, frieze with triglyphs, architrave
    p('M306 106h988v14H306z', 'f'); for (x = 322; x < 1280; x += 14) p('M' + x + ' 120h8v9h-8z');
    p('M330 129h940v34H330z', 'f'); for (x = 350; x < 1260; x += 46) p('M' + x + ' 133v26M' + (x + 8) + ' 133v26M' + (x + 16) + ' 133v26');
    p('M336 163h928v26H336z', 'f'); p('M336 176h928');
    // eight fluted columns with capitals and bases
    for (i = 0; i < 8; i++) {
      var c = 410 + i * 111.4;
      p('M' + (c - 36) + ' 189h72v12h-72z', 'f');
      p('M' + (c - 28) + ' 201q28 15 56 0v7h-56z');
      p('M' + (c - 26) + ' 208h52v232h-52z', 'f');
      p('M' + (c - 15) + ' 214v220M' + (c - 5) + ' 214v220M' + (c + 5) + ' 214v220M' + (c + 15) + ' 214v220');
      p('M' + (c - 30) + ' 440h60v8h-60zM' + (c - 35) + ' 448h70v8h-70z', 'f');
    }
    // wings: cornice, dentils, arched windows with lit glass
    function wing(x0) {
      p('M' + x0 + ' 262h250v14H' + x0 + 'z', 'f'); p('M' + (x0 + 8) + ' 276h234v180H' + (x0 + 8) + 'z', 'f');
      for (var k = 0; k < 3; k++) { var wx = x0 + 34 + k * 68; p('M' + wx + ' 410v-78a18 18 0 0 1 36 0v78z', 'w'); p('M' + (wx + 18) + ' 314v96M' + wx + ' 352h36'); }
      p('M' + (x0 - 6) + ' 456h262v14H' + (x0 - 6) + 'z', 'f');
    }
    wing(40); wing(1310);
    // doorway between the middle columns
    p('M770 456v-96a30 30 0 0 1 60 0v96z', 'w'); p('M800 330v126M785 400h-0M815 400h0M770 380h60');
    p('M726 456v-60M874 456v-60');
    var s = '<div class="art" aria-hidden="true"><svg class="a-court" viewBox="0 0 1600 560" preserveAspectRatio="xMidYMax slice" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">' + o + '</svg></div>';
    host.insertAdjacentHTML('beforeend', s);
  }

  bgArt();
  // Changing page is immediate: no fade-out delay and no page-to-page transition, so the menu never waits.
})();
