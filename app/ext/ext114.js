/* ===================== 11.13 · ext114: birinchi ishga tushish — bitta ekran =====================
   Akmal tasdiqlagan taklif (21.11.2026): koʻp qadamli tanishuv oʻrniga bitta ekran.
   Ekranda (ext50 #onb ichida, faqat birinchi ochilishda — «Sozlashni qayta boshlash» eski toʻliq oqimni ochadi):
   1) Til — Oʻzbekcha / Русский / English (darhol qoʻllanadi);
   2) «Sinab koʻring» — mikrofonni bosib 5 soniya gapiring: matn shu yerda paydo boʻladi (tinish belgilari bilan, ext112);
   3) Hisob — Google yoki email + 6 xonali kod (ext115). Kirish majburiy boʻlsa (ext66 __o66.required()) — «Boshlash» kirishni soʻraydi;
      internet boʻlmasa — «Hozircha internetsiz boshlash» (acctGrace, internet paydo boʻlganda bir marta soʻraladi). Ixtiyoriy boʻlsa — hisobsiz ham boshlanadi.
   4) «Boshlash» (#onbNext) → __o50.finish(): profil saqlanadi, bosh ekran ochiladi. Maqsad, daraja testi va rejim — keyin Profil/Sozlamalarda.
   Orqaga: sinov yozuvi ketayotgan boʻlsa — avval toʻxtatadi; maʼlumot yoʻqolmaydi (til darhol saqlanadi).
   QA: localStorage 'uxLegacy' (qa/mock_native.js) — eski koʻp qadamli oqim (tonb, t66, t92 … sinovlari uchun). */
