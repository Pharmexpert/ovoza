/* Ovoza kengaytmasi — yon panel.
   Ovozlar roʻyxati va hisob holati serverdan olinadi; oʻqish fon xizmati orqali
   boshlanadi (ovoz kengaytmaning yashirin hujjatida ijro etiladi — panel yopilsa
   ham davom etadi); MP3 esa shu yerda yigʻiladi, chunki MV3 xizmat ishchisida
   URL.createObjectURL yoʻq. */
const API = 'https://ovoza.cloud';
const $ = (id) => document.getElementById(id);
let TAB = 0, VOICES = [], FROM = 0, N = 0, ON = false;

const S = {
  lang: 'uz', voice: '', jins: '', sp: 1, pt: 1,
  load() { try { Object.assign(S, JSON.parse(localStorage.ovz || '{}')); } catch (e) {} },
  save() { try { localStorage.ovz = JSON.stringify({ lang: S.lang, voice: S.voice, jins: S.jins, sp: S.sp, pt: S.pt }); } catch (e) {} }
};

function msg(t, err) { const m = $('msg'); m.textContent = t || ''; m.classList.toggle('err', !!err); }

async function ovzHdr(json) {
  const h = json ? { 'Content-Type': 'application/json' } : {};
  try {
    const c = await chrome.cookies.get({ url: API + '/', name: 'ovz_s' });
    if (c && c.value) h['X-Ovoza-Web'] = c.value;
  } catch (e) {}
  return h;
}

/* ——— joriy varaq ——— */
async function tabNow() {
  try {
    const [t] = await chrome.tabs.query({ active: true, currentWindow: true });
    if (t) { TAB = t.id; return t; }
  } catch (e) {}
  return null;
}

/* ——— sahifalarga ruxsat ——— */
async function ruxsatBor() {
  try { return await chrome.permissions.contains({ origins: ['<all_urls>'] }); }
  catch (e) { return false; }
}
async function ruxsatSora() {
  try { return await chrome.permissions.request({ origins: ['<all_urls>'] }); }
  catch (e) { return false; }
}
async function permKorsat() {
  const bor = await ruxsatBor();
  $('perm').hidden = bor;
  return bor;
}
$('permBtn').addEventListener('click', async () => {
  if (await ruxsatSora()) { $('perm').hidden = true; msg('Ruxsat berildi'); }
  else msg('Ruxsat berilmadi', true);
});

