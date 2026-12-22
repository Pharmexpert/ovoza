/* ===================== 11.8 · ext66: Kirish ixtiyoriy — bir marta ulanadi, qayta soʻralmaydi =====================
   11.8 (Akmal, 18.11.2026): «Majburiy kirishni olib tashlash kerak, bir marta Google avtorizatsiyadan oʻtgandan soʻng ishlataversin».
   • Kirish ekrani faqat birinchi ishga tushirishda taklif qilinadi; «Keyinroq» (#gtLater) yoki «Orqaga» — ilova hisobsiz ishlaydi, ekran qayta chiqmaydi (acctLater).
   • Bir marta ulangan hisob qayta soʻralmaydi: token muddati tugasa (401) hisob saqlanadi, faqat «qayta ulash» belgisi (acctStale) qoʻyiladi.
   • Bloklangan hisob olib tashlanadi, lekin ilova yopilmaydi. «Chiqish» — ekran chiqmaydi.
   (10.1.6 tavsifi:)
   • Hisob saqlanmagan boʻlsa — kirish ekrani (#gate): Google · «yoki» · Kirish | Roʻyxatdan oʻtish · email + parol · «Parolni unutdingizmi?»
     · 6 xonali kod (60 s qayta yuborish) · har bir xato kodi uchun aniq matn · Enter bilan yuborish · shartlar/maxfiylik havolalari.
   • Onboardingda: tanishtiruv (va til) dan keyin «Hisob» qadami shu ekranni ochadi; «Keyinroq» hisob qadamini oʻtkazib yubormaydi.
   • Hisob saqlangan boʻlsa — internetsiz ham ilova odatdagidek ishlaydi. Hisob yoʻq va internet yoʻq — doʻstona xabar va «Qayta urinish».
   • Token bekor qilingan/bloklangan (401, err:'auth') — hisob ilovadan olib tashlanadi va kirish ekrani qayta chiqadi.
   • Sozlamalar → Hisob: email va kirish usuli; «Chiqish», «Parolni oʻzgartirish» (tiklash oqimi), «Hisobni oʻchirish» (ext59).
   QA: N.appVersion()==='test' boʻlsa ekran faqat localStorage 'gateForce' yoki 'onbForce' bilan yoqiladi (eski testlar hisobsiz ishlaydi). */
