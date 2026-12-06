// Guided tour: a spotlight and a glass tooltip walk through the 7 steps. Offered once (localStorage hakaku_tour_v1)
// and replayed by "Take the tour". Steps 5 to 7 use the sample answer in frontend/demo, so the tour works offline
// and never sends anything. The page works without this file.
(function () {
  'use strict';
  var KEY = 'hakaku_tour_v1';
  var hooks = window.hakakuTourHooks;
  var T = {
    en: {
      offer: 'First visit? Take a short guided tour', start: 'Start', later: 'Not now', next: 'Next', back: 'Back', skip: 'Skip', done: 'Finish', of: 'Step {n} of {t}',
      label: 'Guided tour', readyT: 'You are ready', readyB: 'Type what happened and press Get my rights. Nothing is stored.', close: 'Close',
      s: [
        ['Say what happened', 'Describe what happened in your own words. You may also use voice input or attach a photo, PDF or Word file.'],
        ['Your choice to share', 'Tick this box to agree that your text goes to the AI on Amazon Bedrock. Nothing is stored, and it may be processed outside Malaysia.'],
        ['Topic and place', 'Pick the topic, where you are and when it happened. These help find the right rule and deadline.'],
        ['Get my rights', 'Press this and the answer appears in a few seconds. The tour now shows a sample answer, not yours.'],
        ['The deadline', 'This countdown is worked out by code from the law, not by AI. It shows how many days are left.'],
        ['Sources you can check', 'Each right shows the Act and section it comes from, so you can read the official text.'],
        ['Letter, PDF, calendar and WhatsApp', 'Copy a ready letter or save it as a PDF, add the deadline to your calendar, or send a summary on WhatsApp.']
      ]
    },
    ms: {
      offer: 'Kali pertama? Ikuti lawatan berpandu ringkas', start: 'Mula', later: 'Bukan sekarang', next: 'Seterusnya', back: 'Kembali', skip: 'Langkau', done: 'Selesai', of: 'Langkah {n} daripada {t}',
      label: 'Lawatan berpandu', readyT: 'Anda sudah bersedia', readyB: 'Taip apa yang berlaku dan tekan Dapatkan hak saya. Tiada apa disimpan.', close: 'Tutup',
      s: [
        ['Ceritakan apa yang berlaku', 'Taip dengan kata-kata anda sendiri. Anda juga boleh bercakap melalui mikrofon atau lampirkan foto, PDF atau fail Word.'],
        ['Pilihan anda untuk berkongsi', 'Tandakan kotak ini untuk bersetuju teks anda dihantar kepada AI di Amazon Bedrock. Tiada apa disimpan, dan ia mungkin diproses di luar Malaysia.'],
        ['Topik dan tempat', 'Pilih topik, di mana anda berada dan bila ia berlaku. Ini membantu mencari peraturan dan tarikh akhir yang betul.'],
        ['Dapatkan hak saya', 'Tekan ini dan jawapan muncul dalam beberapa saat. Lawatan kini menunjukkan jawapan contoh, bukan jawapan anda.'],
        ['Tarikh akhir', 'Kiraan detik ini dikira oleh kod daripada undang-undang, bukan oleh AI. Ia menunjukkan baki hari.'],
        ['Sumber yang boleh disemak', 'Setiap hak menunjukkan Akta dan seksyen asalnya, supaya anda boleh membaca teks rasmi.'],
        ['Surat, PDF, kalendar dan WhatsApp', 'Salin surat siap atau simpan sebagai PDF, tambah tarikh akhir ke kalendar, atau hantar ringkasan melalui WhatsApp.']
      ]
    },
    zh: {
      offer: '首次使用？欢迎参加简短导览', start: '开始', later: '以后再说', next: '下一步', back: '上一步', skip: '跳过', done: '完成', of: '第 {n} 步，共 {t} 步',
      label: '导览', readyT: '您已准备好', readyB: '输入发生的事，然后按“查看我的权利”。不会保存任何内容。', close: '关闭',
      s: [
        ['说说发生了什么', '用您自己的话输入。您也可以用麦克风说话，或附上照片、PDF 或 Word 文件。'],
        ['由您决定是否分享', '勾选此框表示同意将您的文字发送到 Amazon Bedrock 上的 AI。不会保存任何内容，处理地点可能在马来西亚境外。'],
        ['主题和地点', '选择主题、您所在的地方和发生的时间。这有助于找到正确的规定和期限。'],
        ['查看我的权利', '按下后几秒内就会出现答案。导览现在显示的是示例答案，不是您的。'],
        ['期限', '这个倒计时由代码根据法律计算，不是由 AI 计算。它显示还剩多少天。'],
        ['可核对的来源', '每项权利都标明出处的法令和条文，您可以阅读官方原文。'],
        ['信函、PDF、日历和 WhatsApp', '复制现成的信函或存为 PDF，把期限加入日历，或通过 WhatsApp 发送摘要。']
      ]
    },
    ta: {
      offer: 'முதல் வருகையா? ஒரு சிறு வழிகாட்டிப் பயணத்தை மேற்கொள்ளுங்கள்', start: 'தொடங்கு', later: 'இப்போது வேண்டாம்', next: 'அடுத்து', back: 'பின்', skip: 'தவிர்', done: 'முடி', of: 'படி {n} / {t}',
      label: 'வழிகாட்டிப் பயணம்', readyT: 'நீங்கள் தயார்', readyB: 'என்ன நடந்தது என்று தட்டச்சு செய்து “என் உரிமைகளைக் காட்டு” என்பதை அழுத்துங்கள். எதுவும் சேமிக்கப்படாது.', close: 'மூடு',
      s: [
        ['என்ன நடந்தது என்று சொல்லுங்கள்', 'உங்கள் சொந்த வார்த்தைகளில் தட்டச்சு செய்யுங்கள். மைக்கில் பேசலாம் அல்லது படம், PDF, Word கோப்பை இணைக்கலாம்.'],
        ['பகிர்வது உங்கள் தேர்வு', 'உங்கள் உரை Amazon Bedrock இல் உள்ள AI க்கு அனுப்பப்படுவதை ஏற்க இந்தப் பெட்டியைத் தேர்ந்தெடுங்கள். எதுவும் சேமிக்கப்படாது; மலேசியாவுக்கு வெளியே செயலாக்கப்படலாம்.'],
        ['தலைப்பும் இடமும்', 'தலைப்பு, நீங்கள் இருக்கும் இடம், எப்போது நடந்தது என்பதைத் தேர்ந்தெடுங்கள். இது சரியான விதியையும் கெடுவையும் கண்டறிய உதவும்.'],
        ['என் உரிமைகளைக் காட்டு', 'இதை அழுத்தினால் சில விநாடிகளில் பதில் கிடைக்கும். இப்போது இந்த வழிகாட்டி ஒரு மாதிரிப் பதிலைக் காட்டுகிறது; அது உங்களுடையது அல்ல.'],
        ['கெடு', 'இந்தக் காலக்கெடு எண்ணிக்கை சட்டத்தின் அடிப்படையில் நிரல் குறியீட்டால் கணக்கிடப்படுகிறது, AI ஆல் அல்ல. எத்தனை நாட்கள் உள்ளன என்பதைக் காட்டுகிறது.'],
        ['சரிபார்க்கக்கூடிய ஆதாரங்கள்', 'ஒவ்வொரு உரிமையும் அது வந்த சட்டத்தையும் பிரிவையும் காட்டுகிறது; அதிகாரப்பூர்வ உரையை நீங்கள் படிக்கலாம்.'],
        ['கடிதம், PDF, நாட்காட்டி, WhatsApp', 'தயாரான கடிதத்தை நகலெடுங்கள் அல்லது PDF ஆகச் சேமியுங்கள்; கெடுவை நாட்காட்டியில் சேருங்கள்; WhatsApp இல் சுருக்கத்தை அனுப்புங்கள்.']
      ]
    }
  };
  var TARGETS = ['#situation', '.consent', '#areaOpts', '#play', '#dl', '#rights p', '#letter'];
  var calm = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var root = null, hole, tip, live, idx = 0, snap = null, offerEl = null, opener = null, busy = false;

  function L() { var l = (document.documentElement.lang || 'en').slice(0, 2); return T[l] || T.en; }
  function el(tag, cls, text) { var n = document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; }
  function mark(v) { try { localStorage.setItem(KEY, v); } catch (e) { /* storage blocked: the offer may return */ } }
  function seen() { try { return !!localStorage.getItem(KEY); } catch (e) { return false; } }

  var css = document.createElement('style');
  css.textContent =
    '.tr-hole{position:fixed;z-index:9001;border-radius:16px;pointer-events:none;box-shadow:0 0 0 100vmax rgba(11,29,51,.78),0 0 0 3px #E8C44A,0 0 24px 4px rgba(232,196,74,.55);transition:top .4s cubic-bezier(.2,.8,.2,1),left .4s cubic-bezier(.2,.8,.2,1),width .4s cubic-bezier(.2,.8,.2,1),height .4s cubic-bezier(.2,.8,.2,1)}' +
    '.tr-tip,.tr-offer,.tr-ready{position:fixed;z-index:9002;box-sizing:border-box;width:min(360px,calc(100vw - 24px));padding:16px;border-radius:20px;color:#eef3f9;font-family:Ubuntu,system-ui,sans-serif;' +
    'background:linear-gradient(135deg,rgba(255,255,255,.16),rgba(255,255,255,.04)),rgba(14,40,76,.88);-webkit-backdrop-filter:blur(18px) saturate(140%);backdrop-filter:blur(18px) saturate(140%);border:1px solid rgba(232,196,74,.45);box-shadow:0 18px 50px rgba(2,10,24,.6)}' +
    '.tr-tip{transition:top .35s cubic-bezier(.2,.8,.2,1),left .35s cubic-bezier(.2,.8,.2,1)}' +
    '.tr-tip h2,.tr-ready h2{margin:4px 0 6px;font-size:1.15rem;color:#E8C44A}.tr-tip p,.tr-ready p,.tr-offer p{margin:0 0 12px;line-height:1.5;font-size:.95rem}' +
    '.tr-n{font-size:.8rem;color:#bccadb}.tr-row{display:flex;gap:8px;align-items:center;flex-wrap:wrap}.tr-row .tr-sp{flex:1}' +
    '.tr-b{min-height:48px;min-width:48px;padding:0 16px;border-radius:999px;border:1px solid rgba(232,196,74,.6);background:rgba(255,255,255,.08);color:#fff;font:inherit;font-weight:700;cursor:pointer}' +
    '.tr-b.go{background:#E8C44A;color:#0B1D33}.tr-b.q{border-color:transparent;background:transparent;text-decoration:underline}.tr-b:focus-visible{outline:3px solid #fff;outline-offset:2px}' +
    '.tr-dots{display:flex;gap:6px;margin:0 0 10px}.tr-dots i{width:8px;height:8px;border-radius:50%;background:rgba(255,255,255,.3)}.tr-dots i.on{background:#E8C44A}' +
    '.tr-offer{left:12px;bottom:12px;top:auto}@media(min-width:768px){.tr-offer{left:auto;right:24px;bottom:24px}}' +
    '.tr-ready{left:50%;top:50%;transform:translate(-50%,-50%);text-align:center}.tr-ready:before{content:"";position:absolute;left:50%;top:-34px;width:68px;height:68px;margin-left:-34px;border-radius:50%;border:3px solid #E8C44A;background:#0B1D33}' +
    '.tr-ready .tr-ck{position:absolute;left:50%;top:-34px;width:68px;height:68px;margin-left:-34px;display:flex;align-items:center;justify-content:center;font-size:2rem;color:#E8C44A}' +
    '.tr-pulse{position:absolute;left:50%;top:-34px;width:68px;height:68px;margin-left:-34px;border-radius:50%;border:3px solid #E8C44A;opacity:0}' +
    '.tr-ready h2{margin-top:30px}.tr-dim{position:fixed;inset:0;z-index:9000;background:rgba(11,29,51,.78);-webkit-backdrop-filter:blur(4px);backdrop-filter:blur(4px)}' +
    '@media(prefers-reduced-motion:reduce){.tr-hole,.tr-tip{transition:none}}';

  function place() {
    if (!root || !hole) return;
    var target = document.querySelector(TARGETS[idx]);
    if (!target) return;
    var r = target.getBoundingClientRect(), pad = 8;
    var vw = innerWidth, vh = innerHeight, th = tip.offsetHeight, tw = tip.offsetWidth;
    // A tall target is lit only as far as fits above the tip, so the tip never covers what it explains.
    var room = vh - th - 24 - 80, h = Math.min(r.height + pad * 2, Math.max(room, 140)), top;
    hole.style.top = (r.top - pad) + 'px'; hole.style.left = (r.left - pad) + 'px';
    hole.style.width = (r.width + pad * 2) + 'px'; hole.style.height = h + 'px';
    var bottom = r.top - pad + h, below = bottom + 12, above = r.top - pad - 12 - th;
    if (below + th <= vh - 8) top = below;
    else if (above >= 8) top = above;
    else top = Math.max(8, vh - th - 12);
    tip.style.top = top + 'px';
    tip.style.left = Math.max(12, Math.min(vw - tw - 12, r.left + r.width / 2 - tw / 2)) + 'px';
  }
  // The answer is in tabs: open the tab that holds the lit card, so the step never points at something hidden.
  function ensureTab(target) {
    var out = document.getElementById('out'), card = target.closest('[data-tab]');
    if (!out || !card) return;
    var keys = card.getAttribute('data-tab').split(' ');
    if (keys.indexOf(out.getAttribute('data-active')) >= 0) return;
    var b = document.querySelector('.tabs button[data-k="' + keys[0] + '"]');
    if (b) b.click();
  }
  // Every step scrolls by itself so the lit part and its tip are both in view: the person never has to scroll.
  // The sticky header and the answer tabs cover the top of the page, so the lit part is placed below them.
  function reveal(target) {
    var r = target.getBoundingClientRect(), th = tip.offsetHeight;
    var h = document.querySelector('header'), tabs = document.querySelector('.tabs');
    var safe = (h ? h.offsetHeight : 68) + 16;
    if (tabs && target.closest('#out') && getComputedStyle(tabs).position === 'sticky') safe += tabs.offsetHeight;
    var room = innerHeight - th - 24 - safe;
    if (r.top >= safe && r.bottom <= innerHeight - th - 40) return;
    var want = r.height > room ? safe : safe + (room - r.height) / 2;
    window.scrollTo({ top: Math.max(0, window.scrollY + r.top - want), behavior: calm ? 'auto' : 'smooth' });
  }

  function show(i) {
    var t = L();
    idx = i;
    var pre = i < 2 ? hooks.step1() : i < 4 ? hooks.step2() : i === 4 ? hooks.demo() : null;
    busy = true;
    Promise.resolve(pre).then(function () {
      busy = false;
      if (!root) return;
      var target = document.querySelector(TARGETS[i]);
      if (!target) return next(1);
      tip.querySelector('.tr-n').textContent = t.of.replace('{n}', i + 1).replace('{t}', 7);
      tip.querySelector('h2').textContent = t.s[i][0];
      tip.querySelector('p').textContent = t.s[i][1];
      [].forEach.call(tip.querySelectorAll('.tr-dots i'), function (d, k) { d.className = k === i ? 'on' : ''; });
      tip.querySelector('.back').hidden = i === 0;
      tip.querySelector('.nx').textContent = i === 6 ? t.done : t.next;
      ensureTab(target);
      reveal(target);
      place();
      // the page may still be changing (a new step card, the sample answer): look again once it settles
      setTimeout(function () { reveal(target); place(); }, 420);
      setTimeout(place, 900);
      (tip.querySelector('.nx')).focus({ preventScroll: true });
    });
  }
  function next(d) {
    if (busy) return;
    var n = idx + d;
    if (n < 0) return;
    if (n > 6) return finish(true);
    show(n);
  }

  function build() {
    var t = L();
    root = el('div', 'tr-root');
    root.appendChild(css);
    hole = el('div', 'tr-hole');
    tip = el('div', 'tr-tip');
    tip.setAttribute('role', 'dialog'); tip.setAttribute('aria-modal', 'true'); tip.setAttribute('aria-label', t.label);
    live = el('div'); live.setAttribute('aria-live', 'polite');
    live.appendChild(el('div', 'tr-n')); live.appendChild(el('h2')); live.appendChild(el('p'));
    tip.appendChild(live);
    var dots = el('div', 'tr-dots'); dots.setAttribute('aria-hidden', 'true');
    for (var k = 0; k < 7; k++) dots.appendChild(el('i'));
    tip.appendChild(dots);
    var row = el('div', 'tr-row');
    var back = el('button', 'tr-b back', t.back), sk = el('button', 'tr-b q', t.skip), nx = el('button', 'tr-b go nx', t.next);
    [back, sk, nx].forEach(function (b) { b.type = 'button'; });
    row.appendChild(back); row.appendChild(el('span', 'tr-sp')); row.appendChild(sk); row.appendChild(nx);
    tip.appendChild(row);
    back.onclick = function () { next(-1); };
    nx.onclick = function () { next(1); };
    sk.onclick = function () { finish(false); };
    root.appendChild(hole); root.appendChild(tip);
    document.body.appendChild(root);
    document.addEventListener('keydown', keys, true);
    addEventListener('resize', place);
    addEventListener('scroll', place, { passive: true });
  }
  function keys(e) {
    if (!root) return;
    if (e.key === 'Escape') { e.preventDefault(); finish(false); }
    else if (e.key === 'ArrowRight') { e.preventDefault(); next(1); }
    else if (e.key === 'ArrowLeft') { e.preventDefault(); next(-1); }
    else if (e.key === 'Tab') {
      var f = [].filter.call(tip.querySelectorAll('button'), function (b) { return !b.hidden; });
      if (!f.length) return;
      var i = f.indexOf(document.activeElement);
      e.preventDefault();
      f[(i + (e.shiftKey ? f.length - 1 : 1)) % f.length].focus();
    }
  }
  function teardown() {
    document.removeEventListener('keydown', keys, true);
    removeEventListener('resize', place);
    removeEventListener('scroll', place);
    if (root) root.remove();
    root = null;
    if (hooks && snap) { hooks.restore(snap); snap = null; }
    if (opener && opener.focus) { try { opener.focus({ preventScroll: true }); } catch (e) { /* element gone */ } }
  }
  function finish(completed) {
    mark(completed ? 'done' : 'skipped');
    if (!completed) return teardown();
    var t = L();
    if (hole) hole.remove();
    tip.remove();
    var dim = el('div', 'tr-dim'), box = el('div', 'tr-ready');
    box.setAttribute('role', 'dialog'); box.setAttribute('aria-label', t.readyT);
    var pulse = el('i', 'tr-pulse');
    box.appendChild(pulse); box.appendChild(el('span', 'tr-ck', '✓'));
    box.appendChild(el('h2', null, t.readyT)); box.appendChild(el('p', null, t.readyB));
    var b = el('button', 'tr-b go', t.close); b.type = 'button';
    box.appendChild(b);
    root.appendChild(dim); root.appendChild(box);
    if (!calm && box.animate) pulse.animate([{ opacity: .9, transform: 'scale(1)' }, { opacity: 0, transform: 'scale(2.4)' }], { duration: 1100, iterations: 2, easing: 'ease-out' });
    b.focus();
    var close = function () { dim.onclick = null; teardown(); };
    b.onclick = close; dim.onclick = close;
    root.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); close(); } });
  }

  function start() {
    if (root || !hooks) { if (!hooks) location.href = './?tour=1'; return; }
    if (offerEl) { offerEl.remove(); offerEl = null; }
    opener = document.activeElement;
    snap = hooks.snapshot();
    window.scrollTo({ top: 0, behavior: 'auto' });
    build();
    show(0);
  }

  function offer() {
    if (seen() || root || !hooks) return;
    var t = L();
    offerEl = el('div', 'tr-offer');
    offerEl.setAttribute('role', 'region'); offerEl.setAttribute('aria-label', t.label);
    offerEl.appendChild(css);
    offerEl.appendChild(el('p', null, t.offer));
    var row = el('div', 'tr-row'), go = el('button', 'tr-b go', t.start), no = el('button', 'tr-b q', t.later);
    go.type = no.type = 'button';
    row.appendChild(go); row.appendChild(no); offerEl.appendChild(row);
    go.onclick = start;
    no.onclick = function () { mark('later'); offerEl.remove(); offerEl = null; };
    document.body.appendChild(offerEl);
    // The offer follows the language the visitor switches to.
    var obs = new MutationObserver(function () {
      if (!offerEl) { obs.disconnect(); return; }
      var n = L();
      offerEl.setAttribute('aria-label', n.label);
      offerEl.querySelector('p').textContent = n.offer;
      go.textContent = n.start; no.textContent = n.later;
    });
    obs.observe(document.documentElement, { attributes: true, attributeFilter: ['lang'] });
  }

  window.hakakuTour = { start: start };
  function boot() {
    if (!hooks) return;
    if (/[?&]tour=1(&|$)/.test(location.search)) { setTimeout(start, 300); return; }
    setTimeout(offer, 800);
  }
  // After the intro, if there is one.
  if (document.getElementById('intro')) document.addEventListener('hakaku:intro-done', boot, { once: true });
  else boot();
})();
