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
    /* 11.18: tegish nishoni telefonda kamida 40px (barmoq uchun) — #tipOk 36px edi */
    'body.ovzweb #tipOk{min-height:40px;padding-top:9px;padding-bottom:9px}',
    /* 11.18: qisqa oynada tanishtiruv kartasi oxirgi qatoridan kesilgandek
       koʻrinadi — pastda yumshoq soya chiziq qoʻyamiz. U faqat yana oʻqiladigan
       joy qolganda chiqadi va oxirga yetilganda yoʻqoladi. Faqat brauzerda. */
    'body.ovzweb #onb .onbFoot{position:relative}',
    'body.ovzweb #onb.ovzmore .onbFoot::before{content:"";position:absolute;left:0;right:0;',
    'bottom:100%;height:34px;pointer-events:none;z-index:2;',
    'background:linear-gradient(to top,var(--bg,#fff) 18%,transparent)}',
    '@media (prefers-reduced-motion:no-preference){body.ovzweb #onb.ovzmore .onbFoot::before{transition:opacity .2s}}',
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
    '#ovzrail .foot span{display:block;margin-top:8px;opacity:.75}',
    '#ovzrail .foot #ovzkeyb,#ovzrail .foot #ovzcmdb{display:flex;align-items:center;gap:7px;width:100%;padding:7px 10px;border-radius:9px;',
    '  border:0;background:transparent;color:var(--muted,#565B6E);font:inherit;font-size:.78rem;cursor:pointer}',
    '#ovzrail .foot #ovzkeyb:hover,#ovzrail .foot #ovzcmdb:hover{background:rgba(46,62,168,.07);color:var(--ink,#171B2A)}',
    '#ovzrail .foot kbd{margin-left:auto;padding:1px 6px;border-radius:5px;border:1px solid var(--line,#E1E4EF);',
    '  background:var(--surface,#fff);font:inherit;font-size:.72rem;font-weight:700}',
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
    /* 11.18: ikki ustun qilsak, boʻlim sarlavhalari ("BUGUN", "MENING ISHLARIM")
       ajralib ketardi va oʻng yarmi boʻsh qolardi — bitta markazlashgan ustun toʻgʻri keladi */
    /* 11.18: oʻqish ustuni 760px da bir qatorga ~100 belgi sigʻardi — koʻz charchaydi.
       Qulay oʻlcham 45–75 belgi, shuning uchun 34em (foydalanuvchi shrift oʻlchamiga ergashadi). */
    /* 11.18: maslahat lentasi (#tipC) va shunga oʻxshash pastki xabarlar butun
       oyna boʻylab yoyilib, yon menyuni ham bosib ketardi — ustun ichida qoladi */
    '  body.ovzweb #tipC{left:calc(var(--ovz-rail) + max(0px,(100vw - var(--ovz-rail) - var(--ovz-wrap))/2) + 12px)!important;',
    '    right:auto!important;width:min(calc(var(--ovz-wrap) - 24px),calc(100vw - var(--ovz-rail) - 24px))!important}',
    '  body.ovzweb #krText{max-width:34em;margin-inline:auto}',
    '  body.ovzweb #setBody,body.ovzweb #pfBody{grid-template-columns:minmax(0,1fr)!important;',
    '    max-width:720px!important;margin-inline:auto!important;width:100%}',
    /* sozlamalar/profil roʻyxati bitta oʻram ichida — u ikkala ustunni egallasin, aks holda
       oʻng yarmi boʻsh qolardi */
    '  body.ovzweb #setBody>.nav97,body.ovzweb #pfBody>.nav97,',
    '  body.ovzweb #setBody>.grp,body.ovzweb #pfBody>.grp{grid-column:1/-1;width:100%;',
    '    max-width:720px;margin-inline:auto}',
    /* chiplar qatori: telefonda yon surilardi, kompyuterda keyingi qatorga oʻtsin */
    '  body.ovzweb .chips,body.ovzweb .tabs,body.ovzweb .segs,body.ovzweb .filt,',
    '  body.ovzweb [class*="chip"],body.ovzweb [class*="tabs"]{flex-wrap:wrap!important;overflow-x:visible!important}',
    /* Suhbat tarjimoni: telefonda yuqori yarmi 180° aylantirilgan — stol ustida qarama-qarshi
       oʻtirgan odam uchun. Kompyuterda monitor qarshisida hech kim oʻtirmaydi, shuning uchun
       aylantirmaymiz va suhbatdosh tarafini yuqoriga, oddiy holatda qoldiramiz. */
    '  body.ovzweb #cv81 .cvb{transform:none}',
    /* 11.18 · Suhbat tarjimoni: telefonda ikki yarim ustma-ust turadi. Kompyuterda ekran
       keng, balandligi kam — shuning uchun yonma-yon qoʻyamiz: chapda suhbatdosh,
       oʻrtada boshqaruv, oʻngda siz. Har yarmi balandlikni toʻliq egallaydi. */
    '  body.ovzweb #cv81{flex-direction:row}',
    '  body.ovzweb #cv81>.cvh{flex:1 1 0;min-width:0;height:auto}',
    '  body.ovzweb #cv81>.cvmid{flex:0 0 76px;flex-direction:column;justify-content:center;gap:16px;',
    '    border-left:1px solid var(--line,#E1E4EF);border-right:1px solid var(--line,#E1E4EF);height:auto}',
    /* Jonli subtitr — uzoqdan oʻqish uchun; ustunga siqilmasin, butun ekranni egallasin */
    '  body.ovzweb #cap86{left:0!important;right:0!important;width:100vw!important;',
    '    max-width:none!important;border:0!important}',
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
    /* ——— 11.18: ergonomika va dizayn ——— */
    /* keng ekranda ustun kengayadi — oʻqish uchun qulay, boʻsh joy kam */
    /* 11.19.8: ustun kengligi endi oynaga moslashadi. Avval qatʼiy 980/1080px edi:
       1100–1300px li oynada yon menyu (268px) bilan birga sigʻmay, sahifa yon
       tomonga siljib ketar va menyu tugmalari kesilib qolardi (Akmal, 27.12). */
    '@media (min-width:1080px){:root{--ovz-wrap:min(880px,calc(100vw - var(--ovz-rail) - 40px))}}',
    '@media (min-width:1280px){:root{--ovz-wrap:min(980px,calc(100vw - var(--ovz-rail) - 48px))}}',
    '@media (min-width:1600px){:root{--ovz-wrap:min(1120px,calc(100vw - var(--ovz-rail) - 64px))}}',
    'html{overflow-x:hidden}',
    /* kirish va tanishtiruv ekranlari: yon menyusiz, butun ekran boʻylab markazda */
    'html.gated body.ovzweb{padding-left:0}',
    'html.gated #ovzrail{display:none!important}',
    'html.gated body.ovzweb::before{display:none}',
    'body.ovzweb:has(#onb.on) #ovzrail{display:none!important}',
    'body.ovzweb:has(#onb.on){padding-left:0}',
    'body.ovzweb:has(#onb.on)::before{display:none}',
    'body.ovzweb:has(#onb.on) section.screen,html.gated body.ovzweb section.screen{left:0}',
    /* pastdagi yopishqoq panel tarkibni bosib qolmasin (telefonda ham) */
    'body.ovzweb #onbBody{padding-bottom:104px}',
    /* pastdagi panel ostida matn kesilgandek koʻrinmasin — panel ajralib tursin */
    'body.ovzweb .onbFoot{position:relative;background:var(--surface,#fff)}',
    'body.ovzweb .onbFoot::before{content:"";position:absolute;left:0;right:0;bottom:100%;height:30px;',
    '  background:linear-gradient(to top,var(--surface,#fff),rgba(255,255,255,0));pointer-events:none}',
    'body.ovzweb #gate .gtw{padding-bottom:28px}',
    /* sarlavhaga dastur fokus bergani uchun chiziq chizilardi */
    'body.ovzweb #gtH:focus,body.ovzweb #gtH:focus-visible{outline:none;box-shadow:none}',
    /* til tanlash: kompyuterda matn kesilmasin */
    '@media (min-width:900px){body.ovzweb #langs{max-width:none;width:auto;margin-inline:auto}',
    '  body.ovzweb #langs button{text-overflow:clip;overflow:visible;width:auto;min-width:0;padding-inline:18px}}',
    /* aylantirish chizigʻi — sichqoncha uchun koʻrinarli, lekin xira */
    'body.ovzweb *::-webkit-scrollbar{width:11px;height:11px}',
    'body.ovzweb *::-webkit-scrollbar-track{background:transparent}',
    'body.ovzweb *::-webkit-scrollbar-thumb{background:rgba(23,27,42,.16);border:3px solid transparent;',
    '  background-clip:content-box;border-radius:9px}',
    'body.ovzweb *::-webkit-scrollbar-thumb:hover{background:rgba(23,27,42,.3);border:3px solid transparent;background-clip:content-box}',
    /* kartalar va plitkalar: sichqoncha ostida koʻtariladi */
    '@media (hover:hover){',
    '  body.ovzweb .tile,body.ovzweb .q80,body.ovzweb .row1{transition:transform .14s ease,box-shadow .14s ease,background .14s ease}',
    '  body.ovzweb .tile:hover,body.ovzweb .q80:hover{transform:translateY(-1px);',
    '    box-shadow:0 8px 22px rgba(23,27,42,.09);filter:none}',
    '  body.ovzweb .row1:hover{background:rgba(46,62,168,.045);filter:none}}',
    'body.ovzweb .tile:active,body.ovzweb .q80:active{transform:translateY(0)}',
    /* bosh menyu plitkalari: keng ekranda 4–5 ustun (telefonda 6 ta tor ustun edi) */
    '@media (min-width:1080px){body.ovzweb #hubTiles{grid-template-columns:repeat(4,minmax(0,1fr))!important;gap:12px!important}}',
    '@media (min-width:1600px){body.ovzweb #hubTiles{grid-template-columns:repeat(5,minmax(0,1fr))!important}}',
    '@media (min-width:1080px){body.ovzweb #hubTiles .tile{padding:14px 12px!important}}',
    /* pastdan chiqadigan varaq telefon uchun — kompyuterda butun ekran boʻylab yoyilardi.
       Endi markazda, muloqot oynasi koʻrinishida */
    '@media (min-width:1080px){',
    '  body.ovzweb #pkSheet>.pkb,body.ovzweb .pksh>.pkb{left:0;right:0;margin-inline:auto;',
    '    width:min(640px,calc(100vw - 96px));bottom:30px;border-radius:22px;',
    '    max-height:min(78vh,760px);box-shadow:0 26px 70px rgba(23,27,42,.24)}',
    '  body.ovzweb .sheet{border-radius:22px}',
    /* muloqot oynasi ortidagi fon biroz qoraytiriladi — eʼtibor oynaga tushadi */
    '  body.ovzweb #pkSheet.on,body.ovzweb .pksh.on:not(#gate){background:rgba(23,27,42,.26)}',
    '}',
    /* yon menyudagi tashqi havolalar (Fayllarim, Boshqaruv) — tugmalar bilan bir xil */
    '#ovzrail .rlink{display:flex;align-items:center;gap:11px;width:100%;padding:9px 12px;',
    '  border-radius:11px;color:var(--ink,#171B2A);text-decoration:none;font-size:.93rem;',
    '  font-weight:500;border:1px solid transparent}',
    '#ovzrail .rlink svg{width:19px;height:19px;flex:0 0 auto;fill:none;stroke:currentColor;',
    '  stroke-width:1.7;stroke-linecap:round;stroke-linejoin:round;opacity:.85}',
    '@media (hover:hover){#ovzrail .rlink:hover{background:var(--accent-soft,rgba(46,62,168,.08))}}',
    '#ovzrail .rlink:focus-visible{outline:2px solid var(--accent,#2E3EA8);outline-offset:2px}',
    /* klaviatura bilan oʻtish uchun havola */
    '#ovzskip{position:fixed;left:-9999px;top:10px;z-index:30;background:var(--accent,#2E3EA8);color:#fff;',
    '  padding:10px 16px;border-radius:10px;font:inherit;font-weight:600;text-decoration:none}',
    '#ovzskip:focus{left:12px}',
    /* yon menyu: tartib va belgilar */
    '#ovzrail .brand .mark{width:34px;height:34px;border-radius:10px;background:none}',
    '#ovzrail button .kbd{margin-left:auto;font-size:.72rem;color:var(--muted,#565B6E);opacity:0;',
    '  font-weight:600;letter-spacing:.02em}',
    '#ovzrail:hover button .kbd{opacity:.75}',
    '#ovzrail button[aria-current="true"] .kbd{color:#fff;opacity:.8}',
    /* telefon kengligida hech nima oʻzgarmaydi */
    '@media (max-width:760px){body.ovzweb::before{display:none}body.ovzweb{background:var(--bg,#FBFBFE)}}',

    /* ===================== 11.19.3 · dizayn: kompyuter koʻrinishi =====================
       Akmal (27.12): «dizaynni keskin yaxshila, ergonomik va professional».
       Qoida: ilovaning oʻz kodiga va telefon koʻrinishiga tegilmaydi — faqat
       brauzerdagi keng ekran uchun uslub. Oʻzgarishlar CSS oʻzgaruvchilariga
       tayanadi, shuning uchun qorongʻi mavzuda ham oʻzicha moslashadi. */
    '@media (min-width:1080px){',
    /* 1. Sahifa foni: tekis kulrang oʻrniga yumshoq chuqurlik — ustun qogʻoz kabi ajralib turadi */
    '  body.ovzweb{background:' +
    '    radial-gradient(1200px 620px at 18% -8%,rgba(46,62,168,.07),transparent 62%),' +
    '    radial-gradient(900px 520px at 100% 0,rgba(11,122,95,.06),transparent 58%),' +
    '    var(--md-surface-2,#eceff9)}',
    /* 2. Ustun — chegara chiziq emas, karta: soya va yumaloq yuqori burchaklar.
       Asosiy ekran (ovozli daftar) section.screen emas — u body ning oʻzida yashaydi,
       shuning uchun kartani ::before beradi; qoplama ekranlarga oʻzlariga qoʻyiladi. */
    '  body.ovzweb{padding-top:14px}',
    '  body.ovzweb::before{top:14px;border:0;border-radius:18px 18px 0 0;',
    '    box-shadow:0 0 0 1px var(--line,#E1E4EF),0 18px 48px -24px rgba(23,27,42,.28)}',
    '  body.ovzweb section.screen:not(#onb){border:0!important;',
    '    box-shadow:0 0 0 1px var(--line,#E1E4EF),0 18px 48px -24px rgba(23,27,42,.28);',
    '    border-radius:18px 18px 0 0;overflow:hidden;top:14px!important;height:calc(100vh - 14px)!important;',
    '    max-height:calc(100vh - 14px)!important}',
    /* asosiy ekran (ovozli daftar) aylantirilmaydi — sarlavhani yopishqoq qilmaymiz:
       11.19.3 sinovida u til yorliqlarini (#langs) bosib qolgandi. */
    /* 3. Ekran sarlavhasi: yopishqoq, ostida nozik chiziq — aylantirganda yoʻqolmaydi */
    '  body.ovzweb section.screen:not(#onb)>.top{position:sticky;top:0;z-index:5;',
    '    background:color-mix(in srgb,var(--surface,#fff) 88%,transparent);backdrop-filter:blur(10px);',
    '    border-bottom:1px solid var(--line,#E1E4EF);padding-left:30px!important;padding-right:30px!important}',
    '  body.ovzweb section.screen:not(#onb)>.top h2,body.ovzweb section.screen:not(#onb)>.top h1{',
    '    letter-spacing:-.015em;font-weight:650}',
    /* 4. Tipografika: raqamlar bir xil enlikda, sarlavhalar zichroq */
    '  body.ovzweb{font-variant-numeric:tabular-nums;-webkit-font-smoothing:antialiased}',
    '  body.ovzweb h1,body.ovzweb h2,body.ovzweb h3,body.ovzweb h4{letter-spacing:-.015em}',
    '  body.ovzweb small,body.ovzweb .sub{line-height:1.45}',
    /* 5. Qidiruv maydoni — balandroq, yumshoqroq, fokusda halqa */
    '  body.ovzweb input[type="search"],body.ovzweb input[type="text"],body.ovzweb textarea,',
    '  body.ovzweb select{border-radius:12px}',
    '  body.ovzweb input[type="search"]:focus,body.ovzweb input[type="text"]:focus{',
    '    outline:none;box-shadow:0 0 0 3px var(--accent-soft,rgba(46,62,168,.14))}',
    /* 6. Chiplar — bir xil shakl, tanlangani toʻldirilgan */
    '  body.ovzweb .chips button,body.ovzweb .segs button,body.ovzweb .tabs button{border-radius:999px}',
    /* 7. Qatorlar — ajratgich yengilroq, sichqoncha ostida yumshoq fon */
    '  body.ovzweb .row1{border-radius:12px}',
    '}',
    /* 8. Yon menyu: faol boʻlim yonida aniq koʻrsatkich, guruhlar orasi havodor */
    '#ovzrail{padding:20px 12px 16px}',
    '#ovzrail button,#ovzrail .rlink{position:relative}',
    '#ovzrail button[aria-current="true"]{box-shadow:0 6px 16px -8px rgba(46,62,168,.8)}',
    '#ovzrail button[aria-current="true"]::before{content:"";position:absolute;left:-12px;top:50%;',
    '  transform:translateY(-50%);width:3px;height:20px;border-radius:0 3px 3px 0;background:var(--accent,#2E3EA8)}',
    '#ovzrail .lbl{padding-top:10px}',
    '#ovzrail .brand{padding-bottom:18px}',
    '#ovzrail .foot{opacity:.75}',
    '@media (hover:hover){#ovzrail button,#ovzrail .rlink{transition:background .13s ease,color .13s ease}}',

    /* ——— 9. Lugʻatda sichqoncha ostidagi soʻz kartasi (hover preview) ——— */
    '#ovzpv{position:fixed;z-index:60;max-width:360px;min-width:220px;',
    '  background:var(--surface,#fff);color:var(--ink,#171B2A);border:1px solid var(--line,#E1E4EF);',
    '  border-radius:14px;padding:12px 14px;box-shadow:0 18px 44px -14px rgba(23,27,42,.34);',
    '  font-size:.9rem;line-height:1.45;pointer-events:none;opacity:0;transform:translateY(4px);',
    '  transition:opacity .12s ease,transform .12s ease}',
    '#ovzpv.on{opacity:1;transform:translateY(0)}',
    '#ovzpv .pvw{font-weight:650;font-size:1.02rem;letter-spacing:-.01em}',
    '#ovzpv .pvi{color:var(--muted,#565B6E);font-weight:500;margin-left:6px;font-size:.86rem}',
    '#ovzpv .pvlv{display:inline-block;margin-left:7px;padding:1px 7px;border-radius:999px;',
    '  background:var(--accent-soft,rgba(46,62,168,.1));color:var(--accent,#2E3EA8);',
    '  font-size:.72rem;font-weight:700;letter-spacing:.03em;vertical-align:2px}',
    '#ovzpv .pvo{margin-top:6px;display:flex;gap:7px;align-items:baseline}',
    '#ovzpv .pvo i{flex:0 0 auto;font-style:normal;font-size:.68rem;font-weight:700;letter-spacing:.06em;',
    '  color:var(--muted,#565B6E);opacity:.8;min-width:18px}',
    '#ovzpv .pvd{margin-top:8px;padding-top:8px;border-top:1px solid var(--line,#E1E4EF);',
    '  color:var(--muted,#565B6E)}',
    '#ovzpv .pvh{margin-top:8px;font-size:.74rem;color:var(--muted,#565B6E);opacity:.8}',
    '@media (max-width:1079px){#ovzpv{display:none}}',
    /* ——— 11.19.5 · jonli diktovka koʻrinishi ———
       Akmal (27.12): «diktovka qilganimni koʻrmayapman, yozuvlar koʻz oldimda
       paydo boʻlmayapti». Oraliq matn (#live) endi ajralib turadigan karta;
       mikrofon tugmasi atrofida ovoz sathiga qarab halqa kengayadi; yon tomonda
       «Yozilmoqda · 00:12» soati. */
    /* Hali tasdiqlanmagan matn — ilovaning oʻz qizil rangida qoladi, shunda
       foydalanuvchi uni tayyor matndan darhol ajratadi (Akmal: «qizil yozuvlari
       bilan chiqib tursin»). */
    'body.ovzweb #live:not(:empty){position:relative;margin:12px 0 2px;padding:13px 15px 13px 38px;',
    '  border-radius:13px;background:rgba(229,72,77,.07);',
    '  border:1px dashed rgba(229,72,77,.45);',
    '  font-size:1.02rem;line-height:1.55;letter-spacing:-.005em}',
    'body.ovzweb #live:not(:empty)::before{content:"";position:absolute;left:15px;top:20px;',
    '  width:9px;height:9px;border-radius:50%;background:#E5484D;animation:ovzpulse 1.1s infinite}',
    'body.ovzweb #live:not(:empty)::after{content:"";display:inline-block;width:2px;height:1.05em;',
    '  margin-left:4px;background:#E5484D;vertical-align:-3px;animation:ovzcaret 1s steps(1) infinite}',
    '@keyframes ovzpulse{0%,100%{opacity:1;transform:scale(1)}50%{opacity:.3;transform:scale(.7)}}',
    '@keyframes ovzcaret{0%,50%{opacity:1}51%,100%{opacity:0}}',
    '@media (prefers-reduced-motion:reduce){body.ovzweb #live::before,body.ovzweb #live::after{animation:none}}',
    /* mikrofon tugmasi: ovoz sathiga qarab kengayuvchi halqa */
    'body.ovzweb #mic{position:relative}',
    'body.ovzweb #mic::after{content:"";position:absolute;inset:-9px;border-radius:50%;pointer-events:none;',
    '  border:2px solid var(--accent,#2E3EA8);opacity:0;transform:scale(.88);',
    '  transition:transform .09s linear,opacity .18s ease}',
    'body.ovzweb[data-ovzrec="listening"] #mic::after{opacity:.55;',
    '  transform:scale(calc(1 + var(--ovz-lvl,0) * .6))}',
    'body.ovzweb[data-ovzrec="thinking"] #mic::after{opacity:.3;transform:scale(1.05)}',
    /* «Yozilmoqda · 00:12» soati */
    '#ovzrec{position:fixed;z-index:12;right:22px;bottom:22px;transform:translateY(10px);',
    '  display:none;align-items:center;gap:9px;padding:8px 15px 8px 12px;',
    '  border-radius:999px;background:var(--surface,#fff);color:var(--ink,#171B2A);',
    '  border:1px solid var(--line,#E1E4EF);box-shadow:0 10px 26px -10px rgba(23,27,42,.3);',
    '  font-size:.84rem;font-weight:600;opacity:0;transition:opacity .18s ease,transform .18s ease}',
    'body.ovzweb[data-ovzrec="listening"] #ovzrec,body.ovzweb[data-ovzrec="thinking"] #ovzrec{',
    '  display:flex;opacity:1;transform:translateY(0)}',
    '#ovzrec .dot{width:9px;height:9px;border-radius:50%;background:#E5484D;animation:ovzpulse 1.1s infinite}',
    'body.ovzweb[data-ovzrec="thinking"] #ovzrec .dot{background:var(--accent,#2E3EA8);animation:none}',
    '#ovzrec b{font-variant-numeric:tabular-nums;letter-spacing:.01em}',
    '#ovzrec small{color:var(--muted,#565B6E);font-weight:500}',
    '@media (max-width:1079px){#ovzrec{bottom:96px;right:14px}}',
    /* Matn maydoni ostidagi suzuvchi tugmalar («Lotin → Кирилл», «Bayonnoma») panel
       pastiga mixlangan. «Tuzatish» paneli (#fx113) chiqqanda ular ustma-ust tushardi —
       pastdan joy ajratamiz. */
    'body.ovzweb #srcPane,body.ovzweb #dstPane{padding-bottom:58px}',
    /* ——— Kutubxona: mehmon uchun ogohlantirish ——— */
    '#ovzguest{display:flex;gap:12px;align-items:flex-start;margin:0 0 14px;padding:13px 15px;',
    '  border-radius:13px;background:var(--accent-soft,rgba(46,62,168,.07));',
    '  border:1px solid color-mix(in srgb,var(--accent,#2E3EA8) 25%,transparent)}',
    '#ovzguest .ic{flex:0 0 auto;width:20px;height:20px;color:var(--accent,#2E3EA8)}',
    '#ovzguest b{display:block;font-size:.95rem;margin-bottom:3px}',
    '#ovzguest p{margin:0;font-size:.86rem;color:var(--muted,#565B6E);line-height:1.45}',
    '#ovzguest button{margin-left:auto;flex:0 0 auto;align-self:center;padding:9px 16px;border:0;',
    '  border-radius:10px;background:var(--accent,#2E3EA8);color:#fff;font:inherit;font-weight:600;cursor:pointer}',
    '#ovzguest button:hover{filter:brightness(1.08)}',
    /* ——— matnni ovozlash tugmasi va boʻlim manzillari ——— */
    'body.ovzweb #ovzspk.on{color:var(--accent,#2E3EA8)}',
    'body.ovzweb #ovzspk.on svg{animation:ovzpulse 1.3s infinite}',
    /* ——— Ctrl+K buyruq paneli ——— */
    '#ovzcmd{position:fixed;inset:0;z-index:45;display:none;background:rgba(23,27,42,.32)}',
    '#ovzcmd.on{display:block}',
    '#ovzcmd .box{position:absolute;left:50%;top:14vh;transform:translateX(-50%);width:min(560px,92vw);',
    '  background:var(--surface,#fff);border:1px solid var(--line,#E1E4EF);border-radius:16px;overflow:hidden;',
    '  box-shadow:0 30px 80px rgba(23,27,42,.3)}',
    '#ovzcmd input{width:100%;border:0;border-bottom:1px solid var(--line,#E1E4EF);padding:16px 18px;',
    '  font:inherit;font-size:1.02rem;background:transparent;color:var(--ink,#171B2A);outline:none}',
    '#ovzcmd ul{list-style:none;margin:0;padding:6px;max-height:min(52vh,420px);overflow-y:auto}',
    '#ovzcmd li{display:flex;align-items:center;gap:11px;padding:10px 12px;border-radius:10px;cursor:pointer;',
    '  font-size:.95rem;color:var(--ink,#171B2A)}',
    '#ovzcmd li svg{width:18px;height:18px;flex:0 0 auto;fill:none;stroke:currentColor;stroke-width:1.8;',
    '  stroke-linecap:round;stroke-linejoin:round;opacity:.75}',
    '#ovzcmd li .k{margin-left:auto;font-size:.74rem;color:var(--muted,#565B6E);font-weight:600}',
    '#ovzcmd li[aria-selected="true"]{background:var(--accent,#2E3EA8);color:#fff}',
    '#ovzcmd li[aria-selected="true"] .k{color:#fff;opacity:.85}',
    '#ovzcmd .none{padding:18px;color:var(--muted,#565B6E);font-size:.92rem;text-align:center}',
    /* klaviatura yorliqlari varaqasi */
    '#ovzkeys{position:fixed;inset:0;z-index:40;display:none;place-items:center;background:rgba(23,27,42,.3)}',
    '#ovzkeys.on{display:grid}',
    '#ovzkeys .box{background:var(--surface,#fff);border:1px solid var(--line,#E1E4EF);border-radius:18px;',
    '  padding:22px 24px;min-width:340px;box-shadow:0 26px 70px rgba(23,27,42,.26)}',
    '#ovzkeys h3{margin:0 0 14px;font-size:1.05rem;letter-spacing:-.01em}',
    '#ovzkeys table{border-collapse:collapse;width:100%}',
    '#ovzkeys td{padding:5px 0;font-size:.9rem}',
    '#ovzkeys td:first-child{width:112px}',
    '#ovzkeys kbd{display:inline-block;padding:2px 7px;border-radius:6px;border:1px solid var(--line,#E1E4EF);',
    '  background:var(--md-surface-2,#eceff9);font:inherit;font-size:.78rem;font-weight:600}',
    '#ovzkeys .cl{margin-top:16px;width:100%;padding:9px;border-radius:10px;border:1px solid var(--line,#E1E4EF);',
    '  background:transparent;color:var(--ink,#171B2A);font:inherit;font-weight:600;cursor:pointer}',
    /* telefon kengligida hech nima oʻzgarmaydi */
    '@media (max-width:760px){body.ovzweb section.screen:not(#onb){border-radius:0;box-shadow:none}}'
  ].join('\n');

  /* ilovaning oʻz belgisi (ext66 dagi bilan bir xil) */
  var LOGO = '<svg class="mark" viewBox="0 0 64 64" aria-hidden="true"><rect width="64" height="64" rx="16" fill="#0B7A5F"/>' +
    '<g stroke="#fff" stroke-width="3.2" stroke-linecap="round">' +
    '<line x1="43" y1="32" x2="55" y2="32"/><line x1="42.2" y1="36.2" x2="53.2" y2="40.8"/>' +
    '<line x1="39.8" y1="39.8" x2="48.3" y2="48.3"/><line x1="36.2" y1="42.2" x2="40.8" y2="53.2"/>' +
    '<line x1="32" y1="43" x2="32" y2="55"/><line x1="27.8" y1="42.2" x2="23.2" y2="53.2"/>' +
    '<line x1="24.2" y1="39.8" x2="15.7" y2="48.3"/><line x1="21.8" y1="36.2" x2="10.8" y2="40.8"/>' +
    '<line x1="21" y1="32" x2="9" y2="32"/><line x1="21.8" y1="27.8" x2="10.8" y2="23.2"/>' +
    '<line x1="24.2" y1="24.2" x2="15.7" y2="15.7"/><line x1="27.8" y1="21.8" x2="23.2" y2="10.8"/>' +
    '<line x1="32" y1="21" x2="32" y2="9"/><line x1="36.2" y1="21.8" x2="40.8" y2="10.8"/>' +
    '<line x1="39.8" y1="24.2" x2="48.3" y2="15.7"/><line x1="42.2" y1="27.8" x2="53.2" y2="23.2"/></g>' +
    '<circle cx="32" cy="32" r="6.5" fill="none" stroke="#FFC447" stroke-width="4.5"/></svg>';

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
      note: '<path d="M6 3h8l4 4v14H6z"/><path d="M14 3v4h4M9 12h6M9 16h4"/>',
      file: '<path d="M7 3h7l4 4v14H7z"/><path d="M14 3v4h4"/><path d="M10 13h6M10 17h4"/>',
      shield: '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="M9 12l2 2 4-4"/>',
      download: '<path d="M12 3v12M7 11l5 5 5-5"/><path d="M4 19h16"/>'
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

  var HOT = [];

  /* 11.18: platformadan tashqaridagi sahifalar — oʻz hisobidagi fayllar va boshqaruv.
     Ular alohida sahifa (ilova kodiga tegmaydi), shuning uchun oddiy havola. */
  function extraLinks(rail) {
    /* Kengaytma — mehmonga ham koʻrinadi (kengaytma kirmasdan ham ishlaydi) */
    var kg = el('<div class="grp"></div>');
    kg.appendChild(el('<div class="lbl">Kengaytma</div>'));
    kg.appendChild(el('<a class="rlink" href="/app/kengaytma.html">' + icon('download') +
      '<span>Chrome uchun Ovoza</span></a>'));
    if (rail.lastElementChild) rail.insertBefore(kg, rail.lastElementChild);
    else rail.appendChild(kg);

    var wrap = el('<div class="grp"></div>');
    wrap.appendChild(el('<div class="lbl">Hisob</div>'));
    [['Fayllarim', '/app/files.html', 'file'], ['Boshqaruv', '/app/admin.html', 'shield']]
      .forEach(function (x) {
        var a = el('<a class="rlink" href="' + x[1] + '">' + icon(x[2]) +
          '<span>' + x[0] + '</span></a>');
        wrap.appendChild(a);
      });
    /* 11.19: avval yashirin — kim ekani aniqlangach ochiladi. Ilgari «Boshqaruv»
       har kimga, «Fayllarim» esa mehmonga ham koʻrinardi (sahifaning oʻzi baribir
       kiritmasdi, lekin boʻlmagan imkoniyatni koʻrsatish chalgʻitadi). */
    wrap.style.display = 'none';
    var links = wrap.querySelectorAll('a.rlink');
    if (links[1]) links[1].style.display = 'none';
    fetch('/api/web/me', { credentials: 'same-origin' })
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (m) {
        if (!m || !m.kirgan) return;                 /* mehmon — boʻlim koʻrinmaydi */
        wrap.style.display = '';
        if (links[1] && (m.ega || m.rol === 'admin' || m.rol === 'owner')) links[1].style.display = '';
      }).catch(function () {});
    /* «Sozlamalar» eng oxirida qolsin — hisob boʻlimini undan oldin qoʻyamiz */
    if (rail.lastElementChild) rail.insertBefore(wrap, rail.lastElementChild);
    else rail.appendChild(wrap);
  }


  function build() {
    if (document.getElementById('ovzrail')) return;
    HOT.length = 0;
    var rail = document.createElement('aside');
    rail.id = 'ovzrail';
    rail.setAttribute('aria-label', 'Asosiy menyu');
    rail.appendChild(el('<div class="brand">' + LOGO +
      '<b>Ovoza<span>platforma</span></b></div>'));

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
        /* «Tezkor» tugmalari (#q80read va h.k.) Bosh menyu ichida yashaydi:
           boshqa ekran ochiq turganda bosilsa, ishlov beruvchi hech narsa qilmaydi
           (11.18 da «Matnni oʻqib ber» shu sababdan oʻlik edi). Avval Bosh menyuga
           qaytamiz, keyin bosamiz. */
        if (!m.tab) {
          var hb = document.querySelector('[data-t="hub"]');
          if (hb) hb.click();
          setTimeout(function () {
            var q = document.querySelector(m.sel);
            if (q) q.click();
            setTimeout(sync, 60);
          }, 140);
          return;
        }
        var t = document.querySelector(m.sel);
        if (t) t.click();
        setTimeout(sync, 60);
      });
      if (m.tab) {
        b.dataset.sel = m.sel;
        var mm = /data-t="([^"]+)"/.exec(m.sel);
        if (mm) b.dataset.scr = mm[1];
        tabs.push(b);
        if (tabs.length <= 9) {
          b.dataset.key = String(tabs.length);
          b.title = m.nom + ' (Alt+' + tabs.length + ')';
          b.appendChild(el('<span class="kbd">Alt+' + tabs.length + '</span>'));
          HOT.push(b);
        }
      }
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
    var foot = el('<div class="foot"><button type="button" id="ovzcmdb">Qidirish va ochish <kbd>Ctrl K</kbd></button><button type="button" id="ovzkeyb">Klaviatura yorliqlari <kbd>?</kbd></button>' +
      '<span>Brauzer versiyasi · ovoza.cloud</span></div>');
    foot.querySelector('#ovzkeyb').addEventListener('click', keysSheet);
    foot.querySelector('#ovzcmdb').addEventListener('click', cmdPalette);
    rail.appendChild(foot);
    extraLinks(rail);
    document.body.appendChild(rail);

    /* Qaysi boʻlim ochiq: eng ustki koʻrinadigan ekran, hech biri boʻlmasa — «main»
       (ovozli daftar). 11.18 gacha ilovaning yorligʻidagi belgiga tayanardik, lekin u
       hech qanday sinf/atribut qoʻymaydi — shuning uchun yon menyuda hech nima
       belgilanmasdi va foydalanuvchi qayerdaligini bilmасdi. */
    function joriy() {
      var a = [].slice.call(document.querySelectorAll('section.screen.on'));
      for (var i = a.length - 1; i >= 0; i--) {
        var r = a[i].getBoundingClientRect();
        if (r.width > 100 && r.height > 60) return a[i].id;
      }
      return 'main';
    }
    function sync() {
      var now = joriy();
      tabs.forEach(function (b) {
        var on = b.dataset.scr ? (b.dataset.scr === now) : false;
        if (!on && !b.dataset.scr) {
          var t = document.querySelector(b.dataset.sel);
          on = !!t && (t.getAttribute('aria-selected') === 'true' ||
            /\b(on|act|sel|active)\b/.test(t.className || ''));
        }
        b.setAttribute('aria-current', on ? 'true' : 'false');
      });
    }
    var one = document.querySelector('[data-t="hub"]');
    if (one && one.parentElement) one.parentElement.classList.add('ovzbar');
    window.__ovzRailSync = sync;
    sync();
    setInterval(sync, 700);
    pwa();
    try {
      var mo = new MutationObserver(function () { sync(); });
      var hub = document.querySelector('#hub');
      if (hub) mo.observe(hub, { attributes: true, subtree: true, attributeFilter: ['class', 'aria-selected', 'aria-current'] });
      /* ilovaning oʻz yorliqlar paneli ham kuzatilsin — aks holda «Ovozli daftar»
         ochiq turganda yon menyuda hech nima belgilanmaydi (11.18) */
      var bar = one && one.parentElement;
      if (bar) mo.observe(bar, { attributes: true, subtree: true, attributeFilter: ['class', 'aria-selected', 'aria-current'] });
    } catch (e) {}
  }


  /* keng ekranda bosh menyu plitkalari yigʻiq turishi shart emas — bir marta ochib qoʻyamiz */
  var tilesDone = 0;
  function unfoldTiles() {
    if (tilesDone || window.innerWidth < 1080) return;
    var t = document.getElementById('hubTiles'), m = document.getElementById('hubMore');
    if (!t || !m) return;
    if (!/\bfold\b/.test(t.className)) { tilesDone = 1; return; }
    tilesDone = 1;
    try { m.click(); } catch (e) {}
  }

  /* klaviatura bilan tarkibga oʻtish (ekran oʻquvchi va Tab uchun) */
  /* 11.18: «Bosh ekranga qoʻshish» uchun xizmat ishchisi. Usuli: avval tarmoq,
     boʻlmasa kesh — yangi versiya hamisha koʻrinadi, lekin ulanish yoʻq boʻlsa
     ham ilova ochiladi. */
  function pwa() {
    try {
      if (!('serviceWorker' in navigator) || location.protocol !== 'https:') return;
      navigator.serviceWorker.register('sw.js', { scope: './' }).catch(function () {});
    } catch (e) {}
  }

  function skipLink() {
    if (document.getElementById('ovzskip')) return;
    var a = el('<a id="ovzskip" href="#ovzmain">Tarkibga oʻtish</a>');
    a.addEventListener('click', function (e) {
      e.preventDefault();
      var t = document.querySelector('section.screen.on .scroll, section.screen.on, main, body');
      if (t) { t.setAttribute('tabindex', '-1'); try { t.focus({ preventScroll: true }); } catch (x) {} }
    });
    document.body.insertBefore(a, document.body.firstChild);
  }

  /* Alt+1…Alt+6 — yon menyudagi boʻlimlar */
  function hotkeys() {
    document.addEventListener('keydown', function (e) {
      var tag = (e.target && e.target.tagName || '').toLowerCase();
      var yoz = tag === 'input' || tag === 'textarea' || (e.target && e.target.isContentEditable);
      /* Ctrl+Shift+D — diktovka (matn maydonida ham ishlaydi: shunda ayni keraklisi) */
      if (e.ctrlKey && e.shiftKey && !e.altKey && (e.key === 'D' || e.key === 'd')) {
        var mic = document.getElementById('mic');
        if (mic) { e.preventDefault(); mic.click(); }
        return;
      }
      /* Ctrl+K — buyruq paneli */
      if ((e.ctrlKey || e.metaKey) && !e.altKey && (e.key === 'k' || e.key === 'K')) {
        e.preventDefault(); cmdPalette(); return;
      }
      /* Shift+/ — yorliqlar roʻyxati */
      if (!yoz && !e.ctrlKey && !e.metaKey && !e.altKey && e.key === '?') { e.preventDefault(); keysSheet(); return; }
      if (e.key === 'Escape') {
        var w = document.getElementById('ovzkeys');
        if (w && w.classList.contains('on')) { w.classList.remove('on'); return; }
        var c = document.getElementById('ovzcmd');
        if (c && c.classList.contains('on')) { c.classList.remove('on'); return; }
      }
      if (!e.altKey || e.ctrlKey || e.metaKey || e.shiftKey) return;
      if (document.documentElement.classList.contains('gated')) return;
      var n = parseInt(e.key, 10);
      if (!(n >= 1 && n <= 9)) return;
      var b = HOT[n - 1];
      if (!b) return;
      e.preventDefault();
      b.click();
    });
  }

  /* Xavfsizlik tarmogʻi: ilova butunlay boʻsh qolsa — bosh menyuga qaytaramiz.
     11.19.8: avvalgi tekshiruv juda qattiq edi — «koʻz» (grammatik rangli
     markerlar) rejimida matn maydoni (#text) yashirilib, uning oʻrniga qoplama
     (#textV) chiqadi; shunda tekshiruv ekranni «boʻsh» deb hisoblab, ishlayotgan
     odamni Bosh menyuga tashlab yuborardi (Akmal, 27.12). Endi:
       • asosiy oqimning har qanday koʻrinadigan qismi yetarli;
       • qaror 10 soniya ketma-ket boʻshlikdan keyin qabul qilinadi. */
  function koRin(id) {
    var e = document.getElementById(id);
    return !!(e && e.offsetParent !== null && e.getBoundingClientRect().height > 8);
  }
  function watchdog() {
    var yoq = 0;
    setInterval(function () {
      try {
        if (document.documentElement.classList.contains('gated')) { yoq = 0; return; }
        if (document.querySelector('#onb.on, .modal.on, #pkSheet.on, .pksh.on, .sheet.on, #ovzcmd.on, #ovzkeys.on')) { yoq = 0; return; }
        if (document.querySelector('section.screen.on, section.on')) { yoq = 0; return; }
        if (koRin('text') || koRin('textV') || koRin('mode117') || koRin('langs') || koRin('srcPane')) { yoq = 0; return; }
        var m = document.querySelector('body.ovzweb>main');
        if (m && m.offsetParent !== null && m.getBoundingClientRect().height > 40) { yoq = 0; return; }
        if (++yoq < 5) return;                    /* 5 × 2 s = 10 soniya */
        yoq = 0;
        var nav = window.__o20 && window.__o20.navTo;
        if (nav) nav('hub');
      } catch (e) { yoq = 0; }
    }, 2000);
  }

  /* ——— sichqoncha soʻz ustida: lugʻat kartasi (11.19.3) ———
     Akmal: «Lugʻatda soʻzlarga sichqonchani ustiga olib borganda preview chiqsin».
     Maʼlumot ilovaning oʻz lugʻatidan olinadi (__o90.lookup — inglizcha soʻz,
     __o90r.revLookup — oʻzbekcha/ruscha), shuning uchun tarmoqqa chiqilmaydi.
     Faqat sichqonchali qurilmada va keng ekranda ishlaydi. */
  var PV = { el: null, tmr: 0, w: '', host: null };
  var PVsel = '.w97[data-w],.xrl[data-w],.xw[data-w],.fxw[data-w],.lxw,.wn51[data-w],.chips button[data-w]';
  function S(f) { try { return f(); } catch (e) { return null; } }
  function esc1(t) {
    return String(t == null ? '' : t).replace(/[&<>"]/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c];
    });
  }
  function pvWord(t) {
    if (!t) return '';
    var w = String(t.dataset && t.dataset.w || t.textContent || '').trim();
    if (!w || w.length < 2 || w.length > 40) return '';
    if (/^\d+$/.test(w)) return '';                     /* data-w ba'zan tartib raqami */
    return w;
  }
  /* yozuvdan ixcham karta yasaymiz: soʻz, transkripsiya, daraja, UZ/RU, birinchi taʼrif */
  function pvHtml(r, w) {
    if (!r) return '';
    var h = '<div class="pvw noi18n">' + esc1(r.w || w) +
      (r.i ? '<span class="pvi noi18n">' + esc1(r.i) + '</span>' : '') +
      (r.lv ? '<span class="pvlv">' + esc1(r.lv) + '</span>' : '') + '</div>';
    var uz = (r.uz && r.uz.length) ? r.uz.join(' · ') : (r.um || r.gm || r.ut || '');
    var ru = (r.ru && r.ru.length) ? r.ru.join(' · ') : (r.rm || '');
    if (uz) h += '<div class="pvo"><i>UZ</i><span class="noi18n">' + esc1(uz.slice(0, 160)) + '</span></div>';
    if (ru) h += '<div class="pvo"><i>RU</i><span class="noi18n">' + esc1(ru.slice(0, 160)) + '</span></div>';
    var d = S(function () { return r.p[0].d[0]; });
    if (d) h += '<div class="pvd noi18n">' + esc1(String(d).slice(0, 180)) + '</div>';
    h += '<div class="pvh">Batafsil uchun bosing</div>';
    return h;
  }
  function pvFind(w) {
    var lat = /^[A-Za-z][A-Za-z'’ -]*$/.test(w);
    if (lat) {
      var r = S(function () { return window.__o90.lookup(w.toLowerCase(), 1); });
      if (r && r.length) return r[0];
    }
    /* oʻzbekcha/ruscha soʻz — teskari qidiruv: eng yaqin inglizcha moslik */
    var rv = S(function () { return window.__o90r.revLookup(w); });
    if (rv && rv.length && rv[0] && rv[0][2] && rv[0][2].length) {
      var en = rv[0][2][0];
      var r2 = S(function () { return window.__o90.lookup(String(en).toLowerCase(), 1); });
      if (r2 && r2.length) return r2[0];
      return { w: en, uz: [w] };
    }
    return null;
  }
  function pvHide() {
    clearTimeout(PV.tmr); PV.w = ''; PV.host = null;
    if (PV.el) PV.el.classList.remove('on');
  }
  function pvPlace(t) {
    var e = PV.el, r = t.getBoundingClientRect();
    e.style.left = '0px'; e.style.top = '0px'; e.style.visibility = 'hidden';
    e.classList.add('on');
    var b = e.getBoundingClientRect(), pad = 10;
    var x = Math.min(Math.max(pad, r.left), window.innerWidth - b.width - pad);
    var y = r.bottom + 8;
    if (y + b.height > window.innerHeight - pad) {
      var up = r.top - b.height - 8;
      y = up >= pad ? up : Math.max(pad, window.innerHeight - b.height - pad);
    }
    e.style.left = Math.round(x) + 'px';
    e.style.top = Math.round(y) + 'px';
    e.style.visibility = '';
  }
  function pvShow(t) {
    var w = pvWord(t);
    if (!w || w === PV.w) return;
    var r = pvFind(w);
    if (!r) { pvHide(); return; }
    if (!PV.el) {
      PV.el = document.createElement('div');
      PV.el.id = 'ovzpv';
      PV.el.setAttribute('role', 'tooltip');
      document.body.appendChild(PV.el);
    }
    PV.w = w; PV.host = t;
    PV.el.innerHTML = pvHtml(r, w);
    pvPlace(t);
  }
  function hoverCard() {
    if (!window.matchMedia || !matchMedia('(hover:hover) and (pointer:fine)').matches) return;
    document.addEventListener('mouseover', function (e) {
      var t = e.target && e.target.closest && e.target.closest(PVsel);
      if (!t) return;
      if (t === PV.host) return;
      clearTimeout(PV.tmr);
      PV.tmr = setTimeout(function () { S(function () { pvShow(t); }); }, 260);
    }, true);
    document.addEventListener('mouseout', function (e) {
      var t = e.target && e.target.closest && e.target.closest(PVsel);
      if (!t || t !== PV.host) { if (t) clearTimeout(PV.tmr); return; }
      var to = e.relatedTarget;
      if (to && to.closest && to.closest(PVsel) === t) return;
      pvHide();
    }, true);
    document.addEventListener('mousedown', pvHide, true);
    window.addEventListener('scroll', pvHide, true);
    window.addEventListener('blur', pvHide);
  }

  /* ——— yozuv holati koʻrsatkichi (11.19.5) ——— */
  function recHud() {
    var A = window.App;
    if (!A || !A.onState) { setTimeout(recHud, 400); return; }
    if (recHud.on) return;
    recHud.on = 1;
    var oS = A.onState, t0 = 0, iv = 0, badge = null;
    function box() {
      if (badge) return badge;
      badge = el('<div id="ovzrec" role="status" aria-live="polite">' +
        '<span class="dot"></span><b>0:00</b><small>Yozilmoqda</small></div>');
      document.body.appendChild(badge);
      return badge;
    }
    function tick() {
      var m = document.getElementById('mic'), lv = 0;
      try { lv = +window.OVZ_NAT_WEB.micLevel() || 0; } catch (e) {}
      if (m) m.style.setProperty('--ovz-lvl', lv.toFixed(2));
      var n = Math.max(0, Math.floor((Date.now() - t0) / 1000));
      var b = box().querySelector('b');
      var txt = (n / 60 | 0) + ':' + ('0' + (n % 60)).slice(-2);
      if (b.textContent !== txt) b.textContent = txt;
    }
    /* kunlik chegaradan qolgani — yozuv soatida koʻrsatiladi */
    function qolgan() {
      try {
        var i = JSON.parse((window.OVZ_NAT_WEB || {}).asrInfo());
        if (!i || typeof i.qolgan !== 'number' || i.qolgan < 0) return '';
        if (i.qolgan > 600) return '';
        var n = Math.max(0, Math.round(i.qolgan));
        return ' · ' + (n / 60 | 0) + ':' + ('0' + (n % 60)).slice(-2) + ' qoldi';
      } catch (e) { return ''; }
    }
    A.onState = function (s, msg) {
      try {
        document.body.dataset.ovzrec = s || 'idle';
        if (s === 'listening') {
          if (!t0) t0 = Date.now();
          box().querySelector('small').textContent = 'Yozilmoqda' + qolgan();
          if (!iv) { tick(); iv = setInterval(tick, 120); }
        } else if (s === 'thinking' || s === 'loading') {
          if (!t0) t0 = Date.now();
          box().querySelector('small').textContent = 'Tanilmoqda…';
        } else {
          if (iv) { clearInterval(iv); iv = 0; }
          t0 = 0;
          var m = document.getElementById('mic');
          if (m) m.style.setProperty('--ovz-lvl', '0');
        }
      } catch (e) {}
      return oS.apply(this, arguments);
    };
  }

  /* ——— klaviatura yorliqlari varaqasi (Shift+/) ——— */
  var KEYS = [
    ['Ctrl + K', 'Buyruq paneli — boʻlim yoki amalni qidirib ochish'],
    ['Alt + 1…6', 'Boʻlimlar orasida oʻtish'],
    ['Ctrl + Shift + D', 'Diktovkani boshlash / toʻxtatish'],
    ['Esc', 'Ochiq oynani yopish'],
    ['Shift + /', 'Shu roʻyxat']
  ];
  function keysSheet() {
    var w = document.getElementById('ovzkeys');
    if (w) { w.classList.toggle('on'); return; }
    w = el('<div id="ovzkeys" role="dialog" aria-modal="true" aria-label="Klaviatura yorliqlari">' +
      '<div class="box"><h3>Klaviatura yorliqlari</h3><table>' +
      KEYS.map(function (k) { return '<tr><td><kbd>' + k[0] + '</kbd></td><td>' + k[1] + '</td></tr>'; }).join('') +
      '</table><button type="button" class="cl">Yopish</button></div></div>');
    w.addEventListener('click', function (e) {
      if (e.target === w || e.target.classList.contains('cl')) w.classList.remove('on');
    });
    document.body.appendChild(w);
    w.classList.add('on');
  }

  /* ——— Ctrl+K: buyruq paneli (11.19.5) ——— */
  function cmdList() {
    var out = [];
    HOT.forEach(function (b) {
      out.push({ t: (b.querySelector('span') || {}).textContent || '', ic: 'home',
                 k: (b.querySelector('.kbd') || {}).textContent || '', go: function () { b.click(); } });
    });
    [['Matnni oʻqib ber', '#q80read', 'read'], ['Suhbat tarjimoni', '#q80conv', 'chat'],
     ['Jonli subtitr', '#q80cap', 'cap']].forEach(function (x) {
      if (!document.querySelector(x[1])) return;
      out.push({ t: x[0], ic: x[2], go: function () {
        var hb = document.querySelector('[data-t="hub"]'); if (hb) hb.click();
        setTimeout(function () { var q = document.querySelector(x[1]); if (q) q.click(); }, 140);
      } });
    });
    var mic = document.getElementById('mic');
    if (mic) out.push({ t: 'Diktovkani boshlash / toʻxtatish', ic: 'mic', k: 'Ctrl+Shift+D', go: function () { mic.click(); } });
    out.push({ t: 'Klaviatura yorliqlari', ic: 'gear', k: '?', go: keysSheet });
    return out.filter(function (x) { return x.t; });
  }
  function cmdPalette() {
    var w = document.getElementById('ovzcmd');
    if (w && w.classList.contains('on')) { w.classList.remove('on'); return; }
    var items = cmdList(), sel = 0, shown = items;
    if (!w) {
      w = el('<div id="ovzcmd" role="dialog" aria-modal="true" aria-label="Buyruq paneli">' +
        '<div class="box"><input type="text" placeholder="Boʻlim yoki amalni yozing…" ' +
        'aria-label="Qidiruv" autocomplete="off"><ul role="listbox"></ul></div></div>');
      document.body.appendChild(w);
      w.addEventListener('click', function (e) { if (e.target === w) w.classList.remove('on'); });
    }
    var inp = w.querySelector('input'), ul = w.querySelector('ul');
    function paint() {
      ul.innerHTML = shown.length
        ? shown.map(function (x, i) {
            return '<li role="option" data-i="' + i + '" aria-selected="' + (i === sel) + '">' +
              icon(x.ic) + '<span>' + x.t + '</span>' + (x.k ? '<span class="k">' + x.k + '</span>' : '') + '</li>';
          }).join('')
        : '<div class="none">Hech narsa topilmadi</div>';
      var cur = ul.querySelector('[aria-selected="true"]');
      if (cur && cur.scrollIntoView) cur.scrollIntoView({ block: 'nearest' });
    }
    function run(i) {
      var x = shown[i]; if (!x) return;
      w.classList.remove('on');
      try { x.go(); } catch (e) {}
    }
    inp.oninput = function () {
      var q = inp.value.trim().toLowerCase();
      shown = q ? items.filter(function (x) { return x.t.toLowerCase().indexOf(q) >= 0; }) : items;
      sel = 0; paint();
    };
    inp.onkeydown = function (e) {
      if (e.key === 'ArrowDown') { e.preventDefault(); sel = Math.min(shown.length - 1, sel + 1); paint(); }
      else if (e.key === 'ArrowUp') { e.preventDefault(); sel = Math.max(0, sel - 1); paint(); }
      else if (e.key === 'Enter') { e.preventDefault(); run(sel); }
      else if (e.key === 'Escape') { e.preventDefault(); w.classList.remove('on'); }
    };
    ul.onclick = function (e) {
      var li = e.target.closest && e.target.closest('li[data-i]');
      if (li) run(+li.dataset.i);
    };
    inp.value = ''; sel = 0; shown = items; paint();
    w.classList.add('on');
    setTimeout(function () { try { inp.focus(); } catch (e) {} }, 20);
  }

  /* ——— Kutubxona: mehmonga nima qilish kerakligini aytamiz (11.19.6) ———
     Mehmonda server kvotasi 0 — «Fayl tanlash» bosilgach «kirish kerak» degan
     tushunarsiz xato chiqardi. Endi ekranning oʻzida sababi va yoʻli koʻrinadi. */
  var GUEST = null;
  function libGuest() {
    var kt = document.getElementById('kt');
    if (!kt || !kt.classList.contains('on')) return;
    if (GUEST === null) {
      GUEST = 'kutilmoqda';
      fetch('/api/web/me', { credentials: 'same-origin' })
        .then(function (r) { return r.ok ? r.json() : null; })
        /* quota_mb = 0 — serverda «cheksiz» (ega/admin), joy yoʻq degani emas */
        .then(function (m) { GUEST = (m && !m.kirgan) ? 'mehmon' : 'ok'; })
        .catch(function () { GUEST = 'ok'; });
      return;
    }
    if (GUEST !== 'mehmon') return;
    if (document.getElementById('ovzguest')) return;
    var mehmon = true;
    var b = el('<div id="ovzguest" role="note">' +
      '<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" ' +
      'stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/>' +
      '<path d="M12 8h.01M11 12h1v4h1"/></svg><div>' +
      '<b>' + (mehmon ? 'Kitob qoʻshish uchun hisobga kiring' : 'Kitob uchun joy ajratilmagan') + '</b>' +
      '<p>' + (mehmon
        ? 'PDF, EPUB, DOCX va boshqa kitoblar hisobingizda saqlanadi — shuning uchun kirish kerak. Diktovka, lugʻat va matn qaydlari kirishsiz ham ishlaydi.'
        : 'Hisobingizda kitob saqlash uchun joy yoʻq. Administratorga murojaat qiling.') + '</p></div>' +
      (mehmon ? '<button type="button">Kirish</button>' : '') + '</div>');
    var btn = b.querySelector('button');
    if (btn) btn.addEventListener('click', function () {
      try { if (window.__o66 && window.__o66.show) { window.__o66.show(); return; } } catch (e) {}
      var pf = document.querySelector('[data-t="pf"]'); if (pf) pf.click();
    });
    var host = kt.querySelector('.scroll') || kt.querySelector('.wrap') || kt;
    var first = host.firstElementChild;
    if (first) host.insertBefore(b, first); else host.appendChild(b);
  }

  /* ——— 11.19.8: diktovka matnini ovozlash ———
     Ilovadagi «Tinglash» tugmasi faqat TARJIMA maydonini oʻqiydi. Akmal: «ishchi
     oynadagi diktovka qilib yozilgan matnni ham ovozlash imkoni boʻlsin».
     Shuning uchun matn maydoni ustidagi asboblar qatoriga alohida tugma qoʻyamiz. */
  var SPK = { on: false, hooked: false };
  function spkLang() {
    var b = document.querySelector('#langs [aria-selected="true"], #langs .on, #langs button.sel');
    var l = b && (b.dataset.l || b.dataset.lang || b.getAttribute('data-l'));
    if (l) return String(l).slice(0, 2);
    var t = (b && b.textContent || '').toLowerCase();
    if (t.indexOf('рус') >= 0) return 'ru';
    if (t.indexOf('engl') >= 0) return 'en';
    return 'uz';
  }
  function spkBtn() {
    var tools = document.querySelector('#srcPane .tools');
    if (!tools || document.getElementById('ovzspk')) return;
    var b = el('<button class="ib" id="ovzspk" type="button" aria-label="Matnni tinglash" ' +
      'title="Matnni tinglash"><svg viewBox="0 0 24 24" width="22" height="22" fill="none" ' +
      'stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">' +
      '<path d="M4 9v6h4l5 4V5L8 9z"/><path d="M16.5 8.5a5 5 0 0 1 0 7"/>' +
      '<path d="M19 6a9 9 0 0 1 0 12"/></svg></button>');
    b.addEventListener('click', function () {
      var N = window.OVZ_NAT_WEB || window.Native;
      if (!N) return;
      if (SPK.on) { try { N.stopSpeak(); } catch (e) {} return; }
      var ta = document.getElementById('text');
      var t = (ta && ta.value || '').trim();
      if (!t) { try { window.toast && window.toast('Matn boʻsh'); } catch (e) {} return; }
      try { N.speak(t.slice(0, 6000), spkLang()); } catch (e) {}
    });
    var first = tools.firstElementChild;
    if (first) tools.insertBefore(b, first); else tools.appendChild(b);
    /* holatni TTS hodisalaridan olamiz */
    if (!SPK.hooked) {
      SPK.hooked = true;
      var A = window.App;
      if (A) {
        var oT = A.onTts;
        A.onTts = function (st) {
          try {
            var e = document.getElementById('ovzspk');
            if (st === 'start') { SPK.on = true; if (e) e.classList.add('on'); }
            else if (st === 'done' || st === 'error') { SPK.on = false; if (e) e.classList.remove('on'); }
          } catch (x) {}
          return oT && oT.apply(this, arguments);
        };
      }
    }
  }

  /* ——— 11.19.8: har boʻlim — alohida manzil ———
     Akmal: «alohida menyular alohida sahifada ochilishi kerak». Ilova bitta
     sahifa, shuning uchun manzil History API bilan almashadi; serverda shu
     manzillar oʻsha sahifani beradi (api2.py: _APP_SLUGS). Orqaga tugmasi ham
     ishlaydi. */
  var SLUG = {
    main: 'daftar', hub: 'bosh', kt: 'kutubxona', lib: 'lugat', qd: 'qaydlar',
    pf: 'profil', au: 'audiolar', big97: 'katta-lugat', cv81: 'suhbat',
    cap86: 'subtitr', set: 'sozlamalar', kr: 'oquvchi'
  };
  var ROUTE = { now: '', boot: false };
  function slugNow() {
    var ko = function (el) {
      if (!el) return false;
      var r = el.getBoundingClientRect();
      return r.width > 100 && r.height > 60;
    };
    /* Ekranlar bir-birining ustiga ochiladi (masalan «Audiolar» — «Qaydlar»
       ustida). DOM tartibi ustki ekranni bermaydi, shuning uchun hozirgi
       boʻlim hali koʻrinib tursa — oʻshani saqlaymiz. */
    if (ROUTE.now) {
      for (var k in SLUG) {
        if (SLUG[k] !== ROUTE.now) continue;
        var cur = document.getElementById(k);
        if (cur && cur.classList.contains('on') && ko(cur)) return ROUTE.now;
        break;
      }
    }
    var a = [].slice.call(document.querySelectorAll('section.screen.on'));
    for (var i = a.length - 1; i >= 0; i--) {
      if (ko(a[i]) && SLUG[a[i].id]) return SLUG[a[i].id];
    }
    return 'daftar';
  }
  function routePush() {
    if (!ROUTE.boot) return;
    var sl = slugNow();
    if (sl === ROUTE.now) return;
    ROUTE.now = sl;
    try {
      var u = '/app/' + (sl === 'daftar' ? '' : sl);
      if (location.pathname !== u) history.pushState({ ovz: sl }, '', u);
    } catch (e) {}
  }
  function routeOpen(sl, push) {
    var id = null, k;
    for (k in SLUG) if (SLUG[k] === sl) { id = k; break; }
    if (!id) return false;
    ROUTE.now = sl;
    var tab = document.querySelector('[data-t="' + id + '"]');
    if (tab) { tab.click(); return true; }
    if (id === 'au') {
      /* Audiolar — tabbar'da tugmasi yoʻq (u «Qaydlar» ga almashtirilgan),
         shuning uchun ekranni toʻgʻridan-toʻgʻri ochamiz. */
      if (typeof window.scr === 'function' && document.getElementById('au')) {
        try { window.scr('au'); } catch (e) {}
        try { if (typeof window.auRender === 'function') window.auRender(); } catch (e) {}
        return !!document.querySelector('#au.on');
      }
      var ab = document.querySelector('[data-a="au"]');
      if (ab) { ab.click(); return true; }
      var qd = document.querySelector('[data-t="qd"]');
      if (qd) {
        qd.click();
        setTimeout(function () { var b2 = document.querySelector('[data-a="au"]'); if (b2) b2.click(); }, 200);
        return true;
      }
      return false;
    }
    if (id === 'cv81') {
      if (window.__o81 && typeof window.__o81.open === 'function') { try { window.__o81.open(); return true; } catch (e) {} }
      var c = document.getElementById('q80conv'); if (c) { goQuick(c); return true; }
    }
    if (id === 'cap86') {
      /* Jonli subtitr ekrani talab boʻyicha yasaladi; bosh menyudagi tugmasi
         «Soʻz oʻrganish» bilan almashib turadi, shuning uchun moduldan ochamiz */
      if (window.__o86 && typeof window.__o86.open === 'function') { try { window.__o86.open(); return true; } catch (e) {} }
      var p = document.getElementById('q80cap'); if (p) { goQuick(p); return true; }
    }
    if (id === 'set') {
      var sb = document.getElementById('hubSet');
      if (sb) { sb.click(); return true; }
      if (typeof window.scr === 'function' && document.getElementById('set')) {
        try { window.scr('set'); } catch (e) {}
        return !!document.querySelector('#set.on');
      }
    }
    if (id === 'big97') { var g = document.getElementById('big97go'); if (g) { g.click(); return true; } }
    if (typeof window.scr === 'function' && document.getElementById(id)) {
      try { window.scr(id); } catch (e) {}
      return !!document.querySelector('#' + id + '.on');
    }
    return false;
  }
  function goQuick(btn) {
    var hb = document.querySelector('[data-t="hub"]');
    if (hb) hb.click();
    setTimeout(function () { try { btn.click(); } catch (e) {} }, 160);
  }
  function router() {
    var sl = (location.pathname.replace(/^\/app\/?/, '').replace(/\/$/, '') || 'daftar');
    if (sl !== 'daftar') {
      /* Ilova hali qurilmagan boʻlishi mumkin — 6 soniyagacha urinib koʻramiz.
         ROUTE.boot shu paytgacha yoqilmaydi: aks holda davriy routePush
         manzilni «bosh» ga almashtirib, soʻralgan boʻlim ochilmay qolardi. */
      ROUTE.now = sl;
      var k = 0;
      var urin = setInterval(function () {
        var ok = false;
        try { ok = routeOpen(sl, false); } catch (e) { ok = false; }
        if (ok || ++k > 15) {
          clearInterval(urin);
          ROUTE.now = sl;
          setTimeout(function () { ROUTE.boot = true; }, 800);
        }
      }, 400);
    } else { ROUTE.boot = true; ROUTE.now = 'daftar'; }
    window.addEventListener('popstate', function () {
      var s2 = (location.pathname.replace(/^\/app\/?/, '').replace(/\/$/, '') || 'daftar');
      if (s2 === ROUTE.now) return;
      ROUTE.now = s2;
      if (s2 === 'daftar') { var m = document.querySelector('[data-t="main"]'); if (m) m.click(); }
      else routeOpen(s2, false);
    });
    setInterval(routePush, 600);
  }

  function start() {
    document.body.classList.add('ovzweb');
    var s = document.createElement('style');
    s.id = 'ovzweb-css';
    s.textContent = CSS;
    document.head.appendChild(s);
    build();
    skipLink();
    hotkeys();
    watchdog();
    hoverCard();
    recHud();
    router();
    /* interfeys kechroq tuzilsa — bir necha marta qayta urinamiz */
    var n = 0, iv = setInterval(function () {
      build();
      var one = document.querySelector('[data-t="hub"]');
      if (one && one.parentElement) one.parentElement.classList.add('ovzbar');
      if (window.__ovzRailSync) window.__ovzRailSync();
      unfoldTiles();
      onbFade();
      libGuest();
      spkBtn();
      if (++n > 40) clearInterval(iv);
    }, 500);
  }

  /* Tanishtiruv kartasida yana oʻqiladigan joy bormi — soya chizigʻini boshqaradi. */
  function onbFade() {
    var onb = document.getElementById('onb'), bd = document.getElementById('onbBody');
    if (!onb || !bd) return;
    if (!bd.__ovzFade) {
      bd.__ovzFade = true;
      bd.addEventListener('scroll', onbFade, { passive: true });
      window.addEventListener('resize', onbFade);
    }
    var qoldi = bd.scrollHeight - bd.scrollTop - bd.clientHeight;
    onb.classList.toggle('ovzmore', qoldi > 12);
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
  else start();
})();
