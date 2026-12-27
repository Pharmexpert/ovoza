/* Ovoza kengaytmasi — ovoz ijro etiladigan yashirin hujjat.
   Sahifaning oʻzida ijro etilsa, Chrome ning avtomatik ijro siyosati uni toʻsishi
   mumkin (foydalanuvchi oʻsha sahifani bosmagan boʻlsa). Kengaytmaning oʻz
   hujjatida bunday cheklov yoʻq, ijro esa sahifadan va paneldan mustaqil. */
let au = null;

function stop() {
  if (!au) return;
  try { au.onended = null; au.onerror = null; au.pause(); au.src = ''; } catch (e) {}
  au = null;
}

chrome.runtime.onMessage.addListener((m, sender, reply) => {
  if (!m || m.to !== 'off') return false;
  if (m.type === 'ovz:au') {
    stop();
    au = new Audio('data:audio/mpeg;base64,' + m.b64);
    try { au.preservesPitch = false; au.mozPreservesPitch = false; au.webkitPreservesPitch = false; } catch (e) {}
    au.playbackRate = Math.max(0.5, Math.min(2.5, m.rate || 1));
    let javob = false;
    const bir = (v) => { if (!javob) { javob = true; reply(v); } };
    au.onended = () => bir({ ok: true });
    au.onerror = () => bir({ ok: false, xato: 'audio' });
    au.play().catch((e) => bir({ ok: false, xato: String((e && e.name) || e) }));
    return true;
  }
  if (m.type === 'ovz:austop') { stop(); reply({ ok: true }); return true; }
  return false;
});