(function(){
const T=s=>{try{return t18(s)}catch(e){return s}};
const F=(t,v)=>{try{return t18f(t,v)}catch(e){return t}};
const Lg=(k,d)=>{try{const v=LS.get(k,null);return v==null?d:v}catch(e){return d}};
const Ls=(k,v)=>{try{LS.set(k,v)}catch(e){}};
const safe=f=>{try{return f()}catch(e){return null}};
const E=s=>String(s==null?'':s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const O=()=>window.__o49||{};
const lang=()=>{try{return (typeof uiLang!=='undefined'&&uiLang)||'uz'}catch(e){return 'uz'}};
const acct=()=>safe(()=>O().acct())||Lg('acct',null);
const dev=()=>safe(()=>O().dev())||'';
const api=(p,b)=>{const o=O();return o.api?Promise.resolve(o.api(p,b)):Promise.resolve(null)};
const online=()=>{try{if(N.isOnline)return !!N.isOnline()}catch(e){}return navigator.onLine!==false};
const QA=(()=>{try{return N.appVersion&&N.appVersion()==='test'}catch(e){return false}})();
const enabled=()=>!QA||!!(localStorage.getItem('gateForce')||localStorage.getItem('onbForce'));
/* 11.12 (Akmal, 21.11.2026: «Google authorize majburiy boʻlishi kerak»): kirish majburiy, lekin BIR MARTA — keyin qayta soʻralmaydi.
   products/<id>.json "authRequired":false — ixtiyoriy rejim. QA: localStorage 'authOpt' — eski (ixtiyoriy) oqim sinovlari uchun.
   Birinchi ochilishda internet boʻlmasa — vaqtinchalik ishlashga ruxsat (acctGrace), internet paydo boʻlishi bilan kirish ekrani chiqadi. */
const REQ=(()=>{const P=window.OVZ_PRODUCT||{};if(P.authRequired===false)return false;try{if(QA&&localStorage.getItem('authOpt'))return false}catch(e){}return true})();
const EMRE=/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;
const strong=p=>p.length>=8&&/[A-Za-zА-Яа-яЁёʻʼ]/.test(p)&&/\d/.test(p);
const PRIV='https://ovoza.cloud/privacy',TERMS='https://ovoza.cloud/terms';
const ERR={email:'Email notoʻgʻri',weak:'Parol kamida 8 belgi boʻlsin, harf va raqam qatnashsin',exists:'Bu email bilan hisob bor — parol bilan kiring',
  blocked:'Hisobingiz bloklangan — qoʻllab-quvvatlash bilan bogʻlaning',rate:'Juda koʻp urinish — birozdan soʻng qayta urinib koʻring',smtp:'Kod yuborib boʻlmadi — birozdan soʻng qayta urinib koʻring',
  send:'Kod yuborib boʻlmadi — birozdan soʻng qayta urinib koʻring',code:'Kod notoʻgʻri yoki muddati oʻtgan',bad:'Soʻrov notoʻgʻri — qaytadan urinib koʻring',
  nouser:'Bu email bilan hisob topilmadi',nopw:'Bu hisobda hali parol yoʻq — parol oʻrnating, emailingizga kod yuboramiz',pw:'Parol notoʻgʻri',
  net:'Server bilan aloqa yoʻq — internetni tekshiring',pwshort:'Parolni kiriting',codeLen:'6 raqamli kodni kiriting'};
/* V: m — in | reg | code | reset | rcode ; flow — reg | reset ; ctx — onboarding/sozlamalar chaqiruvi */
let V={m:'in',em:'',pw:'',err:'',errK:'',busy:false,show:false,until:0,flow:'reg',ctx:null};
let timer=0;
function ensure(){let g=$('gate');if(g)return g;g=document.createElement('div');g.id='gate';g.className='gate';g.setAttribute('role','dialog');g.setAttribute('aria-modal','true');g.setAttribute('aria-labelledby','gtH');document.body.appendChild(g);return g}
const isOn=()=>{const g=$('gate');return !!(g&&g.classList.contains('on'))};
function err(k,extra){V.errK=k||'';V.err=k?T(ERR[k]||ERR.net):'';V.extra=extra||'';paintErr()}
function paintErr(){const e=$('gtErr');if(!e)return;e.innerHTML=V.err?E(V.err)+(V.extra||''):'';e.hidden=!V.err;bindExtra()}
function bindExtra(){const r=$('gtToReg');if(r)r.onclick=()=>mode('reg');const l=$('gtToIn');if(l)l.onclick=()=>mode('in');const s=$('gtSetPw');if(s)s.onclick=()=>{V.setpw=true;mode('reg');submit()};
  const sp=$('gtSup');if(sp)sp.onclick=()=>{try{O().supOpen()}catch(e){}}}
function mode(m){readF();V.m=m;V.err='';V.extra='';render();setTimeout(()=>{const f=document.querySelector('#gate input:not([type=hidden])');if(f&&!(navigator.maxTouchPoints>0&&m==='in'))try{f.focus({preventScroll:true})}catch(e){}},60)}
function readF(){const e=$('gtEm'),p=$('gtPw');if(e)V.em=e.value.trim();if(p)V.pw=p.value}
function seg(){return '<div class="gtseg" role="tablist" aria-label="'+E(T('Kirish usuli'))+'"><button type="button" role="tab" id="gtTabIn" aria-selected="'+(V.m==='in')+'">'+E(T('Kirish'))+'</button><button type="button" role="tab" id="gtTabReg" aria-selected="'+(V.m==='reg')+'">'+E(T('Roʻyxatdan oʻtish'))+'</button></div>'}
function pwField(id,lbl,auto){return '<label class="gtl" for="'+id+'">'+E(T(lbl))+'</label><div class="gtpw"><input id="'+id+'" type="'+(V.show?'text':'password')+'" autocomplete="'+auto+'" minlength="8" maxlength="128" value="'+E(V.pw)+'" autocapitalize="off" spellcheck="false">'+
  '<button type="button" class="gteye" id="gtEye" aria-pressed="'+V.show+'" aria-label="'+E(T(V.show?'Parolni yashirish':'Parolni koʻrsatish'))+'">'+(V.show?'🙈':'👁')+'</button></div>'}
function strHint(){const p=V.pw||'';if(!p)return '<p class="gtstr" id="gtStr">'+E(T('Kamida 8 belgi, harf va raqam'))+'</p>';
  const s=(p.length>=8)+(/[A-Za-zА-Яа-яЁё]/.test(p)&&/\d/.test(p))+(p.length>=12||/[^A-Za-z0-9]/.test(p));
  const k=strong(p)?(s>=3?'Kuchli parol':'Yaxshi parol'):'Parol juda oddiy — kamida 8 belgi, harf va raqam';
  return '<p class="gtstr s'+(strong(p)?s:0)+'" id="gtStr"><i aria-hidden="true"><b></b><b></b><b></b></i>'+E(T(k))+'</p>'}
function body(){const off=!online()&&!acct();
  const em='<label class="gtl" for="gtEm">Email</label><input id="gtEm" type="email" inputmode="email" autocomplete="'+(V.m==='reg'?'email':'username')+'" placeholder="name@example.com" value="'+E(V.em)+'" autocapitalize="off" spellcheck="false">';
  let h='';
  if(V.m==='in'||V.m==='reg'){
    h+='<button type="button" class="tb big gtg" id="onbG"><span class="gico" aria-hidden="true">G</span>'+E(T('Google bilan davom etish'))+'</button><div class="gtor" role="separator"><span>'+E(T('yoki'))+'</span></div>'+seg()+
      '<form id="gtF" class="gtf" novalidate>'+em+pwField('gtPw','Parol',V.m==='reg'?'new-password':'current-password')+(V.m==='reg'?strHint():'')+
      '<p class="gterr" id="gtErr" role="alert" hidden></p><button type="submit" class="tb pri big" id="gtGo">'+E(T(V.m==='reg'?'Roʻyxatdan oʻtish':'Kirish'))+'</button>'+
      (V.m==='in'?'<button type="button" class="lnk gtlink" id="gtForgot">'+E(T('Parolni unutdingizmi?'))+'</button>':'')+'</form>'}
  else if(V.m==='code'||V.m==='rcode'){
    h+='<div class="gtstep"><h3>'+E(T('Tasdiqlash kodi'))+'</h3><p>'+E(T('Emailga 6 xonali kod yuborildi'))+': <b class="noi18n">'+E(V.em)+'</b></p></div>'+
      '<form id="gtF" class="gtf" novalidate><label class="gtl" for="gtCode">'+E(T('Kod'))+'</label><input id="gtCode" class="gtcode" type="text" inputmode="numeric" pattern="[0-9]*" maxlength="6" autocomplete="one-time-code" placeholder="••••••">'+
      (V.m==='rcode'?pwField('gtPw','Yangi parol','new-password')+strHint():'')+
      '<p class="gterr" id="gtErr" role="alert" hidden></p><button type="submit" class="tb pri big" id="gtGo">'+E(T(V.m==='rcode'?'Parolni saqlash':'Tasdiqlash'))+'</button>'+
      '<div class="gtrow"><button type="button" class="lnk gtlink" id="gtResend"></button><button type="button" class="lnk gtlink" id="gtBack">'+E(T('Emailni oʻzgartirish'))+'</button></div></form>'}
  else if(V.m==='reset'){
    h+='<div class="gtstep"><h3>'+E(T(V.ctx&&V.ctx.change?'Parolni oʻzgartirish':'Parolni tiklash'))+'</h3><p>'+E(T('Emailingizga 6 xonali kod yuboramiz, soʻng yangi parol oʻrnatasiz.'))+'</p></div>'+
      '<form id="gtF" class="gtf" novalidate>'+em+'<p class="gterr" id="gtErr" role="alert" hidden></p><button type="submit" class="tb pri big" id="gtGo">'+E(T('Kod yuborish'))+'</button>'+
      (V.ctx&&V.ctx.change?'':'<button type="button" class="lnk gtlink" id="gtBack">'+E(T('Kirishga qaytish'))+'</button>')+'</form>'}
  return (off?'<div class="gtoff" id="gtOff" role="status"><b>📶 '+E(T('Internetga ulaning — kirish uchun bir marta internet kerak'))+'</b><button type="button" class="tb" id="gtRetry">'+E(T('Qayta urinish'))+'</button></div>':'')+h+
    '<p class="gtlegal">'+F('Davom etish orqali {a} va {b}ga rozilik bildirasiz.',{a:[0,'<button type="button" class="lnk" id="gtTerms">'+E(T('Foydalanish shartlari'))+'</button>'],b:[0,'<button type="button" class="lnk" id="gtPriv">'+E(T('Maxfiylik siyosati'))+'</button>']})+'</p>'}
function render(){const g=ensure();const change=V.ctx&&V.ctx.change;
  g.innerHTML='<div class="gtw">'+(change?'<button type="button" class="ib gtx" id="gtClose" aria-label="'+E(T('Yopish'))+'">✕</button>':(V.ctx&&V.ctx.onb?'<button type="button" class="ib gtx gtbk" id="gtOnbBack" aria-label="'+E(T('Orqaga'))+'">←</button>':''))+
    '<div class="gthd"><div class="gtlogo" aria-hidden="true">' + '<svg viewBox="0 0 64 64" aria-hidden="true"><rect width="64" height="64" rx="16" fill="#0B7A5F"/><g stroke="#fff" stroke-width="3.2" stroke-linecap="round"><line x1="43" y1="32" x2="55" y2="32"/><line x1="42.2" y1="36.2" x2="53.2" y2="40.8"/><line x1="39.8" y1="39.8" x2="48.3" y2="48.3"/><line x1="36.2" y1="42.2" x2="40.8" y2="53.2"/><line x1="32" y1="43" x2="32" y2="55"/><line x1="27.8" y1="42.2" x2="23.2" y2="53.2"/><line x1="24.2" y1="39.8" x2="15.7" y2="48.3"/><line x1="21.8" y1="36.2" x2="10.8" y2="40.8"/><line x1="21" y1="32" x2="9" y2="32"/><line x1="21.8" y1="27.8" x2="10.8" y2="23.2"/><line x1="24.2" y1="24.2" x2="15.7" y2="15.7"/><line x1="27.8" y1="21.8" x2="23.2" y2="10.8"/><line x1="32" y1="21" x2="32" y2="9"/><line x1="36.2" y1="21.8" x2="40.8" y2="10.8"/><line x1="39.8" y1="24.2" x2="48.3" y2="15.7"/><line x1="42.2" y1="27.8" x2="53.2" y2="23.2"/></g><circle cx="32" cy="32" r="6.5" fill="none" stroke="#FFC447" stroke-width="4.5"/></svg>' + '</div><h2 id="gtH">Ovoza</h2><p class="gtv">'+E(T('Ovozli daftar va til oʻrganish — natijalaringiz hisobingizda saqlanadi va istalgan telefonda tiklanadi.'))+'</p></div>'+
    /* 11.10: «Keyinroq» ekranning yuqori oʻng burchagida — pastga varaqlamasdan koʻrinadi (Akmal skrinshoti, 21.11.2026) */
    (change||REQ?'':'<button type="button" class="lnk gtskip" id="gtLater">'+E(T('Keyinroq'))+'</button>')+
    body()+(change?'':REQ?'<p class="gtlh muted">'+E(T('Kirish bir marta talab qilinadi — natijalar hisobingizda saqlanadi, keyin ilova internetsiz ham ishlaydi va qayta soʻramaydi.'))+'</p>'+(!online()?'<button type="button" class="tb big gtlater" id="gtGrace">'+E(T('Hozircha internetsiz davom etish'))+'</button>':''):'<p class="gtlh muted">'+E(T('Ilova hisobsiz ham toʻliq ishlaydi. Hisobni Profil → Sozlamalar orqali istalgan vaqtda ulash mumkin.'))+'</p>')+'</div>';
  bind();paintErr();try{i18Tree(g)}catch(e){}}
function bind(){const q=id=>$(id);
  if(q('onbG')){q('onbG').onclick=google;try{if(window.feat&&!window.feat('google'))q('onbG').style.display='none'}catch(e){}}
  if(q('gtTabIn'))q('gtTabIn').onclick=()=>mode('in');if(q('gtTabReg'))q('gtTabReg').onclick=()=>mode('reg');
  const tl=document.querySelector('#gate .gtseg');if(tl)tl.onkeydown=e=>{if(e.key==='ArrowRight'||e.key==='ArrowLeft'){mode(V.m==='in'?'reg':'in');setTimeout(()=>{const t=$(V.m==='in'?'gtTabIn':'gtTabReg');if(t)t.focus()},80)}};
  if(q('gtF'))q('gtF').onsubmit=e=>{e.preventDefault();submit()};
  if(q('gtEye'))q('gtEye').onclick=()=>{readF();V.show=!V.show;const p=q('gtPw');const pos=p?p.selectionStart:null;render();const n=q('gtPw');if(n){n.focus();try{if(pos!=null)n.setSelectionRange(pos,pos)}catch(e){}}};
  if(q('gtPw'))q('gtPw').oninput=()=>{V.pw=q('gtPw').value;const s=q('gtStr');if(s){s.outerHTML=strHint();try{i18Tree(q('gtStr'))}catch(e){}}if(V.errK)err('')};
  if(q('gtEm'))q('gtEm').oninput=()=>{if(V.errK)err('')};
  if(q('gtCode'))q('gtCode').oninput=()=>{const c=q('gtCode');c.value=c.value.replace(/\D/g,'').slice(0,6);if(V.errK)err('');if(c.value.length===6&&V.m==='code')submit()};
  if(q('gtForgot'))q('gtForgot').onclick=()=>{readF();mode('reset')};
  if(q('gtBack'))q('gtBack').onclick=()=>mode(V.m==='reset'?'in':(V.flow==='reset'?'reset':'reg'));
  if(q('gtResend'))tick();
  if(q('gtRetry'))q('gtRetry').onclick=()=>{render();if(!online())try{toast(T('Internet hali yoʻq'))}catch(e){}};
  if(q('gtTerms'))q('gtTerms').onclick=()=>openUrl(TERMS);if(q('gtPriv'))q('gtPriv').onclick=()=>openUrl(PRIV);
  if(q('gtClose'))q('gtClose').onclick=()=>hide();
  if(q('gtOnbBack'))q('gtOnbBack').onclick=()=>onbBack();
  if(q('gtLater'))q('gtLater').onclick=()=>later();
  if(q('gtGrace'))q('gtGrace').onclick=()=>{Ls('acctGrace',Date.now());const c=V.ctx;hide(true);V.ctx=null;if(c&&c.onLater)c.onLater();try{toast(T('Internet paydo boʻlganda bir marta kirish soʻraladi'))}catch(e){}}}
/* «Keyinroq»: ilova hisobsiz davom etadi, kirish ekrani oʻzi boshqa chiqmaydi */
function later(){Ls('acctLater',Date.now());const c=V.ctx;hide(true);V.ctx=null;clearInterval(timer);
  if(c&&c.onLater){try{c.onLater()}catch(e){}}else{try{toast(T('Hisobni Profil → Sozlamalar orqali istalgan vaqtda ulash mumkin'))}catch(e){}}}
function openUrl(u){try{if(N.openUrl){N.openUrl(u);return}}catch(e){}try{window.open(u)}catch(e){}}
function tick(){clearInterval(timer);const b=$('gtResend');if(!b)return;const up=()=>{const s=Math.ceil((V.until-Date.now())/1000),bb=$('gtResend');if(!bb){clearInterval(timer);return}
    if(s>0){bb.disabled=true;bb.textContent=F('Kodni qayta yuborish ({n} s)',{n:s})}else{bb.disabled=false;bb.textContent=T('Kodni qayta yuborish');clearInterval(timer)}};
  up();timer=setInterval(up,1000);b.onclick=async()=>{if(Date.now()<V.until)return;await sendCode(V.flow,true)}}
function busy(on){V.busy=on;const b=$('gtGo');if(b){b.disabled=on;b.classList.toggle('ld',on);b.setAttribute('aria-busy',String(on))}const g=$('onbG');if(g)g.disabled=on}
async function sendCode(flow,resend){busy(true);const r=flow==='reset'?await api('/auth/email/reset',{email:V.em,lang:lang()}):await api('/auth/email/register',{email:V.em,password:V.pw,lang:lang()});busy(false);
  if(r&&r.ok){V.flow=flow;V.until=Date.now()+60e3;if(!resend||V.m!=='code'&&V.m!=='rcode'){V.m=flow==='reset'?'rcode':'code';if(flow==='reset')V.pw='';render();setTimeout(()=>{const c=$('gtCode');if(c)try{c.focus()}catch(e){}},80)}else{tick();try{toast(T('Kod qayta yuborildi'))}catch(e){}}return true}
  const k=r?r.err:'net';
  if(k==='exists'){V.m='in';render();err('exists')}else err(ERR[k]?k:'net',k==='blocked'?supLink():'');return false}
const supLink=()=>' <button type="button" class="lnk" id="gtSup">'+E(T('Yordam'))+'</button>';
async function submit(){if(V.busy)return;readF();const c=$('gtCode');
  if(!online()){render();err('net');return}
  if(V.m==='in'||V.m==='reg'||V.m==='reset'){if(!EMRE.test(V.em)){err('email');const e=$('gtEm');if(e)e.focus();return}}
  if(V.m==='in'){if(!V.pw){err('pwshort');$('gtPw').focus();return}
    busy(true);const r=await api('/auth/email/login',{email:V.em,password:V.pw,dev:dev()});busy(false);
    if(r&&r.ok&&r.token)return done(r.email||V.em,r.token,'email');
    const k=r?r.err:'net';
    if(k==='nouser')err('nouser',' <button type="button" class="lnk" id="gtToReg">'+E(T('Roʻyxatdan oʻtish'))+'</button>');
    else if(k==='nopw')err('nopw',' <button type="button" class="lnk" id="gtSetPw">'+E(T('Parol oʻrnatish'))+'</button>');
    else if(k==='pw'){err('pw',' <button type="button" class="lnk" id="gtForgot2">'+E(T('Parolni unutdingizmi?'))+'</button>');const f=$('gtForgot2');if(f)f.onclick=()=>mode('reset');const p=$('gtPw');if(p){p.select&&p.select();p.focus()}}
    else err(ERR[k]?k:'net',k==='blocked'?supLink():'');return}
  if(V.m==='reg'){if(!strong(V.pw)){err('weak');$('gtPw').focus();return}return sendCode('reg')}
  if(V.m==='reset')return sendCode('reset');
  if(V.m==='code'||V.m==='rcode'){const code=c?c.value.trim():'';if(!/^\d{6}$/.test(code)){err('codeLen');if(c)c.focus();return}
    if(V.m==='rcode'&&!strong(V.pw)){err('weak');$('gtPw').focus();return}
    busy(true);const r=V.m==='code'?await api('/auth/email/register/verify',{email:V.em,password:V.pw,code,dev:dev()}):await api('/auth/email/reset/verify',{email:V.em,code,password:V.pw,dev:dev()});busy(false);
    if(r&&r.ok&&r.token)return done(r.email||V.em,r.token,'email',V.m==='rcode');
    const k=r?r.err:'net';err(ERR[k]?k:'net',k==='blocked'?supLink():'');if(k==='code'&&c){c.select&&c.select();c.focus()}}}
/* Google: N.googleSignIn(id) → App.onApi(id, {ok,idToken,email,name}) → /auth/google */
const GW={};let gseq=0;
const _on=App.onApi;App.onApi=function(id,r){const f=GW[id];if(f){delete GW[id];let j=null;try{j=r?JSON.parse(r):null}catch(e){}f(j);return}if(_on)return _on.apply(this,arguments)};
function gsign(){return new Promise(ok=>{if(!N.googleSignIn){ok({ok:false,err:'na'});return}const id='gt'+(++gseq);GW[id]=ok;setTimeout(()=>{if(GW[id]){delete GW[id];ok({ok:false,err:'timeout'})}},120000);
  try{const c=safe(()=>window.__o64.cfg().googleClientId)||safe(()=>window.__o50.cfg().googleClientId);if(N.googleClient)N.googleClient(c||'498232726322-05dk6p2l85dotvifctecueqe8r6hi85q.apps.googleusercontent.com')}catch(e){}
  try{N.googleSignIn(id)}catch(e){delete GW[id];ok({ok:false,err:'na'})}})}
async function google(){if(V.busy)return;if(!online()){render();err('net');return}busy(true);const g=await gsign();
  if(!g||!g.ok){busy(false);const e=String(g&&g.err||'');if(/^cancel/.test(e))return;
    if(/client ID/i.test(e)||e==='na'){V.errK='gna';V.err=T('Google orqali kirish hali sozlanmagan — email va parol bilan davom eting');V.extra='';paintErr();return}
    if(/^nocred/.test(e)){V.errK='gnc';V.err=T('Google hisobini tanlab boʻlmadi — email va parol bilan davom eting');V.extra='';paintErr();return}
    V.errK='gx';V.err=T('Google orqali kirib boʻlmadi')+(e?': '+e.slice(0,80):'');V.extra='';paintErr();return}
  const r=await api('/auth/google',{dev:dev(),idToken:g.idToken});busy(false);
  if(r&&r.ok&&r.token){if(!Lg('profile',{}).name&&(r.name||g.name))try{const p=Lg('profile',{})||{};p.name=r.name||g.name;LS.set('profile',p);if(typeof prof!=='undefined'&&prof&&!prof.name)prof.name=p.name}catch(e){}
    return done(r.email||g.email,r.token,'google')}
  const k=r?r.err:'net';err(ERR[k]?k:'net',k==='blocked'?supLink():'')}
async function done(email,token,how,pwChanged){const o=O();try{o.setAcct?o.setAcct({email,token}):Ls('acct',{email,token})}catch(e){Ls('acct',{email,token})}Ls('acctM',how);
  const ctx=V.ctx;V={m:'in',em:'',pw:'',err:'',errK:'',busy:false,show:false,until:0,flow:'reg',ctx:null};clearInterval(timer);hide(true);
  try{toast(T(pwChanged?'Yangi parol saqlandi':'Hisob ulandi'))}catch(e){}
  if(ctx&&ctx.onDone){try{await ctx.onDone(token)}catch(e){}}else await pull(token);
  try{if($('set')&&$('set').classList.contains('on'))setRender()}catch(e){}try{if($('pf')&&$('pf').classList.contains('on'))pfRender()}catch(e){}}
/* profil: serverdagi maʼlumot telefonda boʻsh maydonlarni toʻldiradi (ext50 bilan bir xil) */
async function pull(token){const r=await api('/profile',{dev:dev(),token,op:'get'});const s=r&&r.ok&&r.profile;if(!s||typeof s!=='object')return;
  try{const p=(typeof prof!=='undefined'&&prof)||Lg('profile',{})||{};['name','gender','birthYear','avatar','mode'].forEach(k=>{if(s[k]&&!p[k])p[k]=s[k]});
    if(Array.isArray(s.purposes)&&!(p.purposes||[]).length)p.purposes=s.purposes.slice();if(s.goal&&s.goal.lang&&!p.goal)p.goal=s.goal;LS.set('profile',p)}catch(e){}}
/* koʻrsatish / yashirish */
function show(ctx){if(!enabled()&&!(ctx&&ctx.force))return false;const g=ensure();const keepEm=V.em;
  if(ctx&&ctx.change){V.ctx=ctx;V.m='reset';V.em=ctx.email||keepEm}else{V.ctx=ctx||V.ctx||null;if(!['in','reg','code','rcode','reset'].includes(V.m))V.m='in'}
  render();document.querySelectorAll('.pksh.on').forEach(s=>{if(s.id!=='gate')s.classList.remove('on')});g.classList.add('on');document.documentElement.classList.add('gated');
  setTimeout(()=>{const h=$('gtH');if(h){h.setAttribute('tabindex','-1');try{h.focus({preventScroll:true})}catch(e){}}},120);return true}
function hide(ok){const g=$('gate');if(g)g.classList.remove('on');document.documentElement.classList.remove('gated');if(!ok&&V.ctx&&V.ctx.change)V.ctx=null}
function onbBack(){const c=V.ctx;hide(true);V.ctx=null;if(c&&c.onBack)c.onBack()}
/* hisob kerakmi: hisob yoʻq, onboarding tanishtiruv ekranida emas */
function need(){if(!enabled()||acct())return false;if(!REQ&&Lg('acctLater',0))return false;if(REQ&&!online()&&Lg('acctGrace',0))return false;const o=$('onb');if(o&&o.classList.contains('on'))return false;return true}
function check(){if(need()&&!isOn())show(null);else if(isOn()&&acct()&&!(V.ctx&&V.ctx.change))hide(true)}
setTimeout(check,900);setInterval(()=>{if(!document.hidden)check()},4000);
document.addEventListener('visibilitychange',()=>{if(!document.hidden){check();if(isOn()&&$('gtOff')&&online())render()}});
window.addEventListener('online',()=>{if(isOn())render()});
try{const _b=App2.back;App2.back=function(){if(isOn()){if(V.ctx&&V.ctx.change){hide();return true}if(V.ctx&&V.ctx.onb){onbBack();return true}
  if(V.m!=='in'&&V.m!=='reg'){mode(V.m==='reset'?'in':'reg');return true}if(REQ){try{toast(T('Davom etish uchun hisobingizga kiring'))}catch(e){}return true}later();return true}return _b.apply(this,arguments)}}catch(e){}
/* chiqish / hisob olib tashlansa — darhol kirish ekrani */
function hookAcct(){const o=window.__o49;if(!o||o.__h66)return;o.__h66=1;const sa=o.setAcct;o.setAcct=function(a){const r=sa.apply(this,arguments);if(!a){try{localStorage.removeItem('acctM');localStorage.removeItem('acctStale')}catch(e){}Ls('acctLater',Date.now())}else{try{localStorage.removeItem('acctStale');localStorage.removeItem('acctGrace')}catch(e){}}return r};
  const ap=o.api;o.api=function(path,body){const p=Promise.resolve(ap.apply(this,arguments));if(body&&body.token&&String(path).indexOf('/auth/')!==0)p.then(r=>{if(r&&(r.err==='auth'||r.err==='blocked'||r.status===401||/^(not authenticated|unauthorized|invalid token|token)/i.test(String(r.detail||''))))revoke(r.err==='blocked')});return p}}
hookAcct();setTimeout(hookAcct,0);setTimeout(hookAcct,300);
function revoke(blocked){const a=acct();if(!a)return;
  if(blocked){try{O().setAcct(null)}catch(e){Ls('acct',null)}try{toast(T('Hisobingiz bloklangan — qoʻllab-quvvatlash bilan bogʻlaning'))}catch(e){}return}
  /* 11.8: muddati tugagan token — hisob saqlanadi, ilova ishlayveradi; Sozlamalar → Hisob: «Qayta ulash» */
  if(!Lg('acctStale',0)){Ls('acctStale',Date.now());try{toast(T('Hisobni qayta ulash kerak — Sozlamalar → Hisob'))}catch(e){}}}
/* ishga tushganda: saqlangan token hali amaldami (internet boʻlsa) */
setTimeout(()=>{const a=acct();if(!a||!a.token||!online()||!enabled())return;api('/profile',{dev:dev(),token:a.token,op:'get'})},6500);

/* ======================= Sozlamalar → Hisob ======================= */
function accFix(){const s=$('accSec');if(!s||s.querySelector('#accPw'))return;const a=acct();if(!a)return;
  if(Lg('acctStale',0)&&!s.querySelector('#accRe')){const p0=s.querySelector('p');const h='<p class="accStale" role="status">⚠️ '+E(T('Hisobni qayta ulash kerak — maʼlumotlar telefonda saqlanmoqda'))+' <button type="button" class="lnk" id="accRe">'+E(T('Qayta ulash'))+'</button></p>';
    if(p0)p0.insertAdjacentHTML('afterend',h);else s.insertAdjacentHTML('afterbegin',h);const rb=$('accRe');if(rb)rb.onclick=()=>show({force:true,re:true})}
  const how=Lg('acctM','')==='google'?'Google':T('Email va parol');
  const p=s.querySelector('p');if(p&&!s.querySelector('.accHow'))p.insertAdjacentHTML('afterend','<p class="muted accHow">'+E(T('Kirish usuli'))+': <b>'+E(how)+'</b></p>');
  const row=s.querySelector('.rowb');if(row){const out=$('accOut');const b=document.createElement('button');b.className='tb';b.id='accPw';b.type='button';b.textContent=T('Parolni oʻzgartirish');
    b.onclick=()=>show({change:true,email:a.email,force:true});if(out)out.after(b);else row.prepend(b)}}
try{const _sr=setRender;setRender=function(){const r=_sr.apply(this,arguments);try{accFix()}catch(e){}return r}}catch(e){}
new MutationObserver(()=>{if($('accSec')&&!$('accPw')&&acct())accFix()}).observe(document.body,{childList:true,subtree:true});

const TR={'Kirish bir marta talab qilinadi — natijalar hisobingizda saqlanadi, keyin ilova internetsiz ham ishlaydi va qayta soʻramaydi.':['Вход нужен один раз — результаты сохраняются в аккаунте, потом приложение работает и без интернета и больше не спрашивает.','Sign-in is needed once — your results are saved to your account; afterwards the app works offline and never asks again.'],'Hozircha internetsiz davom etish':['Пока продолжить без интернета','Continue offline for now'],'Internet paydo boʻlganda bir marta kirish soʻraladi':['Когда появится интернет, нужно будет один раз войти','You will be asked to sign in once when you are online'],'Davom etish uchun hisobingizga kiring':['Войдите в аккаунт, чтобы продолжить','Sign in to continue'],'Keyinroq':['Позже','Later'],'Ilova hisobsiz ham toʻliq ishlaydi. Hisobni Profil → Sozlamalar orqali istalgan vaqtda ulash mumkin.':['Приложение полностью работает и без аккаунта. Подключить его можно в любой момент: Профиль → Настройки.','The app works fully without an account. You can connect one any time in Profile → Settings.'],
 'Hisobni Profil → Sozlamalar orqali istalgan vaqtda ulash mumkin':['Аккаунт можно подключить в любой момент: Профиль → Настройки','You can connect an account any time in Profile → Settings'],
 'Hisobni qayta ulash kerak — Sozlamalar → Hisob':['Нужно переподключить аккаунт — Настройки → Аккаунт','Please reconnect your account — Settings → Account'],
 'Hisobni qayta ulash kerak — maʼlumotlar telefonda saqlanmoqda':['Нужно переподключить аккаунт — данные сохраняются на телефоне','Please reconnect your account — your data is kept on the phone'],'Qayta ulash':['Переподключить','Reconnect'],
 'Kirish':['Войти','Sign in'],'Roʻyxatdan oʻtish':['Регистрация','Sign up'],'Kirish usuli':['Способ входа','Sign-in method'],'Google bilan davom etish':['Продолжить с Google','Continue with Google'],'yoki':['или','or'],
 'Parol':['Пароль','Password'],'Yangi parol':['Новый пароль','New password'],'Parolni koʻrsatish':['Показать пароль','Show password'],'Parolni yashirish':['Скрыть пароль','Hide password'],
 'Kamida 8 belgi, harf va raqam':['Минимум 8 символов, буквы и цифры','At least 8 characters, with letters and digits'],'Kuchli parol':['Надёжный пароль','Strong password'],'Yaxshi parol':['Хороший пароль','Good password'],
 'Parol juda oddiy — kamida 8 belgi, harf va raqam':['Слишком простой пароль — минимум 8 символов, буквы и цифры','Password too simple — at least 8 characters, letters and digits'],
 'Parolni unutdingizmi?':['Забыли пароль?','Forgot password?'],'Tasdiqlash kodi':['Код подтверждения','Verification code'],'Emailga 6 xonali kod yuborildi':['На почту отправлен 6-значный код','A 6-digit code was sent to'],
 'Kod':['Код','Code'],'Parolni saqlash':['Сохранить пароль','Save password'],'Tasdiqlash':['Подтвердить','Confirm'],'Emailni oʻzgartirish':['Изменить email','Change email'],
 'Parolni oʻzgartirish':['Изменить пароль','Change password'],'Parolni tiklash':['Восстановление пароля','Reset password'],'Emailingizga 6 xonali kod yuboramiz, soʻng yangi parol oʻrnatasiz.':['Мы отправим 6-значный код на вашу почту, затем вы зададите новый пароль.','We will email you a 6-digit code, then you set a new password.'],
 'Kod yuborish':['Отправить код','Send code'],'Kirishga qaytish':['Вернуться ко входу','Back to sign in'],'Internetga ulaning — kirish uchun bir marta internet kerak':['Подключитесь к интернету — для входа он нужен один раз','Connect to the internet — you need it once to sign in'],
 'Qayta urinish':['Повторить','Try again'],'Internet hali yoʻq':['Интернета пока нет','Still no internet'],'Davom etish orqali {a} va {b}ga rozilik bildirasiz.':['Продолжая, вы соглашаетесь с документами: {a} и {b}.','By continuing you agree to the {a} and the {b}.'],
 'Foydalanish shartlari':['Условия использования','Terms of use'],'Maxfiylik siyosati':['Политика конфиденциальности','Privacy policy'],
 'Ovozli daftar va til oʻrganish — natijalaringiz hisobingizda saqlanadi va istalgan telefonda tiklanadi.':['Голосовой блокнот и изучение языков — результаты сохраняются в аккаунте и восстанавливаются на любом телефоне.','Voice notebook and language learning — your progress is saved to your account and restored on any phone.'],
 'Kodni qayta yuborish ({n} s)':['Отправить код повторно ({n} с)','Resend code ({n} s)'],'Kodni qayta yuborish':['Отправить код повторно','Resend code'],'Kod qayta yuborildi':['Код отправлен повторно','Code sent again'],
 'Email notoʻgʻri':['Неверный email','Invalid email'],'Parol kamida 8 belgi boʻlsin, harf va raqam qatnashsin':['Пароль — минимум 8 символов, буквы и цифры','Password must be at least 8 characters with a letter and a digit'],
 'Bu email bilan hisob bor — parol bilan kiring':['Аккаунт с этим email уже есть — войдите с паролем','An account with this email already exists — sign in with your password'],
 'Hisobingiz bloklangan — qoʻllab-quvvatlash bilan bogʻlaning':['Ваш аккаунт заблокирован — обратитесь в поддержку','Your account is blocked — please contact support'],
 'Juda koʻp urinish — birozdan soʻng qayta urinib koʻring':['Слишком много попыток — попробуйте чуть позже','Too many attempts — please try again a little later'],
 'Kod yuborib boʻlmadi — birozdan soʻng qayta urinib koʻring':['Не удалось отправить код — попробуйте чуть позже','Could not send the code — please try again a little later'],
 'Kod notoʻgʻri yoki muddati oʻtgan':['Код неверный или устарел','The code is wrong or has expired'],'Soʻrov notoʻgʻri — qaytadan urinib koʻring':['Некорректный запрос — попробуйте ещё раз','Invalid request — please try again'],
 'Bu email bilan hisob topilmadi':['Аккаунт с этим email не найден','No account found with this email'],'Bu hisobda hali parol yoʻq — parol oʻrnating, emailingizga kod yuboramiz':['У этого аккаунта ещё нет пароля — задайте его, мы отправим код на почту','This account has no password yet — set one and we will email you a code'],
 'Parol oʻrnatish':['Задать пароль','Set a password'],'Parol notoʻgʻri':['Неверный пароль','Wrong password'],'Server bilan aloqa yoʻq — internetni tekshiring':['Нет связи с сервером — проверьте интернет','No connection to the server — check your internet'],
 'Parolni kiriting':['Введите пароль','Enter your password'],'6 raqamli kodni kiriting':['Введите 6-значный код','Enter the 6-digit code'],
 'Google orqali kirish hali sozlanmagan — email va parol bilan davom eting':['Вход через Google пока не настроен — продолжите с email и паролем','Google sign-in is not set up yet — continue with email and password'],
 'Google hisobini tanlab boʻlmadi — email va parol bilan davom eting':['Не удалось выбрать аккаунт Google — продолжите с email и паролем','Could not pick a Google account — continue with email and password'],
 'Google orqali kirib boʻlmadi':['Не удалось войти через Google','Could not sign in with Google'],'Hisob ulandi':['Аккаунт подключён','Signed in'],'Yangi parol saqlandi':['Новый пароль сохранён','New password saved'],
 'Sessiya tugadi — qaytadan kiring':['Сеанс завершён — войдите снова','Your session has ended — please sign in again'],'Email va parol':['Email и пароль','Email and password'],
 'Davom etish uchun hisobingizga kiring yoki roʻyxatdan oʻting.':['Чтобы продолжить, войдите или зарегистрируйтесь.','To continue, sign in or create an account.'],'Yordam':['Помощь','Help'],'Yopish':['Закрыть','Close'],'Orqaga':['Назад','Back']};
try{for(const k in TR)if(!I18.map.has(k))I18.map.set(k,TR[k])}catch(e){}
window.__o66={required:()=>REQ,show,hide,need,check,isOn,state:()=>Object.assign({},V,{pw:V.pw?'***':''}),revoke,enabled};
})();
