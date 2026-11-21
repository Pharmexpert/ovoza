/* ===================== v9.0 · ext49: Boshqaruv markazi bilan aloqa — faollik belgisi, qoʻllab-quvvatlash, yangilanish, email tasdiqlash ===================== */
(function(){
const T=s=>{try{return t18(s)}catch(e){return s}};
const W={};let seq=0;
const _on=App.onApi;App.onApi=function(id,r){const f=W[id];if(f){delete W[id];let j=null;try{j=r?JSON.parse(r):null}catch(e){}f(j)}else if(_on)try{_on.apply(this,arguments)}catch(e){}};
function api(path,body){return new Promise(ok=>{if(!N.api){ok(null);return}const id='a'+(++seq);W[id]=ok;setTimeout(()=>{if(W[id]){delete W[id];ok(null)}},30000);
  try{N.api(id,path,body?JSON.stringify(body):'')}catch(e){delete W[id];ok(null)}})}
const dev=()=>{try{return N.apiDevice()}catch(e){return ''}},ch=()=>{try{return N.appChannel()}catch(e){return 'side'}},ver=()=>{try{return N.appVersion()}catch(e){return ''}},code=()=>{try{return +N.appCode()||0}catch(e){return 0}};
const lang=()=>typeof uiLang!=='undefined'?uiLang:'uz';
/* 11.14: qaysi ilova (mahsulot) — testerlar markazida har ilova boʻyicha yopiq test kuzatuvi uchun */
const pid=()=>{try{return (window.OVZ_PRODUCT&&OVZ_PRODUCT.id)||'ovoza'}catch(e){return 'ovoza'}};
const L=(k,d)=>{try{const v=localStorage.getItem(k);return v==null?d:JSON.parse(v)}catch(e){return d}},S=(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v))}catch(e){}};
let unread=0;
/* 1) Kuniga bir marta anonim faollik belgisi (Maxfiylik boʻlimida oʻchiriladi) */
async function ping(){if(L('pingOff',false))return;const d=new Date().toISOString().slice(0,10);if(L('pingDay','')===d)return;
  const r=await api('/ping',{dev:dev(),ver:ver(),lang:lang(),ch:ch(),app:pid()});if(r&&r.ok){S('pingDay',d);unread=r.support_unread||0;badge();if(unread)toast(T('Murojaatingizga javob keldi'),T('Ochish'),supOpen)}}
/* 2) Yangilanish: sinov/tashqi nusxa — APK havolasi; Play nusxasi — faqat Play sahifasi */
const cmpV=(a,b)=>{const x=String(a).split(/[.-]/).map(n=>parseInt(n,10)||0),y=String(b).split(/[.-]/).map(n=>parseInt(n,10)||0);for(let i=0;i<Math.max(x.length,y.length);i++){if((x[i]||0)!==(y[i]||0))return (x[i]||0)-(y[i]||0)}return 0};
async function upd(manual){const d=new Date().toISOString().slice(0,10);if(!manual&&L('updDay','')===d)return;const c=ch();
  const r=await api('/update?ch='+c+'&code='+code());if(!r){if(manual)toast(T('Server bilan aloqa yoʻq'));return}S('updDay',d);
  const notes=r.notes&&(r.notes[lang()]||r.notes.uz)||'';
  if(r.play){if(r.ver&&cmpV(r.ver,ver())>0)askSheet(T('Yangi versiya')+' '+r.ver,(notes||T('Yangi imkoniyatlar va tuzatishlar.'))+'\n\n'+T('Yangilash Google Play orqali.'),{ok:'Play’da ochish'}).then(y=>{if(y)nat('openPlay')});else if(manual)toast(T('Sizda eng soʻnggi versiya'));return}
  if(r.update)askSheet(T('Yangi versiya')+' '+r.ver,(notes||'')+'\n\n'+T('Hajmi')+': '+Math.round((r.size||0)/1048576)+' MB',{ok:'Yuklab olish'}).then(y=>{if(y)nat('openUrl',r.url)});
  else if(manual)toast(T('Sizda eng soʻnggi versiya'))}
