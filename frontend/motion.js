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

  // Changing topic: the cards of the page slide away one after another, then the next topic opens.
  function leaveOnTopicChange() {
    if (calm || !document.querySelector('nav.side, main.wrap')) return;
    document.addEventListener('click', function (e) {
      var a = e.target.closest && e.target.closest('a[href]');
      if (!a || e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || a.target) return;
      var h = a.getAttribute('href');
      if (!/^[a-z]+\.html$/.test(h) || !document.querySelector('main.wrap')) return;
      if (location.pathname.indexOf('/learn/') < 0) return;
      e.preventDefault();
      [].forEach.call(document.querySelectorAll('main.wrap>*'), function (el, i) { el.style.setProperty('--o', Math.min(i, 6)); });
      document.documentElement.classList.add('leaving');
      setTimeout(function () { location.href = a.href; }, 170);
    });
    window.addEventListener('pageshow', function (e) { if (e.persisted) document.documentElement.classList.remove('leaving'); });
  }

  window.motion = {
    reveal: reveal,
    count: count,
    afterRender: function () {
      [].forEach.call(document.querySelectorAll('#out h2, #out .big'), reveal);
      lines(document.querySelectorAll('#rights>*, #plan>li, #docs>li'));
    }
  };

  [].forEach.call(document.querySelectorAll('h1'), reveal);
  scrollReveal();
  watchCounts();
  sidePill();
  leaveOnTopicChange();
})();
