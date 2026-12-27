/* Ovoza kengaytmasi — sahifadagi qism.
   Matnni gaplarga ajratadi, sichqoncha bilan boshlanish nuqtasini tanlashga
   ruxsat beradi, ovozni SAHIFADA ijro etadi va joriy gapni belgilaydi.
   Ikki marta joylansa ham bir marta ishga tushadi. */
(() => {
  if (window.__ovzReader) return;
  window.__ovzReader = 1;

  const SKIP = new Set(['SCRIPT', 'STYLE', 'NOSCRIPT', 'IFRAME', 'SVG', 'CANVAS',
    'NAV', 'HEADER', 'FOOTER', 'ASIDE', 'FORM', 'BUTTON', 'SELECT', 'TEXTAREA', 'INPUT']);
  let NODES = [];          /* har gap: [{node,start,end}, ...] — bir necha tugunga tegishi mumkin */
  let SENTS = [];
  let au = null, cur = -1;

  const ko = (el) => {
    if (!el || !el.getBoundingClientRect) return false;
    const r = el.getBoundingClientRect(), s = getComputedStyle(el);
    return r.width > 1 && r.height > 1 && s.visibility !== 'hidden' && s.display !== 'none' && +s.opacity > 0.05;
  };
  function root() {
    const c = document.querySelector('article, main, [role="main"], #content, .content, .post, .article');
    return (c && c.innerText && c.innerText.trim().length > 400) ? c : document.body;
  }
  /* matn tugunlarini yigʻib, gaplarga boʻlamiz */
  function build() {
    NODES = []; SENTS = [];
    const R = root();
    const tw = document.createTreeWalker(R, NodeFilter.SHOW_TEXT, {
      acceptNode(n) {
        const p = n.parentElement;
        if (!p || SKIP.has(p.tagName) || p.closest('nav,header,footer,aside,form')) return NodeFilter.FILTER_REJECT;
        if (!n.nodeValue || !n.nodeValue.trim()) return NodeFilter.FILTER_REJECT;
        if (!ko(p)) return NodeFilter.FILTER_REJECT;
        return NodeFilter.FILTER_ACCEPT;
      }
    });
    const parts = [];
    let n;
    while ((n = tw.nextNode())) parts.push(n);
    /* Har tugun matnini gaplarga ajratamiz. Qisqa parchalar («(yun.», «1952 y.»)
       oʻzidan oldingi gapga qoʻshiladi: shunda TTS ga maʼnosiz boʻlak ketmaydi.
       Qoʻshish faqat bitta blok ichida boʻladi, aks holda roʻyxat bandlari
       bir-biriga yopishib ketardi. */
    const BLK = 'p,li,h1,h2,h3,h4,h5,h6,td,th,blockquote,figcaption,dd,dt,pre,article,section,div,body';
    const blokOf = (node) => {
      const p = node.parentElement;
      return p ? (p.closest(BLK) || p) : null;
    };
    const RE = /[^.!?…]+[.!?…]+[\s"'»)\]]*|[^.!?…]+$/g;
    let oxBlok = null;
    for (const node of parts) {
      const t = node.nodeValue, blok = blokOf(node);
      let m;
      RE.lastIndex = 0;
      while ((m = RE.exec(t))) {
        const s = m[0], a = m.index, b = a + s.length;
        const clean = s.replace(/\s+/g, ' ').trim();
        if (clean.length < 2) continue;
        const ol = SENTS.length - 1;
        const davom = ol >= 0 && blok && blok === oxBlok &&
          (SENTS[ol].length < 40 || /^[\p{Ll}(«"'‘’ʻʼ]/u.test(clean));
        if (davom) {
          SENTS[ol] += ' ' + clean;
          NODES[ol].push({ node, start: a, end: b });
        } else {
          SENTS.push(clean);
          NODES.push([{ node, start: a, end: b }]);
          oxBlok = blok;
        }
      }
      if (blok) oxBlok = blok;
    }
    return SENTS;
  }
  /* joriy gapni belgilash — DOM ga tegmasdan (CSS Custom Highlight), yoki fallback */
  let HL = null;
  function mark(i) {
    cur = i;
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
  let picking = null;
  function pick() {
    return new Promise((ok) => {
      if (!NODES.length) build();
      picking = ok;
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
        picking = null; ok(idx);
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
  function play(i, b64, rate) {
    return new Promise((ok, no) => {
      stop();
      mark(i);
      au = new Audio('data:audio/mpeg;base64,' + b64);
      try { au.preservesPitch = false; au.mozPreservesPitch = false; au.webkitPreservesPitch = false; } catch (e) {}
      au.playbackRate = Math.max(0.5, Math.min(2.5, rate || 1));
      au.onended = () => ok(true);
      au.onerror = () => ok(false);
      au.play().catch(() => ok(false));
    });
  }

  chrome.runtime.onMessage.addListener((m, s, reply) => {
    if (m.type === 'ovz:extract') { reply({ sents: build(), title: document.title, url: location.href }); return true; }
    if (m.type === 'ovz:pick') { pick().then((i) => reply({ i })); return true; }
    if (m.type === 'ovz:mark') { if (!NODES.length) build(); mark(m.i); reply({ ok: true }); return true; }
    if (m.type === 'ovz:play') { play(m.i, m.b64, m.rate).then(() => reply({ ok: true })); return true; }
    if (m.type === 'ovz:stop') { stop(); reply({ ok: true }); return true; }
    return false;
  });
  window.addEventListener('pagehide', stop);
})();
