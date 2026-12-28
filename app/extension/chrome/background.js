/* Ovoza kengaytmasi — fon xizmati.
   Vazifasi: yon panelni ochish, sahifaga oʻquvchini joylash, serverdan ovoz olib
   yashirin hujjatda ijro etish. Har bir xabarga albatta javob qaytariladi —
   javobsiz qolsa, panel «Matn tayyorlanmoqda…» da qotib qolardi. */
const API = 'https://ovoza.cloud';
const ST = {};                 /* tabId → {sents, i, opts, playing} */

chrome.runtime.onInstalled.addListener(() => {
  try { chrome.sidePanel.setPanelBehavior({ openPanelOnActionClick: true }); } catch (e) {}
  try {
    chrome.contextMenus.create({
      id: 'ovoza-read-sel', title: 'Ovoza bilan oʻqib berish', contexts: ['selection', 'page']
    });
  } catch (e) {}
});

chrome.contextMenus && chrome.contextMenus.onClicked.addListener(async (info, tab) => {
  if (info.menuItemId !== 'ovoza-read-sel' || !tab) return;
  try { await chrome.sidePanel.open({ tabId: tab.id }); } catch (e) {}
  chrome.runtime.sendMessage({ type: 'ovz:menu', tabId: tab.id }).catch(() => {});
});

/* ——— hisob: kuki SameSite=lax boʻlgani uchun uning qiymatini sarlavhada yuboramiz ——— */
async function ovzHdr(json) {
  const h = json ? { 'Content-Type': 'application/json' } : {};
  try {
    const c = await chrome.cookies.get({ url: API + '/', name: 'ovz_s' });
    if (c && c.value) h['X-Ovoza-Web'] = c.value;
  } catch (e) {}
  return h;
}

/* ——— sahifaga joylash ——— */
async function inject(tabId) {
  try { await chrome.scripting.insertCSS({ target: { tabId }, files: ['content.css'] }); } catch (e) {}
  await chrome.scripting.executeScript({ target: { tabId }, files: ['content.js'] });
}
async function toTab(tabId, msg) {
  try { return await chrome.tabs.sendMessage(tabId, msg); }
  catch (e) { await inject(tabId); return chrome.tabs.sendMessage(tabId, msg); }
}

/* ——— ovoz ——— */
async function tts(text, opts, urinish = 0) {
  const body = {
    text,
    speed: Math.max(0.5, Math.min(2, (opts.speed || 1) / (opts.pitch || 1))),
    fmt: 'mp3'
  };
  if (opts.voice) body.voice = opts.voice; else body.lang = opts.lang || 'uz';
  const r = await fetch(API + '/api/web/tts', {
    method: 'POST', credentials: 'include', headers: await ovzHdr(true), body: JSON.stringify(body)
  });
  if (!r.ok) {
    let d = 'HTTP ' + r.status;
    try { d = (await r.json()).detail || d; } catch (e) {}
    /* 429 — daqiqalik soʻrov chegarasi; kunlik chegara boshqa matn beradi */
    if (r.status === 429 && !/kunlik|kun/i.test(String(d)) && urinish < 3) {
      await new Promise((ok) => setTimeout(ok, 6000 + 4000 * urinish));
      return tts(text, opts, urinish + 1);
    }
    const err = new Error(String(d)); err.kod = r.status; throw err;
  }
  const buf = await r.arrayBuffer();
  let s = '', u = new Uint8Array(buf);
  for (let i = 0; i < u.length; i += 0x8000) s += String.fromCharCode.apply(null, u.subarray(i, i + 0x8000));
  return btoa(s);
}

let OFFyoq = false;
async function ensureOff() {
  if (OFFyoq || !chrome.offscreen) { OFFyoq = true; return false; }
  try {
    if (chrome.offscreen.hasDocument && await chrome.offscreen.hasDocument()) return true;
    await chrome.offscreen.createDocument({
      url: 'offscreen.html', reasons: ['AUDIO_PLAYBACK'],
      justification: 'Sahifa matnini ovoz bilan oʻqish'
    });
    return true;
  } catch (e) {
    if (/single offscreen|already exist/i.test(String(e && e.message))) return true;
    OFFyoq = true; return false;
  }
}
async function playAudio(b64, rate) {
  if (!(await ensureOff())) return { ok: false, yoq: true };
  try {
    const r = await chrome.runtime.sendMessage({ to: 'off', type: 'ovz:au', b64, rate });
    return r || { ok: false, yoq: true };
  } catch (e) { return { ok: false, yoq: true, xato: String(e && e.message || e) }; }
}
async function stopAudio() {
  try { await chrome.runtime.sendMessage({ to: 'off', type: 'ovz:austop' }); } catch (e) {}
}

function say(m) { chrome.runtime.sendMessage(m).catch(() => {}); }

