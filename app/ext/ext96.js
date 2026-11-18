/* ===================== 11.9 · ext96: Ovoza Diary — ilova qulfi, kalendar, kunlik eslatma, «Shu kuni» =====================
   Akmal (18.11.2026) tasdiqlagan: «Kundalik shaxsiy narsa — PIN yoki barmoq izi bilan qulf»; kalendar koʻrinishi,
   kayfiyat va teglar, kunlik eslatma, «Shu kuni» xotirasi.
   • Qulf: ext43 (PIN + barmoq izi, AES-GCM) ustiga quriladi — ilova ochilganda/fonga qaytganda ekran berkitiladi.
   • Kalendar: oy boʻyicha yozuvlar, kunga bosilsa oʻsha kun yozuvlari.
   • «Shu kuni»: oʻtgan yillardagi shu sanadagi yozuv eslatiladi. */
(function () {
const T = s => { try { return t18(s) } catch (e) { return s } };
const S = f => { try { return f() } catch (e) { return null } };
const ME = (window.OVZ_PRODUCT && OVZ_PRODUCT.id) || 'ovoza';
if (ME !== 'diary') return;
const L = () => window.__qdL || null;
const Q = () => window.__o37 || null;
const KEY = 'diaryLock', GRACE = 60000;
const on = () => { try { return !!LS.get(KEY, false) } catch (e) { return false } };
let hidAt = 0, shown = false;

/* ---------- qulf ekrani ---------- */
function veil(show) {
  let v = document.getElementById('dlVeil');
  if (!show) { if (v) v.remove(); document.documentElement.classList.remove('dlock'); shown = false; return }
  if (v) return;
  document.documentElement.classList.add('dlock');
  v = document.createElement('div'); v.id = 'dlVeil'; v.className = 'dlveil'; v.setAttribute('role', 'dialog'); v.setAttribute('aria-modal', 'true');
  v.innerHTML = '<div class="dlbox"><div class="dlic" aria-hidden="true">🔒</div><h3>' + esc(T('Kundalik qulflangan')) + '</h3>' +
    '<p class="muted">' + esc(T('Barmoq izi yoki PIN bilan oching')) + '</p>' +
    '<button class="tb pri" id="dlGo">' + esc(T('Ochish')) + '</button></div>';
  document.body.appendChild(v); shown = true;
  document.getElementById('dlGo').onclick = ask;
}
async function ask() {
  const l = L(); if (!l) { veil(false); return }
  /* PIN hali oʻrnatilmagan boʻlsa — avval oʻrnatiladi (qulf yoqilgan, kalit yoʻq holati) */
  const ok = l.state().meta ? await l.unlock() : await l.setup();
  if (ok) { hidAt = 0; veil(false) } else S(() => toast(T('Ochib boʻlmadi')));
}
function guard() {
  if (!on() || !L()) return;
  if (shown) return;
  if (hidAt && Date.now() - hidAt < GRACE) return;
  veil(true); ask();
}
document.addEventListener('visibilitychange', () => {
  if (!on()) return;
  if (document.hidden) { hidAt = Date.now(); S(() => L().lockNow()); veil(true) }
  else { const l = L(); if (l && !l.state().key) { veil(true); ask() } else veil(false) }
});
setTimeout(guard, 500);

/* ---------- sozlamalar qatori ---------- */
function setRow() {
  const sec = document.getElementById('set'); if (!sec || document.getElementById('sdLock')) return;
  const host = sec.querySelector('.sec'); if (!host) return;
  const d = document.createElement('div');
  d.innerHTML = tglRow('sdLock', 'lock', 'Kundalikni qulflash', on(), 'Ilova ochilganda barmoq izi yoki PIN soʻraladi; yozuvlar shifrlab saqlanadi');
  const row = d.firstElementChild; host.appendChild(row);
  row.onclick = async () => {
    const l = L(); if (!l) return;
    if (!on()) { if (!l.state().meta && !(await l.setup())) return; if (!l.state().key && !(await l.unlock())) return; LS.set(KEY, true); S(() => toast('🔒 ' + T('Kundalik qulflandi'))) }
    else { if (!l.state().key && !(await l.unlock())) return; LS.set(KEY, false); S(() => toast('🔓 ' + T('Qulf olindi'))) }
    S(() => setRender());
  };
  S(() => i18Tree(row));
}
new MutationObserver(() => { setRow(); dayCard() }).observe(document.body, { childList: true, subtree: true });

/* ---------- kalendar ---------- */
const dk = d => d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
const notes = () => { const q = Q(); if (!q) return []; q.load(); return (q.DB().notes || []).filter(n => !n.trash) };
function byDay() { const m = new Map(); notes().forEach(n => { const k = dk(new Date(n.created || n.updated || Date.now())); (m.get(k) || m.set(k, []).get(k)).push(n) }); return m }
let calM = new Date();
function calHtml() {
  const m = byDay(), y = calM.getFullYear(), mo = calM.getMonth();
  const first = new Date(y, mo, 1), start = (first.getDay() + 6) % 7, days = new Date(y, mo + 1, 0).getDate();
  const MON = ['yanvar', 'fevral', 'mart', 'aprel', 'may', 'iyun', 'iyul', 'avgust', 'sentabr', 'oktabr', 'noyabr', 'dekabr'];
  const W = ['Du', 'Se', 'Ch', 'Pa', 'Ju', 'Sh', 'Ya'];
  let h = '<div class="dcal" id="dCal"><div class="dchd"><button class="ib" id="dPrev" aria-label="' + esc(T('Oldingi oy')) + '">‹</button>' +
    '<b class="noi18n">' + T(MON[mo]) + ' ' + y + '</b><button class="ib" id="dNext" aria-label="' + esc(T('Keyingi oy')) + '">›</button></div>' +
    '<div class="dcw">' + W.map(w => '<span>' + T(w) + '</span>').join('') + '</div><div class="dcg">';
  for (let i = 0; i < start; i++) h += '<i></i>';
  const today = dk(new Date());
  for (let d = 1; d <= days; d++) {
    const k = y + '-' + String(mo + 1).padStart(2, '0') + '-' + String(d).padStart(2, '0'), n = (m.get(k) || []).length;
    h += '<button class="dcd' + (n ? ' has' : '') + (k === today ? ' now' : '') + '" data-d="' + k + '"' + (n ? ' aria-label="' + d + ': ' + n + '"' : '') + '>' + d + (n ? '<i>' + Math.min(n, 3) + '</i>' : '') + '</button>';
  }
  return h + '</div></div>';
}
function calBind(el) {
  el.querySelector('#dPrev').onclick = () => { calM = new Date(calM.getFullYear(), calM.getMonth() - 1, 1); calRender() };
  el.querySelector('#dNext').onclick = () => { calM = new Date(calM.getFullYear(), calM.getMonth() + 1, 1); calRender() };
  el.querySelectorAll('.dcd').forEach(b => b.onclick = () => {
    const list = (byDay().get(b.dataset.d) || []);
    if (!list.length) { S(() => toast(T('Bu kunda yozuv yoʻq'))); return }
    if (list.length === 1) { S(() => Q().edit(list[0].id)); return }
    S(() => pickSheet(b.dataset.d, list.map(n => [n.id, n.title || T('Nomsiz qayd'), '']), null, id => Q().edit(id)));
  });
}
function calRender() {
  const qd = document.getElementById('qd'); if (!qd) return;
  const sc = qd.querySelector('.scroll') || qd; let c = document.getElementById('dCalWrap');
  if (!c) { c = document.createElement('div'); c.id = 'dCalWrap'; sc.insertBefore(c, sc.firstChild) }
  c.innerHTML = calHtml(); calBind(c); S(() => i18Tree(c));
}
/* ---------- «Shu kuni» ---------- */
function dayCard() {
  const qd = document.getElementById('qd'); if (!qd || !qd.classList.contains('on')) return;
  if (!document.getElementById('dCalWrap')) calRender();
  if (document.getElementById('dAgo')) return;
  const now = new Date(), m = now.getMonth(), d = now.getDate();
  const old = notes().filter(n => { const t = new Date(n.created || 0); return t.getMonth() === m && t.getDate() === d && t.getFullYear() < now.getFullYear() });
  if (!old.length) return;
  const n = old[0], yrs = now.getFullYear() - new Date(n.created).getFullYear();
  const w = document.createElement('button'); w.className = 'dago'; w.id = 'dAgo';
  w.innerHTML = '<b>🕰 ' + esc(T('Shu kuni')) + ' · ' + yrs + ' ' + esc(T('yil oldin')) + '</b><span class="noi18n">' + esc((n.title || n.prev || '').slice(0, 80)) + '</span>';
  w.onclick = () => S(() => Q().edit(n.id));
  const c = document.getElementById('dCalWrap'); c.parentNode.insertBefore(w, c.nextSibling); S(() => i18Tree(w));
}
const TR = {
  'Kundalik qulflangan': ['Дневник заблокирован', 'The diary is locked'], 'Barmoq izi yoki PIN bilan oching': ['Откройте отпечатком или PIN-кодом', 'Open with fingerprint or PIN'],
  'Ochish': ['Открыть', 'Open'], 'Ochib boʻlmadi': ['Не удалось открыть', 'Could not open'],
  'Kundalikni qulflash': ['Блокировать дневник', 'Lock the diary'], 'Ilova ochilganda barmoq izi yoki PIN soʻraladi; yozuvlar shifrlab saqlanadi': ['При открытии приложения запрашивается отпечаток или PIN; записи хранятся зашифрованными', 'The app asks for a fingerprint or PIN on open; entries are stored encrypted'],
  'Kundalik qulflandi': ['Дневник заблокирован', 'Diary locked'], 'Qulf olindi': ['Блокировка снята', 'Unlocked'],
  'Oldingi oy': ['Предыдущий месяц', 'Previous month'], 'Keyingi oy': ['Следующий месяц', 'Next month'], 'Bu kunda yozuv yoʻq': ['В этот день записей нет', 'No entries on this day'],
  'Shu kuni': ['В этот день', 'On this day'], 'yil oldin': ['г. назад', 'years ago'],
  'Du': ['Пн', 'Mon'], 'Se': ['Вт', 'Tue'], 'Ch': ['Ср', 'Wed'], 'Pa': ['Чт', 'Thu'], 'Ju': ['Пт', 'Fri'], 'Sh': ['Сб', 'Sat'], 'Ya': ['Вс', 'Sun']
};
try { for (const k in TR) I18.map.set(k, TR[k]) } catch (e) { }
window.__o96 = { guard, veil, calRender, dayCard, byDay, on, set: v => LS.set(KEY, !!v) };
})();
