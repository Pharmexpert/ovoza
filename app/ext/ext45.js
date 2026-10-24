/* ===================== v8.8 · ext45: Ovoza Premium — Google Play obunasi, bepul kirish kodi, masofaviy sozlamalar ===================== */
(function(){
const T=s=>{try{return t18(s)}catch(e){return s}};
const VER=(()=>{try{return N.appVersion()||'8.8'}catch(e){return '8.8'}})(); /* 10.1.4: haqiqiy versiya (avval qattiq '8.8' edi) */
/* Premium imkoniyatlar (panel /config orqali oʻzgartiradi). Qulflangan qaydni OCHISH va qulfni OLISH har doim bepul. */
const DEF_PRO=['audiobook','docaudio','scan','pdf','lock','onlinetts'];
const FEAT={audiobook:'Kitobdan audiokitob (MP3)',docaudio:'Hujjatdan audio (MP3)',scan:'Hujjat skaneri',pdf:'Qaydni PDF ga saqlash',lock:'Qaydlarni qulflash',onlinetts:'Microsoft Azure neyron ovozi (onlayn)'};
let CFG={},PRICES=[],STATE={on:false},busy=0;
const has=()=>!!(window.Native&&N.proState);
function readState(){try{if(has())STATE=JSON.parse(N.proState()||'{}')}catch(e){}return STATE}
function readCfg(){try{const c=has()&&N.proConfig&&N.proConfig();if(c)CFG=JSON.parse(c)||{}}catch(e){}}
function proList(){return Array.isArray(CFG.premium)?CFG.premium:DEF_PRO}
function isPro(){return !!readState().on}
/* imkoniyatga kirish: ruxsat boʻlsa true; aks holda obuna oynasi va false */
/* obuna talabi bosh admin panelda yoqilmaguncha oʻchiq (CFG.paywall) — hamma imkoniyat bepul */
function payOn(){return CFG.paywall===true}
function gate(f){if(!has()||!payOn())return true;if(!proList().includes(f)||isPro())return true;paywall(f);return false}

/* ---------- obuna oynasi ---------- */
const PER={P1M:'oyiga',P3M:'3 oyga',P1Y:'yiliga',P1W:'haftasiga'};
const PNAME={monthly:'1 oy',quarterly:'3 oy',yearly:'1 yil'};
function perTxt(p){return T(PER[p]||p||'')}
function trialTxt(p){const m=/P(\d+)([DWM])/.exec(p||'');if(!m)return '';return T('Bepul sinov')+': '+m[1]+' '+T(m[2]==='D'?'kun':m[2]==='W'?'hafta':'oy')}
function plans(){const order=['monthly','quarterly','yearly'];const by={};PRICES.forEach(p=>{if(!by[p.plan]||p.offer)by[p.plan]=p});return order.filter(k=>by[k]).map(k=>by[k])}
function saving(){const m=PRICES.find(p=>p.plan==='monthly'),y=PRICES.find(p=>p.plan==='yearly');if(!m||!y||!m.micros)return 0;return Math.round((1-y.micros/(m.micros*12))*100)}
let SEL='yearly';
function paywall(f){ensure();const P=$('pwM');P.hidden=false;document.body.classList.add('pwopen');render(f);try{N.proRestore&&N.proRestore()}catch(e){}setTimeout(()=>{const b=$('pwBuy');b&&b.focus()},60)}
function close(){const P=$('pwM');if(P)P.hidden=true;document.body.classList.remove('pwopen')}
function ensure(){if($('pwM'))return;const d=document.createElement('div');d.id='pwM';d.className='pwm';d.hidden=true;d.setAttribute('role','dialog');d.setAttribute('aria-modal','true');d.setAttribute('aria-labelledby','pwH');
  d.innerHTML='<div class="pwb"><button class="ib pwx" id="pwX" aria-label="'+T('Yopish')+'">✕</button><div id="pwC"></div></div>';document.body.appendChild(d);
  $('pwX').onclick=close;d.onclick=e=>{if(e.target===d)close()}}
function render(f){const C=$('pwC');if(!C)return;const st=readState(),pl=plans(),sv=saving();
  if(st.on){C.innerHTML='<div class="pwhd"><span class="pwlogo" aria-hidden="true">★</span><h3 id="pwH">'+T('Ovoza Premium faol')+'</h3><p class="muted">'+(st.src==='play'?T('Google Play obunasi'):T('Bepul kirish kodi')+(st.label?' · '+esc(st.label):'')+(st.until?' · '+T('muddati')+': '+new Date(st.until).toLocaleDateString():' · '+T('muddatsiz')))+'</p></div>'+
    '<div class="rowb wrap">'+(st.src==='play'?'<button class="tb" id="pwMan">'+T('Obunani boshqarish')+'</button>':'')+'<button class="tb pri" id="pwOk">'+T('Yaxshi')+'</button></div>';
    if($('pwMan'))$('pwMan').onclick=()=>{try{N.proManage()}catch(e){}};$('pwOk').onclick=close;i18Tree(C);return}
  C.innerHTML='<div class="pwhd"><span class="pwlogo" aria-hidden="true">★</span><h3 id="pwH">Ovoza Premium</h3>'+(f&&FEAT[f]?'<p class="pwwhy">«'+T(FEAT[f])+'» — '+T('Premium imkoniyat')+'</p>':'')+'</div>'+
   '<ul class="pwf">'+proList().filter(k=>FEAT[k]).map(k=>'<li>'+T(FEAT[k])+'</li>').join('')+'<li>'+T('Diktovka, tarjima, lugʻat va qaydlar — bepul qoladi')+'</li></ul>'+
   (pl.length?'<div class="pwp" role="radiogroup" aria-label="'+T('Obuna muddati')+'">'+pl.map(p=>'<button role="radio" aria-checked="'+(p.plan===SEL)+'" data-p="'+p.plan+'" class="pwo"><b>'+T(PNAME[p.plan]||p.plan)+'</b><span class="noi18n">'+esc(p.price)+'</span><small>'+perTxt(p.period)+(p.trial?' · '+trialTxt(p.trial):'')+'</small>'+(p.plan==='yearly'&&sv>0?'<i>−'+sv+'%</i>':'')+'</button>').join('')+'</div>'
     :'<p class="muted pwld" id="pwLd">'+(has()?T('Narxlar Google Play’dan yuklanmoqda…'):T('Obuna faqat Google Play’dan oʻrnatilgan ilovada ishlaydi'))+'</p>')+
   '<button class="tb pri pwbuy" id="pwBuy"'+(pl.length?'':' disabled')+'>'+T('Obuna boʻlish')+'</button>'+
   '<p class="pwlegal">'+T('Toʻlov Google Play hisobingizdan olinadi. Obuna har davr oxirida avtomatik yangilanadi; Google Play → Toʻlovlar va obunalar boʻlimida istalgan vaqtda bekor qilishingiz mumkin. Bekor qilinsa, toʻlangan davr oxirigacha Premium ishlaydi.')+'</p>'+
   '<div class="rowb wrap pwlinks"><button class="lnk" id="pwRe">'+T('Xaridlarni tiklash')+'</button><button class="lnk" id="pwCode">'+T('Kirish kodim bor')+'</button><button class="lnk" id="pwTerms">'+T('Shartlar va maxfiylik')+'</button></div>';
  C.querySelectorAll('.pwo').forEach(b=>b.onclick=()=>{SEL=b.dataset.p;C.querySelectorAll('.pwo').forEach(x=>x.setAttribute('aria-checked',String(x===b)))});
  $('pwBuy').onclick=()=>{if(busy)return;busy=1;setTimeout(()=>busy=0,2500);try{N.proBuy(SEL)}catch(e){toast(T('Obunani boshlab boʻlmadi'))}};
  $('pwRe').onclick=()=>{try{N.proRestore();toast(T('Tekshirilmoqda…'))}catch(e){}};
  $('pwCode').onclick=codeSheet;$('pwTerms').onclick=()=>{close();try{const b=document.querySelector('[data-k="privacy"],#abPriv');if(b)b.click();else N.openUrl&&N.openUrl(CFG.terms||'https://ovoza.cloud/terms')}catch(e){}};
  i18Tree(C)}
function codeSheet(){window.__o34.inSheet(T('Bepul kirish kodi'),'',T('Masalan: OVZ-7K2P-9QXA'),false,T('Faollashtirish')).then(v=>{if(!v)return;const c=v.trim().toUpperCase();if(!/^[A-Z0-9-]{6,24}$/.test(c)){toast(T('Kod notoʻgʻri koʻrinishda'));return}try{N.proRedeem(c);toast(T('Tekshirilmoqda…'))}catch(e){}})}

/* ---------- native javoblar ---------- */
const ERR={2:'Internet yoʻq yoki Google Play javob bermadi',3:'Bu qurilmada Google Play toʻlovi mavjud emas',4:'Obuna hali Play Console’da faollashtirilmagan',7:'Bu obuna allaqachon faol',6:'Google Play xatosi — keyinroq urinib koʻring'};
setTimeout(()=>{if(!window.App)return;window.App.onPro=(k,j)=>{let o={};try{o=JSON.parse(j||'{}')}catch(e){}
  if(k==='products'){PRICES=o.items||[];if($('pwM')&&!$('pwM').hidden)render()}
  else if(k==='state'){STATE=o;if($('pwM')&&!$('pwM').hidden)render();secRefresh();if(o.on&&window.__proWas===false)toast('★ '+T('Ovoza Premium faollashdi'));window.__proWas=!!o.on}
  else if(k==='cancel')toast(T('Toʻlov bekor qilindi'));
  else if(k==='pending')toast(T('Toʻlov kutilmoqda — tasdiqlangach Premium ochiladi'));
  else if(k==='code'){if(o.ok)toast('★ '+T('Kod qabul qilindi'));else toast(T(o.err==='used'?'Bu kod boshqa qurilmada ishlatilgan':o.err==='expired'?'Kod muddati tugagan':o.err==='net'?'Server bilan bogʻlanib boʻlmadi':'Kod topilmadi'))}
  else if(k==='config'){CFG=o||{};notice()}
  else if(k==='err'){const m=ERR[o.code];if(o.where!=='setup'||m)toast(T(m||'Toʻlov xizmatida xato')+(o.code!=null&&!m?' ('+o.code+')':''))}}},150);

/* ---------- masofaviy eʼlon va majburiy yangilanish ---------- */
function notice(){try{const L=(typeof uiLang!=='undefined'&&uiLang)||'uz';
  if(CFG.min&&cmpVer(VER,CFG.min)<0&&!LS.get('minAsk'+CFG.min,0)){LS.set('minAsk'+CFG.min,1);toast(T('Yangi versiya chiqdi — yangilang'),T('Yangilash'),()=>{try{N.openUrl('https://play.google.com/store/apps/details?id=uz.ovoza')}catch(e){}})}
  const n=CFG.notice;if(n&&n.id&&!LS.get('ntc'+n.id,0)){const t=n[L]||n.uz||'';if(t){LS.set('ntc'+n.id,1);setTimeout(()=>toast(t),3000)}}}catch(e){}}
function cmpVer(a,b){const x=String(a).split(/[.-]/).map(n=>parseInt(n)||0),y=String(b).split(/[.-]/).map(n=>parseInt(n)||0);for(let i=0;i<Math.max(x.length,y.length);i++){if((x[i]||0)!==(y[i]||0))return (x[i]||0)-(y[i]||0)}return 0}

/* ---------- Profil → Sozlamalar: Premium boʻlimi ---------- */
function sec(){const s=readState();return '<div class="sec" id="proSec"><h4>★ Ovoza Premium</h4><p>'+(s.on?T('Faol')+' · '+(s.src==='play'?T('Google Play obunasi'):T('Kirish kodi')):T('Faol emas'))+'</p><div class="rowb wrap"><button class="tb'+(s.on?'':' pri')+'" id="proOpen">'+(s.on?T('Batafsil'):T('Imkoniyatlar va narxlar'))+'</button><button class="tb" id="proCode">'+T('Kirish kodim bor')+'</button></div></div>'}
function secBind(){if($('proOpen'))$('proOpen').onclick=()=>paywall();if($('proCode'))$('proCode').onclick=codeSheet}
function secRefresh(){const s=$('proSec');if(s){s.outerHTML=sec();secBind()}}
try{const _sr=setRender;setRender=function(){const r=_sr.apply(this,arguments);try{if(has()&&payOn()&&!$('proSec')){const k=document.querySelector('#set .sec');if(k){k.insertAdjacentHTML('beforebegin',sec());secBind()}}}catch(e){}return r}}catch(e){}

/* ---------- imkoniyatlarga darvoza ---------- */
try{const _dp=docPick;docPick=function(){if(!gate('docaudio'))return;return _dp.apply(this,arguments)}}catch(e){}
function wrapLater(){
  const S=window.__scan;if(S&&!S.__pro){S.__pro=1;const st=S.start,np=S.notePdf;S.start=function(){if(!gate('scan'))return;return st.apply(this,arguments)};S.notePdf=function(){if(!gate('pdf'))return;return np.apply(this,arguments)}}
  const L=window.__qdL;if(L&&!L.__pro){L.__pro=1;const tg=L.toggle;L.toggle=function(n){if(n&&!n.lock&&!gate('lock'))return;return tg.apply(this,arguments)}}}
setTimeout(wrapLater,300);
window.__pro={payOn,gate,isPro,paywall,state:readState,list:proList,cfg:()=>CFG,cmpVer,prices:()=>PRICES};
setTimeout(()=>{readCfg();readState();window.__proWas=!!STATE.on;try{if(has())N.proInit(VER)}catch(e){}},900);

const TR={'Aylantirish toʻxtatilsinmi?':['Остановить преобразование?','Stop the conversion?'],'Toʻxtatib, tayyor qismini saqlash':['Остановить и сохранить готовую часть','Stop and keep the finished part'],'Hozirgacha aylantirilgan gaplar MP3 boʻlib Audiolarga saqlanadi':['Уже преобразованные предложения сохранятся в MP3 в разделе «Аудио»','Sentences converted so far are saved as MP3 in Audio'],'Tayyor qism saqlanmaydi':['Готовая часть не сохранится','The finished part is not kept'],'Davom etsin':['Продолжить','Keep going'],'Hujjat juda katta: birinchi 300 000 gap olinadi':['Документ очень большой: берутся первые 300 000 предложений','The document is very large: the first 300,000 sentences are used'],'Microsoft Azure neyron ovozi (onlayn)':['Нейронный голос Microsoft Azure (онлайн)','Microsoft Azure neural voice (online)'],'ruscha va inglizcha onlayn ovoz — Premium':['русский и английский онлайн-голос — Premium','Russian and English online voice is Premium'],'Onlayn ovoz yoqildi':['Онлайн-голос включён','Online voice on'],'Kitobdan audiokitob (MP3)':['Аудиокнига из книги (MP3)','Audiobook from a book (MP3)'],'Hujjatdan audio (MP3)':['Аудио из документа (MP3)','Audio from a document (MP3)'],'Hujjat skaneri':['Сканер документов','Document scanner'],
 'Qaydni PDF ga saqlash':['Сохранение заметки в PDF','Save note as PDF'],'Qaydlarni qulflash':['Блокировка заметок','Lock notes'],'oyiga':['в месяц','per month'],'3 oyga':['за 3 месяца','per 3 months'],'yiliga':['в год','per year'],'haftasiga':['в неделю','per week'],
 'Bepul sinov':['Бесплатный пробный период','Free trial'],'kun':['дн.','days'],'hafta':['нед.','weeks'],'oy':['мес.','months'],'1 oy':['1 месяц','1 month'],'3 oy':['3 месяца','3 months'],'1 yil':['1 год','1 year'],
 'Yopish':['Закрыть','Close'],'Ovoza Premium faol':['Ovoza Premium активен','Ovoza Premium is active'],'Google Play obunasi':['Подписка Google Play','Google Play subscription'],'Bepul kirish kodi':['Бесплатный код доступа','Free access code'],'muddati':['до','until'],'muddatsiz':['бессрочно','no expiry'],
 'Obunani boshqarish':['Управление подпиской','Manage subscription'],'Yaxshi':['Хорошо','OK'],'Premium imkoniyat':['функция Premium','a Premium feature'],'Diktovka, tarjima, lugʻat va qaydlar — bepul qoladi':['Диктовка, перевод, словарь и заметки остаются бесплатными','Dictation, translation, vocabulary and notes stay free'],
 'Obuna muddati':['Срок подписки','Subscription period'],'Narxlar Google Play’dan yuklanmoqda…':['Цены загружаются из Google Play…','Loading prices from Google Play…'],'Obuna faqat Google Play’dan oʻrnatilgan ilovada ishlaydi':['Подписка работает только в приложении, установленном из Google Play','Subscriptions work only in the app installed from Google Play'],
 'Obuna boʻlish':['Оформить подписку','Subscribe'],'Toʻlov Google Play hisobingizdan olinadi. Obuna har davr oxirida avtomatik yangilanadi; Google Play → Toʻlovlar va obunalar boʻlimida istalgan vaqtda bekor qilishingiz mumkin. Bekor qilinsa, toʻlangan davr oxirigacha Premium ishlaydi.':['Оплата списывается с аккаунта Google Play. Подписка продлевается автоматически в конце каждого периода; отменить её можно в любое время в Google Play → Платежи и подписки. После отмены Premium работает до конца оплаченного периода.','Payment is charged to your Google Play account. The subscription renews automatically at the end of each period; you can cancel any time in Google Play → Payments & subscriptions. After cancelling, Premium stays active until the end of the paid period.'],
 'Xaridlarni tiklash':['Восстановить покупки','Restore purchases'],'Kirish kodim bor':['У меня есть код доступа','I have an access code'],'Shartlar va maxfiylik':['Условия и конфиденциальность','Terms and privacy'],'Obunani boshlab boʻlmadi':['Не удалось начать оформление','Could not start the subscription'],'Tekshirilmoqda…':['Проверка…','Checking…'],
 'Masalan: OVZ-7K2P-9QXA':['Например: OVZ-7K2P-9QXA','For example: OVZ-7K2P-9QXA'],'Faollashtirish':['Активировать','Activate'],'Kod notoʻgʻri koʻrinishda':['Неверный формат кода','The code format is wrong'],
 'Internet yoʻq yoki Google Play javob bermadi':['Нет интернета или Google Play не ответил','No internet or Google Play did not respond'],'Bu qurilmada Google Play toʻlovi mavjud emas':['На этом устройстве оплата Google Play недоступна','Google Play billing is not available on this device'],'Obuna hali Play Console’da faollashtirilmagan':['Подписка ещё не активирована в Play Console','The subscription is not active in Play Console yet'],
 'Bu obuna allaqachon faol':['Эта подписка уже активна','This subscription is already active'],'Google Play xatosi — keyinroq urinib koʻring':['Ошибка Google Play — попробуйте позже','Google Play error — try again later'],'Ovoza Premium faollashdi':['Ovoza Premium активирован','Ovoza Premium is now active'],'Toʻlov bekor qilindi':['Оплата отменена','Payment cancelled'],
 'Toʻlov kutilmoqda — tasdiqlangach Premium ochiladi':['Платёж ожидается — Premium откроется после подтверждения','Payment pending — Premium unlocks once it is confirmed'],'Kod qabul qilindi':['Код принят','Code accepted'],'Bu kod boshqa qurilmada ishlatilgan':['Этот код уже использован на другом устройстве','This code was already used on another device'],
 'Kod muddati tugagan':['Срок действия кода истёк','The code has expired'],'Server bilan bogʻlanib boʻlmadi':['Не удалось связаться с сервером','Could not reach the server'],'Kod topilmadi':['Код не найден','Code not found'],'Toʻlov xizmatida xato':['Ошибка платёжного сервиса','Billing service error'],
 'Yangi versiya chiqdi — yangilang':['Вышла новая версия — обновите','A new version is out — please update'],'Yangilash':['Обновить','Update'],'Faol':['Активен','Active'],'Kirish kodi':['Код доступа','Access code'],'Faol emas':['Не активен','Not active'],'Batafsil':['Подробнее','Details'],'Imkoniyatlar va narxlar':['Возможности и цены','Features and prices']};
try{for(const k in TR)if(!I18.map.has(k))I18.map.set(k,TR[k])}catch(e){}
})();
/* native xabar (masalan, fayl yuborishdagi xato) */
setTimeout(()=>{if(window.App&&!window.App.onToast)window.App.onToast=m=>{try{toast(m)}catch(e){}}},160);
