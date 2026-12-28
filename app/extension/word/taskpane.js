/* Ovoza — Microsoft Word uchun qoʻshimcha (Office.js taskpane).
   Panel ovoza.cloud da joylashgani uchun soʻrovlar bir manbali (same-origin):
   saytga kirgan boʻlsangiz, hisobingiz shu yerda ham amal qiladi.
   Ovoz shu panelda ijro etiladi — tugma bosilgani foydalanuvchi harakati
   hisoblanadi, shuning uchun brauzer siyosati toʻsmaydi. */
const $ = (id) => document.getElementById(id);
let VOICES = [], ON = false, au = null, STOP = false;

/* Hisob tokeni. Panel Office freymida ochilgani uchun sessiya kukisi
   (SameSite=lax) bu yerga yetib kelmaydi — foydalanuvchi bir marta
   «Kirish» oynasidan oʻtadi, token esa shu yerda saqlanadi. */
let TOK = '';
try { TOK = localStorage.ovzTok || ''; } catch (e) {}
function hdr(json) {
  const h = json ? { 'Content-Type': 'application/json' } : {};
  if (TOK) h['X-Ovoza-Web'] = TOK;
  return h;
}

const S = {
  lang: 'uz', voice: '', jins: '', sp: 1, pt: 1, qam: 'hujjat',
  load() { try { Object.assign(S, JSON.parse(localStorage.ovzw || '{}')); } catch (e) {} },
  save() { try { localStorage.ovzw = JSON.stringify(S); } catch (e) {} }
};
function msg(t, err) { const m = $('msg'); m.textContent = t || ''; m.classList.toggle('err', !!err); }

/* ——— hisob va ovozlar ——— */
async function kim() {
  const a = $('acc');
  try {
    const r = await fetch('/api/web/me', { credentials: 'same-origin', headers: hdr(false) });
    const m = await r.json();
    if (m && m.kirgan) { a.textContent = m.email || m.rol_nomi || 'Hisob'; a.classList.add('ok'); }
    else { a.textContent = 'Kirish →'; a.classList.remove('ok'); }
  } catch (e) { a.textContent = 'Oflayn'; }
}

/* Hisobga ulanish — Office oynasi ochiladi, u token qaytaradi */
function ulan() {
  if (!(window.Office && Office.context && Office.context.ui)) {
    window.open('/app/profil', '_blank');
    return;
  }
  Office.context.ui.displayDialogAsync(
    location.origin + '/app/word/ulash.html',
    { height: 55, width: 45, promptBeforeOpen: false },
    (res) => {
      if (res.status !== Office.AsyncResultStatus.Succeeded) {
        msg('Oynani ochib boʻlmadi: ' + ((res.error && res.error.message) || ''), true);
        return;
      }
      const dlg = res.value;
      dlg.addEventHandler(Office.EventType.DialogMessageReceived, (ev) => {
        let j = null;
        try { j = JSON.parse(ev.message); } catch (e) {}
        if (j && j.token) {
          TOK = j.token;
          try { localStorage.ovzTok = TOK; } catch (e) {}
          msg('Hisob ulandi: ' + (j.email || ''));
          kim();
        }
        try { dlg.close(); } catch (e) {}
      });
      dlg.addEventHandler(Office.EventType.DialogEventReceived, () => { try { dlg.close(); } catch (e) {} });
    }
  );
}
async function ovozlar() {
  try {
    const d = await fetch('/api/web/tts', { credentials: 'same-origin', headers: hdr(false) }).then((r) => r.json());
    VOICES = (d && d.ovozlar) || [];
  } catch (e) { VOICES = []; }
  paintVoices();
}
/* Oʻzbek ovozlari: faqat tabiiy (Lumo) modellari koʻrsatiladi — eski
   «Ovoza bazaviy/ayol/erkak» modellari sifat boʻyicha mos kelmadi. */
const UZ_OVOZ = ['nilufar', 'madina', 'jasur', 'bekzod'];
function ovozOk(v) {
  const til = v.til || 'uz';
  return til !== 'uz' || UZ_OVOZ.indexOf(v.id) >= 0;
}

function jinsOf(v) {
  const n = (v.nom || '').toLowerCase();
  if (n.indexOf('ayol') >= 0) return 'ayol';
  if (n.indexOf('erkak') >= 0) return 'erkak';
  return '';
}
function paintVoices() {
  const sel = $('voice');
  const list = VOICES.filter((v) => (v.til || 'uz') === S.lang && ovozOk(v) &&
    (!S.jins || jinsOf(v) === S.jins));
  sel.innerHTML = list.length
    ? list.map((v) => '<option value="' + v.id + '">' + v.nom + (v.tez ? ' · tez' : '') + '</option>').join('')
    : '<option value="">(bu til uchun ovoz yoʻq)</option>';
  if (list.some((v) => v.id === S.voice)) sel.value = S.voice;
  else { S.voice = list.length ? list[0].id : ''; sel.value = S.voice; }
}

