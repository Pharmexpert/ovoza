/* ===================== v10.0 · ext53: Rejimlar (pro / simple / kids / elder) va bosh ekran ustuvorligi — «Davom ettirish», katta tugmalar, «Yana ▾», Sozlamalar/Profil kartalari ===================== */
(function(){
const T=s=>{try{return t18(s)}catch(e){return s}};
const safe=f=>{try{return f()}catch(e){return null}};
const MODES=['pro','simple','kids','elder'],MNAME={pro:'Professional',simple:'Oddiy',kids:'Bolalar',elder:'Keksalar'},MICON={pro:'💼',simple:'🔆',kids:'🧒',elder:'👓'};
let mode=LS.get('mode','pro');if(!MODES.includes(mode))mode='pro';
/* ---------- rejimni qoʻllash ---------- */
function apply(m){if(!MODES.includes(m))m='pro';mode=m;LS.set('mode',m);document.documentElement.dataset.mode=m;try{N.appMode&&N.appMode(m)}catch(e){}
  try{const p=prof||{};if(p.mode!==m){p.mode=m;LS.set('profile',p)}}catch(e){}
  if($('hub')&&$('hub').classList.contains('on'))safe(()=>hubRender());if($('set')&&$('set').classList.contains('on'))safe(()=>setRender());if($('pf')&&$('pf').classList.contains('on'))safe(()=>pfRender());kidsLabels()}
document.documentElement.dataset.mode=mode;
/* bolalar rejimi: XP → ⭐ yorliqlari */
function kidsLabels(){if(mode!=='kids')return;['pfBody','hubSum','trkBody'].forEach(id=>{const r=$(id);if(!r)return;const w=document.createTreeWalker(r,NodeFilter.SHOW_TEXT);let n;while((n=w.nextNode()))if(/\bXP\b/.test(n.nodeValue))n.nodeValue=n.nodeValue.replace(/\bXP\b/g,'⭐')})}
/* keksalar rejimi: muhim tugmalar bosilganda ovozli aytish */
let sayT=0;const SAYL={uz:'uz',ru:'ru',en:'en'};
document.addEventListener('click',e=>{if(mode!=='elder')return;const b=e.target.closest&&e.target.closest('.tb,.tile,#tabbar button,.hbig button,.onbOpt,.pfqr,.row1,.ib[aria-label]');if(!b)return;
  const now=Date.now();if(now-sayT<400)return;sayT=now;let t=b.getAttribute('aria-label')||b.textContent||'';t=t.replace(/\s+/g,' ').trim().slice(0,80);if(!t)return;
  try{if(typeof say==='function')say(t,SAYL[typeof uiLang!=='undefined'?uiLang:'uz']||'uz');else if(window.speechSynthesis)speechSynthesis.speak(new SpeechSynthesisUtterance(t))}catch(x){}},true);
/* ---------- «Davom ettirish» manbalari ---------- */
try{const _kl=ksLesson;ksLesson=function(n,c){try{LS.set('lastKs',{L:ksLv,n,c,ts:Date.now()})}catch(e){}return _kl.apply(this,arguments)}}catch(e){}
function recent(){const C=[];
  safe(()=>{const B=window.__o34.BOOKS(),st=LS.get('lbState',{}),rid=(st.recent||[]).find(id=>B[id]);if(!rid)return;const b=B[rid],p=st.prog&&st.prog[rid]||{};
    C.push({ts:p.ts||0,ic:'📚',k:'Kitob',t:b.title||b.name||'',sub:p.pct?Math.round(p.pct*100)+'%':(p.pg?p.pg+'-'+T('bet'):''),go:()=>{try{navTo('kt')}catch(e){}window.__o34.openBook(rid)}})});
  safe(()=>{const o=window.__o37;if(!N.load('qd_index.json'))return;o.load();const n=o.DB().notes.filter(x=>!x.trash).sort((a,b)=>(b.updated||0)-(a.updated||0))[0];if(!n)return;
    C.push({ts:n.updated||0,ic:'📝',k:'Qayd',t:n.title||T('Nomsiz qayd'),sub:new Date(n.updated||0).toLocaleDateString(),go:()=>{try{navTo('qd')}catch(e){}o.edit(n.id)}})});
  safe(()=>{const k=LS.get('lastKs',null);if(!k||!k.ts)return;C.push({ts:k.ts,ic:'🎓',k:'Dars',t:k.L+' · '+k.n+'-'+T('boʻlim')+' '+k.c,sub:T('Kurs'),go:()=>{try{ksLv=k.L}catch(e){}scr('ks');ksLesson(k.n,k.c)}})});
  return C.sort((a,b)=>b.ts-a.ts)[0]||null}
/* ---------- maqsadga qarab katta tugmalar ---------- */
const BIG={dict:['mic','Diktovka',()=>navTo('main')],read:['library','Kutubxona',()=>navTo('kt')],audio:['speaker','Ovozli oʻqish',()=>{navTo('kt');setTimeout(()=>safe(()=>window.__o76.readSheet()),250)}],vocab:['book','Lugʻat',()=>navTo('lib')],en:['grad','Kurs',()=>safe(()=>ksOpen())],
  ru:['library','Kutubxona',()=>navTo('kt')],uz:['library','Kutubxona',()=>navTo('kt')],notes:['notes','Qaydlar',()=>navTo('qd')],ielts:['award','IELTS',()=>safe(()=>ieOpen())],gram:['rule','Grammatika',()=>safe(()=>grOpen())],pron:['mic2','Talaffuz',()=>safe(()=>prStart())],school:['grad','Kurs',()=>safe(()=>ksOpen())],work:['notes','Qaydlar',()=>navTo('qd')]};
/* 11.8 (Akmal): Ovoza bosh ekrani — uchta katta tugma: «Gapirib yozish», «Oʻqib berish», «Oʻrganish» */
const ME53=(window.OVZ_PRODUCT&&OVZ_PRODUCT.id)||'ovoza';
const BIG3=[['mic','Gapirib yozish',()=>navTo('main')],['speaker','Oʻqib berish',()=>{navTo('kt');setTimeout(()=>safe(()=>window.__o76.readSheet()),250)}],['grad','Oʻrganish',()=>{studyRender();scr('study')}]];
/* 11.8: Ovoza English — bitta asosiy tugma «Bugungi dars (10 daqiqa)»: 5 ta yangi soʻz → takrorlash → 1 ta mashq */
function lesson(){const s=safe(()=>dayS())||{},due=safe(()=>dueN())||0,ex=LS.get('lsEx',null)===new Date().toDateString();
  return [{id:'new',t:'5 ta yangi soʻz',ok:(s.n||0)+(s.k||0)>=5,go:()=>{studyRender();scr('study')}},
          {id:'rev',t:'Takrorlash',ok:due===0,go:()=>{practice=false;cardsStart();scr('cards')}},
          {id:'ex',t:'1 ta mashq',ok:ex,go:()=>{LS.set('lsEx',new Date().toDateString());drStart();scr('drill')}}]}
function lessonHtml(){const L=lesson(),d=L.filter(x=>x.ok).length,nx=L.find(x=>!x.ok);
  return '<button class="hlesson'+(nx?'':' done')+'" id="hubLesson"><span class="hli" aria-hidden="true">'+(nx?'▶':'✓')+'</span><span class="hlt"><b>'+T(nx?'Bugungi dars':'Bugungi dars bajarildi')+'</b><small>'+T('10 daqiqa')+' · '+d+'/'+L.length+(nx?' · '+T('keyingisi')+': '+T(nx.t):'')+'</small></span></button>'+
    '<ol class="hlsteps">'+L.map(x=>'<li class="'+(x.ok?'ok':'')+'">'+(x.ok?'✓ ':'')+T(x.t)+'</li>').join('')+'</ol>'}
function bigs(){if(ME53==='ovoza')return BIG3;const P=(prof&&prof.purposes)||[];const out=[],seen=new Set();const add=b=>{if(b&&!seen.has(b[1])&&out.length<3){seen.add(b[1]);out.push(b)}};
  P.forEach(k=>add(BIG[k]));[BIG.dict,BIG.read,BIG.vocab].forEach(add);return out}
/* ---------- bosh ekran ---------- */
function hubTop(){const sum=$('hubSum');if(!sum)return;const r=recent(),bb=bigs();
  const h='<div class="hubTop" id="hubTop">'+(r?'<button class="hcont" id="hubCont"><span class="hci" aria-hidden="true">'+r.ic+'</span><span class="hct"><small>'+T('Davom ettirish')+' · '+T(r.k)+'</small><b class="noi18n">'+esc(r.t.slice(0,60))+'</b>'+(r.sub?'<em class="noi18n">'+esc(r.sub)+'</em>':'')+'</span>'+svg('play')+'</button>':'')+
    (ME53==='english'?lessonHtml():'<div class="hbig">'+bb.map((b,i)=>'<button data-b="'+i+'">'+svg(b[0])+'<span>'+T(b[1])+'</span></button>').join('')+'</div>')+'</div>';
  const old=$('hubTop');if(old)old.remove();sum.insertAdjacentHTML('beforebegin',h);if(r)$('hubCont').onclick=r.go;$('hubTop').querySelectorAll('.hbig button').forEach(b=>b.onclick=bb[+b.dataset.b][2]);
  const hl=$('hubLesson');if(hl)hl.onclick=()=>{const nx=lesson().find(x=>!x.ok);if(nx)nx.go();else safe(()=>toast(T('Bugungi dars bajarildi — ertaga davom etamiz')))};
  /* 11.8: qolgan boʻlimlar barcha rejimlarda «Barchasi» ostida (ochiq/yopiq holati eslab qolinadi) */
  const tiles=$('hubTiles');let more=$('hubMore');
  if(!more){more=document.createElement('button');more.id='hubMore';more.className='hmore';tiles.parentNode.insertBefore(more,tiles);more.onclick=()=>{LS.set('hubMore',!LS.get('hubMore',false));hubMoreSync()}}
  hubMoreSync()}
function hubMoreSync(){const open=LS.get('hubMore',false),more=$('hubMore'),tiles=$('hubTiles');if(!more||!tiles)return;tiles.classList.toggle('fold',!open);more.setAttribute('aria-expanded',String(open));more.innerHTML='<span>'+T(open?'Yigʻish':'Barchasi')+'</span><i>'+(open?'▴':'▾')+'</i>'}
try{const _hr=hubRender;hubRender=function(){const r=_hr.apply(this,arguments);try{hubTop();i18Tree($('hubTop'));i18Tree($('hubSum'));kidsLabels()}catch(e){try{console.error('hub53',e)}catch(x){}}return r}}catch(e){}
/* ---------- Sozlamalar: Rejim + Onboardingni qayta koʻrish ---------- */
function modeSec(){return '<div class="sec" id="modeSec"><h4>'+svg('user')+T('Rejim')+'</h4><div class="chips modeCh" id="modeCh">'+MODES.map(m=>'<button data-m="'+m+'" aria-pressed="'+(m===mode)+'"><span aria-hidden="true">'+MICON[m]+'</span> '+T(MNAME[m])+'</button>').join('')+'</div>'+
  '<p class="muted">'+T('Oddiy — katta shrift va kam menyu; Bolalar — yorqin ranglar va yulduzchalar; Keksalar — yuqori kontrast va ovozli tugmalar.')+'</p><div class="rowb wrap"><button class="tb" id="setOnb">'+svg('refresh')+'<span>'+T('Onboardingni qayta koʻrish')+'</span></button>'+(LS.get('iplan',null)?'<button class="tb" id="setPlan">'+svg('flag')+'<span>'+T('Mening dasturim')+'</span></button>':'')+'</div></div>'}
try{const _sr=setRender;setRender=function(){const r=_sr.apply(this,arguments);try{if(!$('modeSec')){$('setBody').insertAdjacentHTML('afterbegin',modeSec());
  $('modeCh').onclick=e=>{const b=e.target.closest('button');if(!b)return;apply(b.dataset.m);toast(T('Rejim')+': '+T(MNAME[b.dataset.m]));vib(12)};
  $('setOnb').onclick=()=>{scr('set',false);if(window.__o50)window.__o50.start({from:'intro'})};if($('setPlan'))$('setPlan').onclick=()=>{scr('set',false);window.__o50&&window.__o50.planOpen()};i18Tree($('modeSec'))}}catch(e){}return r}}catch(e){}
/* ---------- Profil: «Mening dasturim» kartasi, tugmalar tartibi, Rejim qatori ---------- */
function planCard(){const pl=LS.get('iplan',null);if(!pl)return '<div class="card2 pfpl"><h3>'+T('Mening dasturim')+'</h3><p class="muted">'+T('Maqsad, daraja va muddatni belgilang — haftalik reja tuziladi.')+'</p><div class="rowb"><button class="tb pri" id="pfPlanNew">'+svg('flag')+'<span>'+T('Dastur tuzish')+'</span></button></div></div>';
  const o=window.__o50||{};const wn=safe(()=>{const d=Math.floor((Date.now()-new Date(pl.start+'T00:00:00'))/864e5);return Math.min(pl.weeks.length,Math.max(1,Math.floor(d/7)+1))})||1;
  let wp=0,wk='';try{for(let i=0;i<7;i++){const d=dayS(new Date(Date.now()-i*864e5))||{};wp+=Math.min(1,Math.max(pl.daily?((d.n||0)+(d.k||0))/pl.daily:0,pl.min?((d.t||0)/60)/pl.min:0))}wp=Math.round(100*wp/7)}catch(e){}
  try{const s7={vocab:0,gram:0,read:0,pron:0,dict:0,ielts:0};for(let i=0;i<7;i++){const d=dayS(new Date(Date.now()-i*864e5))||{};s7.vocab+=(d.n||0)+(d.k||0)+(d.r||0);s7.gram+=(d.g||0);s7.read+=(d.rd||0)*5;s7.pron+=(d.pr||0);s7.dict+=(d.d||0);s7.ielts+=(d.il||0)*5}
    const names={vocab:'Soʻz boyligi',gram:'Grammatika',read:'Oʻqish',pron:'Talaffuz',dict:'Diktant',ielts:'IELTS'};let wv=1e9;for(const k in pl.shares){if(!pl.shares[k])continue;const v=s7[k]/pl.shares[k];if(v<wv){wv=v;wk=names[k]}}}catch(e){}
  const LN={en:'Ingliz tili',ru:'Rus tili',uz:'Oʻzbek tili'};
  return '<div class="card2 pfpl"><h3>'+T('Mening dasturim')+'<button id="pfPlanOpen">'+T('Ochish')+' ›</button></h3><div class="pfplg"><div><span>'+T('Maqsad')+'</span><b>'+T(LN[pl.lang]||pl.lang)+' <span class="noi18n">'+pl.from+' → '+pl.to+'</span></b></div><div><span>'+T('Muddat')+'</span><b class="noi18n">'+pl.end+'</b></div>'+
   '<div><span>'+T('Hafta')+'</span><b class="noi18n">'+wn+' / '+pl.weeks.length+'</b></div><div><span>'+T('Haftalik progress')+'</span><b>'+wp+'%</b></div></div><div class="bar"><i style="width:'+wp+'%"></i></div>'+
   (wk?'<p class="muted">'+T('Kamchilik')+': <b>'+T(wk)+'</b></p>':'')+'</div>'}
const ORD={notes:'qd',read:'kt',audio:'kt',ru:'kt',uz:'kt',dict:'au',vocab:'dic',en:'dic',ielts:'dic',gram:'dic',pron:'au'};
try{const _pr=pfRender;pfRender=function(){const r=_pr.apply(this,arguments);try{const B=$('pfBody');const ws=B.querySelector('.pfws');const host=ws?ws.closest('.card2'):B.querySelector('.pfh');
  if(host&&!B.querySelector('.pfpl')){host.insertAdjacentHTML('afterend',planCard());const o=$('pfPlanOpen'),n=$('pfPlanNew');if(o)o.onclick=()=>{scr('pf',false);window.__o50&&window.__o50.planOpen()};if(n)n.onclick=()=>{scr('pf',false);window.__o50&&window.__o50.start({from:'purpose'})}}
  if(ws){const P=(prof&&prof.purposes)||[];const want=[];P.forEach(k=>{const w=ORD[k];if(w&&!want.includes(w))want.push(w)});want.reverse().forEach(w=>{const t=ws.querySelector('[data-w="'+w+'"]');if(t)ws.insertBefore(t,ws.firstChild)})}
  const lang=B.querySelector('[data-q="lang"]');if(lang&&!$('pfMode')){lang.insertAdjacentHTML('beforebegin','<button class="pfqr" id="pfMode" data-q="mode"><span aria-hidden="true">'+MICON[mode]+'</span><b>'+T('Rejim')+'</b><small>'+T(MNAME[mode])+'</small>'+svg('next')+'</button>');
    $('pfMode').onclick=e=>{e.stopPropagation();scr('pf',false);setOpen();setTimeout(()=>{const s=$('modeSec');if(s){s.scrollIntoView({block:'start'});s.classList.add('pfhl');setTimeout(()=>s.classList.remove('pfhl'),1600)}},120)}}
  i18Tree(B);kidsLabels()}catch(e){try{console.error('pf53',e)}catch(x){}}return r}}catch(e){}
window.__o53={apply,mode:()=>mode,recent,bigs,hubTop,MODES};
const TR={'Professional':['Профессиональный','Professional'],'Oddiy':['Простой','Simple'],'Bolalar':['Детский','Kids'],'Keksalar':['Для пожилых','Seniors'],'Rejim':['Режим','Mode'],'Davom ettirish':['Продолжить','Continue'],'Kitob':['Книга','Book'],'Qayd':['Заметка','Note'],'Dars':['Урок','Lesson'],'Kurs':['Курс','Course'],'bet':['стр.','p.'],'boʻlim':['разд.','unit'],'Nomsiz qayd':['Без названия','Untitled note'],
 'Diktovka':['Диктовка','Dictation'],'Kutubxona':['Библиотека','Library'],'Ovozli oʻqish':['Озвучивание','Read aloud'],'Lugʻat':['Словарь','Dictionary'],'Qaydlar':['Заметки','Notes'],'Grammatika':['Грамматика','Grammar'],'Talaffuz':['Произношение','Pronunciation'],'Yana':['Ещё','More'],'Barchasi':['Все разделы','All sections'],'Gapirib yozish':['Диктовать','Dictate'],'Oʻqib berish':['Прочитать вслух','Read aloud'],'Oʻrganish':['Учиться','Learn'],'Bugungi dars':['Урок на сегодня','Today’s lesson'],'Bugungi dars bajarildi':['Урок на сегодня выполнен','Today’s lesson is done'],'10 daqiqa':['10 минут','10 minutes'],'keyingisi':['далее','next'],'5 ta yangi soʻz':['5 новых слов','5 new words'],'1 ta mashq':['1 упражнение','1 exercise'],'Takrorlash':['Повторение','Review'],'Bugungi dars bajarildi — ertaga davom etamiz':['Урок на сегодня выполнен — продолжим завтра','Today’s lesson is done — see you tomorrow'],'Yigʻish':['Свернуть','Collapse'],
 'Oddiy — katta shrift va kam menyu; Bolalar — yorqin ranglar va yulduzchalar; Keksalar — yuqori kontrast va ovozli tugmalar.':['Простой — крупный шрифт и меньше меню; Детский — яркие цвета и звёздочки; Для пожилых — высокий контраст и озвучивание кнопок.','Simple — large font and fewer menus; Kids — bright colours and stars; Seniors — high contrast and spoken buttons.'],
 'Onboardingni qayta koʻrish':['Пройти онбординг заново','Redo onboarding'],'Mening dasturim':['Моя программа','My programme'],'Maqsad, daraja va muddatni belgilang — haftalik reja tuziladi.':['Укажите цель, уровень и срок — будет составлен недельный план.','Set a goal, level and deadline — a weekly plan will be built.'],'Dastur tuzish':['Составить программу','Build a programme'],
 'Ochish':['Открыть','Open'],'Maqsad':['Цель','Goal'],'Muddat':['Срок','Deadline'],'Hafta':['Неделя','Week'],'Haftalik progress':['Прогресс за неделю','Weekly progress'],'Kamchilik':['Слабое место','Weak spot'],'Ingliz tili':['Английский язык','English'],'Rus tili':['Русский язык','Russian'],'Oʻzbek tili':['Узбекский язык','Uzbek'],
 'Soʻz boyligi':['Словарный запас','Vocabulary'],'Oʻqish':['Чтение','Reading'],'Diktant':['Диктант','Dictation']};
try{for(const k in TR)if(!I18.map.has(k))I18.map.set(k,TR[k])}catch(e){}
})();