(function(){
const T=s=>{try{return t18(s)}catch(e){return s}};
const S=f=>{try{return f()}catch(e){return null}};
const E=s=>String(s==null?'':s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const legacy=()=>!!S(()=>localStorage.getItem('uxLegacy'));
const P=window.OVZ_PRODUCT||{},PID=P.id||'ovoza';
const UIL=[['uz','Oʻzbekcha'],['ru','Русский'],['en','English']];
const acct=()=>S(()=>window.__o49.acct())||S(()=>LS.get('acct',null));
const online=()=>{try{if(N.isOnline)return !!N.isOnline()}catch(e){}return navigator.onLine!==false};
const gateOn=()=>!!S(()=>window.__o66&&window.__o66.enabled());
const req=()=>gateOn()&&!!S(()=>window.__o66.required());
const ui=()=>S(()=>uiLang)||'uz';
const demoLang=()=>PID==='english'?'en':(ui()==='uzc'?'uz':ui());
let on=false,D=null;
function want(){const o=document.getElementById('onb');if(!o||!o.classList.contains('on')||legacy())return false;const s=S(()=>window.__o50.state());return !!(s&&s.step==='intro'&&!s.rerun)}
function card(cls,h,body){return '<section class="o114c '+cls+'"><h4>'+E(T(h))+'</h4>'+body+'</section>'}
function render(){const o=document.getElementById('onb'),B=document.getElementById('onbBody'),Fo=document.getElementById('onbFoot');if(!o||!B||!Fo)return;
  on=true;o.classList.add('one114');const L=ui(),tg=P.tagline||{},a=acct();
  const tag=tg[L==='uzc'?'uz':L]||tg.uz||T('Yozish, oʻqish va oʻrganish — hammasi bitta joyda');
  B.innerHTML='<div class="o114">'+
   '<header class="o114h"><div class="w97logo" aria-hidden="true"><i></i><i></i><i></i><span>'+(S(()=>svg('mic'))||'')+'</span></div>'+
   '<div><h3 class="noi18n">'+E(P.label||'Ovoza')+'</h3><p class="noi18n">'+E(tag)+'</p></div></header>'+
   card('o114l','Ilova tili','<div class="o114lg" role="group" aria-label="'+E(T('Ilova tili'))+'">'+UIL.map(([k,n])=>'<button type="button" class="noi18n'+(L===k?' on':'')+'" data-l="'+k+'" aria-pressed="'+(L===k)+'" lang="'+k+'">'+n+'</button>').join('')+'</div>')+
   card('o114t','Sinab koʻring','<div class="o114try"><button type="button" class="o114mic" id="try114" aria-label="'+E(T('5 soniya gapirib koʻring'))+'">'+(S(()=>svg('mic'))||'🎙')+'<b id="try114n" aria-hidden="true"></b></button>'+
     '<p class="o114out" id="try114t" aria-live="polite">'+E(T('Mikrofonni bosing va biror gap ayting — 5 soniya. Matn shu yerda chiqadi.'))+'</p></div>'+
     '<p class="o114note muted">'+E(T(online()?'Internet bor — Google bilan eng aniq yoziladi. Internetsiz ham ishlaydi (til modeli yuklangach).':'Internet yoʻq — telefon ichidagi model bilan yoziladi (model yuklangan boʻlsa).'))+'</p>')+
   card('o114a','Hisob',a?'<p class="o114ok" role="status">✓ '+E(T('Hisob ulangan'))+': <b class="noi18n">'+E(a.email||'')+'</b></p>':
     (gateOn()?'<p class="o114note">'+E(T(req()?'Bir marta kirish kerak — natijalaringiz hisobda saqlanadi va yangi telefonda tiklanadi.':'Ixtiyoriy — hisob natijalarni saqlaydi va yangi telefonda tiklaydi. Hisobsiz ham ishlaydi.'))+'</p>'+
       (req()&&!online()?'<p class="o114warn" role="status">📶 '+E(T('Internet yoʻq — hozircha internetsiz boshlashingiz mumkin. Internet paydo boʻlganda bir marta kirish soʻraladi.'))+'</p>':'')+
       '<div id="acc114"></div>':'<p class="o114note">'+E(T('Hisobni keyin Profil → Sozlamalar orqali ulash mumkin.'))+'</p>'))+
   '</div>';
  B.scrollTop=0;
  B.querySelectorAll('.o114lg button').forEach(b=>b.onclick=()=>{S(()=>setUiLang(b.dataset.l));S(()=>vib(8));render()});
  document.getElementById('try114').onclick=()=>{if(D)tryStop();else tryStart()};
  const acc=document.getElementById('acc114');if(acc&&window.__o115)S(()=>window.__o115.mount(acc,{id:'onb115',onDone:async tok=>{S(()=>window.__o50.state()&&Object.assign(window.__o50.state(),{email:(acct()||{}).email||''}));render()}}));
  let lbl='Boshlash';if(!a&&req()&&!online())lbl='Hozircha internetsiz boshlash';
  Fo.innerHTML='<button type="button" class="tb pri grow" id="onbNext">'+E(T(lbl))+'</button>';
  document.getElementById('onbNext').onclick=go;
  S(()=>i18Tree(B));}
function go(){const a=acct();
  if(!a&&req()){if(!online()){S(()=>LS.set('acctGrace',Date.now()));finish();S(()=>toast(T('Internet paydo boʻlganda bir marta kirish soʻraladi')));return}
    const c=document.querySelector('.o114a');if(c){S(()=>c.scrollIntoView({behavior:'smooth',block:'center'}));c.classList.remove('pulse114');void c.offsetWidth;c.classList.add('pulse114')}
    toast(T('Davom etish uchun hisobga kiring — Google yoki email kodi bilan'));const f=document.getElementById('onb115Em');if(f)S(()=>f.focus({preventScroll:true}));return}
  if(!a&&gateOn())S(()=>LS.set('acctLater',Date.now()));
  finish()}
function finish(){tryStop(true);on=false;const o=document.getElementById('onb');if(o)o.classList.remove('one114');S(()=>window.__o50.finish())}
/* ---------- «Sinab koʻring»: 5 soniyalik diktovka ---------- */
function out(t,cls){const p=document.getElementById('try114t');if(p){p.textContent=t;p.className='o114out'+(cls?' '+cls:'')}}
function tryStart(){if(D)return;const lg=demoLang(),onl=online();
  if(!onl&&!S(()=>N.hasModel(lg))){out(T('Internet yoʻq, internetsiz model esa hali yuklanmagan — internetga ulanib sinab koʻring.'),'warn');return}
  const A=window.App;D={lg,buf:'',o:[A.onPartial,A.onResult,A.onState],n:5,live:false};
  A.onPartial=j=>{if(!D)return;let p='';try{p=JSON.parse(j).partial||''}catch(e){}if(p)out((D.buf+' '+p).trim(),'live')};
  A.onResult=j=>{if(!D)return;let t='';try{t=JSON.parse(j).text||''}catch(e){}if(!t)return;
    t=S(()=>window.__dictPost(t,D.lg,{punct:LS.get('punct',true),itn:LS.get('itn',true)}))||t;D.buf=(D.buf+' '+t).trim();out(D.buf,'done')};
  A.onState=(s,m)=>{if(!D)return;if(s==='listening'){D.live=true;paint();return}
    if(s==='error'||s==='denied'||s==='nomodel'){const r=S(()=>window.__o116.explain(s==='error'?(m||'error'):s));const d=D;restore();
      out(r&&r.msg?r.msg:(m||T('Nimadir notoʻgʻri ketdi — qayta urinib koʻring')),'warn');
      if(r){const p=document.getElementById('try114t');if(p){const b=document.createElement('button');b.type='button';b.className='tb o114fix';b.textContent=r.act[0];b.onclick=()=>S(r.act[1]);p.appendChild(document.createElement('br'));p.appendChild(b)}}return}
    if(s==='idle'&&D.stopping){const d=D;restore();if(!d.buf)out(T('Hech narsa eshitilmadi — yana bir bor, balandroq gapiring.'),'warn')}};
  out(T('Gapiring…'),'live');S(()=>vib(15));
  try{N.start(lg,!onl)}catch(e){restore();out(T('Mikrofonni ishga tushirib boʻlmadi'),'warn');return}
  D.tk=setInterval(()=>{if(!D)return;D.n--;paint();if(D.n<=0)tryStop()},1000);paint()}
function tryStop(silent){if(!D)return;clearInterval(D.tk);if(D.stopping){if(silent)restore();return}D.stopping=true;S(()=>N.stop());paint();
  const d=D;setTimeout(()=>{if(D===d){const had=d.buf;restore();if(!had&&!silent)out(T('Hech narsa eshitilmadi — yana bir bor, balandroq gapiring.'),'warn')}},1800)}
function restore(){if(!D)return;const A=window.App;[A.onPartial,A.onResult,A.onState]=D.o;clearInterval(D.tk);D=null;paint()}
function paint(){const b=document.getElementById('try114'),n=document.getElementById('try114n');if(!b)return;const act=!!D&&!D.stopping;
  b.classList.toggle('rec',act);b.setAttribute('aria-pressed',String(act));b.setAttribute('aria-label',T(act?'Toʻxtatish':'5 soniya gapirib koʻring'));if(n)n.textContent=act?String(Math.max(0,D.n)):''}
/* ---------- ext50 ekranini kuzatish ---------- */
let mq=0;S(()=>new MutationObserver(()=>{if(mq)return;mq=requestAnimationFrame(()=>{mq=0;
  if(want()){if(!document.querySelector('#onbBody .o114'))S(render)}else if(on){on=false;tryStop(true);const o=document.getElementById('onb');if(o)o.classList.remove('one114')}})}).observe(document.body,{childList:true,subtree:true,attributes:true,attributeFilter:['class']}));
/* hisob boshqa joyda ulansa (masalan, ext66 oynasi) — ekran yangilanadi */
S(()=>{const o=window.__o49;if(o&&o.setAcct&&!o.__h114){o.__h114=1;const sa=o.setAcct;o.setAcct=function(){const r=sa.apply(this,arguments);if(on)setTimeout(()=>S(render),50);return r}}});
window.addEventListener('online',()=>{if(on)S(render)});window.addEventListener('offline',()=>{if(on)S(render)});
S(()=>{const _b=App2.back;App2.back=function(){if(on&&D){tryStop();return true}return _b.apply(this,arguments)}});
const TR={'Ilova tili':['Язык приложения','App language'],'Sinab koʻring':['Попробуйте','Try it'],'5 soniya gapirib koʻring':['Скажите что-нибудь 5 секунд','Speak for 5 seconds'],
 'Mikrofonni bosing va biror gap ayting — 5 soniya. Matn shu yerda chiqadi.':['Нажмите на микрофон и скажите фразу — 5 секунд. Текст появится здесь.','Tap the microphone and say a sentence — 5 seconds. The text appears here.'],
 'Internet bor — Google bilan eng aniq yoziladi. Internetsiz ham ishlaydi (til modeli yuklangach).':['Есть интернет — самое точное распознавание через Google. Работает и без интернета (после загрузки языковой модели).','Online — Google gives the most accurate results. Works offline too (after the language model is downloaded).'],
 'Internet yoʻq — telefon ichidagi model bilan yoziladi (model yuklangan boʻlsa).':['Нет интернета — запись моделью на телефоне (если она загружена).','No internet — the on-phone model is used (if downloaded).'],
 'Hisob':['Аккаунт','Account'],'Hisob ulangan':['Аккаунт подключён','Account connected'],
 'Bir marta kirish kerak — natijalaringiz hisobda saqlanadi va yangi telefonda tiklanadi.':['Нужно войти один раз — результаты сохранятся в аккаунте и восстановятся на новом телефоне.','Sign in once — your progress is saved to your account and restored on a new phone.'],
 'Ixtiyoriy — hisob natijalarni saqlaydi va yangi telefonda tiklaydi. Hisobsiz ham ishlaydi.':['Необязательно — аккаунт сохраняет результаты и восстанавливает их на новом телефоне. Работает и без аккаунта.','Optional — an account saves your progress and restores it on a new phone. The app works without one too.'],
 'Internet yoʻq — hozircha internetsiz boshlashingiz mumkin. Internet paydo boʻlganda bir marta kirish soʻraladi.':['Нет интернета — можно начать без него. Когда интернет появится, один раз попросим войти.','No internet — you can start offline for now. We will ask you to sign in once when you are online.'],
 'Hisobni keyin Profil → Sozlamalar orqali ulash mumkin.':['Аккаунт можно подключить позже: Профиль → Настройки.','You can connect an account later in Profile → Settings.'],
 'Boshlash':['Начать','Start'],'Hozircha internetsiz boshlash':['Пока начать без интернета','Start offline for now'],'Internet paydo boʻlganda bir marta kirish soʻraladi':['Когда появится интернет, один раз попросим войти','We will ask you to sign in once when you are online'],
 'Davom etish uchun hisobga kiring — Google yoki email kodi bilan':['Чтобы продолжить, войдите — через Google или код на email','To continue, sign in — with Google or an email code'],
 'Internet yoʻq, internetsiz model esa hali yuklanmagan — internetga ulanib sinab koʻring.':['Нет интернета, а офлайн-модель ещё не загружена — подключитесь к интернету и попробуйте.','No internet and the offline model is not downloaded yet — connect and try again.'],
 'Gapiring…':['Говорите…','Speak…'],'Toʻxtatish':['Остановить','Stop'],'Hech narsa eshitilmadi — yana bir bor, balandroq gapiring.':['Ничего не услышали — попробуйте ещё раз погромче.','Nothing was heard — try once more, a little louder.'],
 'Mikrofonni ishga tushirib boʻlmadi':['Не удалось включить микрофон','Could not start the microphone'],'Nimadir notoʻgʻri ketdi — qayta urinib koʻring':['Что-то пошло не так — попробуйте снова','Something went wrong — please try again'],
 'Yozish, oʻqish va oʻrganish — hammasi bitta joyda':['Писать, читать и учиться — всё в одном месте','Write, read and learn — all in one place']};
try{for(const k in TR)if(!I18.map.has(k))I18.map.set(k,TR[k])}catch(e){}
window.__o114={render,tryStart,tryStop,go,active:()=>on,demo:()=>D};
})();
