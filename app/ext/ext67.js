/* ===================== 10.1.5 · ext67: Lugʻat — rus va oʻzbek tillarida ham kross-havolalar =====================
   1) Misollarning UZ/RU tarjimalaridagi soʻzlar (lugʻatda bor boʻlsa) — havola: bosilsa shu tildagi soʻz kartasi ochiladi
      (maʼnolari, inglizcha va boshqa tildagi tarjimasi, variantlar, talaffuz). Rang — inglizcha soʻzlar kabi daraja boʻyicha.
   2) Tarjima qatorining oʻzi bosilsa — oʻz tilida oʻqiladi (avval inglizcha gap oʻqilib, «onlayn ovozga ulanib boʻlmadi» chiqardi).
   3) Soʻz kartasida: EN qatori bosilsa — inglizcha soʻz oynasi (barcha misollar); misol tarjimasi ham havolali va oʻz tilida oʻqiladi.
   Rus/oʻzbek tilini oʻrganuvchilar uchun ham lugʻat ikki tomonlama ishlaydi. */
(function(){
const T=s=>{try{return t18(s)}catch(e){return s}};
const WRE=/[\p{L}ʻʼ'’`ʻʼ]+(?:-\p{L}+)*/gu;
const look=(w,l)=>{try{return lookup(w,l)}catch(e){return null}};
function langOf(x){const d=x.dataset.xtl;if(d)return d;const lab=((x.querySelector('i')||{}).textContent||'').trim();return /RU/.test(lab)?'ru':'uz'}
/* matn tugunlarini havolaga oʻrash (i — til belgisi, .xl — allaqachon oʻralgan) */
function deco(x){if(x.dataset.xl)return;x.dataset.xl=1;const lang=langOf(x);if(x.classList.contains('xt'))x.classList.add(lang==='ru'?'xr':'xu');const nodes=[];
  const tw=document.createTreeWalker(x,NodeFilter.SHOW_TEXT,{acceptNode:n=>n.parentElement.closest('i,.xl')?NodeFilter.FILTER_REJECT:NodeFilter.FILTER_ACCEPT});let n;while((n=tw.nextNode()))nodes.push(n);
  nodes.forEach(n=>{const v=n.nodeValue;let m,last=0,hit=false;const f=document.createDocumentFragment();WRE.lastIndex=0;
    while((m=WRE.exec(v))){const w=m[0];if(w.replace(/[^\p{L}]/gu,'').length<2)continue;const r=look(w,lang);if(!r||!r.a||!r.a.length)continue;hit=true;
      if(m.index>last)f.append(v.slice(last,m.index));const sp=document.createElement('span');const lv=String((r.a[0]||{}).lvl||'A')[0];
      sp.className='xl l'+lv;sp.dataset.l=lang;sp.textContent=w;f.append(sp);last=m.index+w.length}
    if(!hit)return;if(last<v.length)f.append(v.slice(last));n.replaceWith(f)})}
let q=0;function scan(){q=0;document.querySelectorAll('.xt:not([data-xl]),[data-xtl]:not([data-xl])').forEach(x=>{try{deco(x)}catch(e){}})}
new MutationObserver(()=>{if(!q)q=requestAnimationFrame(scan)}).observe(document.body,{childList:true,subtree:true});
function txtOf(x){let t='';x.childNodes.forEach(n=>{if(!(n.nodeType===1&&n.tagName==='I'))t+=n.textContent});return t.trim()}
function sayIn(t,l){if(!t)return;try{if(typeof say==='function')say(t,l);else N.speak(t,l)}catch(e){try{N.speak(t,l)}catch(x){}}}
function card(w,l,ctx){const O=window.__o51;if(O&&O.cardFor){O.cardFor(w,l,ctx||'');return true}return false}
/* bosish: tutib olish bosqichida (eski ishlovchilar inglizcha gapni oʻqimasin) */
document.addEventListener('click',e=>{
  const a=e.target.closest('.xl');
  if(a){const x=a.closest('.xt,[data-xtl]');e.stopPropagation();e.preventDefault();try{vib&&vib(8)}catch(z){}
    if(!card(a.textContent,a.dataset.l,x?txtOf(x):''))sayIn(a.textContent,a.dataset.l);return}
  const x=e.target.closest('.xt,[data-xtl]');
  if(x&&!e.target.closest('button,[data-a]')){e.stopPropagation();e.preventDefault();sayIn(txtOf(x),langOf(x));return}
  /* soʻz kartasidagi inglizcha misol gapi — inglizcha oʻqiladi */
  const p=e.target.closest('#wcB .wcx p');if(p&&!e.target.closest('.xl,[data-xtl]')){const c=p.cloneNode(true);c.querySelectorAll('[data-xtl],br').forEach(z=>z.remove());const s=c.textContent.trim();if(s){e.stopPropagation();sayIn(s,'en')}return}
  /* soʻz kartasidagi EN qatori — inglizcha soʻz oynasi (barcha misollar, sinonimlar) */
  const en=e.target.closest('#wcB .o.xen');if(en){e.stopPropagation();const k=en.dataset.k;try{window.__o51.cardClose()}catch(z){}try{window.__o8.exOpen(k)}catch(z){}}
},true);
/* soʻz kartasi: misol tarjimasini belgilash va EN qatorini havolaga aylantirish */
function cardDeco(){const B=$('wcB');if(!B||B.dataset.x67===B.innerHTML.length+'')return;
  const L=(typeof uiLang==='string'&&uiLang==='ru')?'ru':'uz';
  B.querySelectorAll('.wcx p > span:not([data-xtl])').forEach(s=>{s.dataset.xtl=L});
  B.querySelectorAll('.wce .o').forEach(o=>{const i=o.querySelector('i');if(!i||i.textContent.trim()!=='EN'||o.classList.contains('xen'))return;const v=(o.querySelector('span')||{}).textContent||'';
    const k=(typeof norm==='function'?norm(v):v.toLowerCase()).split(/[,;(]/)[0].trim();
    try{if(k&&window.__o8&&typeof xrInfo==='function'&&xrInfo(k).sl.length){o.classList.add('xen');o.dataset.k=k;o.title=T('Barcha misollar')}}catch(e){}});
  scan();B.dataset.x67=B.innerHTML.length+''}
new MutationObserver(()=>{const B=$('wcB');if(B&&B.offsetParent)requestAnimationFrame(cardDeco)}).observe(document.body,{childList:true,subtree:true});
/* 4) Soʻz oynasi sarlavhasi: «UZ» — faqat oʻzbekcha tarjimalar, «RU» — faqat ruscha, 🎨 — gap boʻlaklari ranglari (yoqish/oʻchirish) */
const Lg=(k,d)=>{try{const v=LS.get(k,null);return v==null?d:v}catch(e){return d}},Ls=(k,v)=>{try{LS.set(k,v)}catch(e){}};
let showUz=Lg('xtUz',true),showRu=Lg('xtRu',true);
function applyXt(){document.body.classList.toggle('xtNoUz',!showUz);document.body.classList.toggle('xtNoRu',!showRu);
  const u=$('exXt'),r=$('exXr'),p=$('exPos');if(u)u.setAttribute('aria-pressed',showUz);if(r)r.setAttribute('aria-pressed',showRu);try{if(p)p.setAttribute('aria-pressed',!!posOn)}catch(e){}}
function headerSetup(){const u=$('exXt');if(!u||u.dataset.x67)return;u.dataset.x67=1;
  try{if(!xtOn){xtOn=true;LS.set('xtOn',true)}}catch(e){}
  u.setAttribute('aria-label',T('Oʻzbekcha tarjimani koʻrsatish/yashirish'));
  const r=document.createElement('button');r.className='ib xtb';r.id='exXr';r.textContent='RU';r.setAttribute('aria-label',T('Ruscha tarjimani koʻrsatish/yashirish'));
  const p=document.createElement('button');p.className='ib xtb';p.id='exPos';p.textContent='🎨';p.setAttribute('aria-label',T('Gap boʻlaklari ranglarini koʻrsatish/yashirish'));
  u.classList.add('xtb');u.after(r);r.after(p);
  u.onclick=e=>{e.stopPropagation();showUz=!showUz;Ls('xtUz',showUz);applyXt();toast(T(showUz?'Oʻzbekcha tarjima koʻrsatiladi':'Oʻzbekcha tarjima yashirildi'))};
  r.onclick=e=>{e.stopPropagation();showRu=!showRu;Ls('xtRu',showRu);applyXt();toast(T(showRu?'Ruscha tarjima koʻrsatiladi':'Ruscha tarjima yashirildi'))};
  p.onclick=e=>{e.stopPropagation();try{posOn=!posOn;LS.set('posOn',posOn)}catch(x){}applyXt();try{exRender();if(typeof stCur!=='undefined'&&stCur)studyRender()}catch(x){}
    toast(T(posOn?'Gap boʻlaklari rangda koʻrsatiladi':'Gap boʻlaklari ranglari oʻchirildi'))};
  applyXt()}
setTimeout(headerSetup,300);new MutationObserver(()=>{if($('exXt')&&!$('exXt').dataset.x67)headerSetup()}).observe(document.body,{childList:true,subtree:true});
const TR={'Barcha misollar':['Все примеры','All examples'],
 'Oʻzbekcha tarjimani koʻrsatish/yashirish':['Показать/скрыть узбекский перевод','Show/hide Uzbek translation'],'Ruscha tarjimani koʻrsatish/yashirish':['Показать/скрыть русский перевод','Show/hide Russian translation'],
 'Gap boʻlaklari ranglarini koʻrsatish/yashirish':['Показать/скрыть цвета членов предложения','Show/hide sentence-part colours'],
 'Oʻzbekcha tarjima koʻrsatiladi':['Узбекский перевод показан','Uzbek translation shown'],'Oʻzbekcha tarjima yashirildi':['Узбекский перевод скрыт','Uzbek translation hidden'],
 'Ruscha tarjima koʻrsatiladi':['Русский перевод показан','Russian translation shown'],'Ruscha tarjima yashirildi':['Русский перевод скрыт','Russian translation hidden'],
 'Gap boʻlaklari rangda koʻrsatiladi':['Члены предложения выделены цветом','Sentence parts are coloured'],'Gap boʻlaklari ranglari oʻchirildi':['Цвета членов предложения выключены','Sentence-part colours turned off']};try{for(const k in TR)I18.map.set(k,TR[k])}catch(e){}
/* 5) Ruscha taxminiy moslikni aniqlashtirish: soʻz oxiriga qarab soʻz turkumi (sifat / feʼl / ot) taxmin qilinadi va mos
      maʼnolar oldinga qoʻyiladi — «большом» → большой (big), «больше» (more) emas. */
const ADJ=/(ый|ий|ой|ая|яя|ое|ее|ые|ие|ого|его|ому|ему|ым|им|ом|ем|ую|юю|ых|их|ыми|ими)$/,VERB=/(ть|ться|л|ла|ло|ли|ет|ют|ит|ят|ешь|ишь|ем|им|ете|ите|ут|ат)$/;
function kindRu(x){x=String(x||'').toLowerCase().trim();if(/(ть|ться|чь)$/.test(x))return 'v';if(/(ый|ий|ой)$/.test(x))return 'a';return 'n'}
try{if(typeof lookup==='function'&&!lookup.__x67){const _lk=lookup;lookup=function(tok,lang){let r=_lk(tok,lang);
  /* «кошек», «собак»: aniq moslik faqat «любитель книг/кошек/собак» kabi iboradan boʻlsa — avval bosh shakl (кошка, собака) */
  if(r&&lang==='ru'&&!r.ap&&r.a&&r.a.every(e=>/[\/]|etc\./.test(String(e.en||'')))){const w=String(tok).toLowerCase();const alt=[w+'а',w.replace(/(е|о)к$/,'ка')];
    for(const x of alt){if(x===w)continue;const q=_lk(x,lang);if(q&&!q.ap&&!q.a.every(e=>/[\/]|etc\./.test(String(e.en||'')))){r=Object.assign({},q,{ap:1});break}}}
  if(!r&&lang==='ru'){const w=String(tok).toLowerCase();const m=w.match(/^(.{2,}?)(ят|ют|ат|ут|ит|ет|ишь|ешь|им|ем|ите|ете|ил|ила|или|ило|ал|ала|али|ало|ял|яла|яли)$/);
    const c=[];if(m){if(/[аяеуо]$/.test(m[1]))c.push(m[1]+'ть');['ить','еть','ать','ять','ыть'].forEach(e=>c.push(m[1]+e))}const n=w.match(/^(.{2,})(ек|ок)$/);if(n)c.push(n[1]+'ка',n[1]+'ко');
    for(const x of c){const q=_lk(x,lang);if(q&&!q.ap){r=Object.assign({},q,{ap:1});break}}}
  try{if(r&&lang==='ru'&&r.ap&&r.a&&r.a.length>1){const w=String(tok).toLowerCase();const want=ADJ.test(w)&&!VERB.test(w.slice(-2))?'a':/(ть|ться|ла|ли|ло|ешь|ишь|ете|ите|ют|ят)$/.test(w)?'v':null;
    if(want){const good=r.a.filter(e=>String(e.ru||'').split(/[,;\/]/).some(x=>kindRu(x.replace(/\([^)]*\)/g,''))===want));if(good.length)return Object.assign({},r,{a:good})}}}catch(e){}
  return r};lookup.__x67=1}}catch(e){}
window.__o67={deco,scan,cardDeco,applyXt,lk:(w,l)=>{try{return lookup(w,l)}catch(e){return null}}};
})();