function xatoMatn(e) {
  const m = String((e && e.message) || e || '');
  if (/Cannot access|Missing host permission|chrome:\/\/|extension:\/\//i.test(m))
    return 'Bu sahifada ruxsat yoʻq. Panelda «Ruxsat berish» tugmasini bosing yoki oddiy veb-sahifani oching.';
  if (/No tab with id|Receiving end does not exist|Frame with ID/i.test(m))
    return 'Sahifa yopilgan yoki yangilangan — qaytadan urinib koʻring.';
  return m || 'Nomaʼlum xato';
}

/* ——— oʻqish: keyingi gap oldindan yuklanadi, shunda gaplar orasida pauza boʻlmaydi ——— */
async function run(tabId) {
  const st = ST[tabId];
  if (!st) return;
  st.playing = true;
  let keyingi = null;                      /* {i, p} */
  while (st.playing && st.i < st.sents.length) {
    const i = st.i;
    say({ type: 'ovz:at', tabId, i, n: st.sents.length });

    let p;
    if (keyingi && keyingi.i === i) p = keyingi.p;
    else { p = tts(st.sents[i], st.opts); p.catch(() => {}); }
    keyingi = null;

    let b64;
    try { b64 = await p; }
    catch (e) {
      /* 1.1.6 — 422 «bu boʻlakda oʻqiladigan soʻz yoʻq»: bitta boʻlak
         tufayli butun oʻqish toʻxtamasin, uni oʻtkazib keyingisiga
         oʻtamiz (28.12.2026 da bitta haqiqiy holat qayd etilgan). */
      if (e.kod === 422) { st.i = i + 1; continue; }
      st.playing = false;
      say({ type: 'ovz:err', tabId, kod: e.kod || 0, xabar: xatoMatn(e) });
      return;
    }
    if (!st.playing) return;

    /* joriy gap ijro etilayotganda keyingisini yuklab qoʻyamiz */
    if (i + 1 < st.sents.length) {
      const q = tts(st.sents[i + 1], st.opts);
      q.catch(() => {});
      keyingi = { i: i + 1, p: q };
    }

    try { await toTab(tabId, { type: 'ovz:mark', i }); } catch (e) {}   /* belgilash — ixtiyoriy */

    const r = await playAudio(b64, st.opts.pitch || 1);
    if (!r.ok) {
      let z = null;
      try { z = await toTab(tabId, { type: 'ovz:play', i, b64, rate: st.opts.pitch || 1 }); }
      catch (e) { z = { ok: false, xato: xatoMatn(e) }; }
      if (!z || !z.ok) {
        st.playing = false;
        const nt = (z && z.xato) || r.xato || '';
        say({
          type: 'ovz:err', tabId,
          xabar: /NotAllowed/i.test(nt)
            ? 'Brauzer ovozni toʻsdi — sahifani bir marta bosib, qaytadan boshlang'
            : ('Ovozni ijro etib boʻlmadi' + (nt ? ' (' + nt + ')' : ''))
        });
        return;
      }
    }
    if (!st.playing) return;
    st.i = i + 1;
  }
  st.playing = false;
  say({ type: 'ovz:end', tabId });
}

/* ——— xabarlar ——— */
chrome.runtime.onMessage.addListener((m, sender, reply) => {
  if (!m || m.to === 'off') return false;
  (async () => {
    const tabId = m.tabId || (sender.tab && sender.tab.id);
    try {
      if (m.type === 'ovz:extract') {
        await inject(tabId);
        reply(await toTab(tabId, { type: 'ovz:extract' }));
      } else if (m.type === 'ovz:pick') {
        await inject(tabId);
        reply(await toTab(tabId, { type: 'ovz:pick' }));
      } else if (m.type === 'ovz:start') {
        await inject(tabId);
        const r = await toTab(tabId, { type: 'ovz:extract' });
        const sents = (r && r.sents) || [];
        ST[tabId] = { sents, i: Math.max(0, Math.min(m.from | 0, sents.length - 1)), opts: m.opts || {}, playing: false };
        if (!sents.length) { reply({ ok: false, n: 0 }); return; }
        run(tabId);
        reply({ ok: true, n: sents.length });
      } else if (m.type === 'ovz:stop') {
        if (ST[tabId]) ST[tabId].playing = false;
        await stopAudio();
        try { await toTab(tabId, { type: 'ovz:stop' }); } catch (e) {}
        reply({ ok: true });
      } else if (m.type === 'ovz:state') {
        const st = ST[tabId];
        reply(st ? { playing: st.playing, i: st.i, n: st.sents.length } : { playing: false, i: 0, n: 0 });
      } else if (m.type === 'ovz:tashxis') {
        const d = { tabId };
        try { const t = await chrome.tabs.get(tabId); d.url = t.url; } catch (e) { d.url = 'oʻqib boʻlmadi'; }
        try { await inject(tabId); const pg = await toTab(tabId, { type: 'ovz:ping' }); d.sahifa = !!(pg && pg.ok); }
        catch (e) { d.sahifa = false; d.sahifaXato = xatoMatn(e); }
        d.offscreen = await ensureOff();
        try {
          const c = await chrome.cookies.get({ url: API + '/', name: 'ovz_s' });
          d.kuki = !!(c && c.value);
        } catch (e) { d.kuki = false; d.kukiXato = String(e && e.message || e); }
        const t0 = Date.now();
        try {
          const rr = await fetch(API + '/api/web/me', { credentials: 'include', headers: await ovzHdr(false) });
          const j = await rr.json();
          d.server = rr.status; d.ms = Date.now() - t0;
          d.rol = j.rol_nomi || j.rol; d.kirgan = !!j.kirgan;
        } catch (e) { d.server = 'xato'; d.serverXato = String(e && e.message || e); }
        reply(d);
      } else reply({});
    } catch (e) {
      reply({ ok: false, xato: xatoMatn(e) });
    }
  })();
  return true;
});
