/* Ovoza kengaytmasi — sahifadagi qism.
   Matnni gaplarga ajratadi, sichqoncha bilan boshlanish nuqtasini tanlashga
   ruxsat beradi, joriy gapni belgilaydi. Ovoz odatda kengaytmaning yashirin
   hujjatida ijro etiladi; bu yerdagi play() — zaxira yoʻl.
   Ikki marta joylansa ham bir marta ishga tushadi. */
(() => {
  if (window.__ovzReader) return;
  window.__ovzReader = 1;

  const SKIP = new Set(['SCRIPT', 'STYLE', 'NOSCRIPT', 'IFRAME', 'SVG', 'CANVAS',
    'NAV', 'HEADER', 'FOOTER', 'ASIDE', 'FORM', 'BUTTON', 'SELECT', 'TEXTAREA', 'INPUT',
    'SUP']);
  /* Maqola matni emas: xizmat qutilari, manbalar roʻyxati, turkumlar,
     ulashish va obuna vidjetlari. Vikipediya va koʻp CMS shu sinflarni
     ishlatadi; topilmasa hech narsa oʻzgarmaydi. */
  const DROP = '.navbox,.infobox,.reflist,.references,.ambox,.metadata,.catlinks,' +
    '.mw-editsection,.hatnote,.sistersitebox,.authority-control,.toc,#toc,' +
    '.printfooter,.noprint,.shortdescription,.mw-jump-link,.navigation-not-searchable,' +
    '[role="note"],[role="navigation"],[role="complementary"]';
  const BLK = 'p,li,h1,h2,h3,h4,h5,h6,td,th,blockquote,figcaption,dd,dt,pre,article,section,div,body';
  /* maqola matni shu joylarda boʻladi — tartib muhim */
  const ROOTS = ['.mw-parser-output', 'article [itemprop="articleBody"]', '[itemprop="articleBody"]',
    'article .content', 'article', '.article__content', '.article-content', '.article__body',
    '.single-content', '.entry-content', '.post-content', '.news-content', '.story-body',
    'main', '[role="main"]', '#content', '.content', '.post'];

  let NODES = [];          /* har gap: [{node,start,end}, ...] */
  let SENTS = [];
  let au = null;

  const ko = (el) => {
    if (!el || !el.getBoundingClientRect) return false;
    const r = el.getBoundingClientRect(), s = getComputedStyle(el);
    return r.width > 1 && r.height > 1 && s.visibility !== 'hidden' &&
      s.display !== 'none' && +s.opacity > 0.05;
  };

  function root() {
    for (const sel of ROOTS) {
      let best = null, bl = 0;
      let list = [];
      try { list = document.querySelectorAll(sel); } catch (e) { continue; }
      for (const c of list) {
        const t = ((c.innerText || '').trim()).length;
        if (t > 400 && t > bl) { best = c; bl = t; }
      }
      if (best) return best;
    }
    return document.body;
  }

  /* Faqat havoladan iborat blok (sarlavhalar roʻyxati, menyu, «oʻxshash
     xabarlar») oʻqilmaydi. Matn ichidagi oddiy havola esa qoladi. */
  function havolaBlok(p) {
    const a = p.closest('a');
    if (!a) return false;
    const blk = a.closest(BLK);
    const at = ((a.innerText || '').trim()).length;
    const bt = blk ? ((blk.innerText || '').trim()).length : at;
    return !bt || at / bt > 0.8;
  }

  function build() {
    NODES = []; SENTS = [];
    const R = root();
    const tw = document.createTreeWalker(R, NodeFilter.SHOW_TEXT, {
      acceptNode(n) {
        const p = n.parentElement;
        if (!p || SKIP.has(p.tagName) || p.closest('nav,header,footer,aside,form')) return NodeFilter.FILTER_REJECT;
        try { if (p.closest(DROP)) return NodeFilter.FILTER_REJECT; } catch (e) {}
        if (!n.nodeValue || !n.nodeValue.trim()) return NodeFilter.FILTER_REJECT;
        if (havolaBlok(p)) return NodeFilter.FILTER_REJECT;
        if (!ko(p)) return NodeFilter.FILTER_REJECT;
        return NodeFilter.FILTER_ACCEPT;
      }
    });
    const parts = [];
    let n;
    while ((n = tw.nextNode())) parts.push(n);

    /* Qisqa parchalar («(yun.», «1952 y.») bitta blok ichida oldingi gapga
       qoʻshiladi: TTS ga maʼnosiz boʻlak ketmaydi. */
    const blokOf = (node) => { const p = node.parentElement; return p ? (p.closest(BLK) || p) : null; };
    const RE = /[^.!?…]+[.!?…]+[\s"'»)\]]*|[^.!?…]+$/g;
    const HARF = /[\p{L}\p{N}]/u;   /* kamida bitta harf yoki raqam */
    let oxBlok = null;
    for (const node of parts) {
      const t = node.nodeValue, blok = blokOf(node);
      let m;
      RE.lastIndex = 0;
      while ((m = RE.exec(t))) {
        const s = m[0], a = m.index, b = a + s.length;
        const clean = s.replace(/\s+/g, ' ').trim();
        if (clean.length < 2) continue;
        /* 1.1.6 — faqat tinish belgisi, belgi yoki emojidan iborat boʻlak
           («— — —», «•••», «()», «👍») serverga yuborilmaydi: TTS unda
           oʻqiladigan soʻz topmay xato qaytaradi va oʻqish uzilardi.
           Raqam OʻQILADI («1952», «12.», «[1][2]» — serverda sinalgan,
           28.12.2026), shuning uchun shart — harf YOKI raqam. */
        if (!HARF.test(clean)) continue;
        const ol = SENTS.length - 1;
        const davom = ol >= 0 && blok && blok === oxBlok &&
          (SENTS[ol].length < 40 || /^[\p{Ll}(«"'‘’ʻʼ]/u.test(clean));
        if (davom) { SENTS[ol] += ' ' + clean; NODES[ol].push({ node, start: a, end: b }); }
        else { SENTS.push(clean); NODES.push([{ node, start: a, end: b }]); oxBlok = blok; }
      }
      if (blok) oxBlok = blok;
    }

    /* Maqola oxiridagi vidjetlar («Obuna boʻlish», «Siz qanday fikrdasiz?»,
       baza raqamlari) oʻqilmasin: dumdagi qisqa boʻlaklarni kesamiz.
       Birinchi uzun gapda toʻxtaymiz va koʻpi bilan 15% ni kesamiz —
       roʻyxatdan iborat sahifa shikastlanmaydi. */
    /* Maqola matni koʻpincha «Manbalar» / «References» kabi boʻlimda tugaydi;
       undan keyingisi — adabiyot roʻyxati va havolalar, ularni oʻqish shart emas.
       Faqat matnning ikkinchi yarmidagi aniq mos sarlavhada toʻxtaymiz. */
    {
      const OXIR = new Set(['manbalar', 'adabiyotlar', 'havolalar', 'tashqi havolalar',
        'yana qarang', 'izohlar', 'eslatmalar', 'qoʻshimcha adabiyotlar', 'foydalanilgan adabiyotlar',
        'примечания', 'источники', 'литература', 'ссылки', 'см. также',
        'references', 'external links', 'see also', 'notes', 'bibliography',
        'further reading', 'sources', 'citations']);
      for (let i = Math.ceil(SENTS.length * 0.3); i < SENTS.length; i++) {
        const t = SENTS[i].replace(/[\s:·—–-]+$/, '').toLowerCase();
        if (t.length <= 28 && OXIR.has(t)) { SENTS.length = i; NODES.length = i; break; }
      }
    }

    {
      const chek = Math.max(1, Math.floor(SENTS.length * 0.15));
      let kes = 0;
      while (SENTS.length - kes > 1 && kes < chek &&
             SENTS[SENTS.length - 1 - kes].length < 80) kes++;
      if (kes) { SENTS.length -= kes; NODES.length -= kes; }
    }

    /* Sarlavha maqola tanasidan tashqarida boʻlsa — eng boshiga qoʻshamiz */
    try {
      const h = document.querySelector('h1');
      if (h && ko(h)) {
        const ht = (h.innerText || '').replace(/\s+/g, ' ').trim();
        const bosh = ht.slice(0, 30);
        if (ht.length > 8 && ht.length < 300 && !SENTS.some((s) => s.indexOf(bosh) >= 0)) {
          const tn = document.createTreeWalker(h, NodeFilter.SHOW_TEXT).nextNode();
          if (tn) { SENTS.unshift(ht); NODES.unshift([{ node: tn, start: 0, end: tn.length }]); }
        }
      }
    } catch (e) {}
    return SENTS;
  }

  /* joriy gapni belgilash — DOM ga tegmasdan (CSS Custom Highlight) */
  let HL = null;
  function mark(i) {
    const it = NODES[i];
    if (!it || !it.length) return;
    try {
      if (window.CSS && CSS.highlights) {
        if (!HL) { HL = new Highlight(); CSS.highlights.set('ovz', HL); }
        HL.clear();
        for (const q of it) {
          const r = document.createRange();
          r.setStart(q.node, q.start); r.setEnd(q.node, Math.min(q.end, q.node.length));
          HL.add(r);
        }
      }
    } catch (e) {}
    try {
      const p = it[0].node.parentElement;
      if (p && p.scrollIntoView) {
        const rc = p.getBoundingClientRect();
        if (rc.top < 60 || rc.bottom > innerHeight - 60) p.scrollIntoView({ block: 'center', behavior: 'smooth' });
      }
    } catch (e) {}
  }
  function clearMark() { try { if (HL) HL.clear(); } catch (e) {} }

  /* sichqoncha bilan boshlanish nuqtasi */
  function pick() {
    return new Promise((ok) => {
      if (!NODES.length) build();
      document.documentElement.classList.add('ovz-pick');
      const tip = document.createElement('div');
      tip.className = 'ovz-tip';
      tip.textContent = 'Qaysi joydan boshlashni bosing · Esc — bekor';
      document.body.appendChild(tip);
      let last = null;
      const over = (e) => {
        const p = e.target && e.target.closest && e.target.closest('p,li,h1,h2,h3,h4,td,div,span,article');
        if (last && last !== p) last.classList.remove('ovz-pick-hover');
        if (p) { p.classList.add('ovz-pick-hover'); last = p; }
      };
      const end = (idx) => {
        document.documentElement.classList.remove('ovz-pick');
        if (last) last.classList.remove('ovz-pick-hover');
        tip.remove();
        document.removeEventListener('mouseover', over, true);
        document.removeEventListener('click', click, true);
        document.removeEventListener('keydown', esc, true);
        ok(idx);
      };
      const click = (e) => {
        e.preventDefault(); e.stopPropagation();
        let best = 0, bd = Infinity;
        const y = e.clientY, x = e.clientX;
        for (let i = 0; i < NODES.length; i++) {
          const p = NODES[i][0].node.parentElement;
          if (!p) continue;
          const r = p.getBoundingClientRect();
          const d = Math.abs(r.top + r.height / 2 - y) + Math.abs(r.left - x) * 0.05;
          if (d < bd) { bd = d; best = i; }
        }
        if (bd < Infinity) mark(best);
        end(best);
      };
      const esc = (e) => { if (e.key === 'Escape') end(-1); };
      document.addEventListener('mouseover', over, true);
      document.addEventListener('click', click, true);
      document.addEventListener('keydown', esc, true);
    });
  }

  function stop() {
    try { if (au) { au.onended = null; au.pause(); au.src = ''; au = null; } } catch (e) {}
    clearMark();
  }
  /* zaxira ijro — yashirin hujjat ishlamasa */
  function play(i, b64, rate) {
    return new Promise((ok) => {
      try { if (au) { au.onended = null; au.pause(); au.src = ''; au = null; } } catch (e) {}
      mark(i);
      au = new Audio('data:audio/mpeg;base64,' + b64);
      try { au.preservesPitch = false; au.mozPreservesPitch = false; au.webkitPreservesPitch = false; } catch (e) {}
      au.playbackRate = Math.max(0.5, Math.min(2.5, rate || 1));
      au.onended = () => ok({ ok: true });
      au.onerror = () => ok({ ok: false, xato: 'audio' });
      au.play().catch((e) => ok({ ok: false, xato: String((e && e.name) || e) }));
    });
  }

  chrome.runtime.onMessage.addListener((m, s, reply) => {
    if (!m || m.to === 'off') return false;
    if (m.type === 'ovz:extract') { reply({ sents: build(), title: document.title, url: location.href }); return true; }
    if (m.type === 'ovz:pick') { pick().then((i) => reply({ i })); return true; }
    if (m.type === 'ovz:mark') { if (!NODES.length) build(); mark(m.i); reply({ ok: true }); return true; }
    if (m.type === 'ovz:play') { play(m.i, m.b64, m.rate).then(reply); return true; }
    if (m.type === 'ovz:stop') { stop(); reply({ ok: true }); return true; }
    if (m.type === 'ovz:ping') { reply({ ok: true, url: location.href }); return true; }
    return false;
  });
  window.addEventListener('pagehide', stop);
})();
