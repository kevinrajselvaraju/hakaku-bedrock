// Shared header for every page: home button, main links, language dropdown, tour button and a phone menu.
// The page still works without this file: the plain header in each page stays.
(function () {
  'use strict';
  var T = {
    en: { hm: 'Home', tl: 'Switch to light mode', td: 'Switch to dark mode', home: 'HAK AKU - home', check: 'Check my situation', laws: 'Laws we cover', how: 'How it works', trust: 'Trust', tour: 'Take the tour', menu: 'Menu', close: 'Close menu', lang: 'Language', nav: 'Main', confirm: 'Start a new case? Your current answer will be cleared.', ft: 'Estimated cost: under US$0.02 per use. HAK AKU is not an official government service. Sabah and Sarawak may have different rules.', trustL: 'How we check ourselves', privL: 'Privacy' },
    ms: { hm: 'Utama', tl: 'Tukar ke mod cerah', td: 'Tukar ke mod gelap', home: 'HAK AKU - laman utama', check: 'Semak kes saya', laws: 'Undang-undang', how: 'Cara kerja', trust: 'Kepercayaan', tour: 'Ikuti lawatan', menu: 'Menu', close: 'Tutup menu', lang: 'Bahasa', nav: 'Utama', confirm: 'Mula kes baharu? Jawapan semasa anda akan dipadam.', ft: 'Anggaran kos: kurang daripada US$0.02 setiap penggunaan. HAK AKU bukan perkhidmatan rasmi kerajaan. Sabah dan Sarawak mungkin mempunyai peraturan berbeza.', trustL: 'Cara kami menyemak diri', privL: 'Privasi' },
    zh: { hm: '首页', tl: '切换到浅色模式', td: '切换到深色模式', home: 'HAK AKU - 首页', check: '查看我的情况', laws: '我们涵盖的法律', how: '运作方式', trust: '可信度', tour: '开始导览', menu: '菜单', close: '关闭菜单', lang: '语言', nav: '主导航', confirm: '开始新案件？您目前的答案将被清除。' },
    ta: { hm: 'முகப்பு', tl: 'வெளிர் பயன்முறைக்கு மாறு', td: 'இருண்ட பயன்முறைக்கு மாறு', home: 'HAK AKU - முகப்பு', check: 'என் நிலை', laws: 'சட்டங்கள்', how: 'செயல்முறை', trust: 'நம்பகத்தன்மை', tour: 'சுற்றுலா', menu: 'பட்டி', close: 'பட்டியை மூடு', lang: 'மொழி', nav: 'முதன்மை', confirm: 'புதிய வழக்கைத் தொடங்கவா? உங்கள் தற்போதைய பதில் அழிக்கப்படும்.' }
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
  // Every page shows the same brand block (logo, name, tagline), so the header never changes size between pages.
  if (brand && !brand.querySelector('small')) {
    var im0 = brand.querySelector('img');
    var src0 = im0 ? im0.getAttribute('src') : up + 'assets/logo.svg';
    brand.innerHTML = '<img src="' + src0 + '" alt="" width="44" height="44"><div><b>HAK AKU</b><small>Hak · Aduan · Kuatkuasa</small></div>';
  }

  var nav = el('nav', 'nav');
  nav.id = 'mainNav';
  var links = [
    ['hm', up + './', 'hm'],
    ['check', up + (onHome ? '#main' : './'), 'check'],
    ['laws', up + 'laws.html', 'laws'],
    ['how', up + './#how', 'how'],
    ['trust', up + 'trust.html', 'trust']
  ];
  var els = {};
  links.forEach(function (x) {
    var a = el('a', 'navlink');
    a.href = x[1];
    a.setAttribute('data-nav', x[0]);
    if (x[0] === 'hm') {
      a.classList.add('navhome');
      a.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M3 11.5 12 4l9 7.5M5.5 10v10h13V10M10 20v-5h4v5"/></svg><span></span>';
      if (onHome) a.setAttribute('aria-current', 'page');
    }
    if (location.pathname.split('/').pop() === x[1].split('#')[0].split('/').pop() && x[0] !== 'check' && x[0] !== 'how' && x[0] !== 'hm') a.setAttribute('aria-current', 'page');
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

  var themeBtn = el('button', 'themebtn');
  themeBtn.type = 'button';
  themeBtn.innerHTML = '<svg class="moon" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M20 14.5A8.5 8.5 0 0 1 9.5 4 8.5 8.5 0 1 0 20 14.5z"/></svg>' +
    '<svg class="sun" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>';
  themeBtn.onclick = function () {
    if (window.hakakuTheme) window.hakakuTheme.set(window.hakakuTheme.get() === 'light' ? 'dark' : 'light');
  };

  var bar = el('div', 'navbar');
  bar.appendChild(nav);
  if (sel) bar.appendChild(sel);
  bar.appendChild(themeBtn);
  bar.appendChild(menu);
  wrap.appendChild(bar);
  document.documentElement.classList.add('has-nav');

  // The logo has white strokes for the dark header; the light theme gets a navy and bronze copy.
  function logo() {
    var im = brand && brand.querySelector('img');
    if (!im) return;
    var light = window.hakakuTheme && window.hakakuTheme.get() === 'light';
    var s = (im.getAttribute('src') || '').replace(/logo(-light)?\.svg/, light ? 'logo-light.svg' : 'logo.svg');
    if (im.getAttribute('src') !== s) im.setAttribute('src', s);
  }

  // Every page ends in the same footer: one notice and the same three links.
  var footWrap = document.querySelector('footer .wrap');
  function footer() {
    if (onHome || !footWrap) return;
    var t = T[lang()], en = T.en;
    footWrap.textContent = '';
    var p1 = el('p', 'small', t.ft || en.ft);
    var p2 = el('p', 'small');
    [[up + 'trust.html', t.trustL || en.trustL], [up + 'privacy.html', t.privL || en.privL], [up + 'laws.html', t.laws]].forEach(function (x, i) {
      if (i) p2.appendChild(document.createTextNode(' · '));
      var a = el('a', '', x[1]);
      a.href = x[0];
      p2.appendChild(a);
    });
    footWrap.appendChild(p1);
    footWrap.appendChild(p2);
  }

  function label() {
    var t = T[lang()];
    logo();
    footer();
    if (brand) {
      brand.setAttribute('aria-label', t.home);
      var sm = brand.querySelector('small');
      if (sm) sm.setAttribute('aria-hidden', 'true'); // the visible name is HAK AKU; the tagline is not part of the link name
    }
    Object.keys(els).forEach(function (k) {
      var span = els[k].querySelector('span');
      (span || els[k]).textContent = t[k];
    });
    tour.textContent = t.tour;
    var light = window.hakakuTheme && window.hakakuTheme.get() === 'light';
    themeBtn.setAttribute('aria-label', light ? t.td : t.tl);
    themeBtn.setAttribute('aria-pressed', String(!!light));
    themeBtn.title = light ? t.td : t.tl;
    nav.setAttribute('aria-label', t.nav);
    if (sel) sel.setAttribute('aria-label', t.lang);
    menu.setAttribute('aria-label', menu.getAttribute('aria-expanded') === 'true' ? t.close : t.menu);
    if (sel && sel.id === 'navLang') sel.value = lang() === 'ms' ? 'ms' : 'en';
  }
  label();
  document.addEventListener('hakaku:theme', label);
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

  // Sticky parts below the header (the answer tabs) sit at the header's real height.
  function hdrH() { document.documentElement.style.setProperty('--hdr', header.offsetHeight + 'px'); }
  hdrH();
  if (window.ResizeObserver) new ResizeObserver(hdrH).observe(header);
  else window.addEventListener('resize', hdrH);

  // The 3D scales of justice behind every page (decoration only; the page works without it).
  var s3 = document.createElement('script');
  s3.src = up + 'scales3d.js';
  s3.defer = true;
  document.body.appendChild(s3);
})();
