/* Ovoza kengaytmasi — yon panel.
   Ovozlar roʻyxati va kim ekanligimiz serverdan olinadi; oʻqish fon xizmati
   orqali boshlanadi (ovoz sahifada ijro etiladi, panel yopilsa ham davom etadi);
   MP3 esa shu yerda yigʻiladi — MV3 xizmat ishchisida URL.createObjectURL yoʻq. */
const API = 'https://ovoza.cloud';
const $ = (id) => document.getElementById(id);
let TAB = 0, VOICES = [], FROM = 0, N = 0, ON = false;

const S = {
  lang: 'uz', voice: '', jins: '', sp: 1, pt: 1,
  load() { try { Object.assign(S, JSON.parse(localStorage.ovz || '{}')); } catch (e) {} },
  save() { try { localStorage.ovz = JSON.stringify({ lang: S.lang, voice: S.voice, jins: S.jins, sp: S.sp, pt: S.pt }); } catch (e) {} }
};

/* Hisob sarlavhasi: ovoza.cloud kukisi SameSite=lax boʻlgani uchun kengaytmadan
   yuborilmasligi mumkin. Kukini oʻqib, qiymatini X-Ovoza-Web sarlavhasida yuboramiz —
   shunda saytga pochta orqali bir marta kirgan foydalanuvchi kengaytmada ham tanildi. */
async function ovzHdr(json) {
  const h = json ? { 'Content-Type': 'application/json' } : {};
  try {
    const c = await chrome.cookies.get({ url: API + '/', name: 'ovz_s' });
    if (c && c.value) h['X-Ovoza-Web'] = c.value;
  } catch (e) {}
  return h;
}

function msg(t, err) { const m = $('msg'); m.textContent = t || ''; m.classList.toggle('err', !!err); }