/* 3) Qoʻllab-quvvatlash */
function diag(){const o={ver:ver(),code:code(),ch:ch(),ua:navigator.userAgent.slice(0,160),lang:lang()};try{o.err=(window.__errLog()||[]).slice(-15)}catch(e){}try{o.mem=performance.memory?Math.round(performance.memory.usedJSHeapSize/1048576)+'MB':''}catch(e){}return o}
function badge(){document.querySelectorAll('[data-q="help"] small').forEach(x=>x.textContent=unread?'● '+unread:'')}
const CATS=[['bug','Xato'],['idea','Taklif'],['pay','Toʻlov / Premium'],['q','Savol'],['other','Boshqa']];
function sheet(){let sh=$('supS');if(!sh){sh=document.createElement('div');sh.id='supS';sh.className='pksh';document.body.appendChild(sh);sh.onclick=e=>{if(e.target===sh)sh.classList.remove('on')}}return sh}
function supOpen(){const sh=sheet(),acc=L('acct',null);
  sh.innerHTML='<div class="pkb sup"><h4>'+T('Yordam va murojaat')+'</h4><div class="supt" role="tablist"><button class="on" data-t="new" role="tab">'+T('Yangi murojaat')+'</button><button data-t="my" role="tab">'+T('Mening murojaatlarim')+(unread?' ●':'')+'</button></div><div id="supB"></div></div>';
  sh.querySelectorAll('[data-t]').forEach(b=>b.onclick=()=>{sh.querySelectorAll('[data-t]').forEach(x=>x.classList.toggle('on',x===b));b.dataset.t==='new'?form():mine()});
  form();i18Tree(sh);requestAnimationFrame(()=>sh.classList.add('on'))}
function form(){const B=$('supB'),acc=L('acct',null);
  B.innerHTML='<label class="supl">'+T('Mavzu')+'<div class="chips" id="supC">'+CATS.map((c,i)=>'<button data-v="'+c[0]+'" class="'+(i?'':'on')+'">'+T(c[1])+'</button>').join('')+'</div></label>'+
   '<label class="supl" for="supTx">'+T('Xabar')+'<textarea id="supTx" rows="5" maxlength="5000" placeholder="'+T('Nima boʻldi? Qaysi ekranda? Qanday takrorlanadi?')+'"></textarea></label>'+
   (acc?'<p class="muted">'+T('Javob shu emailga ham yuborilishi mumkin')+': <b class="noi18n">'+esc(acc.email)+'</b> · <button class="lnk" id="supOut">'+T('Chiqish')+'</button></p>':
    '<label class="supl" for="supEm">'+T('Email (ixtiyoriy)')+'<input id="supEm" type="email" autocomplete="email" placeholder="name@example.com"></label><button class="lnk" id="supAcc">'+T('Emailni tasdiqlash (hisob ochish)')+'</button>')+
   '<label class="supchk"><input type="checkbox" id="supDg" checked> '+T('Diagnostika maʼlumotini qoʻshish (versiya, telefon modeli, oxirgi xatolar)')+'</label>'+
   '<div class="askb"><button class="tb pri" id="supSend">'+T('Yuborish')+'</button></div>';
  let cat='bug';$('supC').onclick=e=>{const b=e.target.closest('button');if(!b)return;cat=b.dataset.v;$('supC').querySelectorAll('button').forEach(x=>x.classList.toggle('on',x===b))};
  if($('supOut'))$('supOut').onclick=()=>{S('acct',null);form()};if($('supAcc'))$('supAcc').onclick=()=>verify($('supEm').value);
  $('supSend').onclick=async()=>{const tx=$('supTx').value.trim();if(tx.length<3){toast(T('Xabarni yozing'));return}$('supSend').disabled=true;
    const r=await api('/support',{dev:dev(),text:tx,cat,email:acc?'':($('supEm')&&$('supEm').value.trim()),token:acc&&acc.token,ver:ver(),lang:lang(),ch:ch(),diag:$('supDg').checked?diag():null});
    $('supSend').disabled=false;
    if(r&&r.ok){toast(T('Murojaat yuborildi')+' #'+r.id);sheet().querySelector('[data-t="my"]').click()}
    else toast(r&&r.err==='rate'?T('Juda koʻp murojaat — keyinroq urinib koʻring'):T('Yuborib boʻlmadi — internetni tekshiring'))};
  i18Tree(B)}
