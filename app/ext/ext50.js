/* ===================== v10.0 · ext50: Onboarding va roʻyxatdan oʻtish — yoʻriqnoma, hisob (Google/email), til, maqsad, daraja testi (en/ru/uz), individual dastur, «?» koʻrsatmalar, Qoʻllanma ===================== */
(function(){
const T=s=>{try{return t18(s)}catch(e){return s}};
const safe=f=>{try{return f()}catch(e){return null}};
const ea=s=>String(s||'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const o49=()=>window.__o49||null;
const api=(p,b)=>{const o=o49();return o&&o.api?o.api(p,b):Promise.resolve(null)};
const dev=()=>{const o=o49();return o&&o.dev?o.dev():''};
const acct=()=>{const o=o49();return o&&o.acct?o.acct():LS.get('acct',null)};
const setAcct=a=>{const o=o49();if(o&&o.setAcct)o.setAcct(a);else LS.set('acct',a)};
const QA=(()=>{try{return N.appVersion&&N.appVersion()==='test'&&!localStorage.getItem('onbForce')}catch(e){return false}})();
const YEAR=new Date().getFullYear();
const LANGS=['en','ru','uz'],LNAME={en:'Ingliz tili',ru:'Rus tili',uz:'Oʻzbek tili'},UIL={uz:'Oʻzbekcha',ru:'Русский',en:'English'};
const PURP=[['read','📖','Kitob oʻqish'],['audio','🎧','Ovozli oʻqish (audiokitob)'],['dict','🎙️','Diktovka / ovozli daftar'],['notes','📝','Qaydlar va skaner'],['en','🇬🇧','Ingliz tilini oʻrganish'],['ru','🇷🇺','Rus tilini oʻrganish'],['uz','🇺🇿','Oʻzbek tilini oʻrganish'],['vocab','🔤','Lugʻat va tarjima'],['ielts','🎓','IELTS tayyorgarlik'],['pron','🗣️','Talaffuz'],['gram','📐','Grammatika'],['school','🏫','Maktab / oʻquvchi'],['work','💼','Ish hujjatlari']];
const MODES=[['pro','💼','Professional','Toʻliq imkoniyatlar, barcha boʻlimlar ochiq.'],['simple','🔆','Oddiy','Katta shrift, kam menyu, eng kerakli tugmalar.'],['kids','🧒','Bolalar','Yorqin ranglar, yulduzchalar va oʻyin uslubidagi mashqlar.'],['elder','👓','Keksalar','Yuqori kontrast, juda katta shrift, tugmalar ovoz bilan aytiladi.']];
const STEPS=['intro','acct','lang','purpose','level','goal','mode','done'];
let CFG=LS.get('cfg10',{});
let S=null,LT=null;
/* ---------- umumiy yordamchilar ---------- */
function ill(ic,c1,c2){return '<svg class="onbill" viewBox="0 0 160 160" aria-hidden="true"><defs><linearGradient id="og'+ic+'" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="'+c1+'"/><stop offset="1" stop-color="'+c2+'"/></linearGradient></defs><circle cx="80" cy="80" r="64" fill="url(#og'+ic+')" stroke="none"/><circle cx="128" cy="36" r="10" fill="'+c2+'" opacity=".5" stroke="none"/><circle cx="30" cy="120" r="7" fill="'+c1+'" opacity=".6" stroke="none"/><circle cx="136" cy="118" r="5" fill="#fff" opacity=".7" stroke="none"/><g transform="translate(44 44) scale(3)" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'+(IC[ic]||IC.grid)+'</g></svg>'}
const SLIDES=[['library','#2F6BFF','#9DB7FF','Kutubxona','Telefoningizdagi kitoblarni (PDF, EPUB, FB2, DOCX…) oching, matnni belgilang, qayd qoldiring va ovozli oʻqishni yoqing — ilova kitobni sizga oʻqib beradi.'],
 ['book','#00B894','#5EE6BF','Lugʻat','Soʻzni bossangiz — talaffuz, maʼnosi, tarjimasi va misollar chiqadi. Soʻzlarni daftarga qoʻshing: takrorlash tizimi ularni unutilgunga qadar eslatadi.'],
 ['mic','#FF6B35','#FFA07A','Ovozli daftar','Gapiring — ilova matnga aylantiradi (internetsiz ham). Diktovka, tarjima, ovozli oʻqish va fayllarga eksport bir joyda.'],
 ['notes','#7C3AED','#C084FC','Qaydlar','Matn, rasm, qoʻlyozma va skaner — barchasi qaydlarda. Papkalar, qulf, PDF ga saqlash va ikki telefon oʻrtasida sinxron.'],
 ['grad','#F59E0B','#FBBF24','Oʻquv markazi','Kurs, grammatika, diktant, talaffuz, oʻqish va IELTS — daraja testi qaysi bosqichdan boshlashni koʻrsatadi, kunlik reja maqsadga yetaklaydi.'],
 ['user','#DB2777','#F472B6','Profil','Natijalar, seriya, nishonlar va individual dasturingiz. Sozlamalarda rejimni (Professional / Oddiy / Bolalar / Keksalar) oʻzgartirish mumkin.']];
function uiLangNow(){return typeof uiLang!=='undefined'?uiLang:'uz'}
function ensure(){if($('onb'))return;const s=document.createElement('section');s.id='onb';s.className='screen xs onbScr';s.setAttribute('aria-label','Onboarding');
  s.innerHTML='<div class="onbTop"><button class="ib" id="onbBack" aria-label="'+T('Orqaga')+'">'+svg('back')+'</button><div class="onbProg" id="onbProg" aria-hidden="true"></div><button class="lnk onbSkip" id="onbSkip">'+T('Keyinroq')+'</button></div><div class="scroll onbBody" id="onbBody"></div><div class="onbFoot" id="onbFoot"></div>';
  document.body.appendChild(s);$('onbBack').onclick=back;$('onbSkip').onclick=()=>skipAll()}
function prog(){const V=STEPS.filter(k=>k===S.step||!(quick(k,1)||(k==='level'||k==='goal')&&!langQueue().length)),i=V.indexOf(S.step);$('onbProg').innerHTML=V.map((k,j)=>'<i class="'+(j<i?'d':j===i?'c':'')+'"></i>').join('')}
function foot(html){$('onbFoot').innerHTML=html||'';i18Tree($('onbFoot'))}
function body(html){const B=$('onbBody');B.innerHTML=html;B.scrollTop=0;i18Tree(B);return B}
function go(step){S.step=step;render()}
/* 11.8: birinchi ishga tushish ≤ 60 s — tanishtiruvdagi til tanlovi «Ilova tili» qadamini, mahsulotda oldindan
   belgilangan maqsadlar «Maqsad» qadamini, birinchi marta «Rejim» qadamini (tavsiya etilgan rejim jimgina qoʻllanadi) oʻtkazib yuboradi;
   qayta sozlashda (Profil → «Sozlashni qayta boshlash») barcha qadamlar koʻrinadi. */
function quick(n,pure){if(S.rerun)return false;
  if(n==='lang')return true;
  if(n==='purpose')return !!(window.OVZ_PRODUCT&&OVZ_PRODUCT.id!=='ovoza'&&S.purposes.length);
  if(n==='mode'){if(!pure&&!S.modeTouched){const sug=suggestMode();if(sug)S.mode=sug}return true}
  /* 11.10: «Maqsad» soʻralmaydi — keyingi daraja, 3 oy, kuniga 20 daqiqa; Profil → «Mening dasturim»da oʻzgartiriladi */
  if(n==='goal'){if(!pure)goalDef();return true}
  return false}
function goalDef(){const q=langQueue();if(!q.length)return;if(!S.goal.lang||!q.includes(S.goal.lang))S.goal.lang=q[0];const ci=LV.indexOf(S.levels[S.goal.lang]||'A1');if(!S.goal.level||LV.indexOf(S.goal.level)<=ci)S.goal.level=LV[Math.min(5,ci+1)]}
function nextStep(){let i=STEPS.indexOf(S.step),n;
  for(;;){n=STEPS[++i];if(!n)break;if((n==='level'||n==='goal')&&!langQueue().length)continue;if(quick(n))continue;break}
  /* 11.10: til oʻrganilmasa yakuniy xulosa oynasi ham koʻrsatilmaydi — toʻgʻridan-toʻgʻri ilovaga */
  if(!n||n==='done'){if(!S.rerun&&!langQueue().length){finish(false);return}n='done'}
  go(n)}
function prevStep(){let i=STEPS.indexOf(S.step),p;
  for(;;){p=STEPS[--i];if(!p)break;if((p==='goal'||p==='level')&&!langQueue().length)continue;if(quick(p))continue;break}
  if(p)go(p);else close(false)}
function langQueue(){return LANGS.filter(l=>S.purposes.includes(l))}
/* ---------- boshlash / yopish ---------- */
function start(o){o=o||{};ensure();
  const p=prof||{};S={step:o.from||'intro',slide:0,view:'',name:p.name||'',email:(acct()||{}).email||p.email||'',gender:p.gender||'',birthYear:p.birthYear||'',purposes:(p.purposes||[]).slice(),levels:Object.assign({},LS.get('levels',{})),lvI:0,goal:Object.assign({lang:'',level:'',months:3,date:'',min:20},p.goal||{}),mode:p.mode||LS.get('mode','pro'),waitPl:false,rerun:!!o.from||!!LS.get('onb',null)};
  document.querySelectorAll('.modal.on,#pkSheet.on').forEach(m=>m.classList.remove('on'));
  scr('onb');try{tabSync()}catch(e){}render();
  if(!CFG.loadedAt)api('/config').then(r=>{if(r&&typeof r==='object'){CFG=Object.assign({},r,{loadedAt:Date.now()});LS.set('cfg10',CFG)}})}
function close(done){S=null;LT=null;scr('onb',false);try{tabSync()}catch(e){}if(done){okAnim();setTimeout(()=>{try{navTo('hub')}catch(e){}},30)}}
/* 11.10: «tayyor» belgisi — 0,9 soniyalik chizilgan ✓ (bosishlarni toʻsmaydi) */
function okAnim(){try{if(matchMedia('(prefers-reduced-motion: reduce)').matches)return;const d=document.createElement('div');d.id='onbOk';d.setAttribute('aria-hidden','true');d.innerHTML='<svg viewBox="0 0 80 80"><circle cx="40" cy="40" r="34"/><path d="M25 41l10 10 20-22"/></svg>';document.body.appendChild(d);setTimeout(()=>d.remove(),1000)}catch(e){}}
async function skipAll(){const req=safe(()=>window.__o66.required());
  if(!acct()&&gateNeed()&&(req||!LS.get('acctLater',0))&&S.step!=='done'){if(S.step!=='acct'){go('acct');return}if(req){toast(T('Davom etish uchun hisobingizga kiring'));gateOpen();return}}
  if(S.step==='done'||S.step==='intro'&&!S.rerun){finish(true);return}
  const y=await askSheet(T('Sozlashni keyinroq davom ettirasizmi?'),T('Ilova hozir ham toʻliq ishlaydi. Hisob, maqsad va dasturni Profil → Sozlamalar orqali istalgan vaqtda sozlash mumkin.'),{ok:'Keyinroq',cancel:'Davom etish'});if(y)finish(true)}
function back(){if(S.step==='intro'){if(S.slide>0){slideTo(S.slide-1);return}if(S.rerun)close(false);return}
  if(S.view){S.view='';render();return}prevStep()}
/* ---------- 1. Yoʻriqnoma slaydlari ---------- */
/* 11.10 (Akmal, 21.11.2026: «ortiqcha soʻrovnomani qisqartirish, keragini qoldirish, animatsiyani koʻpaytirish»):
   olti slayd oʻrniga bitta jonli ekran — ilova nomi, bir jumla va uchta imkoniyat; tugma bitta: «Boshlash».
   Toʻliq tanishtiruv (SLIDES) Sozlamalar → Yordam → «Qoʻllanma»da qoladi. */
const WEL={ovoza:[['mic','Gapirib yozing','Nutq matnga aylanadi — internetsiz ham'],['speaker','Tinglang','Kitob va hujjatni oʻzbekcha ovoz oʻqib beradi'],['book','Oʻrganing','Katta lugʻat va kunlik 10 daqiqalik reja']],
 reader:[['library','Kitobni oching','PDF, EPUB, DOCX, havola yoki surat'],['speaker','Tinglang','Oʻzbekcha ovoz, tezlik va uyqu taymeri'],['book','Soʻzni bosing','Maʼnosi va tarjimasi shu zahoti chiqadi']],
 english:[['grad','Kuniga 10 daqiqa','Yangi soʻz, takrorlash va bitta mashq'],['book','Katta lugʻat','Izoh, misol va talaffuz — oʻzbekcha tushuntirish bilan'],['target','Oʻz darajangizdan','Qisqa test qayerdan boshlashni koʻrsatadi']],
 diary:[['mic','Gapirib yozing','Ovozingiz matnga aylanadi'],['notes','Har kuni bir yozuv','Taqvim, eslatma va «shu kuni» xotiralari'],['user','Faqat sizniki','Yozuvlar telefonda, qulf ostida']]};
function rIntro(){const P=window.OVZ_PRODUCT||{},id=P.id||'ovoza',L=uiLangNow(),tg=P.tagline||{},F=WEL[id]||WEL.ovoza;
  const B=body('<div class="onbW"><div class="w97logo" aria-hidden="true"><i></i><i></i><i></i><span>'+svg(F[0][0])+'</span></div>'+
   '<h3 class="noi18n">'+ea(P.label||'Ovoza')+'</h3><p class="w97tag'+(tg[L]||tg.uz?' noi18n':'')+'">'+ea(tg[L==='uzc'?'uz':L]||tg.uz||T('Yozish, oʻqish va oʻrganish — hammasi bitta joyda'))+'</p>'+
   '<ul class="w97f">'+F.map(f=>'<li><span class="ri" aria-hidden="true">'+svg(f[0])+'</span><div><b>'+T(f[1])+'</b><small>'+T(f[2])+'</small></div></li>').join('')+'</ul></div>'+
   '<div class="onbLang"><span class="muted">'+T('Til')+':</span>'+Object.keys(UIL).map(k=>'<button data-l="'+k+'" class="noi18n'+(uiLangNow()===k?' on':'')+'" aria-pressed="'+(uiLangNow()===k)+'">'+UIL[k]+'</button>').join('')+'</div>');
  B.querySelectorAll('.onbLang button').forEach(b=>b.onclick=()=>{setUiLang(b.dataset.l);render()});
  foot('<button class="tb pri grow" id="onbNext">'+T('Boshlash')+'</button>');$('onbNext').onclick=nextStep}
function slideTo(i){S.slide=i;S.anim=Date.now()+500;const sl=$('onbSl');if(sl)sl.scrollTo({left:i*sl.clientWidth,behavior:'smooth'});dots()}
function dots(){const d=$('onbDots');if(!d)return;d.innerHTML=SLIDES.map((s,i)=>'<i class="'+(i===S.slide?'on':'')+'"></i>').join('');const m=$('onbMore');if(m)m.style.display=S.slide>=SLIDES.length-1?'none':''}
/* ---------- 2. Hisob ---------- */
function gateNeed(){const g=window.__o66;return !!(g&&g.enabled&&g.enabled())}
function gateOpen(){const g=window.__o66;if(!g)return;g.show({onb:true,onDone:async tok=>{if(S&&!S.name)S.name=(prof&&prof.name)||'';await pullProfile(tok);if(S){S.view='';S.email=(acct()||{}).email||S.email;render()}},onBack:()=>{if(S)prevStep()},onLater:()=>{if(S&&S.step==='acct')nextStep()}})}
function rAcct(){const a=acct();
  /* 11.8: hisob ixtiyoriy — kirish ekrani (ext66) bir marta taklif qilinadi, «Keyinroq» bilan oʻtkaziladi */
  if(!a&&gateNeed()){body('<div class="onbH">'+ill('user','#2F6BFF','#00B894')+'<h3>'+T(safe(()=>window.__o66.required())?'Hisobga kiring':'Hisob — ixtiyoriy')+'</h3><p>'+T('Hisob natijalar va dasturni saqlab, yangi telefonda tiklash imkonini beradi. Ilova hisobsiz ham, internetsiz ham toʻliq ishlaydi.')+'</p></div>');
    /* 11.10: kirish oynasi oʻzi ochilmaydi; 11.12: kirish majburiy boʻlsa (ext66 required) — «Hisobsiz davom etish» yoʻq */
    const req=safe(()=>window.__o66.required());
    foot((req?'':'<button class="tb grow" id="onbLater">'+T('Hisobsiz davom etish')+'</button>')+'<button class="tb pri grow" id="onbNext">'+T('Kirish')+'</button>');$('onbNext').onclick=gateOpen;if($('onbLater'))$('onbLater').onclick=()=>{LS.set('acctLater',Date.now());nextStep()};return}
  if(S.view==='email')return rEmail();if(S.view==='code')return rCode();
  body('<div class="onbH">'+ill('user','#2F6BFF','#00B894')+'<h3>'+T('Hisob')+'</h3><p>'+T('Hisob natijalar va dasturni saqlab, yangi telefonda tiklash imkonini beradi. Ilova hisobsiz ham, internetsiz ham toʻliq ishlaydi.')+'</p></div>'+
   (a?'<div class="onbCard ok"><b>✓ '+T('Hisob ulangan')+'</b><p class="noi18n">'+ea(a.email)+'</p><button class="lnk" id="onbOut">'+T('Chiqish')+'</button></div>':
   '<div class="onbBtns"><button class="tb big" id="onbG"><span class="gico" aria-hidden="true">G</span>'+T('Google bilan davom etish')+'</button><button class="tb big" id="onbE"><span aria-hidden="true">✉️</span>'+T('Email bilan')+'</button></div>'));
  if($('onbG'))$('onbG').onclick=google;if($('onbE'))$('onbE').onclick=()=>{S.view='email';render()};
  if($('onbOut'))$('onbOut').onclick=()=>{setAcct(null);render()};
  /* hisob ulangan: ism, jins, tugʻilgan yil (13 yoshgacha — profil serverga yuborilmaydi) */
  if(a&&gateNeed()){const c=document.querySelector('#onbBody .onbCard.ok');if(c)c.insertAdjacentHTML('afterend','<div class="onbCard">'+form()+'</div>');bindForm();
    foot('<button class="tb pri grow" id="onbNext">'+T('Keyingi')+'</button>');$('onbNext').onclick=()=>{readForm();nextStep()};if($('onbOut'))$('onbOut').onclick=()=>{setAcct(null);render()};return}
  foot('<button class="tb grow" id="onbLater">'+T('Keyinroq')+'</button><button class="tb pri grow" id="onbNext">'+T('Keyingi')+'</button>');
  $('onbLater').onclick=nextStep;$('onbNext').onclick=nextStep}
function yearOpts(v){let o='<option value="">'+T('Tanlang')+'</option>';for(let y=YEAR-5;y>=YEAR-100;y--)o+='<option'+(String(v)===String(y)?' selected':'')+'>'+y+'</option>';return o}
function form(){return '<label class="onbL">'+T('Ism-familiya')+'<input id="onbName" type="text" maxlength="80" autocomplete="name" value="'+ea(S.name)+'"></label>'+
   '<div class="onbL"><span>'+T('Jins')+'</span><div class="chips onbChips" id="onbGen">'+[['m','Erkak'],['f','Ayol'],['','Aytmayman']].map(g=>'<button data-g="'+g[0]+'" aria-pressed="'+(S.gender===g[0])+'">'+T(g[1])+'</button>').join('')+'</div></div>'+
   '<label class="onbL">'+T('Tugʻilgan yil')+'<select id="onbYear">'+yearOpts(S.birthYear)+'</select></label>'}
function readForm(){if($('onbName'))S.name=$('onbName').value.trim();if($('onbYear'))S.birthYear=+$('onbYear').value||'';const g=document.querySelector('#onbGen [aria-pressed="true"]');if(g)S.gender=g.dataset.g}
function bindForm(){const G=$('onbGen');if(G)G.onclick=e=>{const b=e.target.closest('button');if(!b)return;G.querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));S.gender=b.dataset.g}}
function rEmail(){body('<div class="onbH sm"><h3>'+T('Email bilan roʻyxatdan oʻtish')+'</h3><p>'+T('Emailga 6 xonali tasdiqlash kodi yuboriladi.')+'</p></div><div class="onbCard">'+
   '<label class="onbL">Email<input id="onbEm" type="email" autocomplete="email" inputmode="email" placeholder="name@example.com" value="'+ea(S.email)+'"></label>'+form()+'</div>');bindForm();
  foot('<button class="tb pri grow" id="onbSend">'+T('Kod yuborish')+'</button>');
  $('onbSend').onclick=async()=>{readForm();const em=$('onbEm').value.trim();if(!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(em)){toast(T('Email notoʻgʻri'));$('onbEm').focus();return}S.email=em;
    if(under13(S.birthYear)){toast(T('13 yoshgacha boʻlganlar hisobsiz foydalanadi — maʼlumotlar faqat telefonda saqlanadi'));S.email='';return}
    $('onbSend').disabled=true;const r=await api('/auth/email/start',{dev:dev(),email:em,lang:uiLangNow()});$('onbSend').disabled=false;
    if(r&&r.ok){S.view='code';render();return}
    const err=r&&r.err;toast(err==='email'?T('Email notoʻgʻri'):err==='rate'?T('Juda koʻp urinish — 15 daqiqadan soʻng'):err==='smtp'?T('Email tasdiqlash hali yoqilmagan'):T('Server bilan aloqa yoʻq'));
    if(!r||err==='smtp'){const y=await askSheet(T('Hisobsiz davom etasizmi?'),T('Ism, jins va yosh telefonda saqlanadi. Emailni keyinroq Profil orqali tasdiqlash mumkin.'),{ok:'Davom etish'});if(y)nextStep()}}}
function rCode(){body('<div class="onbH sm"><h3>'+T('Tasdiqlash kodi')+'</h3><p>'+T('Emailga kelgan 6 xonali kod')+': <b class="noi18n">'+ea(S.email)+'</b></p></div><div class="onbCard"><input id="onbCode" class="onbCode" type="text" inputmode="numeric" pattern="[0-9]*" maxlength="6" autocomplete="one-time-code" aria-label="'+T('Tasdiqlash kodi')+'"><button class="lnk" id="onbRe">'+T('Kodni qayta yuborish')+'</button></div>');
  foot('<button class="tb pri grow" id="onbVer">'+T('Tasdiqlash')+'</button>');setTimeout(()=>{try{$('onbCode').focus()}catch(e){}},200);
  $('onbRe').onclick=()=>{S.view='email';render()};
  $('onbVer').onclick=async()=>{const c=$('onbCode').value.trim();if(!/^\d{6}$/.test(c)){toast(T('6 raqamli kodni kiriting'));return}$('onbVer').disabled=true;
    const v=await api('/auth/email/verify',{dev:dev(),email:S.email,code:c});$('onbVer').disabled=false;
    if(v&&v.ok){setAcct({email:v.email||S.email,token:v.token});toast(T('Email tasdiqlandi'));await pullProfile(v.token);S.view='';nextStep()}else toast(T('Kod notoʻgʻri yoki muddati oʻtgan'))}}
/* Google: N.googleSignIn(id) → App.onApi(id,json) → /auth/google */
const W={};let seq=0;
const _on=App.onApi;App.onApi=function(id,r){const f=W[id];if(f){delete W[id];let j=null;try{j=r?JSON.parse(r):null}catch(e){}f(j);return}if(_on)return _on.apply(this,arguments)};
function gsign(){return new Promise(ok=>{if(!N.googleSignIn){ok({ok:false,err:'na'});return}const id='g'+(++seq);W[id]=ok;setTimeout(()=>{if(W[id]){delete W[id];ok({ok:false,err:'timeout'})}},120000);
  try{if(N.googleClient)N.googleClient(CFG.googleClientId||'498232726322-05dk6p2l85dotvifctecueqe8r6hi85q.apps.googleusercontent.com')}catch(e){}try{N.googleSignIn(id)}catch(e){delete W[id];ok({ok:false,err:'na'})}})}
async function google(){const b=$('onbG');if(b)b.disabled=true;const g=await gsign();if(b)b.disabled=false;
  if(!g||!g.ok){const e=String(g&&g.err||'');
    if(/client ID/i.test(e)||e==='na'){toast(T('Google orqali kirish hali sozlanmagan — hozircha Email bilan davom eting'));try{S.view='email';render()}catch(x){}return}
    if(/^cancel/.test(e))return;
    if(/^nocred/.test(e)){toast(T('Google hisobini tanlab boʻlmadi — Email bilan davom eting (kod emailga keladi)'));try{S.view='email';render()}catch(x){}return}
    toast(T('Google orqali kirib boʻlmadi')+(e?': '+e.slice(0,80):''));return}
  const r=await api('/auth/google',{dev:dev(),idToken:g.idToken});
  if(!r||!r.ok){toast(T('Server bilan aloqa yoʻq'));return}
  setAcct({email:r.email||g.email,token:r.token});if(!S.name)S.name=r.name||g.name||'';S.email=r.email||g.email||'';S.avatar=r.picture||g.picture||'';
  toast(T('Hisob ulandi'));await pullProfile(r.token);nextStep()}
async function pullProfile(token){const r=await api('/profile',{dev:dev(),token,op:'get'});const p=r&&r.ok&&r.profile;if(!p||typeof p!=='object')return;
  if(p.name&&!S.name)S.name=p.name;if(p.gender&&!S.gender)S.gender=p.gender;if(p.birthYear&&!S.birthYear)S.birthYear=p.birthYear;if(p.avatar&&!S.avatar)S.avatar=p.avatar;
  if(Array.isArray(p.purposes)&&!S.purposes.length)S.purposes=p.purposes.slice();if(p.levels&&typeof p.levels==='object')S.levels=Object.assign({},p.levels,S.levels);
  if(p.goal&&p.goal.lang)S.goal=Object.assign(S.goal,p.goal);if(p.mode)S.mode=p.mode;if(p.lang&&['uz','ru','en'].includes(p.lang)&&uiLangNow()!==p.lang)setUiLang(p.lang)}
/* 13 yoshgacha: shaxsiy maʼlumot serverga yuborilmaydi (COPPA / Google Play «Families» siyosati) */
function under13(y){y=+y;return !!y&&(new Date().getFullYear()-y)<13}
function pushProfile(){const a=acct();if(!a||!a.token)return;const p=prof||{};if(under13(p.birthYear))return;
  api('/profile',{dev:dev(),token:a.token,op:'set',profile:{name:p.name||'',gender:p.gender||'',birthYear:p.birthYear||0,lang:uiLangNow(),purposes:p.purposes||[],levels:p.levels||{},goal:p.goal||null,mode:p.mode||LS.get('mode','pro'),avatar:p.avatar||''}})}
/* ---------- 3. Ilova tili ---------- */
function rLang(){body('<div class="onbH sm">'+ill('globe','#00B894','#2F6BFF')+'<h3>'+T('Ilova tili')+'</h3><p>'+T('Barcha ekranlar shu tilda koʻrsatiladi. Keyin Sozlamalarda oʻzgartirish mumkin.')+'</p></div><div class="onbGrid" id="onbLg">'+
   Object.keys(UIL).map(k=>'<button class="onbOpt noi18n'+(uiLangNow()===k?' on':'')+'" data-l="'+k+'" aria-pressed="'+(uiLangNow()===k)+'"><b>'+UIL[k]+'</b><small>'+{uz:'Oʻzbek lotin',ru:'Русский язык',en:'English'}[k]+'</small></button>').join('')+'</div>');
  $('onbLg').onclick=e=>{const b=e.target.closest('button');if(!b)return;setUiLang(b.dataset.l);render()};
  foot('<button class="tb pri grow" id="onbNext">'+T('Keyingi')+'</button>');$('onbNext').onclick=nextStep}
/* ---------- 4. Maqsadlar ---------- */
function purpList(){const srv=CFG.onboarding&&Array.isArray(CFG.onboarding.purposes)?CFG.onboarding.purposes:null;if(!srv||!srv.length)return PURP.map(p=>[p[0],p[1],T(p[2])]);
  const L=uiLangNow();return srv.map(p=>typeof p==='string'?[p,'•',p]:[p.id,p.icon||'•',p[L]||p.uz||p.id])}
function rPurpose(){body('<div class="onbH sm"><h3>'+T('Ilovadan nima maqsadda foydalanasiz?')+'</h3><p>'+T('Bir nechtasini tanlash mumkin — bosh ekran va dastur shunga qarab tuziladi.')+'</p></div><div class="onbGrid p3" id="onbPu">'+
   purpList().map(p=>'<button class="onbOpt'+(S.purposes.includes(p[0])?' on':'')+'" data-p="'+p[0]+'" aria-pressed="'+S.purposes.includes(p[0])+'"><span class="oi" aria-hidden="true">'+p[1]+'</span><b>'+ea(p[2])+'</b></button>').join('')+'</div>');
  $('onbPu').onclick=e=>{const b=e.target.closest('button');if(!b)return;const k=b.dataset.p;const i=S.purposes.indexOf(k);if(i<0)S.purposes.push(k);else S.purposes.splice(i,1);b.classList.toggle('on',i<0);b.setAttribute('aria-pressed',String(i<0));vib(8)};
  foot('<button class="tb pri grow" id="onbNext">'+T('Keyingi')+'</button>');$('onbNext').onclick=()=>{if(!S.purposes.length){toast(T('Kamida bitta maqsad tanlang'));return}S.lvI=0;nextStep()}}
/* ---------- 5. Daraja ---------- */
function rLevel(){const q=langQueue();if(S.lvI>=q.length){nextStep();return}const L=q[S.lvI];
  if(S.view==='lt')return rLT(L);if(S.view==='ltres')return rLTRes(L);
  const cur=S.levels[L]||'';
  body('<div class="onbH sm">'+ill('target','#F59E0B','#FF6B35')+'<h3>'+T(LNAME[L])+': '+T('darajangiz')+'</h3><p>'+T('Moslashuvchan test 12–14 savoldan iborat (3–5 daqiqa). Natija dasturni toʻgʻri tuzish uchun kerak.')+'</p></div>'+
   '<div class="onbBtns"><button class="tb big pri" id="onbLt">🧪 '+T('Daraja testi')+'</button><button class="tb big" id="onbLm">'+T('Darajani oʻzim tanlayman')+'</button></div>'+
   '<div class="chips onbChips lvl" id="onbLv" hidden>'+LV.map(x=>'<button data-v="'+x+'" aria-pressed="'+(cur===x)+'">'+x+'</button>').join('')+'</div>'+(cur?'<p class="muted onbC">'+T('Hozirgi')+': <b>'+cur+'</b></p>':''));
  $('onbLt').onclick=()=>{if(L==='en')enTest();else ltStart(L)};
  $('onbLm').onclick=()=>{$('onbLv').hidden=false;$('onbLm').style.display='none'};
  $('onbLv').onclick=e=>{const b=e.target.closest('button');if(!b)return;S.levels[L]=b.dataset.v;$('onbLv').querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));S.lvI++;render()};
  foot('<button class="tb grow" id="onbSk">'+T('Oʻtkazib yuborish')+'</button>');$('onbSk').onclick=()=>{S.lvI++;render()}}
