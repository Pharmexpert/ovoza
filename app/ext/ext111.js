/* ===================== 11.12 · ext111: nutqni tanish sifati — sozlamalar =====================
   Akmal (21.11.2026): «inglizcha diktovkada xato juda koʻp, oʻzbek va rus tillarida ham aniqlik past».
   Topilgan sabablar va choralar (Java: MainActivity.choose / makeSr):
   1) Samsung va boshqa telefonlarda standart tanish xizmati Google emas — oʻzbek tilini bilmaydi, xato beradi va ilova jimgina
      kichik oflayn modelga (Vosk small, ≈ 40 MB) oʻtib ketadi. Endi Google xizmati aniq tanlanadi (oʻrnatilgan boʻlsa).
   2) Internet yoʻq paytda — avval telefon ichidagi Google tanish (Android 12+, til paketi oʻrnatilgan boʻlsa), soʻng Vosk.
   3) Inglizcha uchun kengaytirilgan Vosk modeli (128 MB) — kichik modelga nisbatan xatolar ancha kam.
   Sozlamalar → Diktovka: «Nutqni tanish» (dvigatel va xizmat), «Telefon ichidagi til paketlari», «Kengaytirilgan inglizcha model». */
(function(){
const T=s=>{try{return t18(s)}catch(e){return s}};
const S=f=>{try{return f()}catch(e){return null}};
const E=s=>{try{return esc(s)}catch(e){return String(s)}};
const ok=()=>typeof N!=='undefined'&&!!N.asrInfo;
const info=()=>S(()=>JSON.parse(N.asrInfo()||'{}'))||{};
const ENG=[['auto','Avto (tavsiya etiladi)','Internet boʻlsa — Google, boʻlmasa — telefon ichidagi Google, soʻng oflayn model'],
 ['google','Google (onlayn)','Eng aniq; internet kerak'],['device','Telefon ichida (Google, internetsiz)','Android 12+; til paketi oʻrnatilgan boʻlishi kerak'],['vosk','Oflayn model (Ovoza)','Har doim internetsiz; telefon ichida ishlaydi']];
function label(){const I=info(),e=ENG.find(x=>x[0]===(I.engine||'auto'))||ENG[0];const sv=(I.services||[]).find(x=>x.id===I.active);return T(e[1])+(sv?' · '+sv.label:'')}
function engSheet(){const I=info();pickSheet(T('Nutqni tanish'),ENG.filter(x=>x[0]!=='device'||I.device).map(([k,t,d])=>[k,(k===(I.engine||'auto')?'✓ ':'')+T(t),T(d)]).concat([['svc',T('Tanish xizmati')+'…',T('Telefondagi xizmatlar: Google, Samsung va boshqalar')]]),null,k=>{
  if(k==='svc'){svcSheet();return}S(()=>N.asrSet('engine',k));paint();toast(T('Saqlandi — keyingi diktovkadan qoʻllanadi'))})}
function svcSheet(){const I=info(),L=I.services||[];if(!L.length){toast(T('Telefonda tanish xizmati topilmadi'));return}
  pickSheet(T('Tanish xizmati'),[['',(I.svc?'':'✓ ')+T('Avto (Google boʻlsa — Google)'),'']].concat(L.map(x=>[x.id,(x.id===I.svc?'✓ ':'')+x.label,x.pkg])),null,k=>{S(()=>N.asrSet('svc',k));paint()})}
function packSheet(){if(!N.asrDeviceDownload){toast(T('Ilovaning yangi versiyasi kerak'));return}
  pickSheet(T('Telefon ichidagi til paketlari'),[['uz','Oʻzbekcha',''],['ru','Русский',''],['en','English','']],null,k=>{const r=S(()=>N.asrDeviceDownload(k));toast(T(r?'Yuklab olish soʻraldi — tizim oynasida tasdiqlang':'Bu telefon Android 13+ talab qiladi yoki telefon ichida tanish yoʻq'))})}
async function bigToggle(b){const I=info(),on=!I.enBig;
  if(on){const y=await askSheet(T('Kengaytirilgan inglizcha model'),T('128 MB yuklab olinadi (Wi-Fi tavsiya etiladi). Inglizcha diktovka internetsiz ham ancha aniq boʻladi.'),{ok:T('Yuklab olish')});if(!y)return}
  S(()=>N.asrSet('enBig',on?'1':'0'));S(()=>N.deleteModel('en'));if(on)S(()=>N.download('en'));
  b.setAttribute('aria-checked',String(on));const g=b.querySelector('.tgl');if(g)g.classList.toggle('on',on);toast(T(on?'Yuklab olinmoqda…':'Kichik modelga qaytildi — kerak boʻlsa qayta yuklab oling'))}
function paint(){const r=document.getElementById('asr111');if(r){const s=r.querySelector('small');if(s)s.textContent=label()}}
function rows(){if(!ok()||document.getElementById('asr111'))return;
  const anchor=document.getElementById('sdPk99')||document.getElementById('sdTerm88')||document.getElementById('sdPun');let host=anchor?null:document.getElementById('stg_voice');if(!anchor&&!host)return;
  const I=info();const d=document.createElement('div');
  d.innerHTML='<button type="button" class="row1" id="asr111"><span class="ri" aria-hidden="true">'+S(()=>svg('mic'))+'</span><b>'+E(T('Nutqni tanish'))+'<small></small></b><span class="chev" aria-hidden="true">›</span></button>'+
   (I.device&&I.sdk>=33?'<button type="button" class="row1" id="asrPk111"><span class="ri" aria-hidden="true">'+S(()=>svg('download'))+'</span><b>'+E(T('Telefon ichidagi til paketlari'))+'<small>'+E(T('Internetsiz aniq tanish uchun (Google)'))+'</small></b><span class="chev" aria-hidden="true">›</span></button>':'')+
   '<button type="button" class="row1" id="asrBig111" role="switch" aria-checked="'+(!!I.enBig)+'"><span class="ri" aria-hidden="true">'+S(()=>svg('globe'))+'</span><b>'+E(T('Kengaytirilgan inglizcha model'))+'<small>'+E(T('128 MB · internetsiz inglizcha diktovka aniqroq'))+'</small></b><span class="tgl'+(I.enBig?' on':'')+'" aria-hidden="true"></span></button>';
  const els=[...d.children];if(anchor){let a=anchor;els.forEach(x=>{a.after(x);a=x})}else els.forEach(x=>host.appendChild(x));
  document.getElementById('asr111').onclick=engSheet;const pk=document.getElementById('asrPk111');if(pk)pk.onclick=packSheet;
  const bg=document.getElementById('asrBig111');bg.onclick=()=>bigToggle(bg);paint();S(()=>i18Tree(bg.parentNode))}
S(()=>new MutationObserver(()=>{if(!document.getElementById('asr111')&&(document.getElementById('sdPk99')||document.getElementById('sdPun')||document.getElementById('stg_voice')))S(rows)}).observe(document.body,{childList:true,subtree:true}));
const TR={'Nutqni tanish':['Распознавание речи','Speech recognition'],'Avto (tavsiya etiladi)':['Авто (рекомендуется)','Auto (recommended)'],
 'Internet boʻlsa — Google, boʻlmasa — telefon ichidagi Google, soʻng oflayn model':['С интернетом — Google, без него — Google на устройстве, затем офлайн-модель','Online — Google; offline — Google on device, then the offline model'],
 'Google (onlayn)':['Google (онлайн)','Google (online)'],'Eng aniq; internet kerak':['Самое точное; нужен интернет','Most accurate; needs internet'],'Telefon ichida (Google, internetsiz)':['На устройстве (Google, без интернета)','On device (Google, offline)'],
 'Android 12+; til paketi oʻrnatilgan boʻlishi kerak':['Android 12+; нужен установленный языковой пакет','Android 12+; the language pack must be installed'],'Oflayn model (Vosk)':['Офлайн-модель (Vosk)','Offline model (Vosk)'],
 'Har doim internetsiz; aniqligi pastroq':['Всегда без интернета; точность ниже','Always offline; lower accuracy'],'Har doim internetsiz; telefon ichida ishlaydi':['Всегда без интернета; работает на телефоне','Always offline; runs on the phone'],'Oflayn model (Ovoza)':['Офлайн-модель (Ovoza)','Offline model (Ovoza)'],'Tanish xizmati':['Служба распознавания','Recognition service'],
 'Telefondagi xizmatlar: Google, Samsung va boshqalar':['Службы на телефоне: Google, Samsung и другие','Services on the phone: Google, Samsung and others'],'Avto (Google boʻlsa — Google)':['Авто (Google, если есть)','Auto (Google if available)'],
 'Telefonda tanish xizmati topilmadi':['На телефоне нет службы распознавания','No recognition service on this phone'],'Saqlandi — keyingi diktovkadan qoʻllanadi':['Сохранено — применится со следующей диктовки','Saved — applies from the next dictation'],
 'Telefon ichidagi til paketlari':['Языковые пакеты на устройстве','On-device language packs'],'Internetsiz aniq tanish uchun (Google)':['Для точного распознавания без интернета (Google)','For accurate offline recognition (Google)'],
 'Yuklab olish soʻraldi — tizim oynasida tasdiqlang':['Загрузка запрошена — подтвердите в системном окне','Download requested — confirm in the system dialog'],'Bu telefon Android 13+ talab qiladi yoki telefon ichida tanish yoʻq':['Нужен Android 13+ или на телефоне нет распознавания на устройстве','Requires Android 13+, or on-device recognition is unavailable'],
 'Kengaytirilgan inglizcha model':['Расширенная английская модель','Extended English model'],'128 MB · internetsiz inglizcha diktovka aniqroq':['128 МБ · английская диктовка без интернета точнее','128 MB · more accurate offline English dictation'],
 '128 MB yuklab olinadi (Wi-Fi tavsiya etiladi). Inglizcha diktovka internetsiz ham ancha aniq boʻladi.':['Будет загружено 128 МБ (лучше по Wi-Fi). Английская диктовка без интернета станет заметно точнее.','128 MB will be downloaded (Wi-Fi recommended). Offline English dictation becomes much more accurate.'],
 'Yuklab olish':['Загрузить','Download'],'Yuklab olinmoqda…':['Загрузка…','Downloading…'],'Kichik modelga qaytildi — kerak boʻlsa qayta yuklab oling':['Возврат к малой модели — при необходимости загрузите её снова','Back to the small model — download it again if needed']};
try{for(const k in TR)if(!I18.map.has(k))I18.map.set(k,TR[k])}catch(e){}
window.__o111={engSheet,svcSheet,label,info};
})();
