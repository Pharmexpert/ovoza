/* ===================== 11.2 · ext90: Katta lugʻat (Wiktionary + WordNet asosidagi baza) =====================
   • assets/lx_idx.json + lx_<ikki harf>.json shardlari — talab boʻyicha oʻqiladi (bir vaqtda 6 tasi xotirada).
   • Lugʻat qidiruvida oʻquv bazasida topilmagan inglizcha soʻz uchun: transkripsiya, soʻz turkumi, inglizcha
     taʼrif, misol (RU tarjimasi bilan), rus/oʻzbek tarjimasi, sinonim va antonimlar.
   • Har bir soʻzga kamida uchta misol: oʻz misollari yetmasa — krossxavola orqali (lxe_* zaxirasi,
     soʻz shakli, sinonim/giperonim misollari, oxirgi chora — taʼrifdan tuzilgan jumla).
   • Har bir soʻz mavzuga (kategoriyaga) ajratilgan: yorliq ustiga bosilsa, shu mavzudagi soʻzlar koʻrinadi.
   • «Lugʻatimga qoʻshish» — yozuv foydalanuvchi lugʻatiga (lib) tushadi va takrorlash navbatiga qoʻshiladi.
   • Oʻzbekchasi topilmasa — «Mashina tarjimasi» tugmasi (qurilmadagi NLLB), natija shunday deb belgilanadi.
   Baza litsenziyasi: CC BY-SA 4.0 (Wiktionary) — tafsilot: Sozlamalar → Litsenziyalar. */