/* Ingliz: mavjud plStart() — #pl yopilgach davom etadi */
function enTest(){if(typeof plStart!=='function'){toast(T('Test mavjud emas'));return}S.waitPl=true;scr('onb',false);plStart()}
new MutationObserver(()=>{const p=$('pl');if(!p||!S||!S.waitPl||p.classList.contains('on'))return;S.waitPl=false;const r=LS.get('placement',null);if(r&&r.level)S.levels.en=r.level;S.lvI++;scr('onb');render()}).observe(document.documentElement,{attributes:true,attributeFilter:['class'],subtree:true});
/* Rus / oʻzbek: content/leveltest_<lang>.json — A2 dan, 2 toʻgʻri → yuqori, 2 xato → past, 12–14 savol */
function ltData(L){const d=jsonAsset('leveltest_'+L+'.json',null);return d&&Array.isArray(d.q)?d:null}
function ltStart(L){const d=ltData(L);if(!d){toast(T('Test mavjud emas'));return}
  LT={lang:L,d,li:LV.indexOf(d.start||'A2'),n:0,ok:0,bad:0,used:new Set(),hist:[],last:0,cur:null,ans:null,min:d.min||12,max:d.max||14,per:{}};LV.forEach(x=>LT.per[x]={n:0,ok:0});S.view='lt';render()}