/* ——— hujjatdan matn ——— */
function gaplarga(matn) {
  const RE = /[^.!?…]+[.!?…]+[\s"'»)\]]*|[^.!?…]+$/g;
  const out = [];
  let m;
  while ((m = RE.exec(matn))) {
    const c = m[0].replace(/\s+/g, ' ').trim();
    if (c.length < 2) continue;
    /* Faqat tinish belgisi yoki belgidan iborat boʻlak («— — —», «•••»,
       «()») serverga yuborilmaydi — TTS unda oʻqiladigan soʻz topmaydi.
       Raqam oʻqiladi, shuning uchun shart — harf YOKI raqam. */
    if (!/[\p{L}\p{N}]/u.test(c)) continue;
    const ol = out.length - 1;
    if (ol >= 0 && (out[ol].length < 40 || /^[\p{Ll}(«"'‘’ʻʼ]/u.test(c))) out[ol] += ' ' + c;
    else out.push(c);
  }
  return out;
}

/* qaytadi: [{text, par}] — par: Word xatboshisi (belgilash uchun) */
async function matnOl() {
  return Word.run(async (ctx) => {
    let paras;
    if (S.qam === 'tanlangan') {
      const sel = ctx.document.getSelection();
      paras = sel.paragraphs;
    } else {
      paras = ctx.document.body.paragraphs;
    }
    paras.load('items/text');
    await ctx.sync();

    let items = paras.items.slice();

    /* «Kursordan» — tanlovdan keyingi xatboshilardan boshlaymiz */
    if (S.qam === 'kursor') {
      const sel = ctx.document.getSelection();
      const sp = sel.paragraphs;
      sp.load('items/text');
      await ctx.sync();
      const bosh = sp.items.length ? (sp.items[0].text || '').trim() : '';
      if (bosh) {
        const k = items.findIndex((p) => (p.text || '').trim() === bosh);
        if (k > 0) items = items.slice(k);
      }
    }

    const out = [];
    for (const p of items) {
      const t = (p.text || '').replace(/\s+/g, ' ').trim();
      if (t.length < 2) continue;
      for (const g of gaplarga(t)) out.push({ text: g, par: p });
    }
    return out;
  });
}

/* ——— ovoz ——— */
async function tts(text, urinish = 0) {
  const body = { text, speed: Math.max(0.5, Math.min(2, S.sp / S.pt)), fmt: 'mp3' };
  if (S.voice) body.voice = S.voice; else body.lang = S.lang;
  const r = await fetch('/api/web/tts', {
    method: 'POST', credentials: 'same-origin', headers: hdr(true), body: JSON.stringify(body)
  });
  if (!r.ok) {
    let d = 'HTTP ' + r.status;
    try { d = (await r.json()).detail || d; } catch (e) {}
    const kunlik = /kunlik|kun/i.test(String(d));
    /* 429 va kunlik emas — daqiqalik soʻrov chegarasi; uzun hujjatda kutamiz */
    if (r.status === 429 && !kunlik && urinish < 3) {
      msg('Chegara — ' + (6 + 4 * urinish) + ' soniya kutilmoqda…');
      await new Promise((ok) => setTimeout(ok, (6 + 4 * urinish) * 1000));
      return tts(text, urinish + 1);
    }
    const err = new Error(kunlik ? 'Kunlik chegara tugadi — hisobga kiring' : String(d));
    err.kod = r.status; throw err;
  }
  return r.blob();
}
function ijro(blob) {
  return new Promise((ok) => {
    stopAu();
    au = new Audio(URL.createObjectURL(blob));
    try { au.preservesPitch = false; au.mozPreservesPitch = false; au.webkitPreservesPitch = false; } catch (e) {}
    au.playbackRate = Math.max(0.5, Math.min(2.5, S.pt));
    au.onended = () => { try { URL.revokeObjectURL(au.src); } catch (e) {} ok(true); };
    au.onerror = () => ok(false);
    au.play().catch(() => ok(false));
  });
}
function stopAu() {
  if (!au) return;
  try { au.onended = null; au.pause(); URL.revokeObjectURL(au.src); } catch (e) {}
  au = null;
}

/* oʻqilayotgan xatboshini Word da belgilash */
async function belgila(par) {
  try { await Word.run(par.context, async (ctx) => { par.select(); await ctx.sync(); }); } catch (e) {}
}

/* ——— tugmalar ——— */
function segs(id, key, after) {
  $(id).addEventListener('click', (e) => {
    const b = e.target.closest('button'); if (!b) return;
    [...$(id).querySelectorAll('button')].forEach((x) => x.classList.toggle('on', x === b));
    S[key] = b.dataset.l !== undefined ? b.dataset.l : (b.dataset.j !== undefined ? b.dataset.j : b.dataset.q);
    S.save(); after && after();
  });
}

function setOn(v) {
  ON = v;
  $('go').textContent = v ? '■ Toʻxtatish' : '▶ Oʻqish';
  $('go').classList.toggle('on', v);
}

async function oqi() {
  msg('Hujjat matni olinmoqda…');
  let gap;
  try { gap = await matnOl(); }
  catch (e) { msg('Hujjatni oʻqib boʻlmadi: ' + ((e && e.message) || e), true); return; }
  if (!gap.length) { msg('Oʻqiladigan matn topilmadi', true); return; }

  setOn(true); STOP = false;
  $('prog').hidden = false; msg('');
  let keyingi = null;
  for (let i = 0; i < gap.length && !STOP; i++) {
    $('bar').style.width = Math.round(100 * i / gap.length) + '%';
    $('pt2').textContent = (i + 1) + ' / ' + gap.length + ' gap';
    let p;
    if (keyingi && keyingi.i === i) p = keyingi.p;
    else { p = tts(gap[i].text); p.catch(() => {}); }
    keyingi = null;
    let blob;
    try { blob = await p; }
    catch (e) {
      /* 422 «bu boʻlakda oʻqiladigan soʻz yoʻq» — bitta gap tufayli
         butun hujjatni oʻqish toʻxtamasin. */
      if (e && e.kod === 422) continue;
      setOn(false); msg((e && e.message) || 'Xatolik', true); return;
    }
    if (STOP) break;
    if (i + 1 < gap.length) {                     /* keyingisini oldindan yuklaymiz */
      const q = tts(gap[i + 1].text); q.catch(() => {});
      keyingi = { i: i + 1, p: q };
    }
    belgila(gap[i].par);
    const ok = await ijro(blob);
    if (!ok && !STOP) { setOn(false); msg('Ovozni ijro etib boʻlmadi', true); return; }
  }
  setOn(false);
  $('bar').style.width = '100%';
  msg(STOP ? 'Toʻxtatildi' : 'Oʻqib boʻlindi');
}

async function mp3() {
  const b = $('dl'); b.disabled = true;
  try {
    msg('Hujjat matni olinmoqda…');
    const gap = await matnOl();
    if (!gap.length) throw new Error('Oʻqiladigan matn topilmadi');
    $('prog').hidden = false;
    const parts = [];
    for (let i = 0; i < gap.length; i++) {
      $('bar').style.width = Math.round(100 * i / gap.length) + '%';
      $('pt2').textContent = 'MP3: ' + (i + 1) + ' / ' + gap.length + ' gap';
      try { parts.push(await tts(gap[i].text)); }
      catch (e) {
        if (e && e.kod === 422) continue;   /* oʻqiladigan soʻz yoʻq — oʻtkazamiz */
        throw e;
      }
    }
    if (!parts.length) throw new Error('Hujjatda oʻqiladigan matn topilmadi');
    const url = URL.createObjectURL(new Blob(parts, { type: 'audio/mpeg' }));
    const a = document.createElement('a');
    a.href = url; a.download = 'ovoza.mp3';
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 60000);
    $('bar').style.width = '100%';
    msg('MP3 tayyor — yuklanmalar papkasiga saqlandi');
  } catch (e) { msg((e && e.message) || 'Yuklab boʻlmadi', true); }
  b.disabled = false;
}

Office.onReady((info) => {
  if (info.host !== Office.HostType.Word) {
    msg('Bu qoʻshimcha Microsoft Word uchun', true);
    return;
  }
  S.load();
  segs('lang', 'lang', paintVoices);
  segs('jins', 'jins', paintVoices);
  segs('qam', 'qam');
  [...$('lang').querySelectorAll('button')].forEach((b) => b.classList.toggle('on', b.dataset.l === S.lang));
  [...$('jins').querySelectorAll('button')].forEach((b) => b.classList.toggle('on', b.dataset.j === S.jins));
  [...$('qam').querySelectorAll('button')].forEach((b) => b.classList.toggle('on', b.dataset.q === S.qam));
  $('voice').addEventListener('change', () => { S.voice = $('voice').value; S.save(); });
  $('sp').value = S.sp; $('spV').textContent = S.sp.toFixed(2) + '×';
  $('pt').value = S.pt; $('ptV').textContent = S.pt.toFixed(2) + '×';
  $('sp').addEventListener('input', () => { S.sp = +$('sp').value; $('spV').textContent = S.sp.toFixed(2) + '×'; S.save(); });
  $('pt').addEventListener('input', () => { S.pt = +$('pt').value; $('ptV').textContent = S.pt.toFixed(2) + '×'; S.save(); });
  $('go').addEventListener('click', () => {
    if (ON) { STOP = true; stopAu(); setOn(false); msg('Toʻxtatildi'); return; }
    oqi();
  });
  $('dl').addEventListener('click', mp3);
  $('acc').addEventListener('click', (e) => { e.preventDefault(); ulan(); });
  kim(); ovozlar();
});
