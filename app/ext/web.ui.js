/* ===================== 11.17 · web.ui: platformaning kompyuter koʻrinishi =====================
   Faqat brauzerda ishlaydi (ilovada window.Native bor — bu fayl u yerda hech narsa qilmaydi).
   Qiladigan ishi:
     1) sahifani markazlashtirilgan ustun qilib qoʻyadi (telefon kengligi emas),
     2) keng ekranda chap tomonda doimiy menyu chizadi — bosilganda ilovaning oʻz tugmasini bosadi,
     3) matn, oraliq va tugmalarni sichqoncha uchun moslaydi.
   Interfeysning oʻz kodiga tegilmaydi — faqat ustidan uslub va bitta yon panel qoʻshiladi. */
(function () {
  if (window.Native) return;                      /* ilovada — kerak emas */
  if (window.__ovzWebUi) return;
  window.__ovzWebUi = 1;

  var CSS = [
    ':root{--ovz-wrap:880px;--ovz-rail:268px}',
    'body.ovzweb{align-items:center;background:var(--md-surface-2,#eceff9)}',
    /* markazdagi oq ustun */
    'body.ovzweb::before{content:"";position:fixed;top:0;bottom:0;left:50%;transform:translateX(-50%);',
    '  width:min(100%,var(--ovz-wrap));background:var(--surface,#fff);border-left:1px solid var(--line,#E1E4EF);',
    '  border-right:1px solid var(--line,#E1E4EF);z-index:-1;pointer-events:none}',
    'body.ovzweb>header,body.ovzweb>main,body.ovzweb>footer,body.ovzweb>#mode117{width:100%;max-width:var(--ovz-wrap)}',
    'body.ovzweb>#langs{max-width:calc(var(--ovz-wrap) - 28px)}',
    'body.ovzweb section.screen{background:var(--surface,#fff)}',
    'body.ovzweb section.screen:not(#onb)>.top,body.ovzweb section.screen:not(#onb)>.scroll,',
    'body.ovzweb section.screen:not(#onb)>.wrap{max-width:var(--ovz-wrap);margin-inline:auto;width:100%}',
    /* ochilish ekrani oʻz holicha qoladi — oʻzi 560px karta qilib markazlaydi */
    /* sichqoncha uchun: holat oʻzgarishi koʻrinadi */
    '@media (hover:hover){body.ovzweb button:not(:disabled):hover,body.ovzweb .q80:hover,',
    '  body.ovzweb .row1:hover{filter:brightness(.97)}',
    '  body.ovzweb a:hover{text-decoration-thickness:2px}}',
    'body.ovzweb :focus-visible{outline:2px solid var(--accent,#2E3EA8);outline-offset:2px;border-radius:8px}',

    /* ——— chap menyu (faqat keng ekranda) ——— */
    '#ovzrail{display:none;position:fixed;left:0;top:0;bottom:0;width:var(--ovz-rail);z-index:7;',
    '  padding:18px 14px;overflow-y:auto;background:var(--md-surface-2,#eceff9);',
    '  border-right:1px solid var(--line,#E1E4EF);flex-direction:column;gap:4px;font:inherit}',
    '#ovzrail .brand{display:flex;align-items:center;gap:10px;padding:4px 8px 14px}',
    '#ovzrail .brand b{font-size:1.15rem;letter-spacing:-.01em;color:var(--ink,#171B2A)}',
    '#ovzrail .brand span{display:block;font-size:.76rem;color:var(--muted,#565B6E);font-weight:500}',
    '#ovzrail .brand .mark{width:34px;height:34px;border-radius:10px;background:var(--accent,#2E3EA8);',
    '  display:grid;place-items:center;color:#fff;flex:0 0 auto}',
    '#ovzrail .brand .mark svg{width:20px;height:20px}',
    '#ovzrail .sep{height:1px;background:var(--line,#E1E4EF);margin:12px 6px}',
    '#ovzrail .lbl{font-size:.72rem;text-transform:uppercase;letter-spacing:.08em;color:var(--muted,#565B6E);',
    '  padding:6px 10px 4px;font-weight:600}',
    '#ovzrail button{display:flex;align-items:center;gap:11px;width:100%;text-align:left;border:0;',
    '  background:transparent;color:var(--ink,#171B2A);font:inherit;font-size:.95rem;font-weight:500;',
    '  padding:10px 11px;border-radius:11px;cursor:pointer;line-height:1.25}',
    '#ovzrail button svg{width:20px;height:20px;flex:0 0 auto;stroke:currentColor;fill:none;stroke-width:1.9;',
    '  stroke-linecap:round;stroke-linejoin:round;opacity:.85}',
    '#ovzrail button:hover{background:rgba(46,62,168,.07)}',
    '#ovzrail button[aria-current="true"]{background:var(--accent,#2E3EA8);color:#fff}',
    '#ovzrail button[aria-current="true"] svg{opacity:1}',
    '#ovzrail .foot{margin-top:auto;padding-top:12px;font-size:.76rem;color:var(--muted,#565B6E);padding-inline:10px}',
    '@media (min-width:1080px){',
    '  #ovzrail{display:flex}',
    '  body.ovzweb{padding-left:var(--ovz-rail)}',
    '  body.ovzweb::before{left:calc(50% + var(--ovz-rail)/2)}',
    '  body.ovzweb section.screen{left:var(--ovz-rail);bottom:0;height:100vh;max-height:100vh}',
    /* 11.17 — ekranning OʻZI ustunga aylanadi. Avval ekran butun enlikni egallab, oq fon bilan
       ustunni koʻrinmas qilardi; ext30 esa yon boʻshliqni ekran enligidan hisoblab (226px!)
       ichki tarkibni 428px ga siqib qoʻyardi. */
    '  body.ovzweb section.screen:not(#onb){width:min(100%,var(--ovz-wrap));right:auto;',
    '    left:calc(var(--ovz-rail) + max(0px,(100vw - var(--ovz-rail) - var(--ovz-wrap))/2));',
    '    border-left:1px solid var(--line,#E1E4EF);border-right:1px solid var(--line,#E1E4EF)}',
    '  body.ovzweb section.screen:not(#onb)>*:not(.top){padding-left:30px!important;padding-right:30px!important}',
    '  body.ovzweb #setBody,body.ovzweb #pfBody{grid-template-columns:repeat(2,minmax(0,1fr))!important}',
    /* sozlamalar/profil roʻyxati bitta oʻram ichida — u ikkala ustunni egallasin, aks holda
       oʻng yarmi boʻsh qolardi */
    '  body.ovzweb #setBody>.nav97,body.ovzweb #pfBody>.nav97,',
    '  body.ovzweb #setBody>.grp,body.ovzweb #pfBody>.grp{grid-column:1/-1;width:100%;',
    '    max-width:660px;margin-inline:auto}',
    /* chiplar qatori: telefonda yon surilardi, kompyuterda keyingi qatorga oʻtsin */
    '  body.ovzweb .chips,body.ovzweb .tabs,body.ovzweb .segs,body.ovzweb .filt,',
    '  body.ovzweb [class*="chip"],body.ovzweb [class*="tabs"]{flex-wrap:wrap!important;overflow-x:visible!important}',
    /* Suhbat tarjimoni: telefonda yuqori yarmi 180° aylantirilgan — stol ustida qarama-qarshi
       oʻtirgan odam uchun. Kompyuterda monitor qarshisida hech kim oʻtirmaydi, shuning uchun
       aylantirmaymiz va suhbatdosh tarafini yuqoriga, oddiy holatda qoldiramiz. */
    '  body.ovzweb #cv81 .cvb{transform:none}',
    /* matn uzun boʻlsa yarim ekranga sigʻmay kesilib qolardi — aylantiriladigan qilamiz */
    '  body.ovzweb #cv81 .cvh{overflow-y:auto;min-height:0}',
    '  body.ovzweb #cv81{left:calc(var(--ovz-rail) + max(0px,(100vw - var(--ovz-rail) - var(--ovz-wrap))/2));',
    '    right:auto;width:min(100%,var(--ovz-wrap));',
    '    border-left:1px solid var(--line,#E1E4EF);border-right:1px solid var(--line,#E1E4EF)}',
    /* kirish oynasi: markazda, kartaga oʻxshab */
    '  body.ovzweb #gate{background:var(--md-surface-2,#eceff9)}',
    '  body.ovzweb #gate .gtw{min-height:auto;margin:48px auto;background:var(--surface,#fff);',
    '    border:1px solid var(--line,#E1E4EF);border-radius:20px;padding:30px 26px;',
    '    box-shadow:0 10px 36px rgba(23,27,42,.07)}',
    '  body.ovzweb .ovzbar,body.ovzweb nav:has(>[data-t="hub"]),body.ovzweb div:has(>[data-t="hub"])',
    '  {display:none!important}',
    '}',
    /* telefon kengligida hech nima oʻzgarmaydi */
    '@media (max-width:760px){body.ovzweb::before{display:none}body.ovzweb{background:var(--bg,#FBFBFE)}}'
  ].join('\n');

  function icon(name) {
    var p = {
      mic: '<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3"/>',
      book: '<path d="M4 5a2 2 0 0 1 2-2h12v18H6a2 2 0 0 1-2-2z"/><path d="M8 7h7M8 11h7"/>',
      learn: '<path d="M3 8l9-4 9 4-9 4z"/><path d="M7 11v5c0 1 2 2 5 2s5-1 5-2v-5"/>',
      read: '<path d="M4 6h7v13H4zM13 6h7v13h-7z"/>',
      chat: '<path d="M4 5h16v10H9l-5 4z"/><path d="M8 9h8M8 12h5"/>',
      cap: '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M7 14h4M14 14h3"/>',
      gear: '<circle cx="12" cy="12" r="3"/><path d="M12 3v2M12 19v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M3 12h2M19 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
      user: '<circle cx="12" cy="8" r="4"/><path d="M4 21c0-4 4-6 8-6s8 2 8 6"/>',
      home: '<path d="M4 11l8-6 8 6v8a1 1 0 0 1-1 1h-5v-6H10v6H5a1 1 0 0 1-1-1z"/>',
      note: '<path d="M6 3h8l4 4v14H6z"/><path d="M14 3v4h4M9 12h6M9 16h4"/>'
    }[name] || '';
    return '<svg viewBox="0 0 24 24" aria-hidden="true">' + p + '</svg>';
  }

  /* ilovaning oʻz tugmalari: bor boʻlsa — yon menyuga koʻchiriladi (belgisi bilan) */
  var MENU = [
    { sel: '[data-t="main"]', nom: 'Ovozli daftar', ic: 'mic', tab: 1 },
    { sel: '[data-t="hub"]', nom: 'Bosh menyu', ic: 'home', tab: 1 },
    { sel: '[data-t="kt"]', nom: 'Kutubxona', ic: 'book', tab: 1 },
    { sel: '[data-t="lib"]', nom: 'Lugʻat', ic: 'learn', tab: 1 },
    { sel: '[data-t="qd"]', nom: 'Qaydlar', ic: 'note', tab: 1 },
    { sel: '[data-t="pf"]', nom: 'Profil', ic: 'user', tab: 1 },
    { sep: 'Tezkor' },
    { sel: '#q80read', nom: 'Matnni oʻqib ber', ic: 'read' },
    { sel: '#q80conv', nom: 'Suhbat tarjimoni', ic: 'chat' },
    { sel: '#q80cap', nom: 'Jonli subtitr', ic: 'cap' }
  ];

  function el(h) { var d = document.createElement('div'); d.innerHTML = h; return d.firstElementChild; }

  function build() {
    if (document.getElementById('ovzrail')) return;
    var rail = document.createElement('aside');
    rail.id = 'ovzrail';
    rail.setAttribute('aria-label', 'Asosiy menyu');
    rail.appendChild(el('<div class="brand"><span class="mark">' + icon('mic') +
      '</span><b>Ovoza<span>platforma</span></b></div>'));

    var tabs = [];
    MENU.forEach(function (m) {
      if (m.sep) { rail.appendChild(el('<div class="sep"></div>')); rail.appendChild(el('<div class="lbl">' + m.sep + '</div>')); return; }
      var src = document.querySelector(m.sel);
      if (!src) return;
      var b = document.createElement('button');
      b.type = 'button';
      var sv = src.querySelector('svg');
      b.innerHTML = (sv ? sv.outerHTML : icon(m.ic)) + '<span>' + m.nom + '</span>';
      b.addEventListener('click', function () {
        var t = document.querySelector(m.sel);
        if (t) t.click();
        setTimeout(sync, 60);
      });
      if (m.tab) { b.dataset.sel = m.sel; tabs.push(b); }
      rail.appendChild(b);
    });

    /* pastda: sozlamalar va hisob — ilovada topilsa */
    var extra = [
      { nom: 'Sozlamalar', ic: 'gear', find: function () {
          return document.querySelector('#hub .top [aria-label*="ozlama"], #hub .top [title*="ozlama"], #sgTop, #toSet'); } },
      { nom: 'Hisob', ic: 'user', find: function () {
          return document.querySelector('#hub .top [aria-label*="isob"], #hub .top [aria-label*="rofil"], #toPf'); } }
    ];
    var pastki = document.createElement('div');
    extra.forEach(function (m) {
      if (!m.find()) return;
      var b = document.createElement('button');
      b.type = 'button';
      b.innerHTML = icon(m.ic) + '<span>' + m.nom + '</span>';
      b.addEventListener('click', function () { var t = m.find(); if (t) t.click(); });
      pastki.appendChild(b);
    });
    if (pastki.children.length) { rail.appendChild(el('<div class="sep"></div>')); rail.appendChild(pastki); }
    rail.appendChild(el('<div class="foot">Brauzer versiyasi · ovoza.cloud</div>'));
    document.body.appendChild(rail);

    function sync() {
      tabs.forEach(function (b) {
        var t = document.querySelector(b.dataset.sel);
        var on = !!t && (t.getAttribute('aria-selected') === 'true' || t.getAttribute('aria-current') === 'true' ||
          /\b(on|act|sel|active)\b/.test(t.className || ''));
        b.setAttribute('aria-current', on ? 'true' : 'false');
      });
    }
    var one = document.querySelector('[data-t="hub"]');
    if (one && one.parentElement) one.parentElement.classList.add('ovzbar');
    window.__ovzRailSync = sync;
    sync();
    try {
      var mo = new MutationObserver(function () { sync(); });
      var hub = document.querySelector('#hub');
      if (hub) mo.observe(hub, { attributes: true, subtree: true, attributeFilter: ['class', 'aria-selected', 'aria-current'] });
    } catch (e) {}
  }

  function start() {
    document.body.classList.add('ovzweb');
    var s = document.createElement('style');
    s.id = 'ovzweb-css';
    s.textContent = CSS;
    document.head.appendChild(s);
    build();
    /* interfeys kechroq tuzilsa — bir necha marta qayta urinamiz */
    var n = 0, iv = setInterval(function () {
      build();
      var one = document.querySelector('[data-t="hub"]');
      if (one && one.parentElement) one.parentElement.classList.add('ovzbar');
      if (window.__ovzRailSync) window.__ovzRailSync();
      if (++n > 40) clearInterval(iv);
    }, 500);
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
  else start();
})();
