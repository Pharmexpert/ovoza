/* Ovoza kengaytmasi — fon xizmati.
   Vazifasi: yon panelni ochish, sahifaga oʻquvchini joylash, serverdan ovoz olib
   sahifaga uzatish. Ovoz SAHIFADA ijro etiladi — shunda panel yopilsa ham oʻqish
   davom etadi. MV3 xizmat ishchisida URL.createObjectURL yoʻq, shuning uchun MP3
   yigʻish panelda bajariladi. */
const API = 'https://ovoza.cloud';
const ST = {};                 /* tabId → {sents, i, opts, playing, stop} */

chrome.runtime.onInstalled.addListener(() => {
  try { chrome.sidePanel.setPanelBehavior({ openPanelOnActionClick: true }); } catch (e) {}
  try {
    chrome.contextMenus.create({
      id: 'ovoza-read-sel', title: 'Ovoza bilan oʻqib berish',
      contexts: ['selection', 'page']
    });
  } catch (e) {}
});

chrome.contextMenus && chrome.contextMenus.onClicked.addListener(async (info, tab) => {
  if (info.menuItemId !== 'ovoza-read-sel' || !tab) return;
  try { await chrome.sidePanel.open({ tabId: tab.id }); } catch (e) {}
  chrome.runtime.sendMessage({ type: 'ovz:menu', tabId: tab.id, selection: info.selectionText || '' }).catch(() => {});
});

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

async function inject(tabId) {
  try {
    await chrome.scripting.insertCSS({ target: { tabId }, files: ['content.css'] });
  } catch (e) {}
  await chrome.scripting.executeScript({ target: { tabId }, files: ['content.js'] });
}
async function toTab(tabId, msg) {
  try { return await chrome.tabs.sendMessage(tabId, msg); }
  catch (e) { await inject(tabId); return chrome.tabs.sendMessage(tabId, msg); }
}

/* bitta gapni ovozga aylantiradi (base64 — xabar orqali uzatish uchun) */
async function tts(text, opts) {
  const body = { text, speed: Math.max(0.5, Math.min(2, (opts.speed || 1) / (opts.pitch || 1))), fmt: 'mp3' };
  if (opts.voice) body.voice = opts.voice; else body.lang = opts.lang || 'uz';
  const r = await fetch(API + '/api/web/tts', {
    method: 'POST', credentials: 'include',
    headers: await ovzHdr(true), body: JSON.stringify(body)
  });
  if (!r.ok) {
    let d = 'HTTP ' + r.status;
    try { d = (await r.json()).detail || d; } catch (e) {}
    const err = new Error(d); err.kod = r.status; throw err;
  }
  const buf = await r.arrayBuffer();
  let s = '', u = new Uint8Array(buf);
  for (let i = 0; i < u.length; i += 0x8000) s += String.fromCharCode.apply(null, u.subarray(i, i + 0x8000));
  return btoa(s);
}

/* ——— ovoz: kengaytmaning yashirin hujjatida ijro etiladi ——— */
let OFFyoq = false;                      /* bu Chrome da offscreen yoʻq */
async function ensureOff() {
  if (OFFyoq || !chrome.offscreen) { OFFyoq = true; return false; }
  try {
    if (chrome.offscreen.hasDocument && await chrome.offscreen.hasDocument()) return true;
    await chrome.offscreen.createDocument({
      url: 'offscreen.html',
      reasons: ['AUDIO_PLAYBACK'],
      justification: 'Sahifa matnini ovoz bilan oʻqish'
    });
    return true;
  } catch (e) {
    if (/single offscreen|already exist/i.test(String(e && e.message))) return true;
    OFFyoq = true; return false;
  }
}
/* qaytadi: true — tugadi; 'blok' — ijro toʻsildi; false — hujjat yoʻq */
async function playAudio(b64, rate) {
  if (!(await ensureOff())) return false;
  try {
    const r = await chrome.runtime.sendMessage({ to: 'off', type: 'ovz:au', b64, rate });
    if (r && r.ok) return true;
    if (r && /NotAllowed/i.test(String(r.xato || ''))) return 'blok';
    return false;
  } catch (e) { return false; }
}
async function stopAudio() {
  try { await chrome.runtime.sendMessage({ to: 'off', type: 'ovz:austop' }); } catch (e) {}
}

function say(m) { chrome.runtime.sendMessage(m).catch(() => {}); }

async function run(tabId) {
  const st = ST[tabId];
  if (!st) return;
  st.playing = true;
  while (st.playing && st.i < st.sents.length) {
    const i = st.i, txt = st.sents[i];
    say({ type: 'ovz:at', tabId, i, n: st.sents.length });
    let b64;
    try { b64 = await tts(txt, st.opts); }
    catch (e) {
      st.playing = false;
      say({ type: 'ovz:err', tabId, kod: e.kod || 0, xabar: e.message || 'xato' });
      return;
    }
    if (!st.playing) return;
    try { await toTab(tabId, { type: 'ovz:mark', i }); } catch (e) {}   /* belgilash — ixtiyoriy */
    const ok = await playAudio(b64, st.opts.pitch || 1);
    if (ok !== true) {
      /* offscreen yoʻq yoki toʻsildi — sahifaning oʻzida urinib koʻramiz */
      try {
        const r = await toTab(tabId, { type: 'ovz:play', i, b64, rate: st.opts.pitch || 1 });
        if (!r || !r.ok) {
          st.playing = false;
          say({ type: 'ovz:err', tabId, xabar: 'Ovozni ijro etib boʻlmadi — sahifani bir marta bosib, qaytadan urinib koʻring' });
          return;
        }
      } catch (e) {
        st.playing = false;
        say({ type: 'ovz:err', tabId, xabar: 'Sahifa yopildi' });
        return;
      }
    }
    if (!st.playing) return;
    st.i = i + 1;
  }
  st.playing = false;
  say({ type: 'ovz:end', tabId });
}

chrome.runtime.onMessage.addListener((m, sender, reply) => {
  if (m && m.to === 'off') return false;      /* yashirin hujjatga tegishli */
  (async () => {
    const tabId = m.tabId || (sender.tab && sender.tab.id);
    if (m.type === 'ovz:extract') {
      await inject(tabId);
      const r = await toTab(tabId, { type: 'ovz:extract' });
      reply(r);
    } else if (m.type === 'ovz:pick') {
      await inject(tabId);
      reply(await toTab(tabId, { type: 'ovz:pick' }));
    } else if (m.type === 'ovz:start') {
      await inject(tabId);
      const r = await toTab(tabId, { type: 'ovz:extract' });
      ST[tabId] = { sents: (r && r.sents) || [], i: Math.max(0, m.from | 0), opts: m.opts || {}, playing: false };
      run(tabId);
      reply({ ok: true, n: ST[tabId].sents.length });
    } else if (m.type === 'ovz:stop') {
      if (ST[tabId]) ST[tabId].playing = false;
      await stopAudio();
      try { await toTab(tabId, { type: 'ovz:stop' }); } catch (e) {}
      reply({ ok: true });
    } else if (m.type === 'ovz:state') {
      const st = ST[tabId];
      reply(st ? { playing: st.playing, i: st.i, n: st.sents.length } : { playing: false, i: 0, n: 0 });
    } else reply({});
  })();
  return true;
});