async function mine(){const B=$('supB');B.innerHTML='<p class="muted">'+T('Yuklanmoqda…')+'</p>';const r=await api('/support',{dev:dev(),op:'list'});
  if(!r||!r.ok){B.innerHTML='<p class="muted">'+T('Server bilan aloqa yoʻq')+'</p>';return}unread=0;badge();
  const st={open:'Koʻrib chiqilmoqda',answered:'Javob berildi',closed:'Yopilgan'};
  B.innerHTML=r.tickets.length?r.tickets.map(t=>'<div class="supi"><div class="muted">#'+t.id+' · '+new Date(t.at*1000).toLocaleDateString()+' · '+T(st[t.status]||t.status)+'</div><div class="supm noi18n">'+esc(t.text)+'</div>'+
    t.replies.map(x=>'<div class="supm re noi18n"><small>Ovoza · '+new Date(x.at*1000).toLocaleDateString()+'</small><br>'+esc(x.text)+'</div>').join('')+'</div>').join(''):'<p class="muted">'+T('Hali murojaat yoʻq')+'</p>';i18Tree(B)}
async function verify(pre){const em=await window.__o34.inSheet(T('Emailingiz'),pre||'','name@example.com');if(!em)return;
  const r=await api('/auth/email/start',{email:em.trim(),lang:lang()});
  if(!r||!r.ok){toast(r&&r.err==='email'?T('Email notoʻgʻri'):r&&r.err==='rate'?T('Juda koʻp urinish — 15 daqiqadan soʻng'):r&&r.err==='smtp'?T('Email tasdiqlash hali yoqilmagan'):T('Server bilan aloqa yoʻq'));return}
  const c=await window.__o34.inSheet(T('Emailga kelgan 6 xonali kod'),'','123456');if(!c)return;
  const v=await api('/auth/email/verify',{email:em.trim(),code:c,dev:dev()});
  if(v&&v.ok){S('acct',{email:v.email,token:v.token});toast(T('Email tasdiqlandi'));if($('supB'))form()}else toast(T('Kod notoʻgʻri yoki muddati oʻtgan'))}
window.__o49={api,ping,upd,supOpen,verify,diag,dev,ch,ver,code,pid,acct:()=>L('acct',null),setAcct:a=>S('acct',a)};
/* Profil → «Yordam va xato hisoboti» endi murojaat oynasini ochadi */
document.addEventListener('click',e=>{const b=e.target.closest&&e.target.closest('[data-q="help"]');if(!b)return;e.stopImmediatePropagation();e.preventDefault();try{scr('pf',false)}catch(x){}supOpen()},true);
/* Sozlamalar → Maxfiylik: faollik belgisini oʻchirish */
function privHook(){const s=$('set');if(!s||$('pingSw'))return;const anchor=$('abPriv')||document.querySelector('#set [data-k="privacy"]');const host=anchor?anchor.closest('.sec'):null;if(!host)return;
  const d=document.createElement('label');d.className='row1 swr';d.innerHTML='<span class="ri">📊</span><b>'+T('Anonim foydalanish statistikasi')+'<small>'+T('Kuniga bir marta: versiya, til, oʻrnatish manbasi. Matn va shaxsiy maʼlumot yuborilmaydi.')+'</small></b><input type="checkbox" id="pingSw" class="sw">';
  host.appendChild(d);$('pingSw').checked=!L('pingOff',false);$('pingSw').onchange=e=>S('pingOff',!e.target.checked);
  const u=document.createElement('button');u.className='row1';u.innerHTML='<span class="ri">⬆️</span><b>'+T('Yangilanishni tekshirish')+'<small class="noi18n">'+esc(ver())+'</small></b><span class="chev">›</span>';u.onclick=()=>upd(true);host.appendChild(u);i18Tree(host)}
