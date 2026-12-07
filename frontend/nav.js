// Shared header for every page: home button, main links, language dropdown, tour button and a phone menu.
// The page still works without this file: the plain header in each page stays.
(function () {
  'use strict';
  var T = {
    en: { hm: 'Home', tl: 'Switch to light mode', td: 'Switch to dark mode', home: 'HAK AKU - home', laws: 'Laws we cover', how: 'How it works', learn: 'Learn your rights', trust: 'Transparency', tour: 'Take the tour', menu: 'Menu', close: 'Close menu', lang: 'Language', nav: 'Main', confirm: 'Start a new case? Your current answer will be cleared.', ft: 'Estimated cost: under US$0.02 per use. HAK AKU is not an official government service. Sabah and Sarawak may have different rules.', trustL: 'How we verify our information', privL: 'Privacy' },
    ms: { hm: 'Utama', tl: 'Tukar ke mod cerah', td: 'Tukar ke mod gelap', home: 'HAK AKU - laman utama', laws: 'Undang-undang', how: 'Cara kerja', learn: 'Ketahui hak anda', trust: 'Ketelusan', tour: 'Ikuti lawatan', menu: 'Menu', close: 'Tutup menu', lang: 'Bahasa', nav: 'Utama', confirm: 'Mula kes baharu? Jawapan semasa anda akan dipadam.', ft: 'Anggaran kos: kurang daripada US$0.02 setiap penggunaan. HAK AKU bukan perkhidmatan rasmi kerajaan. Sabah dan Sarawak mungkin mempunyai peraturan berbeza.', trustL: 'Cara kami mengesahkan maklumat', privL: 'Privasi' },
    zh: { hm: '首页', tl: '切换到浅色模式', td: '切换到深色模式', home: 'HAK AKU - 首页', laws: '我们涵盖的法律', how: '运作方式', learn: '了解您的权利', trust: '透明度', tour: '开始导览', menu: '菜单', close: '关闭菜单', lang: '语言', nav: '主导航', confirm: '开始新案件？您目前的答案将被清除。', ft: '预估费用：每次使用少于 US$0.02。HAK AKU 并非政府官方服务。沙巴和砂拉越的规定可能不同。', trustL: '我们如何核实信息', privL: '隐私' },
    ta: { hm: 'முகப்பு', tl: 'வெளிர் பயன்முறைக்கு மாறு', td: 'இருண்ட பயன்முறைக்கு மாறு', home: 'HAK AKU - முகப்பு', laws: 'சட்டங்கள்', how: 'செயல்முறை', learn: 'உரிமைகளை அறிக', trust: 'வெளிப்படைத்தன்மை', tour: 'வழிகாட்டி', menu: 'பட்டி', close: 'பட்டியை மூடு', lang: 'மொழி', nav: 'முதன்மை', confirm: 'புதிய வழக்கைத் தொடங்கவா? உங்கள் தற்போதைய பதில் அழிக்கப்படும்.', ft: 'மதிப்பிடப்பட்ட செலவு: ஒரு பயன்பாட்டிற்கு US$0.02 க்கும் குறைவு. HAK AKU அதிகாரப்பூர்வ அரசு சேவை அல்ல. சபா, சரவாக்கில் விதிகள் வேறுபடலாம்.', trustL: 'நாங்கள் தகவலை எவ்வாறு சரிபார்க்கிறோம்', privL: 'தனியுரிமை' }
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
    ['learn', up + './#learnT', 'learn'],
    ['laws', up + 'laws.html', 'laws'],
    ['how', up + 'how.html', 'how'],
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
    if (location.pathname.split('/').pop() === x[1].split('#')[0].split('/').pop() && x[0] !== 'hm' && x[0] !== 'learn') a.setAttribute('aria-current', 'page');
    if (x[0] === 'learn' && /\/learn\//.test(location.pathname)) a.setAttribute('aria-current', 'page');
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
    [['en', 'EN'], ['ms', 'BM'], ['zh', '中文'], ['ta', 'தமிழ்']].forEach(function (o) {
      var op = el('option', '', o[1]);
      op.value = o[0];
      sel.appendChild(op);
    });
    sel.onchange = function () {
      var b = toggle.querySelector('[data-lang="' + sel.value + '"]');
      if (b) b.click();
    };
  }

  // Language menu: a glass dropdown that drives the real select (kept in the page, hidden), so every page's own handler still runs.
  var langBtn = null;
  function langMenu() {
    if (!sel) return null;
    var dd = el('div', 'langdd');
    var btn = el('button', 'langsel langbtn');
    btn.type = 'button';
    btn.setAttribute('aria-haspopup', 'listbox');
    btn.setAttribute('aria-expanded', 'false');
    var txt = el('span', 'langtxt');
    btn.appendChild(txt);
    btn.appendChild(el('span', 'langchev'));
    var ul = el('ul', 'langmenu');
    ul.setAttribute('role', 'listbox');
    var items = [];
    Array.prototype.forEach.call(sel.options, function (op) {
      var li = el('li', 'langopt', op.textContent);
      li.setAttribute('role', 'option');
      li.setAttribute('tabindex', '-1');
      li.setAttribute('data-v', op.value);
      li.onclick = function () { choose(op.value); };
      li.onkeydown = function (e) {
        var i = items.indexOf(li);
        if (e.key === 'ArrowDown') { e.preventDefault(); items[(i + 1) % items.length].focus(); }
        else if (e.key === 'ArrowUp') { e.preventDefault(); items[(i + items.length - 1) % items.length].focus(); }
        else if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); choose(op.value); }
        else if (e.key === 'Escape') { e.preventDefault(); close(true); }
        else if (e.key === 'Tab') close(false);
      };
      ul.appendChild(li);
      items.push(li);
    });
    dd.appendChild(btn);
    dd.appendChild(ul);
    function sync() {
      var cur = sel.options[sel.selectedIndex];
      txt.textContent = cur ? cur.textContent : '';
      items.forEach(function (li) { li.setAttribute('aria-selected', String(li.getAttribute('data-v') === sel.value)); });
    }
    function open() {
      dd.setAttribute('data-open', '');
      btn.setAttribute('aria-expanded', 'true');
      var s = items.filter(function (li) { return li.getAttribute('data-v') === sel.value; })[0] || items[0];
      s.focus();
    }
    function close(back) {
      dd.removeAttribute('data-open');
      btn.setAttribute('aria-expanded', 'false');
      if (back) btn.focus();
    }
    function choose(v) {
      sel.value = v;
      sel.dispatchEvent(new Event('change', { bubbles: true }));
      sync();
      close(true);
    }
    btn.onclick = function () { if (dd.hasAttribute('data-open')) close(true); else open(); };
    btn.onkeydown = function (e) { if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); open(); } };
    document.addEventListener('click', function (e) { if (!dd.contains(e.target)) close(false); });
    sel.classList.remove('langsel');
    sel.style.setProperty('display', 'none', 'important');
    sel.addEventListener('change', sync);
    new MutationObserver(sync).observe(document.documentElement, { attributes: true, attributeFilter: ['lang'] });
    sync();
    langBtn = btn;
    dd.sync = sync;
    return dd;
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
  var langDD = langMenu();
  if (langDD) bar.appendChild(langDD);
  bar.appendChild(themeBtn);
  bar.appendChild(menu);
  wrap.appendChild(bar);
  document.documentElement.classList.add('has-nav');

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
    if (langBtn) langBtn.setAttribute('aria-label', t.lang);
    menu.setAttribute('aria-label', menu.getAttribute('aria-expanded') === 'true' ? t.close : t.menu);
    if (sel && sel.id === 'navLang') sel.value = lang();
    if (langDD && langDD.sync) langDD.sync();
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
  // Remember the chosen language between pages (a preference kept in this browser only, never sent anywhere).
  // A language named in the link (#ms or ?lang=ms) wins; otherwise the page switches to the saved one after it loads.
  var LANG_KEY = 'hakaku_lang';
  function savedLang() { try { return localStorage.getItem(LANG_KEY); } catch (e) { return null; } }
  function keepLang() { try { localStorage.setItem(LANG_KEY, lang()); } catch (e) { /* storage blocked: nothing to remember */ } }
  function restoreLang() {
    var asked = [location.hash.replace('#', ''), new URLSearchParams(location.search).get('lang')].filter(function (x) { return x && T[x]; })[0];
    var want = asked || savedLang();
    if (want && T[want] && want !== lang() && sel && sel.querySelector('option[value="' + want + '"]')) {
      sel.value = want;
      sel.dispatchEvent(new Event('change', { bubbles: true }));
    }
    new MutationObserver(keepLang).observe(document.documentElement, { attributes: true, attributeFilter: ['lang'] });
    setTimeout(keepLang, 300); // after any switch above has finished
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', function () { setTimeout(restoreLang, 0); });
  else setTimeout(restoreLang, 0);
})();
