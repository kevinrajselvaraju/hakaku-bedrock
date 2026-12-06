// "How it works": a four-step story that plays as it scrolls into view, then the path of a request and the
// latest test numbers. Counts come from data/laws.json and trust.json, never typed in. Fills <section id="how">.
(function () {
  'use strict';
  var box = document.getElementById('how');
  if (!box) return;
  var T = {
    en: {
      h: 'How it works', sub: 'Four steps from your words to a deadline you can act on.', rail: 'Progress',
      s: [
        ['1. You say what happened', 'Type it in your own words. Nothing is stored.'],
        ['2. We find the verified facts', '{n} verified legal facts are checked, and only the ones that fit are used.'],
        ['3. Code works out the deadline', 'The deadline is calculated by code from the law, not by AI.'],
        ['4. You get your next steps', 'Your rights, a plan, where to go, and a letter you can send.']
      ],
      typed: 'My boss fired me last week and has not paid my last salary.', facts: 'verified facts', left: 'days left', sample: 'Example only',
      cards: ['Your rights', 'Action plan', 'Draft letter'],
      archH: 'What happens to a request', arch: ['Your phone', 'CloudFront + S3', 'API Gateway', 'Lambda: deadlines in code', 'Bedrock: Claude Haiku 4.5, with Guardrails'],
      note: 'The AI step may be processed outside Malaysia. Legal information only, not legal advice.',
      tests: 'Latest test run: {p} passed, {c} answers with a source, {k} cases, {d}.'
    },
    ms: {
      h: 'Cara ia berfungsi', sub: 'Empat langkah daripada kata-kata anda kepada tarikh akhir yang boleh anda tindakkan.', rail: 'Kemajuan',
      s: [
        ['1. Anda ceritakan apa yang berlaku', 'Taip dengan kata-kata anda sendiri. Tiada apa disimpan.'],
        ['2. Kami cari fakta yang disahkan', '{n} fakta undang-undang disahkan disemak, dan hanya yang sesuai digunakan.'],
        ['3. Kod mengira tarikh akhir', 'Tarikh akhir dikira oleh kod daripada undang-undang, bukan oleh AI.'],
        ['4. Anda dapat langkah seterusnya', 'Hak anda, pelan tindakan, ke mana pergi, dan surat yang boleh dihantar.']
      ],
      typed: 'Bos saya memecat saya minggu lalu dan belum membayar gaji terakhir saya.', facts: 'fakta disahkan', left: 'hari lagi', sample: 'Contoh sahaja',
      cards: ['Hak anda', 'Pelan tindakan', 'Draf surat'],
      archH: 'Apa yang berlaku kepada permintaan', arch: ['Telefon anda', 'CloudFront + S3', 'API Gateway', 'Lambda: tarikh akhir dalam kod', 'Bedrock: Claude Haiku 4.5, dengan Guardrails'],
      note: 'Langkah AI mungkin diproses di luar Malaysia. Maklumat undang-undang sahaja, bukan nasihat undang-undang.',
      tests: 'Ujian terkini: {p} lulus, {c} jawapan bersumber, {k} kes, {d}.'
    },
    zh: {
      h: '运作方式', sub: '从您的叙述到可以采取行动的期限，只需四步。', rail: '进度',
      s: [
        ['1. 您说明发生了什么', '用自己的话输入。不会保存任何内容。'],
        ['2. 我们找出已核实的事实', '会检查 {n} 条已核实的法律事实，只使用相关的部分。'],
        ['3. 由代码计算期限', '期限由代码根据法律计算，不是由 AI 计算。'],
        ['4. 您得到下一步', '您的权利、行动计划、该去哪里，以及可以寄出的信函。']
      ],
      typed: '上周老板解雇了我，还没付我最后的工资。', facts: '条已核实事实', left: '天剩余', sample: '仅为示例',
      cards: ['您的权利', '行动计划', '信函草稿'],
      archH: '一次请求的流程', arch: ['您的手机', 'CloudFront + S3', 'API Gateway', 'Lambda：由代码计算期限', 'Bedrock：Claude Haiku 4.5，配合 Guardrails'],
      note: 'AI 步骤可能在马来西亚境外处理。仅为法律信息，不是法律意见。',
      tests: '最新测试：通过 {p}，有来源的答案 {c}，共 {k} 个案例，{d}。'
    },
    ta: {
      h: 'இது எப்படி இயங்குகிறது', sub: 'உங்கள் வார்த்தைகளிலிருந்து நீங்கள் செயல்படக்கூடிய கெடு வரை நான்கு படிகள்.', rail: 'முன்னேற்றம்',
      s: [
        ['1. என்ன நடந்தது என்று சொல்கிறீர்கள்', 'உங்கள் சொந்த வார்த்தைகளில் தட்டச்சு செய்யுங்கள். எதுவும் சேமிக்கப்படாது.'],
        ['2. சரிபார்க்கப்பட்ட உண்மைகளைக் கண்டறிகிறோம்', '{n} சரிபார்க்கப்பட்ட சட்ட உண்மைகள் சோதிக்கப்பட்டு, பொருந்துபவை மட்டுமே பயன்படுத்தப்படும்.'],
        ['3. குறியீடு கெடுவைக் கணக்கிடுகிறது', 'கெடு சட்டத்திலிருந்து குறியீட்டால் கணக்கிடப்படுகிறது, AI ஆல் அல்ல.'],
        ['4. அடுத்த படிகளைப் பெறுகிறீர்கள்', 'உங்கள் உரிமைகள், திட்டம், எங்கே செல்வது, அனுப்பக்கூடிய கடிதம்.']
      ],
      typed: 'என் முதலாளி கடந்த வாரம் என்னை வேலையிலிருந்து நீக்கினார்; கடைசி சம்பளம் இன்னும் தரவில்லை.', facts: 'சரிபார்க்கப்பட்ட உண்மைகள்', left: 'நாட்கள் உள்ளன', sample: 'எடுத்துக்காட்டு மட்டும்',
      cards: ['உங்கள் உரிமைகள்', 'செயல் திட்டம்', 'கடித வரைவு'],
      archH: 'ஒரு கோரிக்கைக்கு என்ன நடக்கிறது', arch: ['உங்கள் தொலைபேசி', 'CloudFront + S3', 'API Gateway', 'Lambda: குறியீட்டில் கெடு', 'Bedrock: Claude Haiku 4.5, Guardrails உடன்'],
      note: 'AI படி மலேசியாவுக்கு வெளியே செயலாக்கப்படலாம். சட்டத் தகவல் மட்டுமே, சட்ட ஆலோசனை அல்ல.',
      tests: 'சமீபத்திய சோதனை: {p} தேர்ச்சி, {c} ஆதாரத்துடன் பதில்கள், {k} வழக்குகள், {d}.'
    }
  };
  var calm = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var law = null, trust = null, played = {}, io = null;

  function L() { var l = (document.documentElement.lang || 'en').slice(0, 2); return T[l] || T.en; }
  function el(tag, cls, text) { var n = document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; }
  function num(n) { return Number(n).toLocaleString('en-US'); }

  var css = document.createElement('style');
  css.textContent =
    '.hw{margin:36px 0 12px}.hw h2{font-size:1.5rem;margin:0 0 4px}.hw>p{margin:0 0 18px;color:#bccadb}' +
    '.hw-wrap{position:relative;padding-left:34px}.hw-rail{position:absolute;left:11px;top:6px;bottom:6px;width:3px;border-radius:3px;background:rgba(255,255,255,.14)}' +
    '.hw-rail i{position:absolute;left:0;top:0;width:100%;height:100%;border-radius:3px;background:#E8C44A;transform-origin:top;transform:scaleY(0);transition:transform .5s cubic-bezier(.2,.8,.2,1)}' +
    '.hw-step{position:relative;margin:0 0 22px;padding:16px;border-radius:20px;border:1px solid rgba(232,196,74,.26);background:rgba(14,40,76,.45);opacity:.55;transform:translateY(8px);transition:opacity .4s,transform .4s}' +
    '.hw-step.on{opacity:1;transform:none}.hw-step:before{content:"";position:absolute;left:-30px;top:20px;width:15px;height:15px;border-radius:50%;background:#0B1D33;border:3px solid rgba(255,255,255,.3)}' +
    '.hw-step.on:before{border-color:#E8C44A;background:#E8C44A}.hw-step h3{margin:0 0 4px;font-size:1.05rem;color:#E8C44A}.hw-step p{margin:0 0 12px;color:#eef3f9}' +
    '.hw-vis{min-height:84px;display:flex;align-items:center;gap:14px;flex-wrap:wrap}' +
    '.hw-box{width:100%;box-sizing:border-box;padding:12px;border-radius:14px;border:1px solid rgba(255,255,255,.2);background:rgba(255,255,255,.06);min-height:56px;font-size:.95rem}' +
    '.hw-box:after{content:"|";color:#E8C44A;margin-left:1px}.hw-chips{position:relative;width:100%;height:96px}' +
    '.hw-chip{position:absolute;left:0;max-width:78%;padding:6px 12px;border-radius:999px;font-size:.78rem;background:rgba(232,196,74,.16);border:1px solid rgba(232,196,74,.5);color:#fff;opacity:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
    '.hw-cnt{font-size:2rem;font-weight:800;color:#E8C44A;font-variant-numeric:tabular-nums}.hw-cnt small{display:block;font-size:.8rem;font-weight:400;color:#bccadb}' +
    '.hw-ring{position:relative;width:96px;height:96px;flex:none}.hw-ring svg{width:100%;height:100%;transform:rotate(-90deg);fill:none;stroke-width:9;stroke-linecap:round}' +
    '.hw-ring .t{stroke:rgba(255,255,255,.14)}.hw-ring .a{stroke:#E8C44A;stroke-dasharray:100;stroke-dashoffset:100;transition:stroke-dashoffset 1.4s cubic-bezier(.2,.7,.2,1)}' +
    '.hw-ring b{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;font-size:1.6rem;line-height:1}.hw-ring b span{font-size:.65rem;font-weight:400;color:#bccadb;margin-top:2px}' +
    '.hw-eg{font-size:.78rem;color:#bccadb}.hw-cards{display:flex;gap:8px;width:100%}' +
    '.hw-card{flex:1;padding:12px 8px;border-radius:14px;text-align:center;font-size:.85rem;font-weight:700;border:1px solid rgba(232,196,74,.4);background:rgba(255,255,255,.07);opacity:0;transform:translateY(24px) rotate(-3deg)}' +
    '.hw-step.on .hw-card{animation:hwdeal .6s cubic-bezier(.2,.8,.2,1) both;animation-delay:calc(var(--k)*140ms)}@keyframes hwdeal{from{opacity:0;transform:translateY(24px) rotate(-3deg)}to{opacity:1;transform:none}}' +
    '.hw-arch{margin-top:8px;padding:16px;border-radius:20px;border:1px solid rgba(232,196,74,.26);background:rgba(14,40,76,.45)}.hw-arch h3{margin:0 0 10px;font-size:1.05rem}' +
    '.hw-flow{display:flex;flex-direction:column;gap:6px;list-style:none;margin:0;padding:0}.hw-flow li{position:relative;padding:10px 14px;border-radius:12px;border:1px solid rgba(255,255,255,.2);background:rgba(255,255,255,.06);font-size:.88rem}' +
    '.hw-flow li+li:before{content:"\\2193";position:absolute;left:50%;top:-17px;color:#E8C44A}.hw-arch p{margin:12px 0 0;font-size:.82rem;color:#bccadb}' +
    '@media(min-width:900px){.hw-flow{flex-direction:row;align-items:stretch}.hw-flow li{flex:1;text-align:center}.hw-flow li+li:before{content:"\\2192";left:-12px;top:50%;transform:translateY(-50%)}.hw-wrap{padding-left:0}.hw-rail{display:none}.hw-steps{display:grid;grid-template-columns:repeat(2,1fr);gap:14px}.hw-step{margin:0}.hw-step:before{display:none}}' +
    '@media(prefers-reduced-motion:reduce){.hw-step,.hw-rail i,.hw-ring .a{transition:none}.hw-step{opacity:1;transform:none}.hw-card{opacity:1;transform:none;animation:none!important}}';

  var steps = [], rail, view = {};
  function build() {
    var t = L();
    box.textContent = '';
    box.className = 'hw';
    box.appendChild(css);
    box.setAttribute('aria-labelledby', 'howT');
    var h = el('h2', null, t.h); h.id = 'howT';
    box.appendChild(h); box.appendChild(el('p', null, t.sub));
    var wrap = el('div', 'hw-wrap'), r = el('div', 'hw-rail'), fill = el('i');
    r.appendChild(fill); r.setAttribute('role', 'progressbar'); r.setAttribute('aria-label', t.rail); r.setAttribute('aria-valuemin', 0); r.setAttribute('aria-valuemax', 4); r.setAttribute('aria-valuenow', 0);
    rail = { box: r, fill: fill };
    wrap.appendChild(r);
    var list = el('div', 'hw-steps');
    steps = t.s.map(function (s, i) {
      var st = el('div', 'hw-step'), vis = el('div', 'hw-vis');
      st.appendChild(el('h3', null, s[0]));
      st.appendChild(el('p', null, s[1].replace('{n}', law ? num(law.totals.facts) : '…')));
      st.appendChild(vis);
      st.setAttribute('data-i', i);
      list.appendChild(st);
      view[i] = vis;
      return st;
    });
    wrap.appendChild(list);
    box.appendChild(wrap);
    // visuals
    var typed = el('div', 'hw-box'); typed.setAttribute('aria-label', t.typed); view[0].appendChild(typed); view.typed = typed;
    var chips = el('div', 'hw-chips'), cnt = el('div', 'hw-cnt');
    chips.setAttribute('aria-hidden', 'true');
    view[1].appendChild(chips); view[1].appendChild(cnt); view.chips = chips; view.cnt = cnt;
    var ring = el('div', 'hw-ring');
    ring.innerHTML = '<svg viewBox="0 0 100 100" aria-hidden="true" focusable="false"><circle class="t" cx="50" cy="50" r="42"/><circle class="a" cx="50" cy="50" r="42" pathLength="100"/></svg><b><em style="font-style:normal">0</em><span></span></b>';
    ring.querySelector('span').textContent = t.left;
    view[2].appendChild(ring); view[2].appendChild(el('span', 'hw-eg', t.sample)); view.ring = ring;
    var cards = el('div', 'hw-cards');
    t.cards.forEach(function (c, k) { var d = el('div', 'hw-card', c); d.style.setProperty('--k', k); cards.appendChild(d); });
    view[3].appendChild(cards);
    // architecture
    var arch = el('div', 'hw-arch');
    arch.appendChild(el('h3', null, t.archH));
    var fl = el('ol', 'hw-flow');
    t.arch.forEach(function (a) { fl.appendChild(el('li', null, a)); });
    arch.appendChild(fl);
    view.tests = el('p'); arch.appendChild(view.tests);
    arch.appendChild(el('p', null, t.note));
    box.appendChild(arch);
    played = {};
    watch();
    fillTests();
    if (calm) { steps.forEach(function (s, i) { play(i); }); }
  }

  function fillTests() {
    if (!trust || !view.tests) return;
    var t = L();
    view.tests.textContent = t.tests.replace('{p}', Math.round(trust.pass_rate * 100) + '%').replace('{c}', Math.round(trust.citation_rate * 100) + '%').replace('{k}', trust.cases).replace('{d}', trust.run_date);
  }

  function count(node, to, ms, suffix) {
    if (calm) { node.textContent = num(to) + (suffix || ''); return; }
    var t0 = null, fin = false;
    setTimeout(function () { fin = true; node.textContent = num(to) + (suffix || ''); }, ms + 150);
    (function tick(ts) {
      if (fin) return;
      t0 = t0 || ts;
      var k = Math.min(1, (ts - t0) / ms);
      node.textContent = num(Math.round(to * (1 - Math.pow(1 - k, 3)))) + (suffix || '');
      if (k < 1) requestAnimationFrame(tick);
    })(performance.now());
  }

  function play(i) {
    if (played[i]) return;
    played[i] = true;
    var t = L(), st = steps[i];
    st.classList.add('on');
    var done = Object.keys(played).length;
    rail.fill.style.transform = 'scaleY(' + done / 4 + ')';
    rail.box.setAttribute('aria-valuenow', done);
    if (i === 0) {
      if (calm) { view.typed.textContent = t.typed; return; }
      var n = 0, tm = setInterval(function () { view.typed.textContent = t.typed.slice(0, ++n); if (n >= t.typed.length) clearInterval(tm); }, 38);
    } else if (i === 1) {
      var total = law ? law.totals.facts : 0;
      var names = law ? law.topics.slice().sort(function (a, b) { return b.facts - a.facts; }).slice(0, 5).map(function (x) { return x.title.replace(/\s*\(.*$/, ''); }) : [];
      names.forEach(function (nm, k) {
        var c = el('span', 'hw-chip', nm); c.style.top = (k * 18) + 'px'; view.chips.appendChild(c);
        if (calm || !c.animate) { c.style.opacity = 1; return; }
        c.animate([{ opacity: 0, transform: 'translate(120%,-30px) scale(.8)' }, { opacity: 1, transform: 'translate(' + (k * 6) + 'px,0) scale(1)' }], { duration: 600, delay: k * 160, fill: 'forwards', easing: 'cubic-bezier(.2,.8,.2,1)' });
      });
      view.cnt.textContent = '';
      var big = el('span'); view.cnt.appendChild(big); view.cnt.appendChild(el('small', null, t.facts));
      count(big, total, 1400);
    } else if (i === 2) {
      var arc = view.ring.querySelector('.a'), val = view.ring.querySelector('em');
      requestAnimationFrame(function () { arc.style.strokeDashoffset = '30'; });
      var from = 70, to = 45;
      if (calm) { val.textContent = to; return; }
      var t0 = null, fin = false;
      setTimeout(function () { fin = true; val.textContent = to; }, 1550);
      (function tick(ts) {
        if (fin) return;
        t0 = t0 || ts;
        var k = Math.min(1, (ts - t0) / 1400);
        val.textContent = Math.round(from - (from - to) * (1 - Math.pow(1 - k, 3)));
        if (k < 1) requestAnimationFrame(tick);
      })(performance.now());
    }
  }

  function watch() {
    if (io) io.disconnect();
    if (!('IntersectionObserver' in window)) { steps.forEach(function (s, i) { play(i); }); return; }
    io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) { if (e.isIntersecting) play(+e.target.getAttribute('data-i')); });
    }, { threshold: .45 });
    steps.forEach(function (s) { io.observe(s); });
  }

  // Lets a test or a keyboard-only reader play a step without scrolling.
  box.addEventListener('hw:play', function (e) { play(+e.detail); });
  build();
  fetch('data/laws.json').then(function (r) { return r.ok ? r.json() : null; }).then(function (d) { if (d) { law = d; build(); } }).catch(function () {});
  fetch('trust.json', { cache: 'no-store' }).then(function (r) { return r.ok ? r.json() : null; }).then(function (d) { if (d) { trust = d; fillTests(); } }).catch(function () {});
  new MutationObserver(function () { build(); fillTests(); }).observe(document.documentElement, { attributes: true, attributeFilter: ['lang'] });
})();
