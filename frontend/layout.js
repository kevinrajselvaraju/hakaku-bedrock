// Layout helpers for the home page. Phones and tablets: the answer is split into tabs (Deadline, Rights, Plan,
// Where to go, Letter, Share) with a bottom action bar. Desktops: an animated empty state in the answer column.
// The answer works without this file: every card still shows, one under another.
(function () {
  'use strict';
  var out = document.getElementById('out');
  if (!out) return;
  var T = {
    en: { tabs: ['Deadline', 'Rights', 'Plan', 'Where to go', 'Letter', 'Share'], bar: ['Copy', 'PDF', 'Calendar', 'WhatsApp'], next: 'Next', back: 'Back', tabsLabel: 'Parts of your answer', barLabel: 'Quick actions', et: 'Your answer will appear here', eb: 'Tell us what happened on the left. You get your rights, a deadline worked out by code, and a letter you can send.' },
    ms: { tabs: ['Tarikh akhir', 'Hak', 'Pelan', 'Ke mana', 'Surat', 'Kongsi'], bar: ['Salin', 'PDF', 'Kalendar', 'WhatsApp'], next: 'Seterusnya', back: 'Kembali', tabsLabel: 'Bahagian jawapan anda', barLabel: 'Tindakan pantas', et: 'Jawapan anda akan muncul di sini', eb: 'Ceritakan apa yang berlaku di sebelah kiri. Anda dapat hak anda, tarikh akhir yang dikira oleh kod, dan surat yang boleh dihantar.' },
    zh: { tabs: ['期限', '权利', '计划', '去哪里', '信函', '分享'], bar: ['复制', 'PDF', '日历', 'WhatsApp'], next: '下一步', back: '上一步', tabsLabel: '答案的各个部分', barLabel: '快捷操作', et: '您的答案会显示在这里', eb: '请在左侧说明发生了什么。您将得到您的权利、由代码计算的期限，以及可以寄出的信函。' },
    ta: { tabs: ['கெடு', 'உரிமைகள்', 'திட்டம்', 'எங்கே செல்வது', 'கடிதம்', 'பகிர்'], bar: ['நகல்', 'PDF', 'நாட்காட்டி', 'WhatsApp'], next: 'அடுத்து', back: 'பின்', tabsLabel: 'உங்கள் பதிலின் பகுதிகள்', barLabel: 'விரைவு செயல்கள்', et: 'உங்கள் பதில் இங்கே தோன்றும்', eb: 'இடதுபுறம் என்ன நடந்தது என்று சொல்லுங்கள். உங்கள் உரிமைகள், குறியீட்டால் கணக்கிடப்பட்ட கெடு, அனுப்பக்கூடிய கடிதம் கிடைக்கும்.' }
  };
  var KEYS = ['deadline', 'rights', 'plan', 'where', 'letter', 'share'];
  var calm = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  function L() { var l = (document.documentElement.lang || 'en').slice(0, 2); return T[l] || T.en; }
  function $(id) { return document.getElementById(id); }
  function tag(node, key) { if (node) node.setAttribute('data-tab', key); }
  function el(t, c, x) { var n = document.createElement(t); if (c) n.className = c; if (x != null) n.textContent = x; return n; }

  // Which tab each card belongs to. The plan card holds both the plan and "Where to go": split it in two.
  function assign() {
    tag($('nc'), 'deadline'); tag($('dl'), 'deadline'); tag($('first'), 'deadline');
    tag($('rightsCard'), 'rights');
    var tri = $('tags') && $('tags').closest('.card');
    tag(tri, 'rights');
    var plan = $('plan') && $('plan').closest('.card');
    if (plan && !plan.querySelector('.pane-where')) {
      plan.setAttribute('data-tab', 'plan where');
      var heads = plan.querySelectorAll(':scope > h2'), cut = heads[1];
      var a = el('div', 'pane'), b = el('div', 'pane pane-where');
      a.setAttribute('data-tab', 'plan'); b.setAttribute('data-tab', 'where');
      var kids = [].slice.call(plan.childNodes), into = a;
      kids.forEach(function (n) { if (n === cut) into = b; into.appendChild(n); });
      plan.appendChild(a); plan.appendChild(b);
      if (cut) cut.removeAttribute('style');
    }
    tag($('letter') && $('letter').closest('.card'), 'letter');
    tag($('wa') && $('wa').closest('.card'), 'share');
    ['ready', 'follow', 'fb', 'keepBox', 'sample', 'disc'].forEach(function (id) { tag($(id), 'share'); });
  }

  var tabs, bar, nextRow, nextBtn, backBtn, tabBtns = [], barBtns = [];
  function select(key, focus, user) {
    out.setAttribute('data-active', key);
    nextLabel(key);
    tabBtns.forEach(function (b) {
      var on = b.getAttribute('data-k') === key;
      b.setAttribute('aria-selected', String(on)); b.tabIndex = on ? 0 : -1;
      if (on && focus) b.focus();
    });
    if (user && !calm) window.scrollTo({ top: Math.max(0, out.getBoundingClientRect().top + window.scrollY - 130), behavior: 'smooth' });
  }
  // A clear way forward: every part ends in a button to the next numbered part.
  function nextLabel(key) {
    if (!nextRow) return;
    var i = KEYS.indexOf(key), t = L();
    nextBtn.hidden = i < 0 || i >= KEYS.length - 1;
    backBtn.hidden = i <= 0;
    if (!nextBtn.hidden) {
      nextBtn.textContent = t.next + ': ' + (i + 2) + '. ' + t.tabs[i + 1] + ' →';
      nextBtn.setAttribute('data-to', KEYS[i + 1]);
    }
    if (!backBtn.hidden) {
      backBtn.textContent = '← ' + t.back + ': ' + i + '. ' + t.tabs[i - 1];
      backBtn.setAttribute('data-to', KEYS[i - 1]);
    }
  }
  function build() {
    var t = L();
    assign();
    tabs = el('div', 'tabs'); tabs.setAttribute('role', 'tablist'); tabs.setAttribute('aria-label', t.tabsLabel);
    KEYS.forEach(function (k, i) {
      var b = el('button', null, t.tabs[i]); b.type = 'button'; b.setAttribute('role', 'tab'); b.setAttribute('data-k', k);
      b.onclick = function () { select(k, false, true); };
      b.onkeydown = function (e) {
        var j = KEYS.indexOf(k), n = e.key === 'ArrowRight' ? j + 1 : e.key === 'ArrowLeft' ? j - 1 : -1;
        if (n >= 0 && n < KEYS.length) { e.preventDefault(); select(KEYS[n], true, true); }
      };
      tabs.appendChild(b); tabBtns.push(b);
    });
    out.insertBefore(tabs, out.firstChild);
    nextRow = el('div', 'nextrow'); nextBtn = el('button', 'nextbtn'); nextBtn.type = 'button';
    nextBtn.onclick = function () { select(nextBtn.getAttribute('data-to'), false, true); };
    backBtn = el('button', 'backbtn'); backBtn.type = 'button';
    backBtn.onclick = function () { select(backBtn.getAttribute('data-to'), false, true); };
    nextRow.appendChild(backBtn);
    nextRow.appendChild(nextBtn);
    out.appendChild(nextRow);
    bar = el('div', 'quickbar'); bar.setAttribute('role', 'group'); bar.setAttribute('aria-label', t.barLabel); bar.hidden = true;
    [['copyLetter'], ['pdf'], ['icsLink'], ['waShare']].forEach(function (x, i) {
      var b = el('button', null, t.bar[i]); b.type = 'button';
      b.onclick = function () { var s = $(x[0]); if (s) s.click(); };
      bar.appendChild(b); barBtns.push(b);
    });
    document.body.appendChild(bar);
    select('deadline');
    labels();
  }
  function labels() {
    var t = L();
    if (!tabs) return;
    tabs.setAttribute('aria-label', t.tabsLabel);
    tabBtns.forEach(function (b, i) { b.textContent = t.tabs[i]; });
    nextLabel(out.getAttribute('data-active'));
    bar.setAttribute('aria-label', t.barLabel);
    barBtns.forEach(function (b, i) { b.textContent = t.bar[i]; });
    var e = $('emptyT'); if (e) { e.textContent = t.et; $('emptyB').textContent = t.eb; }
  }
  function sync() {
    var shown = out.style.display === 'grid' && !out.classList.contains('nc');
    if (bar) { bar.hidden = !shown; barBtns[2].disabled = !$('cal') || $('cal').hidden; }
    document.body.classList.toggle('has-quickbar', shown);
  }

  // Desktop: the answer column shows a quiet scale of justice until an answer arrives.
  function empty() {
    var host = $('spin');
    if (!host || $('empty')) return;
    var t = L(), d = el('div', 'empty'); d.id = 'empty';
    d.innerHTML = '<svg viewBox="0 0 120 100" aria-hidden="true" focusable="false"><g class="sway"><path d="M60 14v66M36 80h48M26 34h68" fill="none" stroke="#E8C44A" stroke-width="3" stroke-linecap="round"/><g fill="none" stroke="#E8C44A" stroke-width="2.4" stroke-linecap="round"><path d="M26 34l-12 26h24zM94 34l-12 26h24z"/></g></g></svg>' +
      '<h2 id="emptyT"></h2><p id="emptyB"></p><div class="ln" aria-hidden="true"><i></i><i></i><i></i></div>';
    host.parentNode.insertBefore(d, host);
    labels();
  }
  function empties() {
    var e = $('empty'), spin = $('spin');
    if (!e) return;
    e.hidden = out.style.display === 'grid' || (spin && spin.style.display === 'block');
  }

  window.hakakuSelectTab = select;
  build();
  empty();
  sync(); empties();
  new MutationObserver(function () {
    var wasHidden = bar ? bar.hidden : true;
    sync(); empties();
    if (wasHidden && bar && !bar.hidden) select('deadline');
  }).observe(out, { attributes: true, attributeFilter: ['style', 'class'] });
  var spin = $('spin');
  if (spin) new MutationObserver(empties).observe(spin, { attributes: true, attributeFilter: ['style'] });
  new MutationObserver(labels).observe(document.documentElement, { attributes: true, attributeFilter: ['lang'] });
})();
