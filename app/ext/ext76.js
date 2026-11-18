/* 10.4 · ext76: Artemis (Galaxy S25 Ultra) testi topilmalari bo'yicha tuzatishlar (31.10.2026).
   1) Boshqa ekran ochiq bo'lganda Ovozli daftar (sarlavha, til tugmalari, matn, mikrofon) ko'rinmaydi va
      TalkBack/avtotestlar uchun «inert» — ilgari ular ustidagi ekran ostida bosiladigan bo'lib qolardi.
   2) Mikrofon: «To'xtatish» bosilgach 1,5 s ichidagi takroriy bosish yozuvni qayta boshlamaydi; tugma darhol
      «to'xtatilmoqda» holatini ko'rsatadi (sekin telefonda ikki marta bosish muammosi).
   3) Yozish davomida va to'xtatilgandan keyingi 2 s ichida «Tozalash» (savat) matnni o'chirmaydi — tasodifiy «Oyna tozalandi» oldi olinadi
      (Artemis 2-tekshiruvi: sekin telefonda to'xtatish va tozalash bir vaqtga to'g'ri kelgan).
   4) Bosh ekrandagi «Ovozli o'qish» tugmasi — kutubxona o'rniga tez menyu: buferdan matn, matn kiritish, fayl, kutubxona. */
(function(){
const T=s=>{try{return t18(s)}catch(e){return s}};
const safe=f=>{try{return f()}catch(e){return null}};
const q=s=>document.querySelector(s);
/* 1) yashirin Daftar */
const PARTS=['body>header','#langs','body>main','body>footer'];
function syncHidden(){const ov=!!document.querySelector('section.screen.on,section#saved.on');
  PARTS.forEach(s=>{const e=q(s);if(!e)return;if(e.inert!==ov)e.inert=ov;e.classList.toggle('hid76',ov);if(ov)e.setAttribute('aria-hidden','true');else e.removeAttribute('aria-hidden')})}
let syT=0,recOn=false,recEnd=0;
const recNow=()=>{const m=$('mic');return !!m&&/listening|loading|stopping76/.test(m.className)||(typeof state!=='undefined'&&state!=='idle')};
const mo=new MutationObserver(()=>{const r=recNow();if(recOn&&!r)recEnd=Date.now();recOn=r;if(!syT)syT=requestAnimationFrame(()=>{syT=0;syncHidden()})});
safe(()=>mo.observe(document.body,{subtree:true,attributes:true,attributeFilter:['class']}));
setTimeout(syncHidden,0);
/* 2) mikrofon: to'xtatishdan keyingi takroriy bosish */
let stopAt=0;
safe(()=>{const m=$('mic'),orig=m.onclick;if(!orig)return;
  m.onclick=function(e){const now=Date.now();
    if(now-stopAt<1500){return}
    if(typeof state!=='undefined'&&state!=='idle'){stopAt=now;m.classList.add('stopping76');setTimeout(()=>m.classList.remove('stopping76'),1500)}
    return orig.call(this,e)}});
/* 3) yozish paytida tozalash yo'q */
safe(()=>{const c=$('clear'),orig=c.onclick;if(!orig)return;
  c.onclick=function(e){if(recNow()||Date.now()-recEnd<2000){toast(T('Yozish paytida matnni tozalab boʻlmaydi — avval toʻxtating'));return}return orig.call(this,e)}});
/* 4) «Ovozli o'qish» tez menyusi */
function readSheet(){const o=window.__o34;if(!o)return;
  const go=k=>{if(k==='clip'){const t=safe(()=>N.paste())||'';if(!t.trim()){toast(T('Buferda matn yoʻq'));return}o.textBook(t)}
    else if(k==='type')o.textBook('');else if(k==='file')o.addMenu();};
  if(typeof pickSheet!=='function'){o.addMenu();return}
  pickSheet(T('Ovozli oʻqish'),[['clip','📋 '+T('Buferdan matn'),T('Nusxalangan matnni darhol ovoz bilan oʻqish')],['type','✍️ '+T('Matn kiritish'),T('Matnni yozing yoki joylang')],
    ['file','📂 '+T('Fayl yoki papka'),'PDF, EPUB, DOCX, TXT…'],['lib','📚 '+T('Kutubxonadan tanlash'),T('Qoʻshilgan kitoblar roʻyxati')]],null,go)}
const TR={'Yozish paytida matnni tozalab boʻlmaydi — avval toʻxtating':['Во время записи текст нельзя очистить — сначала остановите','Cannot clear text while recording — stop first'],
 'Nusxalangan matnni darhol ovoz bilan oʻqish':['Сразу прочитать скопированный текст вслух','Read copied text aloud right away'],'Fayl yoki papka':['Файл или папка','File or folder'],
 'Kutubxonadan tanlash':['Выбрать из библиотеки','Choose from library'],'Qoʻshilgan kitoblar roʻyxati':['Список добавленных книг','List of added books']};
safe(()=>{for(const k in TR)I18.map.set(k,TR[k])});
/* 5) uzun tanlov oynasi (masalan, qayd menyusi: «O'chirish» eng pastda) — pastki qism xiralashadi, oxirigacha aylantirilganda yo'qoladi */
safe(()=>{const _ps=pickSheet;pickSheet=function(){const r=_ps.apply(this,arguments);
  requestAnimationFrame(()=>{const b=q('#pkSheet .pkb');if(!b)return;const f=()=>b.classList.toggle('more76',b.scrollHeight-b.clientHeight-b.scrollTop>24);f();b.onscroll=f});return r}});
/* 6) yordam kartasi («Tushunarli») 12 s da o'zi yopiladi — barmoq ostida yo'qolsa, bosish ostidagi tugmaga o'tib ketardi
      (Artemis: Lug'atda tasodifan boshqa bo'limga o'tish). Yopilgandan keyin 700 ms davomida o'sha joydagi bosish yutiladi. */
let tipGone=null;
let tipRect=null,lastPtr=0;document.addEventListener('pointerdown',()=>{lastPtr=Date.now()},true);
function tipWatch(ms){for(const m of ms){const c=m.target;if(!c||c.id!=='tipC')continue;
  if(c.classList.contains('on')){tipRect=c.getBoundingClientRect();setTimeout(()=>{if(c.classList.contains('on'))tipRect=c.getBoundingClientRect()},350)}
  else if(m.oldValue&&/\bon\b/.test(m.oldValue)&&tipRect&&Date.now()-lastPtr>2000)tipGone={r:tipRect,t:Date.now()}}}
safe(()=>new MutationObserver(tipWatch).observe(document.body,{subtree:true,attributes:true,attributeFilter:['class'],attributeOldValue:true}));
['pointerdown','click'].forEach(ev=>document.addEventListener(ev,e=>{if(ev==='pointerdown'&&tipGone&&Date.now()-tipGone.t>700)tipGone=null;if(!tipGone||Date.now()-tipGone.t>700)return;const r=tipGone.r;
  if(e.clientX>=r.left&&e.clientX<=r.right&&e.clientY>=r.top&&e.clientY<=r.bottom){e.preventDefault();e.stopPropagation()}},true));
window.__o76={syncHidden,readSheet,pick:(...a)=>pickSheet(...a)};
})();