function ltPick(){const t=LT,want=t.n%2?'g':'v';const at=i=>t.d.q.filter(q=>q.lv===LV[i]&&!t.used.has(q));
  let pool=at(t.li);if(!pool.length){for(const j of [t.li+1,t.li-1,t.li+2,t.li-2]){if(j>=0&&j<6){pool=at(j);if(pool.length)break}}}if(!pool.length)return null;
  const k=pool.filter(q=>q.k===want);const q=(k.length?k:pool)[Math.floor(Math.random()*(k.length?k:pool).length)];t.used.add(q);return q}
function rLT(L){const t=LT;if(!t.cur){t.cur=ltPick();t.ans=null;if(!t.cur){ltEnd();return}}
  const q=t.cur,e=uiLangNow();
  body('<div class="ltBar"><div class="bar"><i style="width:'+Math.round(100*t.n/t.max)+'%"></i></div><p class="muted">'+(t.n+1)+' / '+t.max+' · <span class="noi18n">'+q.lv+'</span> · '+T(q.k==='v'?'soʻz boyligi':'grammatika')+'</p></div>'+
   '<div class="onbCard lt"><div class="ltQ noi18n">'+ea(q.q)+'</div><div class="ltO noi18n" id="ltO">'+q.o.map((o,i)=>'<button data-i="'+i+'"'+(t.ans!=null?' disabled class="'+(i===q.a?'ok':i===t.ans?'bad':'')+'"':'')+'>'+ea(o)+'</button>').join('')+'</div>'+
   (t.ans!=null?'<p class="ltE '+(t.ans===q.a?'ok':'bad')+'"><b>'+T(t.ans===q.a?'Toʻgʻri':'Xato')+'.</b> <span class="noi18n">'+ea((q.e&&(q.e[e]||q.e.uz))||'')+'</span></p>':'')+'</div>');
  $('ltO').onclick=ev=>{const b=ev.target.closest('button');if(!b||t.ans!=null)return;ltAnswer(+b.dataset.i)};
  foot(t.ans!=null?'<button class="tb pri grow" id="ltNext">'+T('Keyingi')+'</button>':'<button class="tb grow" id="ltSkip">'+T('Bilmayman')+'</button>');
  if($('ltNext'))$('ltNext').onclick=()=>{t.cur=null;t.ans=null;if(ltDone())ltEnd();else render()};if($('ltSkip'))$('ltSkip').onclick=()=>ltAnswer(-1)}
