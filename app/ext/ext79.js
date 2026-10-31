/* 10.3.2 · ext79: takliflar M4, D4, D5, D9, X1 (31.10.2026).
   M4  Baholash soʻrovi: 3 ta muvaffaqiyatli saqlashdan keyin, oʻrnatilganiga ≥ 2 kun boʻlsa, bosh ekranga qaytganda bir marta
       yumshoq soʻrov (Play’da baholash / keyinroq). 60 kunda bir martadan koʻp emas, jami 3 marta; «Baholash» bosilsa boshqa soʻralmaydi.
   D4  Daftar holat qatori: «● Tinglayapman 00:04 · oflayn», «Tayyorlanmoqda…», «Toʻxtatilmoqda…» — ekran oʻquvchi uchun aria-live.
   D5  Avtomatik «?» maslahatlari onboardingdan 3 kun oʻtgach chiqmaydi; Sozlamalar → Yordam: «Maslahatlarni qayta koʻrsatish».
   D9  Tebranish: saqlash va xato xabarlarida (Sozlamalar → Tebranish yoqiq boʻlsa).
   X1  Sozlamalar → Maxfiylik: «Maʼlumotlar qayerga boradi» — har funksiya qayerda ishlaydi va nima yuboriladi (koddan tekshirilgan). */
