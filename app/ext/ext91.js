/* ===================== 11.8 · ext91: Oflayn belgisi va tushunarli xato xabarlari =====================
   Akmal (18.11.2026): «Oflayn ishlayapti» belgisi; «Xato 500» oʻrniga «Internet yoʻq — yozuv telefonda saqlandi» kabi xabar.
   • #netBadge — internet yoʻqligida ekran tepasida doimiy, kichik belgi: «Oflayn ishlayapti — maʼlumotlar telefonda saqlanadi».
     Internet qaytsa belgi yoʻqoladi va bir marta «Internet qaytdi» xabari chiqadi. role=status, aria-live=polite.
   • toast() oʻrami: texnik xatolar (HTTP 4xx/5xx, «Failed to fetch», «NetworkError», «timeout», «Unexpected token»,
     JSON/TypeError …) foydalanuvchi tilidagi maslahatga almashtiriladi; xabarning oddiy boshi («PDF ni ochib boʻlmadi»)
     saqlanadi, texnik dumi olib tashlanadi. Asl matn xato jurnaliga (logErr, ext27) yoziladi. */
(function(){
const T=s=>{try{return t18(s)}catch(e){return s}};
const online=()=>{try{if(typeof N!=='undefined'&&N.isOnline)return !!N.isOnline()}catch(e){}return navigator.onLine!==false};
/* ---------- 1) oflayn belgisi ---------- */
let was=null;
function badge(){const on=online();let b=document.getElementById('netBadge');
  if(on){if(b)b.remove();document.documentElement.classList.remove('offline91');
    if(was===false)try{_toast(T('Internet qaytdi'))}catch(e){}was=true;return}
  document.documentElement.classList.add('offline91');
  if(!b){b=document.createElement('div');b.id='netBadge';b.className='netbadge';b.setAttribute('role','status');b.setAttribute('aria-live','polite');
    b.innerHTML='<span aria-hidden="true">📴</span> <span class="nbt"></span>';document.body.appendChild(b)}
  b.querySelector('.nbt').textContent=T('Oflayn ishlayapti — maʼlumotlar telefonda saqlanadi');was=false}
window.addEventListener('online',badge);window.addEventListener('offline',badge);
document.addEventListener('visibilitychange',()=>{if(!document.hidden)badge()});
setInterval(()=>{if(!document.hidden)badge()},5000);setTimeout(badge,600);
/* ---------- 2) tushunarli xatolar ---------- */
/* raqamli kodlar faqat «HTTP/status/xato/error/kod» soʻzi bilan birga tanladi — «512 MB», «523-sahifa» kabi matnlar tegilmaydi */
const C='(?:http|status|xato|xatosi|error|ошибка|code|kod)\\D{0,4}';
const TECH=[
 [new RegExp(C+'5\\d\\d|internal server error|bad gateway|service unavailable|gateway time-?out','i'),'srv'],
 [new RegExp(C+'(?:401|403)|unauthori[sz]ed|forbidden|not authenticated|invalid token','i'),'auth'],
 [new RegExp(C+'404','i'),'nf'],
 [new RegExp(C+'413|payload too large|request entity too large','i'),'big'],
 [new RegExp(C+'429|too many requests|rate limit','i'),'rate'],
 [/timed out|timeout error|ETIMEDOUT|SocketTimeout/i,'slow'],
 [/failed to fetch|networkerror|network error|net::ERR_|ECONN|ENOTFOUND|EAI_AGAIN|connection (refused|reset|closed)|unable to resolve host|no address associated|UnknownHost/i,'net'],
 [/unexpected token|syntaxerror|typeerror|referenceerror|undefined is not|cannot read propert|null is not an object|is not a function/i,'bug']];
const MSG={
 net:'Internet yoʻq — ish telefonda saqlandi, internet qaytganda davom etadi',
 srv:'Server hozir javob bermayapti — birozdan soʻng qayta urinib koʻring. Maʼlumotlaringiz telefonda saqlangan',
 slow:'Internet juda sekin — javob kelmadi. Qayta urinib koʻring',
 auth:'Hisobni qayta ulash kerak — Sozlamalar → Hisob',
 nf:'Kerakli maʼlumot serverda topilmadi — ilovani yangilab koʻring',
 big:'Fayl juda katta — kichikroq fayl tanlang',
 rate:'Juda koʻp soʻrov — bir daqiqadan soʻng qayta urinib koʻring',
 bug:'Kutilmagan xato yuz berdi — qayta urinib koʻring. Takrorlansa: Profil → Yordam'};
function kind(s){for(const [re,k] of TECH)if(re.test(s))return k;return ''}
/* «PDF ni ochib boʻlmadi: TypeError: x is undefined» → «PDF ni ochib boʻlmadi — Kutilmagan xato …» */
function human(m){if(typeof m!=='string'||!m)return m;
  const i=m.search(/:\s|\s—\s/),head=i>0?m.slice(0,i):'',tail=i>0?m.slice(i).replace(/^(:\s|\s—\s)/,''):m;
  let k=kind(tail);if(!k&&!head)return m;if(!k)return m;
  if(k!=='auth'&&k!=='big'&&k!=='nf'&&!online())k='net';
  try{if(window.logErr)logErr('toast',m,'')}catch(e){}
  const h=T(MSG[k]);return head&&!kind(head)?head+' — '+h:h}
/* toast — umumiy qobiq ichidagi funksiya (global emas): shu bogʻlanishning oʻzi almashtiriladi, barcha modullar yangisini chaqiradi */
const _toast=toast;
toast=function(m){const a=Array.prototype.slice.call(arguments);a[0]=human(m);return _toast.apply(this,a)};
const TR={'Oflayn ishlayapti — maʼlumotlar telefonda saqlanadi':['Работает офлайн — данные сохраняются на телефоне','Working offline — your data is saved on the phone'],
 'Internet qaytdi':['Интернет снова есть','Back online'],
 'Internet yoʻq — ish telefonda saqlandi, internet qaytganda davom etadi':['Нет интернета — всё сохранено на телефоне, продолжим, когда интернет появится','No internet — your work is saved on the phone and will continue when you are back online'],
 'Server hozir javob bermayapti — birozdan soʻng qayta urinib koʻring. Maʼlumotlaringiz telefonda saqlangan':['Сервер сейчас не отвечает — попробуйте чуть позже. Ваши данные сохранены на телефоне','The server is not responding right now — please try again shortly. Your data is saved on the phone'],
 'Internet juda sekin — javob kelmadi. Qayta urinib koʻring':['Интернет слишком медленный — ответа нет. Попробуйте ещё раз','The connection is too slow — no response. Please try again'],
 'Hisobni qayta ulash kerak — Sozlamalar → Hisob':['Нужно переподключить аккаунт — Настройки → Аккаунт','Please reconnect your account — Settings → Account'],
 'Kerakli maʼlumot serverda topilmadi — ilovani yangilab koʻring':['Нужные данные не найдены на сервере — обновите приложение','The data was not found on the server — please update the app'],
 'Fayl juda katta — kichikroq fayl tanlang':['Файл слишком большой — выберите файл поменьше','The file is too large — choose a smaller one'],
 'Juda koʻp soʻrov — bir daqiqadan soʻng qayta urinib koʻring':['Слишком много запросов — попробуйте через минуту','Too many requests — please try again in a minute'],
 'Kutilmagan xato yuz berdi — qayta urinib koʻring. Takrorlansa: Profil → Yordam':['Произошла непредвиденная ошибка — попробуйте ещё раз. Если повторится: Профиль → Помощь','Something unexpected went wrong — please try again. If it repeats: Profile → Help']};
try{for(const k in TR)I18.map.set(k,TR[k])}catch(e){}
window.__o91={human,kind,badge,online,say:m=>toast(m)};
})();
