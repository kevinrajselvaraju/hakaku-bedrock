// Shared header for every page: home button, main links, language dropdown, tour button and a phone menu.
// The page still works without this file: the plain header in each page stays.
(function () {
  'use strict';
  var T = {
    en: { home: 'HAK AKU - home', check: 'Check my situation', laws: 'Laws we cover', how: 'How it works', trust: 'Trust', tour: 'Take the tour', menu: 'Menu', close: 'Close menu', lang: 'Language', nav: 'Main', confirm: 'Start a new case? Your current answer will be cleared.' },
    ms: { home: 'HAK AKU - laman utama', check: 'Semak keadaan saya', laws: 'Undang-undang kami', how: 'Cara ia berfungsi', trust: 'Kepercayaan', tour: 'Ikuti lawatan', menu: 'Menu', close: 'Tutup menu', lang: 'Bahasa', nav: 'Utama', confirm: 'Mula kes baharu? Jawapan semasa anda akan dipadam.' },
    zh: { home: 'HAK AKU - 首页', check: '查看我的情况', laws: '我们涵盖的法律', how: '运作方式', trust: '可信度', tour: '开始导览', menu: '菜单', close: '关闭菜单', lang: '语言', nav: '主导航', confirm: '开始新案件？您目前的答案将被清除。' },
    ta: { home: 'HAK AKU - முகப்பு', check: 'என் நிலையைச் சரிபார்', laws: 'நாங்கள் உள்ளடக்கும் சட்டங்கள்', how: 'இது எப்படி இயங்குகிறது', trust: 'நம்பகத்தன்மை', tour: 'சுற்றுலா தொடங்கு', menu: 'பட்டி', close: 'பட்டியை மூடு', lang: 'மொழி', nav: 'முதன்மை', confirm: 'புதிய வழக்கைத் தொடங்கவா? உங்கள் தற்போதைய பதில் அழிக்கப்படும்.' }
  };
  var header = document.querySelector('header');
  var wrap = header && header.querySelector('.wrap');
  if (!wrap) return;
  var up = /\/learn\//.test(location.pathname) ? '../' : '';
  var onHome = !!document.getElementById('situation');
  function lang() {
    var l = (document.documentElement.lang || 'en').slice(0, 2);
    return T[l] ? l : 'en';
  }
  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text) n.textContent = text;
    return n;
  }

  var brand = wrap.querySelector('.brand');
  if (brand && brand.tagName !== 'A') {
    var a = el('a', brand.className);
    a.href = './';
    while (brand.firstChild) a.appendChild(brand.firstChild);
    brand.parentNode.replaceChild(a, brand);
    brand = a;
  }
  if (brand) brand.id = 'home';

  var nav = el('nav', 'nav');
  nav.id = 'mainNav';
  var links = [
    ['check', up + (onHome ? '#main' : './'), 'check'],
    ['laws', up + 'laws.html', 'laws'],
    ['how', up + './#how', 'how'],
    ['trust', up + 'trust.html', 'trust']
  ];
  var els = {};
  links.forEach(function (x) {
    var a = el('a', 'navlink');
    a.href = x[1];
    a.setAttribute('data-n', x[0]);
    if (location.pathname.split('/').pop() === x[1].split('#')[0].split('/').pop() && x[0] !== 'check') a.setAttribute('aria-current', 'page');
    nav.appendChild(a);
    els[x[0]] = a;
  });
  var tour = el('button', 'navtour');
  tour.type = 'button';
  nav.appendChild(tour);

  // Language dropdown: the page's own EN/BM buttons are used where there is no dropdown yet.
  var sel = document.getElementById('uiLangSel');
  var toggle = wrap.querySelector('.toggle');
  if (!sel && toggle) {
    sel = el('select', 'langsel');
    sel.id = 'navLang';
    [['en', 'EN'], ['ms', 'BM']].forEach(function (o) {
      var op = el('option', '', o[1]);
      op.value = o[0];
      sel.appendChild(op);
    });
    sel.onchange = function () {
      var b = toggle.querySelector('[data-lang="' + sel.value + '"]');
      if (b) b.click();
    };
  }

  var menu = el('button', 'menubtn');
  menu.type = 'button';
  menu.setAttribute('aria-controls', 'mainNav');
  menu.setAttribute('aria-expanded', 'false');
  menu.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M4 7h16M4 12h16M4 17h16"/></svg>';

  var bar = el('div', 'navbar');
  bar.appendChild(nav);
  if (sel) bar.appendChild(sel);
  bar.appendChild(menu);
  wrap.appendChild(bar);
  document.documentElement.classList.add('has-nav');

  function label() {
    var t = T[lang()];
    if (brand) {
      brand.setAttribute('aria-label', t.home);
      var sm = brand.querySelector('small');
      if (sm) sm.setAttribute('aria-hidden', 'true'); // the visible name is HAK AKU; the tagline is not part of the link name
    }
    Object.keys(els).forEach(function (k) { els[k].textContent = t[k]; });
    tour.textContent = t.tour;
    nav.setAttribute('aria-label', t.nav);
    if (sel) sel.setAttribute('aria-label', t.lang);
    menu.setAttribute('aria-label', menu.getAttribute('aria-expanded') === 'true' ? t.close : t.menu);
    if (sel && sel.id === 'navLang') sel.value = lang() === 'ms' ? 'ms' : 'en';
  }
  label();
  new MutationObserver(label).observe(document.documentElement, { attributes: true, attributeFilter: ['lang'] });

  function setMenu(open) {
    menu.setAttribute('aria-expanded', String(open));
    document.documentElement.classList.toggle('menu-open', open);
    label();
    if (open) {
      var first = nav.querySelector('a');
      if (first) first.focus();
    }
  }
  menu.onclick = function () { setMenu(menu.getAttribute('aria-expanded') !== 'true'); };
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && menu.getAttribute('aria-expanded') === 'true') { setMenu(false); menu.focus(); }
  });
  nav.addEventListener('click', function (e) {
    if (e.target.closest('a,button')) setMenu(false);
  });

  tour.onclick = function () {
    if (window.hakakuTour) window.hakakuTour.start();
    else location.href = up + './?tour=1';
  };

  // The HAK AKU button returns to the start. On the home page it clears a case after asking.
  if (brand) {
    brand.addEventListener('click', function (e) {
      if (!onHome || !window.hakakuHome) return;
      e.preventDefault();
      window.hakakuHome(T[lang()].confirm);
    });
  }

  var ticking = false;
  function shrink() {
    ticking = false;
    header.classList.toggle('shrunk', window.scrollY > 24);
  }
  window.addEventListener('scroll', function () {
    if (!ticking) { ticking = true; requestAnimationFrame(shrink); }
  }, { passive: true });
  shrink();
})();
