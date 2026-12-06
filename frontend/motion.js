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

  window.motion = {
    reveal: reveal,
    afterRender: function () {
      [].forEach.call(document.querySelectorAll('#out h2, #out .big'), reveal);
      lines(document.querySelectorAll('#rights>*, #plan>li, #docs>li'));
    }
  };

  [].forEach.call(document.querySelectorAll('h1'), reveal);
  scrollReveal();
  watchCounts();
})();