(function(){
const safe=f=>{try{return f()}catch(e){}};
const T=s=>{try{return t18(s)}catch(e){return s}};
const DAY=864e5,now=()=>Date.now();
/* tarjimalar (ru, en) */
const TR={'Ovoza sizga yoqdimi?':['Вам нравится Ovoza?','Do you like Ovoza?'],
 'Google Play’da bir daqiqada baho qoldirsangiz, boshqalar ham Ovoza’ni topadi. Taklif yoki xato boʻlsa — Sozlamalar → Yordam orqali yozing.':['Оцените Ovoza в Google Play — это займёт минуту и поможет другим найти приложение. Предложения и ошибки — через Настройки → Помощь.','Rate Ovoza on Google Play — it takes a minute and helps others find it. Ideas or bugs — write via Settings → Help.'],
 'Baholash':['Оценить','Rate'],'Keyinroq':['Позже','Later'],'Tinglayapman':['Слушаю','Listening'],'Toʻxtatilmoqda…':['Останавливаю…','Stopping…'],
 'Maslahatlar har boʻlimda yana bir marta koʻrsatiladi':['Подсказки снова покажутся в каждом разделе','Tips will show again once in each section'],
 'Maʼlumotlar qayerga boradi':['Куда уходят данные','Where your data goes'],'Har funksiya: telefonda yoki serverda, nima yuboriladi':['Каждая функция: на телефоне или на сервере, что отправляется','Each feature: on the phone or on a server, what is sent'],
 'Maslahatlarni qayta koʻrsatish':['Показать подсказки снова','Show tips again'],'«?» koʻrsatmalari har boʻlimda yana bir marta chiqadi':['Подсказки «?» снова появятся в каждом разделе','The «?» hints will appear again in each section'],
 'Funksiya':['Функция','Feature'],'Qayerda':['Где','Where'],'Nima yuboriladi':['Что отправляется','What is sent'],'Maxfiylik siyosati':['Политика конфиденциальности','Privacy policy'],'Yopish':['Закрыть','Close'],
 'Oflayn diktovka (Vosk)':['Офлайн-диктовка (Vosk)','Offline dictation (Vosk)'],'Telefonda':['На телефоне','On the phone'],'Hech narsa yuborilmaydi':['Ничего не отправляется','Nothing is sent'],
 'Onlayn diktovka':['Онлайн-диктовка','Online dictation'],'Android nutq xizmati (Google)':['Речевой сервис Android (Google)','Android speech service (Google)'],'Ovoz — faqat yozish paytida':['Голос — только во время записи','Voice — only while recording'],
 'Diktovkani serverda aniqlashtirish':['Уточнение диктовки на сервере','Server-side dictation refinement'],'Diktovka yozuvi (MP3) — faqat siz bosganda':['Запись диктовки (MP3) — только по вашему нажатию','Dictation recording (MP3) — only when you tap'],
 'Onlayn ovozli oʻqish':['Онлайн-чтение вслух','Online read-aloud'],'Oʻqilayotgan matn boʻlaklari. Oflayn ovozni tanlasangiz — yuborilmaydi':['Фрагменты читаемого текста. С офлайн-голосом — не отправляются','Chunks of the text being read. With the offline voice — nothing is sent'],
 'Oflayn oʻzbekcha ovoz va tarjima':['Офлайн узбекский голос и перевод','Offline Uzbek voice and translation'],'Hech narsa yuborilmaydi (model bir marta yuklab olinadi)':['Ничего не отправляется (модель скачивается один раз)','Nothing is sent (the model is downloaded once)'],
 'AI yordamchi (Claude)':['AI-помощник (Claude)','AI assistant (Claude)'],'Siz tanlagan matn — faqat oʻz kalitingiz bilan':['Выбранный вами текст — только с вашим ключом','Text you select — only with your own key'],
 'DjVu → PDF aylantirish':['Конвертация DjVu → PDF','DjVu → PDF conversion'],'Siz tanlagan fayl — aylantirib qaytariladi':['Выбранный файл — конвертируется и возвращается','The file you choose — converted and returned'],
 'Modellar, OCR tillari':['Модели, языки OCR','Models, OCR languages'],'ovoza.cloud, Hugging Face, GitHub, alphacephei.com':['ovoza.cloud, Hugging Face, GitHub, alphacephei.com','ovoza.cloud, Hugging Face, GitHub, alphacephei.com'],'Faqat yuklab olish soʻrovi':['Только запрос на скачивание','Only a download request'],
 'Matn kirillga oʻgirildi':['Текст переведён в кириллицу','Text converted to Cyrillic'],'Matn lotinga oʻgirildi':['Текст переведён в латиницу','Text converted to Latin'],'Matnni kirillga oʻgirish':['Перевести текст в кириллицу','Convert text to Cyrillic'],'Matnni lotinga oʻgirish':['Перевести текст в латиницу','Convert text to Latin'],'Lotinga oʻgirish hozircha mavjud emas':['Перевод в латиницу пока недоступен','Latin conversion is not available yet'],
 'Soʻz, ibora yoki gap':['Слово, фраза или предложение','Word, phrase or sentence'],
 'Hisob va Premium':['Аккаунт и Premium','Account and Premium'],'Hisob maʼlumotlari; 13 yoshgacha — shaxsiy maʼlumot yuborilmaydi':['Данные аккаунта; до 13 лет личные данные не отправляются','Account data; under 13 — no personal data is sent']};
try{for(const k in TR)if(!I18.map.has(k))I18.map.set(k,TR[k])}catch(e){}
/* ---------- D9 + M4 hisoblagich: toast orqali ---------- */
const OKRE=/saqlandi|saqlanadi|qoʻshildi|tiklandi|yuklab olindi/i,ERRRE=/xato|topilmadi|boʻlmaydi|ishlamadi|muvaffaqiyatsiz|yoʻq —|ruxsat yoʻq/i;
try{const _toast=toast;toast=function(m){const s=String(m||'');
    safe(()=>{if(OKRE.test(s)){vib(15);if(/saqlandi/i.test(s))okSave()}else if(ERRRE.test(s))vib(45)});
    return _toast.apply(this,arguments)}}catch(e){}
/* ---------- M4 ---------- */
const R=()=>LS.get('rate78',{n:0,asked:0,last:0,done:false});
function okSave(){const r=R();r.n=(r.n||0)+1;LS.set('rate78',r)}
function joinedDays(){try{const j=(LS.get('profile',{})||{}).joined;if(!j)return 0;return Math.floor((now()-new Date(j).getTime())/DAY)}catch(e){return 0}}
function channel(){try{return N.appChannel?String(N.appChannel()):'side'}catch(e){return 'side'}}
function due(){const r=R();if(r.done||(r.asked||0)>=3||(r.n||0)<3)return false;
  if(r.last&&now()-r.last<60*DAY)return false;
  if(LS.get('rate78Force',false))return true;
  return channel()==='play'&&joinedDays()>=2}
function busy(){return !!document.querySelector('.pksh.on,#onb.on,#tipC.on')||!!(typeof state!=='undefined'&&state!=='idle')}
let asking=false;
function maybeAsk(){if(asking||!due()||busy())return;const tk=window.__o77&&__o77.topScreen?__o77.topScreen():'';if(tk&&tk!=='hub'&&tk!=='main')return;
  asking=true;const r=R();r.asked=(r.asked||0)+1;r.last=now();LS.set('rate78',r);
  askSheet(T('Ovoza sizga yoqdimi?'),T('Google Play’da bir daqiqada baho qoldirsangiz, boshqalar ham Ovoza’ni topadi. Taklif yoki xato boʻlsa — Sozlamalar → Yordam orqali yozing.'),{ok:'Baholash',cancel:'Keyinroq'})
    .then(y=>{asking=false;if(!y)return;const q=R();q.done=true;LS.set('rate78',q);try{N.openPlay&&N.openPlay()}catch(e){}}).catch(()=>{asking=false})}
setInterval(()=>{if(!document.hidden)safe(maybeAsk)},4000);
/* ---------- D4 ---------- */
safe(()=>{const l=$('srcLbl');if(l){l.setAttribute('aria-live','polite');l.setAttribute('role','status')}});
try{const _label=label;label=function(){const r=_label.apply(this,arguments);safe(()=>{const l=$('srcLbl');if(!l)return;
    if(state==='listening'&&!l.querySelector('.sr79')){const t=l.textContent;l.innerHTML='<span class="sr79">'+esc(T('Tinglayapman'))+' </span><span aria-hidden="true">● </span>'+esc(t)}
    else if(mic&&mic.classList.contains('stopping76'))l.textContent=T('Toʻxtatilmoqda…')});return r}}catch(e){}
/* ---------- D5 ---------- */
const TIPK=['hub','kt','lib','main','qd','pf'];
function tipsMute(){const t=LS.get('tips',{});let ch=false;TIPK.forEach(k=>{if(!t[k]){t[k]=now();ch=true}});if(ch)LS.set('tips',t)}
safe(()=>{const o=LS.get('onb',null);let ts=0;if(o&&typeof o==='object')ts=+(o.t||o.at||o.done||0);else if(typeof o==='number')ts=o;
  if(!(ts>1e12))ts=0;
  if(!ts){ts=LS.get('onb79',0)||now();LS.set('onb79',ts)}
  if(o&&!LS.get('tipsKeep',false)&&now()-ts>3*DAY)tipsMute()});
function tipsReset(){LS.set('tips',{});LS.set('tipsKeep',true);LS.set('onb79',now());toast(T('Maslahatlar har boʻlimda yana bir marta koʻrsatiladi'))}
/* ---------- X1 ---------- */
const FLOW=[
 ['Oflayn diktovka (Vosk)','Telefonda','Hech narsa yuborilmaydi'],
 ['Onlayn diktovka','Android nutq xizmati (Google)','Ovoz — faqat yozish paytida'],
 ['Diktovkani serverda aniqlashtirish','ovoza.cloud','Diktovka yozuvi (MP3) — faqat siz bosganda'],
 ['Onlayn ovozli oʻqish','lex.uz','Oʻqilayotgan matn boʻlaklari. Oflayn ovozni tanlasangiz — yuborilmaydi'],
 ['Oflayn oʻzbekcha ovoz va tarjima','Telefonda','Hech narsa yuborilmaydi (model bir marta yuklab olinadi)'],
 ['AI yordamchi (Claude)','api.anthropic.com','Siz tanlagan matn — faqat oʻz kalitingiz bilan'],
 ['DjVu → PDF aylantirish','ovoza.cloud','Siz tanlagan fayl — aylantirib qaytariladi'],
 ['Modellar, OCR tillari','ovoza.cloud, Hugging Face, GitHub, alphacephei.com','Faqat yuklab olish soʻrovi'],
 ['Hisob va Premium','ovoza.cloud','Hisob maʼlumotlari; 13 yoshgacha — shaxsiy maʼlumot yuborilmaydi']];
function flowOpen(){const rows=FLOW.map(f=>'<tr><th scope="row">'+esc(T(f[0]))+'</th><td>'+esc(T(f[1]))+'</td><td>'+esc(T(f[2]))+'</td></tr>').join('');
  askSheet(T('Maʼlumotlar qayerga boradi'),'',{ok:'Maxfiylik siyosati',cancel:'Yopish'}).then(y=>{if(y)safe(()=>N.openUrl('https://ovoza.cloud/privacy'))});
  setTimeout(()=>{const sh=document.querySelector('#askSheet .pkb');if(!sh)return;
    const m=sh.querySelector('h4');const d=document.createElement('div');d.className='flow79';
    d.innerHTML='<table><thead><tr><th>'+esc(T('Funksiya'))+'</th><th>'+esc(T('Qayerda'))+'</th><th>'+esc(T('Nima yuboriladi'))+'</th></tr></thead><tbody>'+rows+'</tbody></table>';
    if(m&&m.parentNode)m.parentNode.insertBefore(d,m.nextSibling);else sh.appendChild(d);safe(()=>i18Tree(d))},30)}
/* ---------- Sozlamalarga qatorlar ---------- */
function rowHtml(id,ic,t,s){return '<button type="button" class="row1" id="'+id+'"><span class="ri" aria-hidden="true">'+ic+'</span><b>'+esc(T(t))+'<small>'+esc(T(s))+'</small></b><span class="chev" aria-hidden="true">›</span></button>'}
function settingsRows(){const p=$('stg_priv');if(p&&!$('flow79')){p.insertAdjacentHTML('beforeend',rowHtml('flow79','🛡️','Maʼlumotlar qayerga boradi','Har funksiya: telefonda yoki serverda, nima yuboriladi'));$('flow79').onclick=flowOpen}
  const h=$('stg_help');if(h&&!$('tips79')){h.insertAdjacentHTML('beforeend',rowHtml('tips79','💡','Maslahatlarni qayta koʻrsatish','«?» koʻrsatmalari har boʻlimda yana bir marta chiqadi'));$('tips79').onclick=tipsReset}}
try{new MutationObserver(()=>{if($('stg_priv')||$('stg_help'))settingsRows()}).observe(document.body,{childList:true,subtree:true})}catch(e){}

/* ---------- N5: Daftar matnini kirill ↔ lotin oʻgirish (oʻzbekcha oynada) ---------- */
function scriptOf(t){const c=(t.match(/[Ѐ-ӿ]/g)||[]).length,l=(t.match(/[A-Za-z]/g)||[]).length;return c>l?'c':'l'}
function convText(){const ta=$('text');if(!ta)return;const o=ta.value;if(!o.trim())return;
  let r=o;if(scriptOf(o)==='c'){const U=window.__o51&&__o51.uzLat;if(!U){toast(T('Lotinga oʻgirish hozircha mavjud emas'));return}r=U(o)}else{const C=window.__o78&&__o78.cyr;if(!C)return;r=C(o)}
  if(r===o)return;ta.value=r;ta.dispatchEvent(new Event('input'));vib(12);
  toast(scriptOf(r)==='c'?T('Matn kirillga oʻgirildi'):T('Matn lotinga oʻgirildi'),T('Qaytarish'),()=>{ta.value=o;ta.dispatchEvent(new Event('input'))});paintConv()}
function paintConv(){const p=$('srcPane'),ta=$('text');if(!p||!ta)return;let b=$('conv79');
  if(!b){b=document.createElement('button');b.id='conv79';b.type='button';b.className='conv79 noi18n';b.onclick=convText;p.appendChild(b)}
  const uz=typeof cur==='undefined'||cur==='uz',has=/[A-Za-zЀ-ӿ]{3}/.test(ta.value);
  /* DOM faqat oʻzgarganda yangilanadi — aks holda har 1,5 s da body kuzatuvchilari (onBodyChange) behuda ishga tushadi */
  const hid=!(uz&&has&&state==='idle');if(b.hidden!==hid)b.hidden=hid;const toC=scriptOf(ta.value)!=='c',txt=toC?'Lotin → Кирилл':'Кирилл → Lotin';
  if(b.textContent!==txt){b.textContent=txt;b.setAttribute('aria-label',T(toC?'Matnni kirillga oʻgirish':'Matnni lotinga oʻgirish'))}}
safe(()=>{const ta=$('text');if(ta)ta.addEventListener('input',()=>setTimeout(paintConv,0))});
setInterval(()=>{if(!document.hidden)safe(paintConv)},1500);setTimeout(()=>safe(paintConv),800);

/* Telefon sinovi: Lugʻat qidiruv maydonidagi uzun yozuv tor ekranda kesilardi — qisqaroq */
safe(()=>{const q=$('q');if(q&&/^Qidirish: soʻz, ibora/.test(q.getAttribute('placeholder')||''))q.setAttribute('placeholder','Soʻz, ibora yoki gap')});
window.__o79={convText,paintConv,due,maybeAsk,R,okSave,FLOW,flowOpen,tipsMute,tipsReset};
})();