/* ——— hisob va ovozlar ——— */
async function kim() {
  const a = $('acc');
  try {
    const r = await fetch(API + '/api/web/me', { credentials: 'include', headers: await ovzHdr(false) });
    const m = await r.json();
    if (m && m.kirgan) { a.textContent = m.email || m.rol_nomi || 'Hisob'; a.classList.add('ok'); a.title = m.rol_nomi || ''; }
    else { a.textContent = 'Kirish →'; a.classList.remove('ok'); a.title = 'Mehmon'; }
    return m;
  } catch (e) { a.textContent = 'Oflayn'; return null; }
}
async function ovozlar() {
  try {
    const r = await fetch(API + '/api/web/tts', { credentials: 'include', headers: await ovzHdr(false) });
    const d = await r.json();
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

/* ——— boshqaruv ——— */
function segs(id, key, after) {
  $(id).addEventListener('click', (e) => {
    const b = e.target.closest('button'); if (!b) return;
    [...$(id).querySelectorAll('button')].forEach((x) => x.classList.toggle('on', x === b));
    S[key] = b.dataset.l !== undefined ? b.dataset.l : b.dataset.j;
    S.save(); after && after();
  });
}
segs('lang', 'lang', paintVoices);
segs('jins', 'jins', paintVoices);
$('voice').addEventListener('change', () => { S.voice = $('voice').value; S.save(); });
$('sp').addEventListener('input', () => { S.sp = +$('sp').value; $('spV').textContent = S.sp.toFixed(2) + '×'; S.save(); });
$('pt').addEventListener('input', () => { S.pt = +$('pt').value; $('ptV').textContent = S.pt.toFixed(2) + '×'; S.save(); });

/* har amaldan oldin: joriy varaq + ruxsat */
async function tayyor() {
  const t = await tabNow();
  if (!t) { msg('Varaq topilmadi', true); return false; }
  if (/^(chrome|edge|about|devtools|chrome-extension|moz-extension|view-source):/i.test(t.url || '') ||
      /^https:\/\/chromewebstore\.google\.com/i.test(t.url || '')) {
    msg('Brauzerning ichki sahifasida ishlamaydi — oddiy sahifani oching', true);
    return false;
  }
  if (!(await ruxsatBor())) {
    const ok = await ruxsatSora();          /* tugma bosilgani — foydalanuvchi harakati */
    $('perm').hidden = ok;
    if (!ok) { msg('Sahifani oʻqish uchun ruxsat kerak', true); return false; }
  }
  return true;
}

$('pickBtn').addEventListener('click', async () => {
  if (!(await tayyor())) return;
  msg('Sahifada kerakli joyni bosing…');
  const r = await chrome.runtime.sendMessage({ type: 'ovz:pick', tabId: TAB });
  if (r && r.xato) { msg(r.xato, true); return; }
  if (r && r.i >= 0) { FROM = r.i; msg((r.i + 1) + '-gapdan boshlanadi'); }
  else msg('Bekor qilindi');
});

$('go').addEventListener('click', async () => {
  if (ON) {
    await chrome.runtime.sendMessage({ type: 'ovz:stop', tabId: TAB });
    setOn(false); msg('Toʻxtatildi');
    return;
  }
  if (!(await tayyor())) return;
  msg('Matn tayyorlanmoqda…');
  const r = await chrome.runtime.sendMessage({
    type: 'ovz:start', tabId: TAB, from: FROM,
    opts: { lang: S.lang, voice: S.voice, speed: S.sp, pitch: S.pt }
  });
  if (!r || r.xato) { msg((r && r.xato) || 'Boshlanmadi', true); return; }
  if (!r.n) { msg('Sahifada oʻqiladigan matn topilmadi', true); return; }
  N = r.n; setOn(true); $('prog').hidden = false; msg('');
});

$('dl').addEventListener('click', async () => {
  if (!(await tayyor())) return;
  const b = $('dl');
  b.disabled = true;
  try {
    msg('Matn olinmoqda…');
    const ex = await chrome.runtime.sendMessage({ type: 'ovz:extract', tabId: TAB });
    if (ex && ex.xato) throw new Error(ex.xato);
    const sents = (ex && ex.sents) || [];
    if (!sents.length) throw new Error('Sahifada oʻqiladigan matn topilmadi');
    const list = sents.slice(FROM);

    /* Gaplarni boʻlaklarga birlashtiramiz. Har gap uchun alohida soʻrov
       yuborish uzun sahifada juda sekin: Vikipediya maqolasi ~478 gap =
       478 soʻrov ≈ 12 daqiqa va daqiqalik chegaraga urilish. 2500 belgilik
       boʻlaklar bilan oʻsha sahifa ~15 soʻrovga tushadi. Mehmon uchun bitta
       soʻrov chegarasi 6000 belgi, shuning uchun 2500 xavfsiz. */
    const CHUNK = 2500;
    const bloklar = [];
    for (const g of list) {
      if (g.length > CHUNK) {
        let q = g;
        while (q.length > CHUNK) {
          let k = q.lastIndexOf(' ', CHUNK);
          if (k < CHUNK * 0.5) k = CHUNK;
          bloklar.push(q.slice(0, k).trim());
          q = q.slice(k).trim();
        }
        if (q) bloklar.push(q);
        continue;
      }
      const ox = bloklar.length - 1;
      if (ox >= 0 && bloklar[ox].length + 1 + g.length <= CHUNK) bloklar[ox] += ' ' + g;
      else bloklar.push(g);
    }

    $('prog').hidden = false;
    const parts = [];
    for (let i = 0; i < bloklar.length; i++) {
      $('bar').style.width = Math.round(100 * i / bloklar.length) + '%';
      $('pt2').textContent = 'MP3: ' + (i + 1) + ' / ' + bloklar.length + ' boʻlak';
      const body = { text: bloklar[i], speed: Math.max(0.5, Math.min(2, S.sp / S.pt)), fmt: 'mp3' };
      if (S.voice) body.voice = S.voice; else body.lang = S.lang;
      let blob = null, otkaz = false;
      for (let u = 0; u < 4 && !blob; u++) {
        const r = await fetch(API + '/api/web/tts', {
          method: 'POST', credentials: 'include', headers: await ovzHdr(true), body: JSON.stringify(body)
        });
        if (r.ok) { blob = await r.blob(); break; }
        let d = 'HTTP ' + r.status;
        try { d = (await r.json()).detail || d; } catch (e) {}
        if (r.status === 429 && /kunlik|kun/i.test(String(d))) throw new Error('Kunlik chegara tugadi — hisobga kiring');
        if (r.status === 429 && u < 3) {
          /* daqiqalik soʻrov chegarasi — uzun sahifada tabiiy; kutamiz */
          $('pt2').textContent = 'Chegara — ' + (6 + 4 * u) + ' soniya kutilmoqda…';
          await new Promise((ok) => setTimeout(ok, (6 + 4 * u) * 1000));
          continue;
        }
        /* 1.1.6 — 422 «bu boʻlakda oʻqiladigan soʻz yoʻq»: bitta boʻlak
           tufayli butun MP3 bekor qilinmasin. Avval uzun maqolada bitta
           belgilardan iborat boʻlak bir necha daqiqalik ishni yoʻqqa
           chiqarardi (28.12.2026). */
        if (r.status === 422) { otkaz = true; break; }
        throw new Error(d);
      }
      if (otkaz || !blob) continue;
      parts.push(blob);
    }
    if (!parts.length) throw new Error('Bu sahifada oʻqiladigan matn topilmadi');
    const nom = ((ex.title || 'ovoza').replace(/[\\/:*?"<>|]/g, ' ').trim().slice(0, 60) || 'ovoza') + '.mp3';
    const url = URL.createObjectURL(new Blob(parts, { type: 'audio/mpeg' }));
    await chrome.downloads.download({ url, filename: nom, saveAs: true });
    setTimeout(() => URL.revokeObjectURL(url), 60000);
    $('bar').style.width = '100%';
    msg('MP3 tayyor: ' + nom);
  } catch (e) { msg((e && e.message) || 'Yuklab boʻlmadi', true); }
  b.disabled = false;
});

$('diag').addEventListener('click', async () => {
  const out = $('diagOut');
  out.hidden = false; out.textContent = 'tekshirilmoqda…';
  await tabNow();
  const d = await chrome.runtime.sendMessage({ type: 'ovz:tashxis', tabId: TAB }).catch((e) => ({ xato: String(e) }));
  const q = [
    'varaq: ' + (d.url || '?'),
    'sahifaga kirish: ' + (d.sahifa ? 'bor' : 'YOʻQ' + (d.sahifaXato ? ' — ' + d.sahifaXato : '')),
    'ruxsat (<all_urls>): ' + ((await ruxsatBor()) ? 'bor' : 'yoʻq'),
    'yashirin hujjat: ' + (d.offscreen ? 'bor' : 'yoʻq (sahifada ijro etiladi)'),
    'kuki: ' + (d.kuki ? 'bor' : 'yoʻq' + (d.kukiXato ? ' — ' + d.kukiXato : '')),
    'server: ' + d.server + (d.ms ? ' · ' + d.ms + ' ms' : '') + (d.serverXato ? ' — ' + d.serverXato : ''),
    'rol: ' + (d.rol || '?') + (d.kirgan ? ' (kirgan)' : ' (mehmon)'),
    'ovozlar: ' + VOICES.length
  ];
  out.textContent = q.join('\n');
});

function setOn(v) {
  ON = v;
  $('go').textContent = v ? '■ Toʻxtatish' : '▶ Sahifani oʻqish';
  $('go').classList.toggle('on', v);
}

chrome.runtime.onMessage.addListener((m) => {
  if (!m || m.to === 'off') return;
  if (m.type === 'ovz:menu') { FROM = 0; $('go').click(); return; }
  if (m.tabId !== TAB) return;
  if (m.type === 'ovz:at') {
    N = m.n; $('prog').hidden = false;
    $('bar').style.width = Math.round(100 * m.i / Math.max(1, m.n)) + '%';
    $('pt2').textContent = (m.i + 1) + ' / ' + m.n + ' gap';
  } else if (m.type === 'ovz:end') { setOn(false); $('bar').style.width = '100%'; msg('Oʻqib boʻlindi'); }
  else if (m.type === 'ovz:err') {
    setOn(false);
    msg(m.kod === 429 ? 'Kunlik chegara tugadi — hisobga kiring (ovoza.cloud)' : (m.xabar || 'Xatolik'), true);
  }
});

chrome.tabs.onActivated.addListener(async () => {
  await tabNow();
  if (!ON) { FROM = 0; $('prog').hidden = true; }
  permKorsat();
});

(async function init() {
  S.load();
  await tabNow();
  [...$('lang').querySelectorAll('button')].forEach((b) => b.classList.toggle('on', b.dataset.l === S.lang));
  [...$('jins').querySelectorAll('button')].forEach((b) => b.classList.toggle('on', b.dataset.j === S.jins));
  $('sp').value = S.sp; $('spV').textContent = S.sp.toFixed(2) + '×';
  $('pt').value = S.pt; $('ptV').textContent = S.pt.toFixed(2) + '×';
  permKorsat();
  await Promise.all([kim(), ovozlar()]);
  try {
    const st = await chrome.runtime.sendMessage({ type: 'ovz:state', tabId: TAB });
    if (st && st.playing) { setOn(true); N = st.n; $('prog').hidden = false; }
  } catch (e) {}
})();