(function () {
const T = s => { try { return t18(s) } catch (e) { return s } };
const S = f => { try { return f() } catch (e) { return null } };
let IDX, CACHE = new Map(), MT = {};
/* yordamchi fayllar (shakl, misol, mavzu) uchun alohida kesh — katta shardlarni siqib chiqarmasin */
const C2 = new Map();
function c2(name, def) {
  if (C2.has(name)) return C2.get(name);
  let d; try { d = JSON.parse(N.asset(name + '.json') || def) } catch (e) { d = JSON.parse(def) }
  if (C2.size >= 6) C2.delete(C2.keys().next().value);
  C2.set(name, d); return d;
}

/* 11.8 · Play Asset Delivery: Reader va Ovoza Play'dan oʻrnatilganda katta lugʻat alohida «lexpack» paketida —
   birinchi marta kerak boʻlganda (lugʻat qidiruvi, soʻzga bosish) avtomatik yuklanadi; holat #padBar da. */
let PADS = '';
function padNeed() {
  if (PADS === 'ready' || PADS === 'na' || !N.padState) return false;
  const st = S(() => JSON.parse(N.padState('lexpack'))) || {};
  if (st.s === 'ready' || st.s === 'na') { PADS = st.s; return false }
  if (PADS !== 'dl' && PADS !== 'wait') { PADS = 'dl'; padBar('dl', 0); S(() => N.padFetch('lexpack')) }
  return true;
}
function padBar(st, p) {
  let b = document.getElementById('padBar');
  if (st === 'ready' || st === 'na') { if (b) b.remove(); return }
  if (!b) { b = document.createElement('div'); b.id = 'padBar'; b.className = 'padbar'; b.setAttribute('role', 'status'); b.setAttribute('aria-live', 'polite'); document.body.appendChild(b) }
  b.textContent = st === 'err' ? T('Lugʻatni yuklab boʻlmadi — internetni tekshiring, keyin qayta urinib koʻring') :
    st === 'wait' ? T('Lugʻat Wi-Fi ulanishini kutmoqda') : T('Katta lugʻat yuklanmoqda') + ' — ' + (p | 0) + '%';
  b.classList.toggle('err', st === 'err');
  b.onclick = st === 'err' ? () => { PADS = ''; padNeed() } : null;
}
const _onPad = App.onPad;
App.onPad = function (pack, st, p) {
  if (pack === 'lexpack') {
    PADS = st; padBar(st, +p || 0);
    if (st === 'ready') {
      IDX = undefined; FIDX = undefined; IIDX = undefined; TIDX = undefined; CACHE.clear(); C2.clear();
      S(() => toast(T('Katta lugʻat tayyor')));
      const q = document.getElementById('q'); if (q && q.value) S(() => q.dispatchEvent(new Event('input', { bubbles: true })));
    }
  }
  if (_onPad) return _onPad.apply(this, arguments);
};
/* ovoz modellari «voicepack» (fast-follow): Play oʻzi yuklaydi; ilova ochilganda tugallanmagan boʻlsa — davom ettirish */
setTimeout(() => S(() => { if (!N.padState) return; const v = JSON.parse(N.padState('voicepack')) || {}; if (v.s === 'none' || v.s === 'err') N.padFetch('voicepack') }), 5000);
function idx(quiet) {
  if (IDX === undefined) {
    const raw = S(() => N.asset('lx_idx.json')) || '';
    if (!raw && quiet) return null;                // 11.12: holat tekshiruvi — paketni yuklashni boshlamaydi
    if (!raw && padNeed()) return null;            // paket hali yoʻq — keshlamaymiz, tayyor boʻlgach qayta oʻqiladi
    try { IDX = JSON.parse(raw || 'null') } catch (e) { IDX = null }
  }
  return IDX;
}
function shardKey(w) { return (String(w).toLowerCase() + '__').slice(0, 2).replace(/[^a-z]/g, '_') }
function shard(k) {
  if (CACHE.has(k)) return CACHE.get(k);
  let d = []; try { d = JSON.parse(N.asset('lx_' + k + '.json') || '[]') } catch (e) { d = [] }
  if (CACHE.size >= 6) CACHE.delete(CACHE.keys().next().value);
  CACHE.set(k, d); return d;
}
/* qidiruv: aniq moslik → soʻz boshi → ichida; faqat lotin yozuvidagi soʻrov uchun */
/* qatordagi soʻzning oʻzi: «№3015» raqami va «idiom» kabi guruh yorligʻisiz */
function headword(el) {
  const c = el.cloneNode(true);
  c.querySelectorAll('.num,.gw,.lxi').forEach(x => x.remove());
  return key((c.textContent || '').split(/\n/)[0]);
}

/* taqqoslash kaliti: tutuq belgisining har qanday varianti bir xil hisoblanadi */
const key = w => String(w || '').toLowerCase().replace(/[‘’ʻʼ'`´]/g, '').trim();

const FORM = /^(plural|past tense|past participle|present participle|simple past|third-person|comparative|superlative|alternative (form|spelling)|inflection|misspelling|initialism|abbreviation|acronym)\b/i;
function weight(r) {   /* toʻlaroq yozuv ustun: taʼrif, tarjima, misol, transkripsiya */
  let n = (r.p || []).reduce((a, p) => a + (p.d || []).length + (p.x || []).length, 0);
  n += (r.ru || []).length + (r.uz || []).length * 2 + (r.i ? 1 : 0) + (r.lv ? 3 : 0);
  if ((r.p || []).every(p => (p.d || []).every(d => FORM.test(d)))) n -= 6;   /* faqat soʻz shakli */
  return n;
}
function lookup(q, limit) {
  const I = idx(); if (!I || !q || !/^[a-z][a-z' -]*$/i.test(q)) return [];
  const rows = shard(shardKey(q)), ql = q.toLowerCase(), best = new Map();
  for (const r of rows) {
    const w = r.w.toLowerCase();
    const rank = w === ql ? 0 : w.startsWith(ql) ? 1 : w.indexOf(ql) >= 0 ? 2 : 9;
    if (rank > 8) continue;
    const cur = best.get(w);                     /* «Kidneys» va «kidneys» — bittasi */
    if (!cur || weight(r) > weight(cur[2])) best.set(w, [rank, w.length, r]);
  }
  const out = [...best.values()];
  out.sort((a, b) => a[0] - b[0] || weight(b[2]) - weight(a[2]) || a[1] - b[1]);
  return out.slice(0, limit || 12).map(x => x[2]);
}
window.__o90 = { lookup, idx, addSet, has: w => !!lookup(w, 1).length,
  /* 11.10 · ext97 «Katta lugʻat» koʻrish ekrani uchun */
  card: r => card(r), tidx: () => tidx(), tname: c => tname(c), tlist: c => tlist(c), shard: k => shard(k), shardKey: w => shardKey(w) };

/* ——— soʻz shakllari indeksi: «running» → «run» (grammatik belgi bilan) ——— */
let FIDX;
const FTAG = { pl: 'koʻplik', pt: 'oʻtgan zamon', pp: 'sifatdosh', pr: 'hozirgi zamon',
  '3s': 'III shaxs birlik', cm: 'qiyosiy daraja', sp: 'orttirma daraja', alt: 'muqobil shakl',
  eq: 'muqobil shakl' };
/* soʻz boshqa soʻzning shakli yoki muqobili boʻlsa — oʻsha asosiy yozuv ([yozuv, belgi]) */
function baseOf(r) {
  const f = r.rf || formOf(r.w);
  if (!f) return null;
  const b = lookup(f[0], 1).find(x => key(x.w) === key(f[0])) || lookup(f[0], 1)[0];
  return b && key(b.w) !== key(r.w) ? [b, f[1]] : null;
}
function fidx() {
  if (FIDX === undefined) { try { FIDX = JSON.parse(N.asset('lf_idx.json') || 'null') } catch (e) { FIDX = null } }
  return FIDX;
}
function formOf(w) {
  if (!fidx()) return null;
  return c2('lf_' + shardKey(w), '{}')[String(w).toLowerCase()] || null;
}

/* ——— teskari indeks: oʻzbekcha/ruscha soʻrovdan inglizcha soʻzlarni topish ——— */
const RU_AB = 'абвгдеёжзийклмнопрстуфхцчшщыэюя';
let IIDX;
function iidx() {
  if (IIDX === undefined) { const raw = S(() => N.asset('li_idx.json')) || ''; if (!raw && padNeed()) return null; try { IIDX = JSON.parse(raw || 'null') } catch (e) { IIDX = null } }
  return IIDX;
}
function pack(name) { return c2(name, '{}') }
const isCyr = s => /[\u0400-\u04FF]/.test(s);
function revLookup(q) {
  if (!iidx()) return [];
  const ql = String(q).toLowerCase().trim();
  if (!ql) return [];
  let d;
  if (isCyr(ql)) {
    const i = RU_AB.indexOf(ql[0]);
    d = pack('lr_' + ('0' + (i < 0 ? RU_AB.length : i)).slice(-2));
  } else {
    d = pack('lv_' + (ql.replace(/[ʻʼ]/g, '')[0] || '_').replace(/[^a-z]/, '_'));
  }
  const out = [];
  if (d[ql]) out.push([0, ql, d[ql]]);
  for (const k in d) {
    if (out.length > 40) break;
    if (k !== ql && k.startsWith(ql)) out.push([1, k, d[k]]);
  }
  out.sort((a, b) => a[0] - b[0] || a[1].length - b[1].length);
  return out.slice(0, 8);
}
/* oʻzbekcha soʻzning ruscha ekvivalenti (uz.wiktionary lugʻati) */
function uzRu(q) { return iidx() ? (pack('lz')[String(q).toLowerCase().trim()] || null) : null }
window.__o90r = { revLookup, uzRu, formOf };

/* ——— mavzu (kategoriya) ——— */
let TIDX;
function tidx() {
  if (TIDX === undefined) { try { TIDX = JSON.parse(N.asset('lt_idx.json') || 'null') } catch (e) { TIDX = null } }
  return TIDX;
}
const tname = c => { const I = tidx(); return (I && I.names && I.names[c]) || '' };
const tlist = c => c2('lt_' + c, '[]');

/* ——— misollar: oʻz misollari, soʻng krossxavolalar; kamida uchta ——— */
const NEEDX = 3;
const dxList = r => !r.dx ? [] : (Array.isArray(r.dx[0]) ? r.dx : [r.dx]);
function exOwn(r) {
  const out = [];
  (r.p || []).forEach(p => (p.x || []).forEach(t => out.push({ t: t })));
  (r.rx || []).forEach(x => out.push({ t: x[0], ru: x[1] || '' }));
  dxList(r).forEach(d => out.push({ t: d[0], uz: d[1] || '', ru: d[2] || '' }));
  return out.filter(x => x.t);
}
const exPack = w => c2('lxe_' + shardKey(w), '{}');
/* taʼrifdan tuzilgan jumla — eng oxirgi chora, «taʼrifdan» deb belgilanadi */
const LOW = s => s ? s[0].toLowerCase() + s.slice(1) : s;
function defEx(r, src) {
  const out = [], w = r.w, a = /^[aeiouAEIOU]/.test(w) ? 'An' : 'A';
  (r.p || []).forEach(p => (p.d || []).forEach(d => {
    if (!d || out.length >= NEEDX + 2) return;
    const g = String(d).replace(/[.;]+$/, '');
    if (p.t === 'noun' && /^(a|an|any|the|one)\b/i.test(g)) out.push(a + ' ' + w + ' is ' + LOW(g) + '.');
    else if (p.t === 'verb' && /^to\s/i.test(g)) out.push('To ' + w + ' is ' + LOW(g) + '.');
    else out.push(w + ' means «' + LOW(g) + '».');
  }));
  (r.p || []).forEach(p => {            /* giperonim va sinonim orqali tuzilgan jumlalar */
    const h = (p.h || [])[0], y = (p.s || [])[0];
    if (h && out.length < NEEDX + 2)
      out.push(p.t === 'verb' ? ('To ' + w + ' is a way to ' + h + '.')
                              : (a + ' ' + w + ' is a kind of ' + h + '.'));
    if (y && out.length < NEEDX + 2)
      out.push('«' + w + '» and «' + y + '» are close in meaning.');
  });
  return out.map(t => ({ t: t, def: 1, src: src || '' }));
}
/* taʼrif boshqa soʻzga havola qilsa («plural of…», «synonym of…») — oʻsha soʻz nomi */
const STOP = new Set(['the','and','for','with','from','into','that','this','its','his','her',
  'are','was','not','out','off','own','one','per','via','non','pre','sub']);
const PTR_K = /^(plural|past|present|simple|third-person|comparative|superlative|alternative|synonym|abbreviation|initialism|acronym|clipping|short|misspell|archaic|obsolete|eye dialect|inflection|form|variant|nonstandard|dated)\b/i;
const PTR_T = /\b(?:of|for)\s+([A-Za-z][A-Za-z'\u02bc\u02bb -]{1,40}?)\s*[.,;]?\s*$/;
function ptrOf(r) {
  for (const p of r.p || []) for (const d of p.d || []) {
    const t = String(d || '');
    if (!PTR_K.test(t)) continue;
    const m = PTR_T.exec(t);
    if (m && key(m[1]) && key(m[1]) !== key(r.w)) return m[1].trim();
  }
  return '';
}

function exFor(r) {
  const out = exOwn(r), seen = new Set(out.map(x => x.t));
  const push = o => { if (!o.t || seen.has(o.t) || out.length >= NEEDX) return; seen.add(o.t); out.push(o) };
  if (out.length < NEEDX)                       /* 1. boshqa maqolalardagi, shu soʻz qatnashgan misollar */
    (exPack(r.w)[String(r.w).toLowerCase()] || []).forEach(x =>
      push({ t: x[0], src: x[1] || '', ru: x[2] || '' }));
  if (out.length < NEEDX) {                     /* 2. soʻz shaklining asosiy shakli */
    const f = formOf(r.w);
    if (f) { const b = lookup(f[0], 1)[0];
      if (b && key(b.w) !== key(r.w)) exOwn(b).forEach(x => push({ t: x.t, ru: x.ru, uz: x.uz, src: b.w })) }
  }
  if (out.length < NEEDX) {                     /* 3. taʼrif havola qilgan soʻz misollari */
    const pw = (r.rf && r.rf[0]) || ptrOf(r), b = pw ? lookup(pw, 1)[0] : null;
    if (b && key(b.w) !== key(r.w)) {
      exOwn(b).forEach(x => push({ t: x.t, ru: x.ru, uz: x.uz, src: b.w }));
      if (out.length < NEEDX)
        (exPack(b.w)[String(b.w).toLowerCase()] || []).forEach(x =>
          push({ t: x[0], src: b.w, ru: x[2] || '' }));
      if (out.length < NEEDX) defEx(b, b.w).forEach(push);
    }
  }
  if (out.length < NEEDX && /[\s-]/.test(r.w)) { /* 4. qoʻshma/koʻp soʻzli bosh soʻz — tarkibidagi soʻzlar */
    const parts = String(r.w).toLowerCase().split(/[\s\u2011-]+/)
      .filter(w => w.length > 2 && !STOP.has(w)).reverse();
    for (const w of parts) {
      if (out.length >= NEEDX) break;
      const b = lookup(w, 1)[0]; if (!b || key(b.w) === key(r.w)) continue;
      exOwn(b).slice(0, 2).forEach(x => push({ t: x.t, ru: x.ru, uz: x.uz, src: b.w }));
      if (out.length < NEEDX)
        (exPack(b.w)[w] || []).forEach(x => push({ t: x[0], src: b.w, ru: x[2] || '' }));
    }
  }
  let rel = [];
  if (out.length < NEEDX) {                     /* 5. sinonim va giperonim misollari */
    (r.p || []).forEach(p => { (p.s || []).forEach(w => rel.push(w)); (p.h || []).forEach(w => rel.push(w)) });
    rel = rel.slice(0, 4).map(w => lookup(w, 1)[0]).filter(b => b && key(b.w) !== key(r.w));
    for (const b of rel) {
      if (out.length >= NEEDX) break;
      exOwn(b).slice(0, 2).forEach(x => push({ t: x.t, ru: x.ru, uz: x.uz, src: b.w }));
    }
  }
  if (out.length < NEEDX) defEx(r).forEach(push);          /* 6. oʻz taʼriflaridan */
  for (const b of rel) {                                   /* 7. qarindosh soʻz taʼrifidan */
    if (out.length >= NEEDX) break;
    defEx(b, b.w).forEach(push);
  }
  return out;
}
/* 11.9: misolda soʻzning oʻzi ajratib koʻrsatiladi (shakllari ham: -s, -es, -ed, -ing; iborada har bir asosiy soʻz) */
const RX = s => String(s).replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
function mark(text, w) {
  const t = esc(text);
  const parts = String(w).toLowerCase().split(/[\s\u2011-]+/).filter(p => p.length > 2 && !STOP.has(p));
  const whole = String(w).trim();
  const pats = [];
  if (/\s/.test(whole)) pats.push(RX(whole).replace(/\s+/g, '\\s+'));
  (parts.length ? parts : [whole]).forEach(p => pats.push(RX(p) + '(?:s|es|ed|ing|d|ies)?'));
  try {
    return t.replace(new RegExp('(^|[^\\p{L}\u02bb\'])(' + pats.join('|') + ')(?![\\p{L}\u02bb\'])', 'giu'), (m, a0, b0) => a0 + '<b class="lxw">' + b0 + '</b>');
  } catch (e) { return t }
}
function exHtml(r) {
  const rows = exFor(r);
  if (!rows.length) return '';
  return '<div class="lxex"><i>' + esc(T('Misollar')) + '</i>' + rows.map(x =>
    '<p class="lxx noi18n">' + mark(x.t, r.w) +
    (x.uz ? '<br><span class="lxu">' + esc(x.uz) + '</span>' : '') +
    (x.ru ? '<br><span class="lxr">' + esc(x.ru) + '</span>' : '') +
    (x.src ? ' <button class="xrl lxsrc noi18n" data-w="' + esc(x.src) + '">↗ ' + esc(x.src) + '</button>' : '') +
    (x.def ? ' <small class="lxmtx">' + esc(T('taʼrifdan')) + '</small>' : '') + '</p>').join('') + '</div>';
}

const POS = { noun: 'ot', verb: 'feʼl', adj: 'sifat', adv: 'ravish', prep: 'koʻmakchi', conj: 'bogʻlovchi',
  pron: 'olmosh', num: 'son', intj: 'undov', phrase: 'ibora', name: 'atoqli ot', det: 'aniqlovchi' };

function card(r) {
  const li = document.createElement('li'); li.className = 'lx90';
  const h = document.createElement('div'); h.className = 'en';
  h.innerHTML = esc(r.w) + (r.i ? ' <span class="lxi noi18n">' + esc(r.i) + '</span>' : '') +
    (r.lv ? ' <b class="no">' + esc(r.lv) + '</b>' : '') +
    (r.t && tname(r.t) ? ' <button class="lxcat" data-t="' + esc(r.t) + '">' + esc(T(tname(r.t))) + '</button>' : '');
  li.appendChild(h);
  const mt = ' <small class="lxmtx">' + esc(T('mashina tarjimasi')) + '</small>';
  /* 11.11: foydalanuvchi tuzatgan tarjima (ext98) — asl tarjima oʻrnida */
  const FX = S(() => window.__o98 && window.__o98.get(r.w));
  if (FX) li.insertAdjacentHTML('beforeend', '<div class="o lxfx"><i>UZ</i>' + esc(FX) + ' <small class="lxmtx">' + esc(T('sizning tarjimangiz')) + '</small></div>');
  else if (r.uz && r.uz.length) li.insertAdjacentHTML('beforeend', '<div class="o"><i>UZ</i>' + esc(r.uz.join(' · ')) + '</div>');
  else if (r.um) li.insertAdjacentHTML('beforeend', '<div class="o lxmt"><i>UZ</i>' + esc(r.um) +
    (r.gm ? ' <small class="lxmtx">' + esc(T('soʻzma-soʻz')) + '</small>' : mt) + '</div>');
  else if (r.ut) li.insertAdjacentHTML('beforeend', '<div class="o lxmt"><i>UZ</i>' + esc(r.ut) +
    ' <small class="lxmtx">' + esc(T('transliteratsiya')) + '</small></div>');
  if (r.gm && !(r.uz && r.uz.length) && !FX) li.insertAdjacentHTML('beforeend', '<div class="o lxmt"><i>UZ</i>' +
    '<b class="lxgm">' + esc(T('maʼnosi')) + ':</b> ' + esc(r.gm) + mt + '</div>');
  if (r.ru && r.ru.length) li.insertAdjacentHTML('beforeend', '<div class="o"><i>RU</i>' + esc(r.ru.join(' · ')) + '</div>');
  else if (r.rm) li.insertAdjacentHTML('beforeend', '<div class="o lxmt"><i>RU</i>' + esc(r.rm) + mt + '</div>');
  (r.p || []).forEach(p => {
    const d = document.createElement('div'); d.className = 'lxp';
    d.innerHTML = '<span class="lxt">' + esc(T(POS[p.t] || p.t || '')) + '</span>' +
      '<ol>' + (p.d || []).map(x => '<li>' + esc(x) + '</li>').join('') + '</ol>' +
      (p.s && p.s.length ? '<p class="lxs"><i>SIN</i>' + p.s.map(w => '<button class="xrl noi18n" data-w="' + esc(w) + '">' + esc(w) + '</button>').join('') + '</p>' : '') +
      (p.a && p.a.length ? '<p class="lxs"><i class="ant">ANT</i>' + p.a.map(w => '<button class="xrl noi18n" data-w="' + esc(w) + '">' + esc(w) + '</button>').join('') + '</p>' : '') +
      (p.h && p.h.length ? '<p class="lxs"><i class="hyp">⌃</i>' + p.h.map(w => '<button class="xrl noi18n" data-w="' + esc(w) + '">' + esc(w) + '</button>').join('') + '</p>' : '');
    li.appendChild(d);
  });
  const bo = baseOf(r);
  if (bo) {                                    /* «koʻplik: whale shark — kit akulasi» */
    const b = bo[0], bt = (b.uz || [])[0] || b.um || (b.ru || [])[0] || b.rm || '';
    const bmt = !(b.uz && b.uz.length) && b.um && bt === b.um;
    li.insertAdjacentHTML('beforeend', '<div class="o lxf"><i>' + esc(T(FTAG[bo[1]] || 'shakl')) + '</i>' +
      '<button class="xrl noi18n" data-w="' + esc(b.w) + '">' + esc(b.w) + '</button>' +
      (bt ? ' — ' + esc(bt) + (bmt ? mt : '') : '') + '</div>');
  }
  li.insertAdjacentHTML('beforeend', exHtml(r));
  if (MT[r.w]) li.insertAdjacentHTML('beforeend', '<div class="o lxmt"><i>UZ</i>' + esc(MT[r.w]) + ' <small>' + esc(T('mashina tarjimasi')) + '</small></div>');

  const row = document.createElement('div'); row.className = 'row';
  row.innerHTML = '<span>' + esc(T('Katta lugʻat')) + '</span>';
  const t = document.createElement('span'); t.className = 'tools';
  t.append(ibtn('speaker', 'Tinglash', () => S(() => say(r.w, 'en'))));
  const bTr = bo && ((bo[0].uz && bo[0].uz.length) || bo[0].um);
  if (!(r.uz && r.uz.length) && !r.um && !r.ut && !MT[r.w] && !bTr && typeof tr === 'function')
    t.append(ibtn('lang', 'Mashina tarjimasi', () => {
      try {
        if (N.hasMt && !N.hasMt()) { toast(T('Avval tarjima modelini yuklang')); return }
        toast(T('Tarjima qilinmoqda…'));
        tr(r.w, 'en', 'uz', v => {
          const s = String(v || '').trim();
          if (s && s.toLowerCase() !== r.w.toLowerCase()) { MT[r.w] = s; libRender() }
          else toast(T('Tarjima qilib boʻlmadi'));
        });
      } catch (e) { toast(T('Tarjima qilib boʻlmadi')) }
    }));
  if (window.__o98) t.append(ibtn('pen', T('Tarjimani tuzatish'), ev => { if (ev) ev.stopPropagation(); window.__o98.edit(r, () => { const n = card(r); li.replaceWith(n); S(() => i18Tree(n)) }) }));
  t.append(ibtn('bookPlus', 'Lugʻatimga qoʻshish', () => {
    const B = bo ? bo[0] : {};
    const uz = FX || (r.uz && r.uz[0]) || MT[r.w] || r.um || r.ut || (B.uz && B.uz[0]) || B.um || '';
    const ru = (r.ru && r.ru[0]) || r.rm || (B.ru && B.ru[0]) || B.rm || '';
    /* izohga: taʼrif, mavzu va ikkita misol — takrorlashda koʻrinib turadi */
    const note = [(r.p && r.p[0] && r.p[0].d && r.p[0].d[0]) || '',
      r.gm ? T('maʼnosi') + ': ' + r.gm : '',
      r.t && tname(r.t) ? T(tname(r.t)) : '',
      ...exFor(r).slice(0, 2).map(x => x.t)].filter(Boolean).join('\n');
    S(() => edit(null, { en: r.w, uz: uz, ru: ru, note: note }));
  }));
  row.appendChild(t); li.appendChild(row);
  li.addEventListener('click', ev => {
    const c = ev.target.closest('.lxcat');
    if (c) {
      const old = li.querySelector('.lxcl');
      if (old) { old.remove(); return }
      const rows = tlist(c.dataset.t).slice(0, 60);
      if (!rows.length) return;
      const d = document.createElement('div'); d.className = 'lxcl';
      d.innerHTML = '<i>' + esc(T(tname(c.dataset.t))) + '</i>' +
        '<button class="tb sm lxset" data-set="' + esc(c.dataset.t) + '">+ ' + esc(T('20 tasini oʻrganishga qoʻshish')) + '</button>' +
        rows.map(x =>
        '<button class="xrl noi18n" data-w="' + esc(x[0]) + '" title="' + esc(x[1] || '') + '">' +
        esc(x[0]) + '</button>').join('');
      li.appendChild(d); S(() => i18Tree(d));
      return;
    }
    const st = ev.target.closest('.lxset');
    if (st) { ev.stopPropagation(); addSet(st.dataset.set, 20); return }
    const b = ev.target.closest('.xrl'); if (!b) return;
    $('q').value = b.dataset.w; S(() => { synView = null }); libRender(); $('libList').scrollTop = 0;
  });
  return li;
}

/* 11.9: mavzudan tayyor toʻplam — N ta soʻz/ibora foydalanuvchi lugʻatiga va takrorlash (FSRS) navbatiga qoʻshiladi.
   «Iboralar va frazeologiya» mavzusi IELTS uchun ham shu yoʻl bilan toʻplanadi. */
function addSet(code, n) {
  const have = new Set((typeof lib !== 'undefined' ? lib : []).map(e => String(e.en || '').toLowerCase()));
  const out = [];
  for (const x of tlist(code)) {
    const w = x[0]; if (!w || have.has(String(w).toLowerCase())) continue;
    const r = lookup(w, 1)[0]; if (!r) continue;
    const uz = S(() => window.__o98 && window.__o98.get(r.w)) || (r.uz && r.uz[0]) || r.gm || r.um || r.ut || '';
    const ru = (r.ru && r.ru[0]) || r.rm || '';
    if (!uz && !ru) continue;
    const ex = exFor(r).slice(0, 2).map(e => e.t);
    const note = [(r.p && r.p[0] && r.p[0].d && r.p[0].d[0]) || '', ...ex].filter(Boolean).join('\n');
    out.push({ en: w, uz, ru, note, ts: Date.now(), box: 0, due: 0 });
    if (out.length >= n) break;
  }
  if (!out.length) { S(() => toast(T('Bu mavzudan yangi soʻz topilmadi'))); return 0 }
  S(() => { out.forEach(e => lib.push(e)); libSave(); if ($('lib') && $('lib').classList.contains('on')) libRender(); });
  S(() => toast(out.length + ' ' + T('ta soʻz oʻrganishga qoʻshildi'), T('Takrorlash'), () => { practice = false; cardsStart(); scr('cards') }));
  return out.length;
}

/* oʻquv bazasi qatorlariga transkripsiya qoʻshish (qidiruv natijalarida, 30 tagacha) */
function ipaRows(ul, q) {
  if (q.length < 2) return;
  let n = 0;
  for (const el of ul.querySelectorAll('li:not(.lx90) .en')) {
    if (++n > 30) break;
    if (el.querySelector('.lxi')) continue;
    const w = (el.textContent || '').replace(/^№\d+\s*/, '').split(/\s{2,}|\n/)[0].trim();
    if (!w || !/^[a-z][a-z' -]*$/i.test(w)) continue;
    const hit = lookup(w, 1)[0];
    if (!hit || hit.w.toLowerCase() !== w.toLowerCase() || !hit.i) continue;
    const s = document.createElement('span'); s.className = 'lxi noi18n'; s.textContent = ' ' + hit.i;
    el.appendChild(s);
  }
}

/* mavjud lugʻat roʻyxatiga «Katta lugʻat» boʻlimini qoʻshish */
try {
  const _lr = libRender;
  libRender = function () {
    const r = _lr.apply(this, arguments);
    try {
      if (!idx()) return r;
      const q = $('q').value.trim(); if (q.length < 2) return r;
      if (!idx() && !iidx()) return r;
      const ul = $('libList');
      const have = new Set([...ul.querySelectorAll('li:not(.lx90) .en')].map(headword));
      ipaRows(ul, q);
      let hits = lookup(q, 12).filter(x => !have.has(key(x.w)));
      /* inglizcha topilmasa — oʻzbekcha/ruscha soʻrov deb qaraladi */
      let rev = [];
      if (!hits.length || isCyr(q)) {
        rev = revLookup(q);
        const seen = new Set(hits.map(x => key(x.w)));
        for (const [, , ens] of rev) {
          for (const en of ens) {
            if (seen.has(key(en)) || have.has(key(en))) continue;
            const e = lookup(en, 1).find(x => key(x.w) === key(en));
            if (e) { hits.push(e); seen.add(key(en)) }
            if (hits.length >= 12) break;
          }
          if (hits.length >= 12) break;
        }
      }
      const ru = uzRu(q);
      if (!hits.length && !ru) return r;
      const h = document.createElement('div'); h.className = 'lxh';
      h.textContent = T('Katta lugʻat') + (hits.length ? ' · ' + hits.length : '');
      ul.appendChild(h);
      if (ru) {
        const li = document.createElement('li'); li.className = 'lx90';
        li.innerHTML = '<div class="en">' + esc(q) + '</div><div class="o"><i>RU</i>' + esc(ru.join(' · ')) + '</div>' +
          '<div class="row"><span>' + esc(T('Oʻzbekcha-ruscha lugʻat')) + '</span></div>';
        ul.appendChild(li);
      }
      hits.forEach(x => ul.appendChild(card(x)));
      S(() => i18Tree(ul));
    } catch (e) { S(() => console.error('lx90', e)) }
    return r;
  };
} catch (e) {}

/* Sozlamalar → Litsenziyalar: katta lugʻat manbalari va CC BY-SA 4.0 atributi */
try {
  const _ab = abOpen;
  abOpen = function () {
    const r = _ab.apply(this, arguments);
    try {
      if (!idx()) return r;
      const b = $('abLic'); if (!b) return r;
      const prev = b.onclick;
      b.onclick = () => {
        if (prev) prev();
        const t = $('abTxt'); if (!t) return;
        t.insertAdjacentHTML('beforeend',
          '<h4>' + esc(T('Katta lugʻat manbalari')) + '</h4><p>' + esc(T(
          'Inglizcha taʼriflar, misollar, transkripsiya va tarjimalar — Wiktionary (English va Russian) ' +
          'maʼlumotlaridan, Wiktextract (kaikki.org) orqali; transkripsiyaning bir qismi — ipa-dict (MIT); ' +
          'soʻz sinflari va sinonim/giperonimlar — Open English WordNet 2024 (CC BY 4.0); ' +
          'ikki tilli misol jumlalar — Tatoeba (CC BY 2.0 FR), WikiMatrix va wikimedia korpuslari ' +
          '(OPUS, CC BY-SA 4.0). Bu baza CC BY-SA 4.0 litsenziyasida: undan foydalanganda manba ' +
          'koʻrsatiladi va hosilaviy baza ham shu litsenziyada tarqatiladi. Oʻzbekcha va ruscha oʻquv ' +
          'tarjimalari — Ovozaning oʻz bazasi.')) + '</p>');
        i18Tree(t);
      };
    } catch (e) {}
    return r;
  };
} catch (e) {}

const TR = { 'Katta lugʻat': ['Большой словарь', 'Full dictionary'],
  'Katta lugʻat yuklanmoqda': ['Загружается большой словарь', 'Downloading the full dictionary'], 'Katta lugʻat tayyor': ['Большой словарь готов', 'The full dictionary is ready'],
  'Lugʻat Wi-Fi ulanishini kutmoqda': ['Словарь ждёт подключения к Wi-Fi', 'The dictionary is waiting for Wi-Fi'],
  'Lugʻatni yuklab boʻlmadi — internetni tekshiring, keyin qayta urinib koʻring': ['Не удалось загрузить словарь — проверьте интернет и попробуйте снова', 'Could not download the dictionary — check your internet and try again'],
  'Lugʻatimga qoʻshish': ['Добавить в мой словарь', 'Add to my dictionary'],
  '20 tasini oʻrganishga qoʻshish': ['Добавить 20 слов в обучение', 'Add 20 words to learning'],
  'ta soʻz oʻrganishga qoʻshildi': ['слов(а) добавлено в обучение', 'words added to learning'],
  'Bu mavzudan yangi soʻz topilmadi': ['В этой теме новых слов не найдено', 'No new words found in this theme'],
  'Takrorlash': ['Повторение', 'Review'],
  'mashina tarjimasi': ['машинный перевод', 'machine translation'],
  'Mashina tarjimasi': ['Машинный перевод', 'Machine translation'],
  'Katta lugʻat manbalari': ['Источники большого словаря', 'Full dictionary sources'],
  'Oʻzbekcha-ruscha lugʻat': ['Узбекско-русский словарь', 'Uzbek–Russian dictionary'],
  'shakl': ['форма', 'form'],
  'Misollar': ['Примеры', 'Examples'], 'maʼnosi': ['значение', 'meaning'],
  'soʻzma-soʻz': ['дословно', 'literal'], 'transliteratsiya': ['транслитерация', 'transliteration'], 'taʼrifdan': ['из определения', 'from the definition'],
  'Tibbiyot': ['Медицина', 'Medicine'], 'Biologiya': ['Биология', 'Biology'],
  'Hayvonot': ['Животные', 'Animals'], 'Oʻsimliklar': ['Растения', 'Plants'],
  'Kimyo': ['Химия', 'Chemistry'], 'Fizika': ['Физика', 'Physics'],
  'Matematika': ['Математика', 'Mathematics'], 'Astronomiya': ['Астрономия', 'Astronomy'],
  'Geografiya va geologiya': ['География и геология', 'Geography and geology'],
  'Texnika va sanoat': ['Техника и промышленность', 'Engineering and industry'],
  'Kompyuter va elektronika': ['Компьютеры и электроника', 'Computing and electronics'],
  'Transport': ['Транспорт', 'Transport'], 'Harbiy ish': ['Военное дело', 'Military'],
  'Huquq': ['Право', 'Law'], 'Siyosat va davlat': ['Политика и государство', 'Politics and government'],
  'Iqtisod va biznes': ['Экономика и бизнес', 'Economy and business'], 'Tarix': ['История', 'History'],
  'Din va mifologiya': ['Религия и мифология', 'Religion and mythology'],
  'Falsafa': ['Философия', 'Philosophy'], 'Psixologiya': ['Психология', 'Psychology'],
  'Iboralar va frazeologiya': ['Идиомы и фразеология', 'Idioms and set phrases'],
  'Tilshunoslik': ['Языкознание', 'Linguistics'], 'Adabiyot': ['Литература', 'Literature'],
  'Sanʼat va arxitektura': ['Искусство и архитектура', 'Art and architecture'],
  'Musiqa': ['Музыка', 'Music'],
  'Kino, teatr va matbuot': ['Кино, театр и пресса', 'Film, theatre and press'],
  'Sport': ['Спорт', 'Sport'], 'Oʻyin va koʻngilochar': ['Игры и развлечения', 'Games and leisure'],
  'Ovqat va ichimlik': ['Еда и напитки', 'Food and drink'],
  'Qishloq xoʻjaligi': ['Сельское хозяйство', 'Agriculture'],
  'Kiyim va moda': ['Одежда и мода', 'Clothing and fashion'],
  'Uy va roʻzgʻor': ['Дом и быт', 'Home and household'],
  'Tana aʼzolari': ['Части тела', 'Body parts'], 'Odam va kasblar': ['Люди и профессии', 'People and jobs'],
  'Jamiyat va taʼlim': ['Общество и образование', 'Society and education'],
  'Hissiyot va holat': ['Эмоции и состояния', 'Feelings and states'],
  'Harakat': ['Движение', 'Movement'], 'Fikr va bilim': ['Мысль и знание', 'Thought and knowledge'],
  'Muloqot': ['Общение', 'Communication'], 'Vaqt': ['Время', 'Time'],
  'Miqdor va oʻlchov': ['Количество и измерение', 'Quantity and measurement'],
  'Shakl va xususiyat': ['Форма и свойства', 'Form and properties'],
  'Buyum va asbob': ['Предметы и инструменты', 'Objects and tools'],
  'Tabiat hodisalari': ['Явления природы', 'Natural phenomena'],
  'Jarayon va hodisa': ['Процессы и события', 'Processes and events'],
  'Umumiy': ['Общее', 'General'],
  'koʻplik': ['мн. ч.', 'plural'], 'oʻtgan zamon': ['прош. вр.', 'past'], 'sifatdosh': ['прич.', 'participle'],
  'hozirgi zamon': ['наст. вр.', 'present'], 'III shaxs birlik': ['3 л. ед. ч.', '3rd person sing.'],
  'qiyosiy daraja': ['сравн. ст.', 'comparative'], 'orttirma daraja': ['превосх. ст.', 'superlative'],
  'muqobil shakl': ['вариант написания', 'alternative form'],
  'Avval tarjima modelini yuklang': ['Сначала загрузите модель перевода', 'Download the translation model first'],
  'Tarjima qilinmoqda…': ['Перевод…', 'Translating…'],
  'ot': ['сущ.', 'noun'], 'feʼl': ['глаг.', 'verb'], 'sifat': ['прил.', 'adjective'], 'ravish': ['нареч.', 'adverb'],
  'koʻmakchi': ['предлог', 'preposition'], 'bogʻlovchi': ['союз', 'conjunction'], 'olmosh': ['мест.', 'pronoun'],
  'son': ['числ.', 'numeral'], 'undov': ['межд.', 'interjection'], 'ibora': ['выражение', 'phrase'],
  'atoqli ot': ['имя собств.', 'proper noun'], 'aniqlovchi': ['детерминатив', 'determiner'] };
try { for (const k in TR) if (!I18.map.has(k)) I18.map.set(k, TR[k]) } catch (e) {}
})();
