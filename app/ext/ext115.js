/* ===================== 11.13 · ext115: sodda kirish — avval Google, keyin email + 6 xonali kod (parolsiz) =====================
   Akmal tasdiqlagan taklif (21.11.2026): kirish oynasi sodda boʻlsin, parol esda tutish shart boʻlmasin.
   • Kirish oynasida (#gate, ext66) birinchi — «Google bilan davom etish» (telefondagi hisobni bir bosishda tanlash).
     Uning ostida parol oʻrniga: email → «Emailga kod yuborish» → 6 xonali kod (avtomatik toʻldiriladi, 6-raqamda oʻzi tasdiqlanadi).
     Server: mavjud POST /api/auth/email/start {email,lang} va /api/auth/email/verify {email,code,dev} (otp «app», 10 daqiqa) — serverga oʻzgartirish yoʻq.
   • «Parol bilan kirish» havolasi — eski email + parol shakli (ext66) ochiladi (avval parol oʻrnatganlar uchun).
   • Har xato uchun oddiy tilda aniq gap va keyingi qadam (masalan, «Kod notoʻgʻri yoki eskirgan — qayta yuboring»).
   • window.__o115.mount(host,{onDone}) — xuddi shu shakl boshqa joyda (birinchi ishga tushish ekrani ext114).
   QA: localStorage 'uxLegacy' boʻlsa (qa/mock_native.js — eski sinovlar) kirish oynasi oʻzgartirilmaydi. */