function ltAnswer(i){const t=LT,q=t.cur,ok=i===q.a;t.ans=i;t.n++;const P=t.per[q.lv];P.n++;if(ok)P.ok++;t.hist.push([q.lv,ok]);
  if(ok){t.ok++;t.bad=0;if(t.ok>=2&&t.li<5){t.li++;t.ok=0;t.last=t.n}}else{t.bad++;t.ok=0;if(t.bad>=2&&t.li>0){t.li--;t.bad=0;t.last=t.n}}
  vib(ok?10:30);render()}
function ltDone(){const t=LT;return t.n>=t.max||(t.n>=t.min&&t.n-t.last>=3)}
function ltEnd(){const t=LT;let li=t.li;if(t.bad>=1&&t.per[LV[li]].n&&t.per[LV[li]].ok/t.per[LV[li]].n<0.5&&li>0)li--;t.level=LV[li];
  S.levels[t.lang]=t.level;LS.set('placement_'+t.lang,{ts:Date.now(),level:t.level,steps:t.n,hist:t.hist});S.view='ltres';render()}
function rLTRes(L){const t=LT;body('<div class="onbH sm">'+ill('award','#00B894','#2F6BFF')+'<h3>'+T('Taxminiy darajangiz')+': <span class="noi18n">'+t.level+'</span></h3><p>'+T('Soʻz boyligi va grammatika savollari asosida')+' ('+t.n+' '+T('savol')+').</p></div>'+
   '<div class="onbCard">'+LV.filter(x=>t.per[x].n).map(x=>'<div class="lvr"><b class="lv noi18n">'+x+'</b><div class="bar"><i style="width:'+pct(t.per[x].ok,t.per[x].n)+'%"></i></div><em class="noi18n">'+t.per[x].ok+' / '+t.per[x].n+'</em></div>').join('')+'<p class="muted">'+T('Bu taxminiy baho; rasmiy sertifikat oʻrnini bosmaydi.')+'</p></div>');
  foot('<button class="tb pri grow" id="onbNext">'+T('Davom etish')+'</button>');$('onbNext').onclick=()=>{S.view='';LT=null;S.lvI++;render()}}
/* ---------- 6. Maqsad ---------- */
function rGoal(){const q=langQueue();if(!S.goal.lang||!q.includes(S.goal.lang))S.goal.lang=q[0];const L=S.goal.lang,cur=S.levels[L]||'A1',ci=LV.indexOf(cur);
  if(!S.goal.level||LV.indexOf(S.goal.level)<=ci)S.goal.level=LV[Math.min(5,ci+1)];
  body('<div class="onbH sm">'+ill('flag','#DB2777','#F59E0B')+'<h3>'+T('Maqsad')+'</h3><p>'+T('Qaysi darajaga va qancha muddatda yetmoqchisiz? Dastur shunga qarab hisoblanadi.')+'</p></div>'+
   (q.length>1?'<div class="onbL"><span>'+T('Til')+'</span><div class="chips onbChips" id="gLang">'+q.map(l=>'<button data-l="'+l+'" aria-pressed="'+(l===L)+'">'+T(LNAME[l])+'</button>').join('')+'</div></div>':'')+
   '<div class="onbCard"><p class="muted">'+T('Hozirgi daraja')+': <b class="noi18n">'+cur+'</b></p><div class="onbL"><span>'+T('Maqsad daraja')+'</span><div class="chips onbChips lvl" id="gLv">'+LV.map((x,i)=>'<button data-v="'+x+'" aria-pressed="'+(x===S.goal.level)+'"'+(i<=ci&&ci<5?' disabled':'')+'>'+x+'</button>').join('')+'</div></div>'+
   '<div class="onbL"><span>'+T('Muddat')+'</span><div class="chips onbChips" id="gMo">'+[1,3,6,12].map(m=>'<button data-m="'+m+'" aria-pressed="'+(!S.goal.date&&S.goal.months===m)+'">'+m+' '+T('oy')+'</button>').join('')+'</div></div>'+
   '<label class="onbL">'+T('yoki sana')+'<input type="date" id="gDate" value="'+ea(S.goal.date)+'" min="'+new Date(Date.now()+14*864e5).toISOString().slice(0,10)+'"></label>'+
   '<div class="onbL"><span>'+T('Kunlik vaqt')+'</span><div class="chips onbChips" id="gMin">'+[10,20,30,45].map(m=>'<button data-n="'+m+'" aria-pressed="'+(S.goal.min===m)+'">'+m+' '+T('daq')+'</button>').join('')+'</div></div></div>');
  const press=(id,attr,f)=>{const el=$(id);if(!el)return;el.onclick=e=>{const b=e.target.closest('button');if(!b||b.disabled)return;el.querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));f(b.dataset[attr])}};
  press('gLang','l',v=>{S.goal.lang=v;S.goal.level='';render()});press('gLv','v',v=>S.goal.level=v);press('gMo','m',v=>{S.goal.months=+v;S.goal.date='';$('gDate').value=''});press('gMin','n',v=>S.goal.min=+v);
  $('gDate').onchange=()=>{S.goal.date=$('gDate').value;if(S.goal.date)$('gMo').querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed','false'))};
  foot('<button class="tb pri grow" id="onbNext">'+T('Keyingi')+'</button>');$('onbNext').onclick=nextStep}
/* ---------- 7. Rejim ---------- */
function suggestMode(){const y=+S.birthYear;if(!y)return S.purposes.includes('school')?'simple':'';const age=YEAR-y;return age<12?'kids':age>=60?'elder':''}
function rMode(){const sug=suggestMode();if(sug&&!S.modeTouched)S.mode=sug;
  body('<div class="onbH sm"><h3>'+T('Rejim')+'</h3><p>'+T('Interfeys koʻrinishi. Keyin Sozlamalarda oʻzgartirish mumkin.')+'</p></div><div class="onbGrid p2" id="onbMo">'+
   MODES.map(m=>'<button class="onbOpt'+(S.mode===m[0]?' on':'')+'" data-m="'+m[0]+'" aria-pressed="'+(S.mode===m[0])+'"><span class="oi" aria-hidden="true">'+m[1]+'</span><b>'+T(m[2])+(sug===m[0]?' <i class="onbTag">'+T('Tavsiya')+'</i>':'')+'</b><small>'+T(m[3])+'</small></button>').join('')+'</div>');
  $('onbMo').onclick=e=>{const b=e.target.closest('button');if(!b)return;S.mode=b.dataset.m;S.modeTouched=true;$('onbMo').querySelectorAll('button').forEach(x=>{x.classList.toggle('on',x===b);x.setAttribute('aria-pressed',String(x===b))});applyMode(S.mode)};
  foot('<button class="tb pri grow" id="onbNext">'+T('Keyingi')+'</button>');$('onbNext').onclick=nextStep}
function applyMode(m){if(window.__o53&&window.__o53.apply)window.__o53.apply(m);else{document.documentElement.dataset.mode=m;LS.set('mode',m)}}
/* ---------- 8. Yakun: individual dastur ---------- */
const THEMES=['Soʻz boyligi','Grammatika','Oʻqish','Talaffuz','Diktant','Takrorlash haftasi'];
function computePlan(p){const fi=Math.max(0,LV.indexOf(p.from)),ti=Math.max(fi,LV.indexOf(p.to)),diff=Math.max(1,ti-fi);
  let days=p.date?Math.ceil((new Date(p.date+'T23:59:59')-Date.now())/864e5):(p.months||3)*30;days=Math.max(14,days|0);
  let need=0;if(p.lang==='en'){const ls=safe(()=>lvStats());if(ls)LV.forEach((L,i)=>{if(i>fi&&i<=ti)need+=Math.max(0,ls[L].tot-ls[L].k);else if(i===fi)need+=Math.round(Math.max(0,ls[L].tot-ls[L].k)*0.3)})}
  if(!need)need=700*diff;
  const req=Math.ceil(need/days),cap=Math.max(5,Math.round((p.min||20)*0.7)),tight=req>cap,daily=Math.max(5,Math.min(req,Math.round(cap*1.3))),rev=Math.min(60,daily*2);
  const sh={vocab:35,gram:20,read:20,pron:10,dict:15,ielts:0},P=p.purposes||[];
  if(P.includes('ielts')){sh.ielts=20;sh.read-=5;sh.gram-=5;sh.dict-=5;sh.vocab-=5}if(P.includes('pron')){sh.pron+=10;sh.vocab-=10}if(P.includes('gram')){sh.gram+=10;sh.read-=10}
  if(P.includes('dict')||P.includes('work')){sh.dict+=5;sh.vocab-=5}if(P.includes('read')||P.includes('audio')){sh.read+=5;sh.gram-=5}if(fi>=3){sh.read+=10;sh.vocab-=10}
  for(const k in sh)sh[k]=Math.max(0,sh[k]);const tot=Object.values(sh).reduce((a,b)=>a+b,0);for(const k in sh)sh[k]=Math.round(sh[k]*100/tot);
  const weeks=Math.ceil(days/7),W=[];for(let w=0;w<weeks;w++)W.push({w:w+1,lvl:LV[Math.min(ti,fi+1+Math.floor(w*diff/weeks))],theme:THEMES[w%THEMES.length],words:daily*7});
  const start=new Date().toISOString().slice(0,10),end=new Date(Date.now()+days*864e5).toISOString().slice(0,10);
  return{v:1,lang:p.lang,from:LV[fi],to:LV[ti],months:p.months||0,date:p.date||'',start,end,days,need,req,daily,rev,cap,tight,min:p.min||20,shares:sh,weeks:W,purposes:P.slice(),ts:Date.now()}}
function minOf(pl,k){return Math.max(2,Math.round(pl.min*pl.shares[k]/100))}
function plHtml(pl){const sh=pl.shares,row=(k,t)=>sh[k]?'<li><span>'+T(t)+'</span><b>'+minOf(pl,k)+' '+T('daq')+' · '+sh[k]+'%</b></li>':'';
  return '<div class="onbCard plan"><div class="plH"><b class="noi18n">'+T(LNAME[pl.lang])+' · '+pl.from+' → '+pl.to+'</b><span class="muted">'+pl.weeks.length+' '+T('hafta')+' · '+T('kuniga')+' '+pl.min+' '+T('daq')+'</span></div>'+
   '<div class="plNums"><div><b>'+pl.daily+'</b><span>'+T('yangi soʻz / kun')+'</span></div><div><b>'+pl.rev+'</b><span>'+T('takrorlash / kun')+'</span></div><div><b>'+pl.need+'</b><span>'+T('jami soʻz')+'</span></div></div>'+
   (pl.tight?'<p class="plWarn">⚠️ '+T('Muddat qisqa')+': '+T('maqsad uchun kuniga')+' '+pl.req+' '+T('soʻz kerak')+', '+T('kunlik vaqtga')+' ≈ '+pl.cap+' '+T('soʻz sigʻadi')+'. '+T('Muddatni uzaytiring yoki vaqtni oshiring.')+'</p>':'')+
   '<ul class="plSh">'+row('vocab','Soʻz boyligi')+row('gram','Grammatika')+row('read','Oʻqish')+row('pron','Talaffuz')+row('dict','Diktant')+row('ielts','IELTS')+'</ul></div>'}