setTimeout(()=>{ping();upd(false)},8000);onBodyChange(()=>setTimeout(privHook,80));setTimeout(privHook,1500);
const TR={'Murojaatingizga javob keldi':['Пришёл ответ на ваше обращение','You have a reply to your request'],'Ochish':['Открыть','Open'],'Server bilan aloqa yoʻq':['Нет связи с сервером','No connection to the server'],'Yangi versiya':['Новая версия','New version'],
 'Yangi imkoniyatlar va tuzatishlar.':['Новые возможности и исправления.','New features and fixes.'],'Yangilash Google Play orqali.':['Обновление — через Google Play.','Update through Google Play.'],'Play’da ochish':['Открыть в Play','Open in Play'],'Sizda eng soʻnggi versiya':['У вас последняя версия','You have the latest version'],
 'Hajmi':['Размер','Size'],'Yuklab olish':['Скачать','Download'],'Xato':['Ошибка','Bug'],'Taklif':['Предложение','Suggestion'],'Toʻlov / Premium':['Оплата / Premium','Payment / Premium'],'Savol':['Вопрос','Question'],'Boshqa':['Другое','Other'],
 'Yordam va murojaat':['Помощь и обращения','Help and requests'],'Yangi murojaat':['Новое обращение','New request'],'Mening murojaatlarim':['Мои обращения','My requests'],'Mavzu':['Тема','Topic'],'Xabar':['Сообщение','Message'],
 'Nima boʻldi? Qaysi ekranda? Qanday takrorlanadi?':['Что случилось? На каком экране? Как повторить?','What happened? On which screen? How to reproduce?'],'Javob shu emailga ham yuborilishi mumkin':['Ответ может прийти и на этот email','The reply may also be sent to this email'],'Chiqish':['Выйти','Sign out'],
 'Email (ixtiyoriy)':['Email (необязательно)','Email (optional)'],'Emailni tasdiqlash (hisob ochish)':['Подтвердить email (создать аккаунт)','Verify email (create an account)'],'Diagnostika maʼlumotini qoʻshish (versiya, telefon modeli, oxirgi xatolar)':['Добавить диагностику (версия, модель телефона, последние ошибки)','Attach diagnostics (version, phone model, recent errors)'],
 'Yuborish':['Отправить','Send'],'Xabarni yozing':['Напишите сообщение','Write a message'],'Murojaat yuborildi':['Обращение отправлено','Request sent'],'Juda koʻp murojaat — keyinroq urinib koʻring':['Слишком много обращений — попробуйте позже','Too many requests — try later'],
 'Yuborib boʻlmadi — internetni tekshiring':['Не удалось отправить — проверьте интернет','Could not send — check your connection'],'Yuklanmoqda…':['Загрузка…','Loading…'],'Koʻrib chiqilmoqda':['На рассмотрении','In review'],'Javob berildi':['Есть ответ','Answered'],'Yopilgan':['Закрыто','Closed'],
 'Hali murojaat yoʻq':['Обращений пока нет','No requests yet'],'Emailingiz':['Ваш email','Your email'],'Email notoʻgʻri':['Неверный email','Invalid email'],'Juda koʻp urinish — 15 daqiqadan soʻng':['Слишком много попыток — через 15 минут','Too many attempts — try in 15 minutes'],
 'Email tasdiqlash hali yoqilmagan':['Подтверждение email пока не включено','Email verification is not enabled yet'],'Emailga kelgan 6 xonali kod':['6-значный код из письма','6-digit code from the email'],'Email tasdiqlandi':['Email подтверждён','Email verified'],'Kod notoʻgʻri yoki muddati oʻtgan':['Код неверный или истёк','The code is wrong or expired'],
 'Anonim foydalanish statistikasi':['Анонимная статистика использования','Anonymous usage statistics'],'Kuniga bir marta: versiya, til, oʻrnatish manbasi. Matn va shaxsiy maʼlumot yuborilmaydi.':['Раз в день: версия, язык, источник установки. Тексты и личные данные не отправляются.','Once a day: version, language, install source. No texts or personal data are sent.'],
 'Lugʻat, natijalar, qaydlar, kitoblar va audiolar faqat telefoningizda saqlanadi. Ilova reklama va kuzatuvchi ishlatmaydi. Serverga faqat: kuniga bir marta anonim statistika (tasodifiy qurilma ID, versiya, til — Sozlamalarda oʻchiriladi), Premium/kod tekshiruvi va siz yozgan murojaatlar yuboriladi. Hisob ixtiyoriy — faqat emailni oʻzingiz tasdiqlasangiz.':['Словарь, результаты, заметки, книги и аудио хранятся только на вашем телефоне. Приложение не использует рекламу и трекеры. На сервер отправляются только: раз в день анонимная статистика (случайный ID устройства, версия, язык — отключается в настройках), проверка Premium/кода и ваши обращения. Аккаунт необязателен — только если вы сами подтвердите email.','Vocabulary, results, notes, books and audio are stored only on your phone. The app uses no ads or trackers. Only these go to the server: once-a-day anonymous statistics (random device ID, version, language — can be turned off in Settings), Premium/code checks and requests you write. An account is optional — only if you verify your email yourself.'],'Toʻliq matn: ovoza.cloud/privacy':['Полный текст: ovoza.cloud/privacy','Full text: ovoza.cloud/privacy'],
 'Yangilanishni tekshirish':['Проверить обновления','Check for updates']};
try{for(const k in TR)if(!I18.map.has(k))I18.map.set(k,TR[k])}catch(e){}
})();