(function(){
const T=s=>{try{return t18(s)}catch(e){return s}};
const F=(t,v)=>{try{return t18f(t,v)}catch(e){return t}};
const S=f=>{try{return f()}catch(e){return null}};
const E=s=>String(s==null?'':s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const O=()=>window.__o49||{};
const legacy=()=>!!S(()=>localStorage.getItem('uxLegacy'));
const dev=()=>S(()=>O().dev())||'';
const api=(p,b)=>{const o=O();return o.api?Promise.resolve(o.api(p,b)).catch(()=>null):Promise.resolve(null)};
const online=()=>{try{if(N.isOnline)return !!N.isOnline()}catch(e){}return navigator.onLine!==false};
const uil=()=>{try{return (typeof uiLang!=='undefined'&&uiLang)||'uz'}catch(e){return 'uz'}};
const EMRE=/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;
const P=window.OVZ_PRODUCT||{};
const gOk=()=>((P.id||'ovoza')==='ovoza'||P.googleSignIn===true)&&!!S(()=>N.googleSignIn)&&(typeof window.feat!=='function'||!!S(()=>window.feat('google')));
const ERR={email:'Email manzili notoʻgʻri — masalan: ism@gmail.com',rate:'Juda koʻp urinish — 15 daqiqadan soʻng qayta urinib koʻring',
  smtp:'Hozir kod yuborib boʻlmadi — birozdan soʻng qayta urinib koʻring yoki Google bilan kiring',send:'Hozir kod yuborib boʻlmadi — birozdan soʻng qayta urinib koʻring yoki Google bilan kiring',
  code:'Kod notoʻgʻri yoki eskirgan (10 daqiqa amal qiladi) — tekshiring yoki qayta yuboring',codeLen:'Emailga kelgan 6 xonali kodni kiriting',
  blocked:'Hisobingiz bloklangan — «Yordam» orqali bizga yozing',bad:'Soʻrov qabul qilinmadi — ilovani qayta ochib, yana urinib koʻring',
  net:'Internet yoʻq — internetga ulaning va qayta urinib koʻring',gna:'Google bilan kirish bu ilovada hali sozlanmagan — email orqali kiring',
  gnc:'Telefonda Google hisobi topilmadi — email orqali kiring',gx:'Google orqali kirib boʻlmadi — email orqali kiring yoki keyinroq urinib koʻring'};
/* holat: har bir oʻrnatish joyi uchun alohida (gate / onb) */
const ST={};
function st(id){return ST[id]||(ST[id]={step:'email',em:'',err:'',busy:false,until:0})}
function html(id){const s=st(id);
  if(s.step==='code')return '<form class="gtf p115" id="'+id+'F" novalidate><p class="p115h">'+E(T('Emailga 6 xonali kod yuborildi'))+': <b class="noi18n">'+E(s.em)+'</b></p>'+
    '<label class="gtl" for="'+id+'Code">'+E(T('Kod'))+'</label><input id="'+id+'Code" class="gtcode" type="text" inputmode="numeric" pattern="[0-9]*" maxlength="6" autocomplete="one-time-code" placeholder="••••••" aria-describedby="'+id+'Err">'+
    '<p class="gterr" id="'+id+'Err" role="alert"'+(s.err?'':' hidden')+'>'+E(s.err)+'</p>'+
    '<button type="submit" class="tb pri big" id="'+id+'Go">'+E(T('Kirish'))+'</button>'+
    '<div class="gtrow"><button type="button" class="lnk gtlink" id="'+id+'Re"></button><button type="button" class="lnk gtlink" id="'+id+'Chg">'+E(T('Emailni oʻzgartirish'))+'</button></div></form>';
  return '<form class="gtf p115" id="'+id+'F" novalidate><label class="gtl" for="'+id+'Em">Email</label><input id="'+id+'Em" type="email" inputmode="email" autocomplete="email" placeholder="name@example.com" value="'+E(s.em)+'" autocapitalize="off" spellcheck="false" aria-describedby="'+id+'Err">'+
    '<p class="gterr" id="'+id+'Err" role="alert"'+(s.err?'':' hidden')+'>'+E(s.err)+'</p>'+
    '<button type="submit" class="tb pri big" id="'+id+'Go">'+E(T('Emailga kod yuborish'))+'</button>'+
    '<p class="p115n muted">'+E(T('Parol kerak emas — emailingizga 6 xonali kod keladi.'))+'</p></form>'}
function err(id,k,host){const s=st(id);s.err=k?T(ERR[k]||ERR.net):'';const e=document.getElementById(id+'Err');if(e){e.textContent=s.err;e.hidden=!s.err}
  if(k==='blocked'&&e){e.insertAdjacentHTML('beforeend',' <button type="button" class="lnk" id="'+id+'Sup">'+E(T('Yordam'))+'</button>');const b=document.getElementById(id+'Sup');if(b)b.onclick=()=>S(()=>O().supOpen())}}
function busy(id,on){const s=st(id);s.busy=on;const b=document.getElementById(id+'Go');if(b){b.disabled=on;b.classList.toggle('ld',on);b.setAttribute('aria-busy',String(on))}}
let timers={};
function tick(id){clearInterval(timers[id]);const up=()=>{const b=document.getElementById(id+'Re');if(!b){clearInterval(timers[id]);return}const s=Math.ceil((st(id).until-Date.now())/1000);
    if(s>0){b.disabled=true;b.textContent=F('Kodni qayta yuborish ({n} s)',{n:s})}else{b.disabled=false;b.textContent=T('Kodni qayta yuborish');clearInterval(timers[id])}};up();timers[id]=setInterval(up,1000)}
async function send(id,host,o,resend){const s=st(id);if(s.busy)return;if(!online()){err(id,'net');return}
  if(!EMRE.test(s.em)){err(id,'email');const e=document.getElementById(id+'Em');if(e)S(()=>e.focus());return}
  busy(id,true);const r=await api('/auth/email/start',{email:s.em,lang:uil(),dev:dev()});busy(id,false);
  if(r&&r.ok){s.until=Date.now()+60e3;s.err='';if(!resend){s.step='code';paint(id,host,o);setTimeout(()=>{const c=document.getElementById(id+'Code');if(c)S(()=>c.focus())},80)}else{tick(id);toast(T('Kod qayta yuborildi'))}return}
  err(id,r?(ERR[r.err]?r.err:'net'):'net')}
async function verify(id,host,o){const s=st(id);if(s.busy)return;const c=document.getElementById(id+'Code');const code=c?c.value.replace(/\D/g,''):'';
  if(!/^\d{6}$/.test(code)){err(id,'codeLen');if(c)S(()=>c.focus());return}if(!online()){err(id,'net');return}
  busy(id,true);const r=await api('/auth/email/verify',{email:s.em,code,dev:dev()});busy(id,false);
  if(r&&r.ok&&r.token){const em=r.email||s.em;ST[id]={step:'email',em:'',err:'',busy:false,until:0};clearInterval(timers[id]);await done(em,r.token,'email',o);return}
  err(id,r?(ERR[r.err]?r.err:'net'):'net');if(c&&r&&r.err==='code'){S(()=>c.select());S(()=>c.focus())}}
async function done(email,token,how,o){try{O().setAcct?O().setAcct({email,token}):LS.set('acct',{email,token})}catch(e){S(()=>LS.set('acct',{email,token}))}S(()=>LS.set('acctM',how));
  const ctx=S(()=>window.__o66.state().ctx);S(()=>window.__o66.hide(true));toast(T('Hisob ulandi'));
  if(o&&o.onDone){try{await o.onDone(token)}catch(e){}}
  else if(ctx&&ctx.onDone){try{await ctx.onDone(token)}catch(e){}}
  else{const r=await api('/profile',{dev:dev(),token,op:'get'});const p0=r&&r.ok&&r.profile;if(p0&&typeof p0==='object')S(()=>{const p=(typeof prof!=='undefined'&&prof)||LS.get('profile',{})||{};
      ['name','gender','birthYear','avatar','mode'].forEach(k=>{if(p0[k]&&!p[k])p[k]=p0[k]});LS.set('profile',p)})}
  S(()=>{if(document.getElementById('set')&&document.getElementById('set').classList.contains('on'))setRender()})}
function paint(id,host,o){if(!host)return;let w=host.querySelector('.p115w');if(!w){w=document.createElement('div');w.className='p115w';host.appendChild(w)}
  w.innerHTML=html(id);bind(id,host,o);S(()=>i18Tree(w))}
function bind(id,host,o){const s=st(id),q=x=>document.getElementById(id+x);
  const f=q('F');if(f)f.onsubmit=e=>{e.preventDefault();if(s.step==='code')verify(id,host,o);else{const em=q('Em');s.em=em?em.value.trim():s.em;send(id,host,o)}};
  const em=q('Em');if(em)em.oninput=()=>{s.em=em.value.trim();if(s.err)err(id,'')};
  const c=q('Code');if(c)c.oninput=()=>{c.value=c.value.replace(/\D/g,'').slice(0,6);if(s.err)err(id,'');if(c.value.length===6)verify(id,host,o)};
  if(q('Re')){tick(id);q('Re').onclick=()=>{if(Date.now()<s.until)return;send(id,host,o,true)}}
  if(q('Chg'))q('Chg').onclick=()=>{s.step='email';s.err='';paint(id,host,o);setTimeout(()=>{const e=q('Em');if(e)S(()=>e.focus())},60)}}
/* ---------- Google (bir bosishda hisob tanlash) ---------- */
const GW={};let gseq=0;
S(()=>{const _on=App.onApi;App.onApi=function(id,r){const f=GW[id];if(f){delete GW[id];let j=null;try{j=r?JSON.parse(r):null}catch(e){}f(j);return}if(_on)return _on.apply(this,arguments)}});
function gsign(){return new Promise(ok=>{if(!S(()=>N.googleSignIn)){ok({ok:false,err:'na'});return}const id='g115_'+(++gseq);GW[id]=ok;
  setTimeout(()=>{if(GW[id]){delete GW[id];ok({ok:false,err:'timeout'})}},120000);
  try{const c=S(()=>window.__o64.cfg().googleClientId)||S(()=>window.__o50.cfg().googleClientId);if(N.googleClient)N.googleClient(c||'498232726322-05dk6p2l85dotvifctecueqe8r6hi85q.apps.googleusercontent.com')}catch(e){}
  try{N.googleSignIn(id)}catch(e){delete GW[id];ok({ok:false,err:'na'})}})}
async function google(o,onErr){if(!online()){onErr&&onErr('net');return false}const g=await gsign();
  if(!g||!g.ok){const e=String(g&&g.err||'');if(/^cancel/.test(e))return false;onErr&&onErr(/client ID/i.test(e)||e==='na'?'gna':/^nocred/.test(e)?'gnc':'gx');return false}
  const r=await api('/auth/google',{dev:dev(),idToken:g.idToken});
  if(r&&r.ok&&r.token){S(()=>{const p=LS.get('profile',{})||{};if(!p.name&&(r.name||g.name)){p.name=r.name||g.name;LS.set('profile',p);if(typeof prof!=='undefined'&&prof&&!prof.name)prof.name=p.name}});
    await done(r.email||g.email,r.token,'google',o);return true}
  onErr&&onErr(r?(ERR[r.err]?r.err:'net'):'net');return false}
/* ---------- boshqa ekranga oʻrnatish (ext114) ---------- */
function mount(host,o){o=o||{};if(!host)return;const id=o.id||'p115m';host.innerHTML='';
  if(gOk()){const g=document.createElement('button');g.type='button';g.className='tb big gtg';g.id=id+'G';g.innerHTML='<span class="gico" aria-hidden="true">G</span>'+E(T('Google bilan davom etish'));host.appendChild(g);
    g.onclick=async()=>{g.disabled=true;await google(o,k=>err(id,k));g.disabled=false};
    host.insertAdjacentHTML('beforeend','<div class="gtor" role="separator"><span>'+E(T('yoki'))+'</span></div>')}
  paint(id,host,o)}
/* ---------- kirish oynasi (#gate) ---------- */
let pwMode=false;
function gate(){const g=document.getElementById('gate');if(!g||legacy())return;const s66=S(()=>window.__o66.state())||{};
  if(!g.classList.contains('on')){pwMode=false;return}
  if(pwMode||!['in','reg'].includes(s66.m)||s66.ctx&&s66.ctx.change){return}
  if(g.querySelector('.p115w'))return;const F0=g.querySelector('#gtF'),seg=g.querySelector('.gtseg');if(!F0)return;
  F0.classList.add('pw115h');if(seg)seg.classList.add('pw115h');
  const host=document.createElement('div');host.className='p115host';F0.after(host);paint('gt115',host,null);
  const pw=document.createElement('button');pw.type='button';pw.className='lnk gtlink p115pw';pw.id='gtPwd115';pw.textContent=T('Parol bilan kirish');host.appendChild(pw);
  pw.onclick=()=>{pwMode=true;host.remove();F0.classList.remove('pw115h');if(seg)seg.classList.remove('pw115h');const e=document.getElementById('gtEm');if(e&&st('gt115').em){e.value=st('gt115').em}};
  const gb=g.querySelector('#onbG');if(gb&&!gOk()){gb.style.display='none';const or=g.querySelector('.gtor');if(or)or.style.display='none'}
  /* Google xatosi ham shu shaklda va «parol» soʻzisiz */
  else if(gb)gb.onclick=async()=>{if(gb.disabled)return;gb.disabled=true;err('gt115','');await google(null,k=>err('gt115',k));gb.disabled=false};
  g.classList.add('g115')}
let gq=0;S(()=>new MutationObserver(()=>{if(gq)return;gq=requestAnimationFrame(()=>{gq=0;S(gate)})}).observe(document.body,{childList:true,subtree:true,attributes:true,attributeFilter:['class']}));
const TR={'Emailga kod yuborish':['Отправить код на email','Email me a code'],'Parol kerak emas — emailingizga 6 xonali kod keladi.':['Пароль не нужен — на почту придёт 6-значный код.','No password needed — we will email you a 6-digit code.'],
 'Parol bilan kirish':['Войти с паролем','Sign in with a password'],'Email manzili notoʻgʻri — masalan: ism@gmail.com':['Неверный адрес почты — например: name@gmail.com','That email address looks wrong — for example: name@gmail.com'],
 'Juda koʻp urinish — 15 daqiqadan soʻng qayta urinib koʻring':['Слишком много попыток — попробуйте через 15 минут','Too many attempts — try again in 15 minutes'],
 'Hozir kod yuborib boʻlmadi — birozdan soʻng qayta urinib koʻring yoki Google bilan kiring':['Сейчас не удалось отправить код — попробуйте чуть позже или войдите через Google','Could not send the code right now — try again a bit later or use Google'],
 'Kod notoʻgʻri yoki eskirgan (10 daqiqa amal qiladi) — tekshiring yoki qayta yuboring':['Код неверный или устарел (действует 10 минут) — проверьте или отправьте снова','The code is wrong or expired (valid for 10 minutes) — check it or send a new one'],
 'Emailga kelgan 6 xonali kodni kiriting':['Введите 6-значный код из письма','Enter the 6-digit code from the email'],'Hisobingiz bloklangan — «Yordam» orqali bizga yozing':['Ваш аккаунт заблокирован — напишите нам через «Помощь»','Your account is blocked — write to us via “Help”'],
 'Soʻrov qabul qilinmadi — ilovani qayta ochib, yana urinib koʻring':['Запрос не принят — откройте приложение заново и попробуйте ещё раз','The request was not accepted — reopen the app and try again'],
 'Internet yoʻq — internetga ulaning va qayta urinib koʻring':['Нет интернета — подключитесь и попробуйте снова','No internet — connect and try again'],
 'Google bilan kirish bu ilovada hali sozlanmagan — email orqali kiring':['Вход через Google в этом приложении пока не настроен — войдите по email','Google sign-in is not set up in this app yet — use email'],
 'Telefonda Google hisobi topilmadi — email orqali kiring':['На телефоне нет аккаунта Google — войдите по email','No Google account on this phone — use email'],
 'Google orqali kirib boʻlmadi — email orqali kiring yoki keyinroq urinib koʻring':['Не удалось войти через Google — войдите по email или попробуйте позже','Could not sign in with Google — use email or try later'],
 'Emailga 6 xonali kod yuborildi':['На почту отправлен 6-значный код','A 6-digit code was sent to'],'Kod':['Код','Code'],'Kirish':['Войти','Sign in'],'Emailni oʻzgartirish':['Изменить email','Change email'],
 'Kodni qayta yuborish ({n} s)':['Отправить код повторно ({n} с)','Resend code ({n} s)'],'Kodni qayta yuborish':['Отправить код повторно','Resend code'],'Kod qayta yuborildi':['Код отправлен повторно','Code sent again'],
 'Hisob ulandi':['Аккаунт подключён','Signed in'],'Google bilan davom etish':['Продолжить с Google','Continue with Google'],'yoki':['или','or'],'Yordam':['Помощь','Help']};
try{for(const k in TR)if(!I18.map.has(k))I18.map.set(k,TR[k])}catch(e){}
window.__o115={mount,google,gOk,send,verify,state:id=>Object.assign({},st(id||'gt115'))};
})();