function rDone(){const q=langQueue();let pl=null;if(q.length&&S.goal.lang){pl=computePlan({lang:S.goal.lang,from:S.levels[S.goal.lang]||'A1',to:S.goal.level,months:S.goal.months,date:S.goal.date,min:S.goal.min,purposes:S.purposes});S.plan=pl}
  body('<div class="onbH sm">'+ill('check','#00B894','#2F6BFF')+'<h3>'+(pl?T('Individual dasturingiz tayyor'):T('Hammasi tayyor'))+'</h3><p>'+(pl?T('Javoblaringiz asosida haftalik reja tuzildi. Uni Bosh menyu → «Mening dasturim» orqali istalgan vaqtda koʻrish va qayta hisoblash mumkin.'):T('Tanlangan maqsadlar bosh ekranda birinchi oʻrinda turadi. Dasturni keyin Profil orqali qoʻshish mumkin.'))+'</p></div>'+
   (pl?plHtml(pl):'')+'<div class="onbCard sum"><div><span>'+T('Ism')+'</span><b class="noi18n">'+ea(S.name||'—')+'</b></div><div><span>'+T('Maqsadlar')+'</span><b>'+S.purposes.length+'</b></div><div><span>'+T('Rejim')+'</span><b>'+T((MODES.find(m=>m[0]===S.mode)||MODES[0])[2])+'</b></div></div>');
  foot('<button class="tb pri grow" id="onbFin">'+T('Boshlash')+'</button>');$('onbFin').onclick=()=>finish(false)}
function finish(skipped){const p=prof||{};
  if(S){if(S.name)p.name=S.name;if(S.gender!==undefined)p.gender=S.gender;if(S.birthYear)p.birthYear=S.birthYear;if(S.email)p.email=S.email;if(S.avatar)p.avatar=S.avatar;
    if(S.purposes.length)p.purposes=S.purposes.slice();p.levels=Object.assign({},S.levels);LS.set('levels',p.levels);p.mode=S.mode||'pro';
    if(S.levels.en){try{stSc.lv=S.levels.en;stSc.tp='';LS.set('stSc',stSc)}catch(e){}if(!LS.get('placement',null))LS.set('placement',{ts:Date.now(),level:S.levels.en,steps:0,src:'manual'})}
    if(S.plan){p.goal={lang:S.plan.lang,level:S.plan.to,months:S.plan.months,date:S.plan.date,min:S.plan.min};LS.set('iplan',S.plan);applyGoals(S.plan)}
    LS.set('profile',p);applyMode(p.mode)}
  LS.set('onb',{done:Date.now(),v:1,skipped:!!skipped});ensureHub();pushProfile();close(true)}
function applyGoals(pl){try{if(pl.lang==='en'){goals.target=pl.to;goals.date=pl.end;goals.daily=pl.daily}goals.min=pl.min;goals.dict=Math.max(0,Math.round(pl.min*pl.shares.dict/100*1.5));LS.set('goals',goals);try{remText()}catch(e){}}catch(e){}}
function render(){if(!S)return;prog();$('onbBack').style.visibility=(S.step==='intro'&&S.slide===0&&!S.rerun)?'hidden':'';$('onbSkip').style.display=S.step==='done'?'none':'';
  ({intro:rIntro,acct:rAcct,lang:rLang,purpose:rPurpose,level:rLevel,goal:rGoal,mode:rMode,done:rDone})[S.step]()}
/* ---------- «Mening dasturim» sahifasi (#iplan) ---------- */
function ensureHub(){if(!LS.get('iplan',null)||HUB.some(x=>x[1]==='📅 Mening dasturim'))return;
  try{HUB.unshift(['flag','📅 Mening dasturim',planOpen,()=>{const pl=LS.get('iplan',null);return pl?pl.from+' → '+pl.to+' · '+weekNow(pl)+'/'+pl.weeks.length+' '+T('hafta'):''}])}catch(e){}}
function weekNow(pl){const d=Math.floor((Date.now()-new Date(pl.start+'T00:00:00'))/864e5);return Math.min(pl.weeks.length,Math.max(1,Math.floor(d/7)+1))}
function elapsedPct(pl){return Math.min(100,Math.max(0,pct(Math.floor((Date.now()-new Date(pl.start+'T00:00:00'))/864e5),pl.days)))}
function wkPct(pl){let s=0;for(let i=0;i<7;i++){const d=safe(()=>dayS(new Date(Date.now()-i*864e5)))||{};const w=(d.n||0)+(d.k||0),t=(d.t||0)/60;s+=Math.min(1,Math.max(pl.daily?w/pl.daily:0,pl.min?t/pl.min:0))}return Math.round(100*s/7)}
function weak(pl){const s7={vocab:0,gram:0,read:0,pron:0,dict:0,ielts:0};for(let i=0;i<7;i++){const d=safe(()=>dayS(new Date(Date.now()-i*864e5)))||{};s7.vocab+=(d.n||0)+(d.k||0)+(d.r||0);s7.gram+=(d.g||0);s7.read+=(d.rd||0)*5;s7.pron+=(d.pr||0);s7.dict+=(d.d||0);s7.ielts+=(d.il||0)*5}
  const names={vocab:'Soʻz boyligi',gram:'Grammatika',read:'Oʻqish',pron:'Talaffuz',dict:'Diktant',ielts:'IELTS'};let worst=null,wv=1e9;for(const k in pl.shares){if(!pl.shares[k])continue;const v=s7[k]/pl.shares[k];if(v<wv){wv=v;worst=k}}return worst?names[worst]:''}
function ensurePlan(){if($('iplan'))return;const s=document.createElement('section');s.id='iplan';s.className='screen xs';
  s.innerHTML='<div class="top"><button class="ib" id="iplBack" aria-label="'+T('Orqaga')+'">'+svg('back')+'</button><h2>'+T('Mening dasturim')+'</h2><button class="ib" id="iplRe" aria-label="'+T('Dasturni qayta hisoblash')+'">'+svg('refresh')+'</button></div><div class="scroll" id="iplBody"></div>';
  document.body.appendChild(s);$('iplBack').onclick=()=>scr('iplan',false);$('iplRe').onclick=recalc}
function planOpen(){const pl=LS.get('iplan',null);if(!pl){start({from:'purpose'});return}ensurePlan();scr('iplan');planRender()}
function tasks(pl){const B=[],P=pl.purposes||[];
  if(pl.lang==='en'){const tp=safe(()=>todayPlan())||[];const order={rev:1,new:1,ks:2,gr:3,rd:4,pr:5,dic:6},cat={rev:'vocab',new:'vocab',gr:'gram',rd:'read',pr:'pron',dic:'dict'};
    tp.filter(x=>x.id!=='min').sort((a,b)=>((pl.shares[cat[b.id]]||10)-(pl.shares[cat[a.id]]||10))||(order[a.id]||9)-(order[b.id]||9)).forEach(x=>B.push({ok:x.ok,t:x.t,go:x.go}));
    if(pl.shares.ielts)B.push({ok:(safe(()=>dayS().il)||0)>0,t:'IELTS: '+minOf(pl,'ielts')+' '+T('daq'),go:()=>safe(()=>ieOpen())})}
  else{const s=safe(()=>dayS())||{};B.push({ok:(s.rd||0)>0||(s.t||0)>=pl.min*30,t:T('Kutubxonada oʻqish')+': '+minOf(pl,'read')+' '+T('daq'),go:()=>navTo('kt')},{ok:(s.d||0)>0,t:T('Diktovka yoki diktant')+': '+minOf(pl,'dict')+' '+T('daq'),go:()=>navTo('main')},
    {ok:false,t:T('Lugʻat')+': '+pl.daily+' '+T('yangi soʻz'),go:()=>navTo('lib')},{ok:false,t:T('Talaffuz')+': '+minOf(pl,'pron')+' '+T('daq')+' '+T('ovoz chiqarib oʻqish'),go:()=>navTo('kt')})}
  if(P.includes('notes'))B.push({ok:false,t:T('Qaydlar: bugungi xulosa'),go:()=>navTo('qd')});return B}
function tasksHtml(pl){return '<ul class="plan ipl">'+tasks(pl).map((b,i)=>'<li class="'+(b.ok?'ok':'')+'"><button data-i="'+i+'"><span class="ck">'+(b.ok?'✓':'')+'</span><span>'+ea(b.t)+'</span></button></li>').join('')+'</ul>'}
function planRender(){const pl=LS.get('iplan',null);if(!pl)return;const B=$('iplBody'),wn=weekNow(pl),gp=pl.lang==='en'?safe(()=>goalPlan()):null,wp=wkPct(pl),wk=weak(pl);
  B.innerHTML=plHtml(pl)+'<div class="sec"><h4>'+svg('chart')+T('Progress')+'</h4><div class="iplP"><div><span>'+T('Vaqt')+'</span><div class="bar"><i style="width:'+elapsedPct(pl)+'%"></i></div><em>'+elapsedPct(pl)+'% · '+pl.start.slice(5)+' → '+pl.end.slice(5)+'</em></div>'+
   (gp?'<div><span>'+T('Soʻzlar')+'</span><div class="bar"><i style="width:'+pct(gp.done,gp.tot)+'%"></i></div><em>'+gp.done+' / '+gp.tot+'</em></div>':'')+'<div><span>'+T('Bu hafta')+'</span><div class="bar"><i style="width:'+wp+'%"></i></div><em>'+wp+'%</em></div></div>'+
   (wk?'<p class="muted">'+T('Kamchilik')+': <b>'+T(wk)+'</b> — '+T('bu boʻlimga koʻproq vaqt ajrating.')+'</p>':'')+'</div>'+
   '<div class="sec"><h4>'+svg('target')+T('Bugungi vazifalar')+'</h4>'+tasksHtml(pl)+'</div>'+
   '<div class="sec"><h4>'+svg('list')+T('Yoʻl xaritasi')+'</h4><div class="iplW">'+pl.weeks.map(w=>'<div class="iplw'+(w.w===wn?' cur':w.w<wn?' done':'')+'"><b>'+w.w+'</b><div><span class="noi18n">'+w.lvl+'</span> · '+T(w.theme)+'</div><small>'+w.words+' '+T('soʻz')+'</small></div>').join('')+'</div></div>'+
   '<div class="rowb wrap"><button class="tb" id="iplRe2">'+svg('refresh')+'<span>'+T('Dasturni qayta hisoblash')+'</span></button><button class="tb" id="iplEd">'+svg('gear')+'<span>'+T('Maqsadni oʻzgartirish')+'</span></button></div>';
  B.querySelectorAll('.ipl [data-i]').forEach(b=>b.onclick=()=>{const x=tasks(LS.get('iplan',null))[+b.dataset.i];if(x&&x.go){scr('iplan',false);x.go()}});
  $('iplRe2').onclick=recalc;$('iplEd').onclick=()=>{scr('iplan',false);start({from:'goal'})};i18Tree(B)}