async function tab() {
  const [t] = await chrome.tabs.query({ active: true, currentWindow: true });
  return t;
}
async function kim() {
  try {
    const r = await fetch(API + '/api/web/me', { credentials: 'include', headers: await ovzHdr(false) });
    const m = await r.json();
    const a = $('acc');
    if (m && m.kirgan) { a.textContent = m.email || m.rol_nomi || 'Hisob'; a.classList.add('ok'); a.title = m.rol_nomi || ''; }
    else { a.textContent = 'Kirish →'; a.classList.remove('ok'); a.href = API + '/app/profil'; }
    return m;
  } catch (e) { $('acc').textContent = 'Oflayn'; return null; }
}
async function ovozlar() {
  try {
    const r = await fetch(API + '/api/web/tts', { credentials: 'include', headers: await ovzHdr(false) });
    const d = await r.json();
    VOICES = (d && d.ovozlar) || [];
  } catch (e) { VOICES = []; }
  paintVoices();
}
function jinsOf(v) {
  const n = (v.nom || '').toLowerCase();
  if (n.indexOf('ayol') >= 0) return 'ayol';
  if (n.indexOf('erkak') >= 0) return 'erkak';
  return '';
}
function paintVoices() {
  const sel = $('voice');
  const list = VOICES.filter((v) => (v.til || 'uz') === S.lang && (!S.jins || jinsOf(v) === S.jins));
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

$('pickBtn').addEventListener('click', async () => {
  msg('Sahifada kerakli joyni bosing…');
  try {
    const r = await chrome.runtime.sendMessage({ type: 'ovz:pick', tabId: TAB });
    if (r && r.i >= 0) { FROM = r.i; msg((r.i + 1) + '-gapdan boshlanadi'); }
    else msg('Bekor qilindi');
  } catch (e) { msg('Bu sahifada ishlamaydi (brauzer sahifasi)', true); }
});

$('go').addEventListener('click', async () => {
  if (ON) {
    await chrome.runtime.sendMessage({ type: 'ovz:stop', tabId: TAB });
    setOn(false); msg('Toʻxtatildi');
    return;
  }
  msg('Matn tayyorlanmoqda…');
  try {
    const r = await chrome.runtime.sendMessage({
      type: 'ovz:start', tabId: TAB, from: FROM,
      opts: { lang: S.lang, voice: S.voice, speed: S.sp, pitch: S.pt }
    });
    if (!r || !r.n) { msg('Sahifada oʻqiladigan matn topilmadi', true); return; }
    N = r.n; setOn(true); $('prog').hidden = false; msg('');
  } catch (e) { msg('Bu sahifada ishlamaydi (brauzer sahifasi yoki fayl)', true); }
});

$('dl').addEventListener('click', async () => {
  const b = $('dl');
  b.disabled = true;
  try {
    msg('Matn olinmoqda…');
    const ex = await chrome.runtime.sendMessage({ type: 'ovz:extract', tabId: TAB });
    const sents = (ex && ex.sents) || [];
    if (!sents.length) { msg('Sahifada oʻqiladigan matn topilmadi', true); b.disabled = false; return; }
    const list = sents.slice(FROM);
    $('prog').hidden = false;
    const parts = [];
    for (let i = 0; i < list.length; i++) {
      $('bar').style.width = Math.round(100 * i / list.length) + '%';
      $('pt2').textContent = 'MP3: ' + (i + 1) + ' / ' + list.length + ' gap';
      const body = { text: list[i], speed: Math.max(0.5, Math.min(2, S.sp / S.pt)), fmt: 'mp3' };
      if (S.voice) body.voice = S.voice; else body.lang = S.lang;
      const r = await fetch(API + '/api/web/tts', {
        method: 'POST', credentials: 'include',
        headers: await ovzHdr(true), body: JSON.stringify(body)
      });
      if (!r.ok) {
        let d = 'HTTP ' + r.status;
        try { d = (await r.json()).detail || d; } catch (e) {}
        throw new Error(r.status === 429 ? 'Kunlik chegara tugadi — hisobga kiring' : d);
      }
      parts.push(await r.blob());
    }
    const nom = ((ex.title || 'ovoza').replace(/[\\/:*?"<>|]/g, ' ').trim().slice(0, 60) || 'ovoza') + '.mp3';
    const url = URL.createObjectURL(new Blob(parts, { type: 'audio/mpeg' }));
    await chrome.downloads.download({ url, filename: nom, saveAs: true });
    setTimeout(() => URL.revokeObjectURL(url), 60000);
    $('bar').style.width = '100%';
    msg('MP3 tayyor: ' + nom);
  } catch (e) { msg(e.message || 'Yuklab boʻlmadi', true); }
  b.disabled = false;
});

function setOn(v) {
  ON = v;
  $('go').textContent = v ? '■ Toʻxtatish' : '▶ Sahifani oʻqish';
  $('go').classList.toggle('on', v);
}

chrome.runtime.onMessage.addListener((m) => {
  if (!m || m.tabId !== TAB) return;
  if (m.type === 'ovz:at') {
    N = m.n; $('prog').hidden = false;
    $('bar').style.width = Math.round(100 * m.i / Math.max(1, m.n)) + '%';
    $('pt2').textContent = (m.i + 1) + ' / ' + m.n + ' gap';
  } else if (m.type === 'ovz:end') { setOn(false); $('bar').style.width = '100%'; msg('Oʻqib boʻlindi'); }
  else if (m.type === 'ovz:err') {
    setOn(false);
    msg(m.kod === 429 ? 'Kunlik chegara tugadi — hisobga kiring (ovoza.cloud)' : (m.xabar || 'Xatolik'), true);
  } else if (m.type === 'ovz:menu') { FROM = 0; $('go').click(); }
});

(async function init() {
  S.load();
  const t = await tab(); TAB = t ? t.id : 0;
  [...$('lang').querySelectorAll('button')].forEach((b) => b.classList.toggle('on', b.dataset.l === S.lang));
  [...$('jins').querySelectorAll('button')].forEach((b) => b.classList.toggle('on', b.dataset.j === S.jins));
  $('sp').value = S.sp; $('spV').textContent = S.sp.toFixed(2) + '×';
  $('pt').value = S.pt; $('ptV').textContent = S.pt.toFixed(2) + '×';
  await Promise.all([kim(), ovozlar()]);
  try {
    const st = await chrome.runtime.sendMessage({ type: 'ovz:state', tabId: TAB });
    if (st && st.playing) { setOn(true); N = st.n; $('prog').hidden = false; }
  } catch (e) {}
})();