function recalc(){const pl=LS.get('iplan',null);if(!pl)return;const n=computePlan({lang:pl.lang,from:(LS.get('levels',{})[pl.lang])||pl.from,to:pl.to,months:pl.months,date:pl.date,min:pl.min,purposes:pl.purposes});n.start=pl.start;LS.set('iplan',n);applyGoals(n);planRender();toast(T('Dastur qayta hisoblandi'))}
/* ---------- «?» koʻrsatmalar (coach-mark) ---------- */
const TIPS={hub:'Bosh menyu: katta karta — asosiy amal. Ostida tezkor tugmalar va bugungi reja, qolgan boʻlimlar «Barchasi» ostida.',kt:'Kutubxona: «+» orqali kitob yoki papka qoʻshing. Kitob ichida matnni bosing — lugʻat kartasi, belgilang — qayd.',lib:'Lugʻat: soʻzni yozing yoki ayting. «Katta lugʻat»da 387 ming soʻz bor — mavzular va A–Z boʻyicha varaqlang.',main:'Ovozli daftar: mikrofonni bosib gapiring — matn paydo boʻladi. Pastdagi tugmalar: tarjima, ovozli oʻqish, saqlash.',qd:'Qaydlar: matn, rasm, qoʻlyozma va skaner. Papkalarga ajrating, muhimlarini qulflang.',pf:'Profil: natijalar, seriya va dasturingiz. Tishli tugma — Sozlamalar (rejim, til, eslatma).'};
function tip(k){if(!TIPS[k]||!LS.get('onb',null))return;const t=LS.get('tips',{});if(t[k])return;t[k]=Date.now();LS.set('tips',t);
  let c=$('tipC');if(!c){c=document.createElement('div');c.id='tipC';c.setAttribute('role','note');document.body.appendChild(c)}
  c.innerHTML='<span class="tq" aria-hidden="true">?</span><p>'+T(TIPS[k])+'</p><button class="tb sm pri" id="tipOk">'+T('Tushunarli')+'</button>';c.classList.add('on');i18Tree(c);
  $('tipOk').onclick=tipClose;clearTimeout(c._t);c._t=setTimeout(tipClose,12000)}
function tipClose(){const c=$('tipC');if(c)c.classList.remove('on')}
try{const _nv=navTo;navTo=function(t){const r=_nv.apply(this,arguments);try{setTimeout(()=>{if(!$('onb')||!$('onb').classList.contains('on'))tip(t)},400)}catch(e){}return r}}catch(e){}
/* ---------- Qoʻllanma (#help) ---------- */
const HELP=[['hub','🏠','Bosh menyu',['«Davom ettirish» — oxirgi kitob, mashq yoki qayd.','Katta tugmalar — maqsadlaringizga mos boʻlimlar.','«Yana ▾» — qolgan barcha boʻlimlar.']],
 ['kt','📚','Kutubxona',['«+» → fayl, papka, bufer yoki Google Drive.','Kitobni oching, matnni bosing — lugʻat kartasi.','▶ tugmasi — ovozli oʻqish; «Aa» — shrift va mavzu.']],
 ['lib','🔤','Lugʻat',['Soʻzni yozing yoki mikrofon orqali ayting.','Karta: talaffuz, maʼno, tarjima, misollar.','«Daftarga» — takrorlash tizimiga qoʻshish.']],
 ['main','🎙️','Ovozli daftar',['Mikrofonni bosing va gapiring.','Matnni tahrirlang, tarjima qiling, ovozli oʻqing.','Saqlash → Qaydlar yoki fayl.']],
 ['qd','📝','Qaydlar',['«+» — yangi qayd: matn, rasm, qoʻlyozma, skaner.','Papkalar va teglar bilan tartiblang.','Qulf, PDF, sinxron — qayd menyusida.']],
 ['study','🎓','Oʻquv markazi',['Daraja testi → boshlangʻich daraja.','Kunlik reja: yangi soʻz, takrorlash, grammatika…','«Mening dasturim» — haftalik yoʻl xaritasi.']],
 ['pf','👤','Profil',['Natijalar, nishonlar, seriya.','Sozlamalar: rejim, til, eslatma, zaxira.','Yordam: murojaat yuborish va Qoʻllanma.']]];
function ensureHelp(){if($('help'))return;const s=document.createElement('section');s.id='help';s.className='screen xs';
  s.innerHTML='<div class="top"><button class="ib" id="helpBack" aria-label="'+T('Orqaga')+'">'+svg('back')+'</button><h2>'+T('Qoʻllanma')+'</h2></div><div class="scroll" id="helpBody"></div>';document.body.appendChild(s);$('helpBack').onclick=()=>scr('help',false)}
function helpOpen(){ensureHelp();scr('help');helpRender();if(!CFG.loadedAt||Date.now()-CFG.loadedAt>864e5)api('/config').then(r=>{if(r&&typeof r==='object'){CFG=Object.assign({},r,{loadedAt:Date.now()});LS.set('cfg10',CFG);if($('help').classList.contains('on'))helpRender()}})}
function media(u){if(!u)return '';if(/\.(gif|png|jpe?g|webp)(\?|$)/i.test(u))return '<img class="helpM" src="'+ea(u)+'" alt="" loading="lazy">';if(/\.(mp4|webm)(\?|$)/i.test(u))return '<video class="helpM" src="'+ea(u)+'" controls playsinline preload="none"></video>';return '<button class="lnk helpV" data-u="'+ea(u)+'">▶ '+T('Videoni ochish')+'</button>'}
function helpRender(){const H=CFG.help||{};const B=$('helpBody');
  B.innerHTML='<p class="muted helpI">'+T('Har bir ekran uchun qisqa qadamlar. Video mavjud boʻlsa, pastda koʻrsatiladi.')+'</p>'+HELP.map(h=>'<div class="sec helpS"><h4><span aria-hidden="true">'+h[1]+'</span> '+T(h[2])+'</h4><ol>'+h[3].map(s=>'<li>'+T(s)+'</li>').join('')+'</ol>'+media(H[h[0]])+'</div>').join('')+
   '<div class="rowb wrap"><button class="tb" id="helpOnb">'+svg('refresh')+'<span>'+T('Yoʻriqnomani qayta koʻrish')+'</span></button></div>';
  B.querySelectorAll('.helpV').forEach(b=>b.onclick=()=>{try{N.webOpen?N.webOpen(b.dataset.u,T('Qoʻllanma')):N.openUrl(b.dataset.u)}catch(e){}});$('helpOnb').onclick=()=>{scr('help',false);start({from:'intro'})};i18Tree(B)}
/* Profil → Sozlamalar roʻyxatiga «Qoʻllanma» qatori; Yordam varagʻiga tugma */
try{const _pr=pfRender;pfRender=function(){const r=_pr.apply(this,arguments);try{const h=document.querySelector('#pfBody [data-q="help"]');if(h&&!$('pfGuide')){h.insertAdjacentHTML('beforebegin','<button class="pfqr" id="pfGuide" data-q="guide"><span aria-hidden="true">📖</span><b>'+T('Qoʻllanma')+'</b><small></small>'+svg('next')+'</button>');$('pfGuide').onclick=e=>{e.stopPropagation();scr('pf',false);helpOpen()}}}catch(e){}return r}}catch(e){}
new MutationObserver(()=>{const s=$('supS');if(!s||!s.classList.contains('on')||$('supGuide'))return;const h=s.querySelector('.pkb h4');if(h)h.insertAdjacentHTML('afterend','<button class="lnk" id="supGuide">📖 '+T('Qoʻllanma (ekranlar boʻyicha qadamlar)')+'</button>'),$('supGuide').onclick=()=>{s.classList.remove('on');helpOpen()}}).observe(document.body,{attributes:true,subtree:true,attributeFilter:['class']});
/* ---------- orqaga tugmasi ---------- */
try{const _b=App2.back;App2.back=function(){if($('tipC')&&$('tipC').classList.contains('on')&&!document.querySelector('#pkSheet.on,#askSheet.on,#wcard.on')){tipClose();return true}
  if($('onb')&&$('onb').classList.contains('on')){if(S&&S.step==='intro'&&S.slide===0&&!S.rerun)return _b.apply(this,arguments);back();return true}
  for(const id of ['iplan','help']){if($(id)&&$(id).classList.contains('on')){scr(id,false);return true}}return _b.apply(this,arguments)}}catch(e){}
/* ---------- ishga tushirish ---------- */
ensureHub();
/* onboarding paytida «Nima yangi?» oynasi koʻrsatilmaydi (yangi foydalanuvchi uchun maʼnosiz) */
try{onBodyChange(()=>{const w=$('nwM');if(w&&S&&!w.__onb){w.__onb=1;w.style.display='none';setTimeout(()=>w.remove(),400)}})}catch(e){}
setTimeout(()=>{try{if(!LS.get('onb',null)&&!QA)start()}catch(e){}},400);
window.__o50={start,finish:()=>finish(false),planOpen,planRender,computePlan,recalc,tip,tipClose,helpOpen,ltStart,state:()=>S,lt:()=>LT,cfg:()=>CFG,PURP,MODES,applyMode,pushProfile};
const TR={'Google hisobini tanlab boʻlmadi — Email bilan davom eting (kod emailga keladi)':['Не удалось выбрать аккаунт Google — продолжите через Email (код придёт на почту)','Could not pick a Google account — continue with Email (a code will be emailed)'],'Google orqali kirish hali sozlanmagan — hozircha Email bilan davom eting':['Вход через Google ещё не настроен — пока продолжите через Email','Google sign-in is not set up yet — continue with Email for now'],'Telefonda Google hisobi topilmadi — Sozlamalar → Hisoblar orqali qoʻshing yoki Email bilan davom eting':['На телефоне нет аккаунта Google — добавьте его в Настройки → Аккаунты или продолжите через Email','No Google account on this phone — add one in Settings → Accounts or continue with Email'],'13 yoshgacha boʻlganlar hisobsiz foydalanadi — maʼlumotlar faqat telefonda saqlanadi':['До 13 лет приложением пользуются без аккаунта — данные хранятся только на телефоне','Under 13s use the app without an account — data stays on the phone only'],'Keyinroq':['Позже','Later'],'Orqaga':['Назад','Back'],'Keyingi':['Далее','Next'],'Boshlash':['Начать','Start'],'Til':['Язык','Language'],'Kutubxona':['Библиотека','Library'],'Lugʻat':['Словарь','Dictionary'],'Ovozli daftar':['Голосовой блокнот','Voice notebook'],'Qaydlar':['Заметки','Notes'],'Oʻquv markazi':['Учебный центр','Learning hub'],'Profil':['Профиль','Profile'],
 'Telefoningizdagi kitoblarni (PDF, EPUB, FB2, DOCX…) oching, matnni belgilang, qayd qoldiring va ovozli oʻqishni yoqing — ilova kitobni sizga oʻqib beradi.':['Открывайте книги с телефона (PDF, EPUB, FB2, DOCX…), выделяйте текст, оставляйте пометки и включайте озвучивание — приложение прочитает книгу вслух.','Open books from your phone (PDF, EPUB, FB2, DOCX…), highlight text, leave notes and turn on read-aloud — the app reads the book to you.'],
 'Soʻzni bossangiz — talaffuz, maʼnosi, tarjimasi va misollar chiqadi. Soʻzlarni daftarga qoʻshing: takrorlash tizimi ularni unutilgunga qadar eslatadi.':['Нажмите на слово — произношение, значение, перевод и примеры. Добавляйте слова в тетрадь: система повторения напомнит о них до того, как вы их забудете.','Tap a word for pronunciation, meaning, translation and examples. Add words to your notebook: spaced repetition reminds you before you forget.'],
 'Gapiring — ilova matnga aylantiradi (internetsiz ham). Diktovka, tarjima, ovozli oʻqish va fayllarga eksport bir joyda.':['Говорите — приложение превращает речь в текст (даже без интернета). Диктовка, перевод, озвучивание и экспорт в файлы в одном месте.','Speak and the app turns it into text (even offline). Dictation, translation, read-aloud and export in one place.'],
 'Matn, rasm, qoʻlyozma va skaner — barchasi qaydlarda. Papkalar, qulf, PDF ga saqlash va ikki telefon oʻrtasida sinxron.':['Текст, изображения, рукописный ввод и сканер — всё в заметках. Папки, блокировка, сохранение в PDF и синхронизация между двумя телефонами.','Text, images, handwriting and scanner — all in notes. Folders, lock, save to PDF and sync between two phones.'],
 'Kurs, grammatika, diktant, talaffuz, oʻqish va IELTS — daraja testi qaysi bosqichdan boshlashni koʻrsatadi, kunlik reja maqsadga yetaklaydi.':['Курс, грамматика, диктант, произношение, чтение и IELTS — тест уровня покажет, с чего начать, а дневной план ведёт к цели.','Course, grammar, dictation, pronunciation, reading and IELTS — the level test shows where to start and the daily plan leads to your goal.'],
 'Natijalar, seriya, nishonlar va individual dasturingiz. Sozlamalarda rejimni (Professional / Oddiy / Bolalar / Keksalar) oʻzgartirish mumkin.':['Результаты, серия, значки и ваша индивидуальная программа. В настройках можно сменить режим (Профессиональный / Простой / Детский / Для пожилых).','Results, streak, badges and your personal programme. In Settings you can switch the mode (Professional / Simple / Kids / Seniors).'],
 'Hisob':['Аккаунт','Account'],'Hisob natijalar va dasturni saqlab, yangi telefonda tiklash imkonini beradi. Ilova hisobsiz ham, internetsiz ham toʻliq ishlaydi.':['Аккаунт сохраняет результаты и программу и позволяет восстановить их на новом телефоне. Приложение полностью работает и без аккаунта, и без интернета.','An account saves your results and programme so you can restore them on a new phone. The app works fully without an account and offline.'],
 'Hisob ulangan':['Аккаунт подключён','Account connected'],'Chiqish':['Выйти','Sign out'],'Google bilan davom etish':['Продолжить с Google','Continue with Google'],'Email bilan':['По email','With email'],'Tanlang':['Выберите','Select'],'Ism-familiya':['Имя и фамилия','Full name'],'Jins':['Пол','Gender'],'Erkak':['Мужской','Male'],'Ayol':['Женский','Female'],'Aytmayman':['Не указывать','Prefer not to say'],'Tugʻilgan yil':['Год рождения','Year of birth'],
 'Email bilan roʻyxatdan oʻtish':['Регистрация по email','Sign up with email'],'Emailga 6 xonali tasdiqlash kodi yuboriladi.':['На email придёт 6-значный код подтверждения.','A 6-digit verification code will be sent to your email.'],'Kod yuborish':['Отправить код','Send code'],'Email notoʻgʻri':['Неверный email','Invalid email'],'Juda koʻp urinish — 15 daqiqadan soʻng':['Слишком много попыток — через 15 минут','Too many attempts — try in 15 minutes'],'Email tasdiqlash hali yoqilmagan':['Подтверждение email пока не включено','Email verification is not enabled yet'],'Server bilan aloqa yoʻq':['Нет связи с сервером','No connection to the server'],
 'Hisobsiz davom etasizmi?':['Продолжить без аккаунта?','Continue without an account?'],'Ism, jins va yosh telefonda saqlanadi. Emailni keyinroq Profil orqali tasdiqlash mumkin.':['Имя, пол и возраст сохранятся на телефоне. Email можно подтвердить позже через Профиль.','Name, gender and age are saved on the phone. You can verify the email later from Profile.'],'Davom etish':['Продолжить','Continue'],
 'Tasdiqlash kodi':['Код подтверждения','Verification code'],'Emailga kelgan 6 xonali kod':['6-значный код из письма','6-digit code from the email'],'Kodni qayta yuborish':['Отправить код ещё раз','Resend code'],'Tasdiqlash':['Подтвердить','Verify'],'6 raqamli kodni kiriting':['Введите 6-значный код','Enter the 6-digit code'],'Email tasdiqlandi':['Email подтверждён','Email verified'],'Kod notoʻgʻri yoki muddati oʻtgan':['Код неверный или истёк','The code is wrong or expired'],
 'Google kirish bu versiyada mavjud emas — Email bilan davom eting':['Вход через Google недоступен в этой версии — продолжите по email','Google sign-in is not available in this version — continue with email'],'Google orqali kirib boʻlmadi':['Не удалось войти через Google','Could not sign in with Google'],'Hisob ulandi':['Аккаунт подключён','Account connected'],
 'Ilova tili':['Язык приложения','App language'],'Barcha ekranlar shu tilda koʻrsatiladi. Keyin Sozlamalarda oʻzgartirish mumkin.':['Все экраны будут на этом языке. Позже его можно сменить в настройках.','All screens will use this language. You can change it later in Settings.'],
 'Ilovadan nima maqsadda foydalanasiz?':['Для чего вы будете использовать приложение?','What will you use the app for?'],'Bir nechtasini tanlash mumkin — bosh ekran va dastur shunga qarab tuziladi.':['Можно выбрать несколько — главный экран и программа подстроятся.','You can pick several — the home screen and programme adapt to them.'],'Kamida bitta maqsad tanlang':['Выберите хотя бы одну цель','Choose at least one goal'],
 'Kitob oʻqish':['Чтение книг','Reading books'],'Ovozli oʻqish (audiokitob)':['Озвучивание (аудиокнига)','Read-aloud (audiobook)'],'Diktovka / ovozli daftar':['Диктовка / голосовой блокнот','Dictation / voice notebook'],'Qaydlar va skaner':['Заметки и сканер','Notes and scanner'],'Ingliz tilini oʻrganish':['Изучение английского','Learning English'],'Rus tilini oʻrganish':['Изучение русского','Learning Russian'],'Oʻzbek tilini oʻrganish':['Изучение узбекского','Learning Uzbek'],'Lugʻat va tarjima':['Словарь и перевод','Dictionary and translation'],'IELTS tayyorgarlik':['Подготовка к IELTS','IELTS preparation'],'Talaffuz':['Произношение','Pronunciation'],'Grammatika':['Грамматика','Grammar'],'Maktab / oʻquvchi':['Школа / ученик','School / student'],'Ish hujjatlari':['Рабочие документы','Work documents'],
 'Ingliz tili':['Английский язык','English'],'Rus tili':['Русский язык','Russian'],'Oʻzbek tili':['Узбекский язык','Uzbek'],'darajangiz':['ваш уровень','your level'],'Moslashuvchan test 12–14 savoldan iborat (3–5 daqiqa). Natija dasturni toʻgʻri tuzish uchun kerak.':['Адаптивный тест из 12–14 вопросов (3–5 минут). Результат нужен для правильной программы.','An adaptive test of 12–14 questions (3–5 minutes). The result is used to build the right programme.'],
 'Daraja testi':['Тест уровня','Level test'],'Darajani oʻzim tanlayman':['Выберу уровень сам','I will choose my level'],'Hozirgi':['Текущий','Current'],'Oʻtkazib yuborish':['Пропустить','Skip'],'Test mavjud emas':['Тест недоступен','Test is not available'],'soʻz boyligi':['словарный запас','vocabulary'],'grammatika':['грамматика','grammar'],'Toʻgʻri':['Верно','Correct'],'Xato':['Неверно','Wrong'],'Bilmayman':['Не знаю','I don’t know'],
 'Taxminiy darajangiz':['Ваш примерный уровень','Your approximate level'],'Soʻz boyligi va grammatika savollari asosida':['На основе вопросов по лексике и грамматике','Based on vocabulary and grammar questions'],'savol':['вопр.','questions'],'Bu taxminiy baho; rasmiy sertifikat oʻrnini bosmaydi.':['Это приблизительная оценка; она не заменяет официальный сертификат.','This is an estimate; it does not replace an official certificate.'],
 'Maqsad':['Цель','Goal'],'Qaysi darajaga va qancha muddatda yetmoqchisiz? Dastur shunga qarab hisoblanadi.':['Какого уровня и за какой срок хотите достичь? Программа рассчитывается по этому.','Which level do you want to reach and by when? The programme is calculated from this.'],'Hozirgi daraja':['Текущий уровень','Current level'],'Maqsad daraja':['Целевой уровень','Target level'],'Muddat':['Срок','Deadline'],'oy':['мес.','mo'],'yoki sana':['или дата','or a date'],'Kunlik vaqt':['Время в день','Time per day'],'daq':['мин','min'],
 'Rejim':['Режим','Mode'],'Interfeys koʻrinishi. Keyin Sozlamalarda oʻzgartirish mumkin.':['Вид интерфейса. Позже можно сменить в настройках.','Interface style. You can change it later in Settings.'],'Professional':['Профессиональный','Professional'],'Oddiy':['Простой','Simple'],'Bolalar':['Детский','Kids'],'Keksalar':['Для пожилых','Seniors'],'Tavsiya':['Рекомендуем','Suggested'],
 'Toʻliq imkoniyatlar, barcha boʻlimlar ochiq.':['Все возможности, все разделы открыты.','All features, all sections open.'],'Katta shrift, kam menyu, eng kerakli tugmalar.':['Крупный шрифт, меньше меню, самые нужные кнопки.','Large font, fewer menus, the most needed buttons.'],'Yorqin ranglar, yulduzchalar va oʻyin uslubidagi mashqlar.':['Яркие цвета, звёздочки и упражнения в игровом стиле.','Bright colours, stars and game-style exercises.'],'Yuqori kontrast, juda katta shrift, tugmalar ovoz bilan aytiladi.':['Высокий контраст, очень крупный шрифт, кнопки озвучиваются.','High contrast, very large font, buttons are read aloud.'],
 'Individual dasturingiz tayyor':['Ваша индивидуальная программа готова','Your personal programme is ready'],'Hammasi tayyor':['Всё готово','All set'],'Javoblaringiz asosida haftalik reja tuzildi. Uni Bosh menyu → «Mening dasturim» orqali istalgan vaqtda koʻrish va qayta hisoblash mumkin.':['На основе ваших ответов составлен недельный план. Его можно посмотреть и пересчитать в любое время: Главное меню → «Моя программа».','A weekly plan was built from your answers. You can view and recalculate it any time: Main menu → “My programme”.'],
 'Tanlangan maqsadlar bosh ekranda birinchi oʻrinda turadi. Dasturni keyin Profil orqali qoʻshish mumkin.':['Выбранные цели будут первыми на главном экране. Программу можно добавить позже через Профиль.','Your chosen goals come first on the home screen. You can add a programme later from Profile.'],'Ism':['Имя','Name'],'Maqsadlar':['Цели','Goals'],
 'hafta':['нед.','wk'],'kuniga':['в день','per day'],'yangi soʻz / kun':['новых слов / день','new words / day'],'takrorlash / kun':['повторений / день','reviews / day'],'jami soʻz':['всего слов','words total'],'Muddat qisqa':['Срок короткий','The deadline is tight'],'maqsad uchun kuniga':['для цели нужно в день','the goal needs per day'],'soʻz kerak':['слов','words'],'kunlik vaqtga':['в дневное время помещается','the daily time fits'],'soʻz sigʻadi':['слов','words'],'Muddatni uzaytiring yoki vaqtni oshiring.':['Увеличьте срок или время.','Extend the deadline or add time.'],
 'Soʻz boyligi':['Словарный запас','Vocabulary'],'Oʻqish':['Чтение','Reading'],'Diktant':['Диктант','Dictation'],'Takrorlash haftasi':['Неделя повторения','Review week'],'Dastur tayyor':['Программа готова','Programme ready'],'Ochish':['Открыть','Open'],
 '📅 Mening dasturim':['📅 Моя программа','📅 My programme'],'Mening dasturim':['Моя программа','My programme'],'Dasturni qayta hisoblash':['Пересчитать программу','Recalculate programme'],'Progress':['Прогресс','Progress'],'Vaqt':['Время','Time'],'Soʻzlar':['Слова','Words'],'Bu hafta':['Эта неделя','This week'],'Kamchilik':['Слабое место','Weak spot'],'bu boʻlimga koʻproq vaqt ajrating.':['уделите этому разделу больше времени.','spend more time on this section.'],
 'Bugungi vazifalar':['Задачи на сегодня','Today’s tasks'],'Yoʻl xaritasi':['Дорожная карта','Roadmap'],'soʻz':['слов','words'],'Maqsadni oʻzgartirish':['Изменить цель','Change goal'],'Dastur qayta hisoblandi':['Программа пересчитана','Programme recalculated'],'Kutubxonada oʻqish':['Чтение в библиотеке','Reading in the Library'],'Diktovka yoki diktant':['Диктовка или диктант','Dictation'],'yangi soʻz':['новых слов','new words'],'ovoz chiqarib oʻqish':['чтение вслух','reading aloud'],'Qaydlar: bugungi xulosa':['Заметки: итог дня','Notes: today’s summary'],
 'Sozlashni keyinroq davom ettirasizmi?':['Продолжить настройку позже?','Continue setup later?'],'Ilova hozir ham toʻliq ishlaydi. Hisob, maqsad va dasturni Profil → Sozlamalar orqali istalgan vaqtda sozlash mumkin.':['Приложение уже полностью работает. Аккаунт, цель и программу можно настроить в любое время: Профиль → Настройки.','The app already works fully. You can set up the account, goal and programme any time: Profile → Settings.'],
 'Bosh menyu: katta karta — asosiy amal. Ostida tezkor tugmalar va bugungi reja, qolgan boʻlimlar «Barchasi» ostida.':['Главное меню: большая карточка — основное действие. Ниже быстрые кнопки и план на сегодня, остальные разделы — под «Все».','Main menu: the big card is the main action. Quick buttons and today’s plan are below; other sections are under “All”.'],
 'Kutubxona: «+» orqali kitob yoki papka qoʻshing. Kitob ichida matnni bosing — lugʻat kartasi, belgilang — qayd.':['Библиотека: «+» добавляет книгу или папку. В книге нажмите слово — карточка словаря, выделите — пометка.','Library: “+” adds a book or folder. In a book, tap a word for the dictionary card, highlight for a note.'],
 'Lugʻat: soʻzni yozing yoki ayting. «Katta lugʻat»da 387 ming soʻz bor — mavzular va A–Z boʻyicha varaqlang.':['Словарь: введите или произнесите слово. В «Большом словаре» 387 тысяч слов — листайте по темам и A–Z.','Dictionary: type or say a word. The full dictionary has 387,000 words — browse by topic or A–Z.'],
 'Ovozli daftar: mikrofonni bosib gapiring — matn paydo boʻladi. Pastdagi tugmalar: tarjima, ovozli oʻqish, saqlash.':['Голосовой блокнот: нажмите микрофон и говорите — появится текст. Кнопки внизу: перевод, озвучивание, сохранение.','Voice notebook: tap the mic and speak — text appears. Buttons below: translate, read aloud, save.'],
 'Qaydlar: matn, rasm, qoʻlyozma va skaner. Papkalarga ajrating, muhimlarini qulflang.':['Заметки: текст, изображения, рукописный ввод и сканер. Разложите по папкам, важные заблокируйте.','Notes: text, images, handwriting and scanner. Sort into folders, lock the important ones.'],
 'Profil: natijalar, seriya va dasturingiz. Tishli tugma — Sozlamalar (rejim, til, eslatma).':['Профиль: результаты, серия и программа. Шестерёнка — настройки (режим, язык, напоминание).','Profile: results, streak and programme. The gear opens Settings (mode, language, reminder).'],'Tushunarli':['Понятно','Got it'],
 'Qoʻllanma':['Руководство','Guide'],'Qoʻllanma (ekranlar boʻyicha qadamlar)':['Руководство (шаги по экранам)','Guide (steps per screen)'],'Har bir ekran uchun qisqa qadamlar. Video mavjud boʻlsa, pastda koʻrsatiladi.':['Короткие шаги для каждого экрана. Если есть видео, оно показано ниже.','Short steps for each screen. A video is shown below when available.'],'Videoni ochish':['Открыть видео','Open video'],'Yoʻriqnomani qayta koʻrish':['Посмотреть вводный тур снова','Watch the intro again'],'Bosh menyu':['Главное меню','Main menu'],
 '«Davom ettirish» — oxirgi kitob, mashq yoki qayd.':['«Продолжить» — последняя книга, упражнение или заметка.','“Continue” — the last book, exercise or note.'],'Katta tugmalar — maqsadlaringizga mos boʻlimlar.':['Крупные кнопки — разделы под ваши цели.','Large buttons — sections matching your goals.'],'«Yana ▾» — qolgan barcha boʻlimlar.':['«Ещё ▾» — все остальные разделы.','“More ▾” — all other sections.'],
 '«+» → fayl, papka, bufer yoki Google Drive.':['«+» → файл, папка, буфер обмена или Google Drive.','“+” → file, folder, clipboard or Google Drive.'],'Kitobni oching, matnni bosing — lugʻat kartasi.':['Откройте книгу, нажмите слово — карточка словаря.','Open a book, tap a word — dictionary card.'],'▶ tugmasi — ovozli oʻqish; «Aa» — shrift va mavzu.':['▶ — озвучивание; «Aa» — шрифт и тема.','▶ — read aloud; “Aa” — font and theme.'],
 'Soʻzni yozing yoki mikrofon orqali ayting.':['Введите слово или произнесите в микрофон.','Type a word or say it into the mic.'],'Karta: talaffuz, maʼno, tarjima, misollar.':['Карточка: произношение, значение, перевод, примеры.','Card: pronunciation, meaning, translation, examples.'],'«Daftarga» — takrorlash tizimiga qoʻshish.':['«В тетрадь» — добавить в систему повторения.','“To notebook” — add to spaced repetition.'],
 'Mikrofonni bosing va gapiring.':['Нажмите микрофон и говорите.','Tap the mic and speak.'],'Matnni tahrirlang, tarjima qiling, ovozli oʻqing.':['Редактируйте, переводите, озвучивайте текст.','Edit, translate and read the text aloud.'],'Saqlash → Qaydlar yoki fayl.':['Сохранить → Заметки или файл.','Save → Notes or a file.'],
 '«+» — yangi qayd: matn, rasm, qoʻlyozma, skaner.':['«+» — новая заметка: текст, изображение, рукопись, скан.','“+” — new note: text, image, handwriting, scan.'],'Papkalar va teglar bilan tartiblang.':['Упорядочьте папками и тегами.','Organise with folders and tags.'],'Qulf, PDF, sinxron — qayd menyusida.':['Блокировка, PDF, синхронизация — в меню заметки.','Lock, PDF, sync — in the note menu.'],
 'Daraja testi → boshlangʻich daraja.':['Тест уровня → стартовый уровень.','Level test → starting level.'],'Kunlik reja: yangi soʻz, takrorlash, grammatika…':['Дневной план: новые слова, повторение, грамматика…','Daily plan: new words, review, grammar…'],'«Mening dasturim» — haftalik yoʻl xaritasi.':['«Моя программа» — недельная дорожная карта.','“My programme” — the weekly roadmap.'],
 'Natijalar, nishonlar, seriya.':['Результаты, значки, серия.','Results, badges, streak.'],'Sozlamalar: rejim, til, eslatma, zaxira.':['Настройки: режим, язык, напоминание, резервная копия.','Settings: mode, language, reminder, backup.'],'Yordam: murojaat yuborish va Qoʻllanma.':['Помощь: отправить обращение и Руководство.','Help: send a request and the Guide.']};
Object.assign(TR,{'Hisobga kiring':['Войдите в аккаунт','Sign in to your account']});
Object.assign(TR,{'Hisob — ixtiyoriy':["Аккаунт — по желанию", "Account — optional"],'Hisobsiz davom etish':["Продолжить без аккаунта", "Continue without an account"],'Gapirib yozing':["Диктуйте", "Speak to write"],'Nutq matnga aylanadi — internetsiz ham':["Речь превращается в текст — даже без интернета", "Speech becomes text — even offline"],'Tinglang':["Слушайте", "Listen"],'Kitob va hujjatni oʻzbekcha ovoz oʻqib beradi':["Книги и документы читает узбекский голос", "An Uzbek voice reads books and documents aloud"],'Oʻrganing':["Учитесь", "Learn"],'Katta lugʻat va kunlik 10 daqiqalik reja':["Большой словарь и план на 10 минут в день", "A full dictionary and a 10-minute daily plan"],'Kitobni oching':["Откройте книгу", "Open a book"],'PDF, EPUB, DOCX, havola yoki surat':["PDF, EPUB, DOCX, ссылка или фото", "PDF, EPUB, DOCX, a link or a photo"],'Oʻzbekcha ovoz, tezlik va uyqu taymeri':["Узбекский голос, скорость и таймер сна", "Uzbek voice, speed and a sleep timer"],'Soʻzni bosing':["Нажмите на слово", "Tap a word"],'Maʼnosi va tarjimasi shu zahoti chiqadi':["Значение и перевод появятся сразу", "Its meaning and translation appear instantly"],'Kuniga 10 daqiqa':["10 минут в день", "10 minutes a day"],'Yangi soʻz, takrorlash va bitta mashq':["Новые слова, повторение и одно упражнение", "New words, review and one exercise"],'Izoh, misol va talaffuz — oʻzbekcha tushuntirish bilan':["Толкование, примеры и произношение — с объяснением на узбекском", "Definitions, examples and pronunciation — explained in Uzbek"],'Oʻz darajangizdan':["С вашего уровня", "From your level"],'Qisqa test qayerdan boshlashni koʻrsatadi':["Короткий тест покажет, с чего начать", "A short test shows where to start"],'Ovozingiz matnga aylanadi':["Ваш голос превращается в текст", "Your voice becomes text"],'Har kuni bir yozuv':["Одна запись в день", "One entry a day"],'Taqvim, eslatma va «shu kuni» xotiralari':["Календарь, напоминание и воспоминания «в этот день»", "Calendar, reminder and “on this day” memories"],'Faqat sizniki':["Только ваше", "Only yours"],'Yozuvlar telefonda, qulf ostida':["Записи на телефоне, под замком", "Entries stay on your phone, locked"],'Yozish, oʻqish va oʻrganish — hammasi bitta joyda':["Писать, читать и учиться — всё в одном", "Write, read and learn — all in one place"]});
try{for(const k in TR)if(!I18.map.has(k))I18.map.set(k,TR[k])}catch(e){}
})();
