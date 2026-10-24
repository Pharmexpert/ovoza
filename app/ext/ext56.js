/* ===================== v10.0 · ext56: hujjatdan qidirish (soʻz kartasidan), lotin yozuvida oʻqish, kitob lugʻati ===================== */
(function(){
const T=s=>{try{return t18(s)}catch(e){return s}};
const O34=()=>window.__o34||{},O51=()=>window.__o51||{};
const RR=()=>O34().R||{};
const CYR=/[Ѐ-ӿ]/;

/* 1) Soʻz kartasida «🔎 Hujjatda» — shu soʻz kitobning qayerlarida kelganini koʻrsatadi */
function hookCard(){const c=$('wcard');if(!c||$('wcFind'))return;const row=c.querySelector('.wca');if(!row)return;
  const b=document.createElement('button');b.className='tb';b.id='wcFind';b.innerHTML='🔎 <span>'+T('Hujjatda')+'</span>';b.setAttribute('aria-label',T('Hujjatdan qidirish'));
  row.insertBefore(b,row.children[1]||null);
  b.onclick=()=>{const w=(($('wcW')||{}).textContent||'').trim();if(!w)return;const r=RR();if(!r.b||!O34().findSheet){toast(T('Kitob ochiq boʻlganda ishlaydi'));return}
    try{O51().cardClose()}catch(e){}O34().findSheet(w)};
  new MutationObserver(()=>{const r=RR(),kr=$('kr');b.style.display=(r.b&&kr&&kr.classList.contains('on'))?'':'none'}).observe(c,{attributes:true,attributeFilter:['class']})}

/* 2) Oʻzbek kirill matnni lotin yozuvida oʻqish (kitob boʻyicha eslab qolinadi; asl matn oʻzgarmaydi) */
const latKey=()=>{const r=RR();return r.b?'lat_'+r.b.id:''};
function isLat(){const k=latKey();return !!(k&&LS.get(k,false))}
function canLat(){const r=RR(),el=$('krText');if(!r.b||!el||!el.offsetParent)return false;const t=el.textContent||'';return CYR.test(t)&&O51().UZW&&O51().UZW.test(t.slice(0,30000))||isLat()}
function applyLat(){const el=$('krText');if(!el||!O51().uzLat)return;const on=isLat()&&RR().b;
  const w=document.createTreeWalker(el,NodeFilter.SHOW_TEXT);let n;
  while((n=w.nextNode())){if(on){if(n.__o==null&&CYR.test(n.nodeValue)){n.__o=n.nodeValue;n.nodeValue=O51().uzLat(n.nodeValue)}}else if(n.__o!=null){n.nodeValue=n.__o;n.__o=null}}
  el.dataset.lat=on?'1':''}
function toggleLat(){const k=latKey();if(!k)return;LS.set(k,!isLat());applyLat();toast(isLat()?'🔤 '+T('Lotin yozuvida'):'🔤 '+T('Asl (kirill) yozuvda'))}
let latObs=null;function hookLat(){const el=$('krText');if(!el||latObs)return;let t=0;
  latObs=new MutationObserver(()=>{clearTimeout(t);t=setTimeout(()=>{if(isLat()||el.dataset.lat)applyLat()},60)});latObs.observe(el,{childList:true,subtree:true})}

/* 3) Kitob lugʻati: kitobda eng koʻp uchraydigan (daftarda yoʻq) soʻzlar, tarjimasi bilan */
async function bookText(){const r=RR();
  if(r.kind==='pdf'){let s='';const n=Math.min(r.pages||0,80);for(let p=1;p<=n;p++){try{s+=' '+(await O34().pageText(p)||'')}catch(e){}}return s}
  return ((r.data&&r.data.chapters)||[]).map(c=>String(c.h||'').replace(/<[^>]*>/g,' ')).join(' ')}
/* taxminiy moslik faqat maʼlum qoʻshimchalar bilan qabul qilinadi (ishlari → ishlar ✓, davom → davo ✗) */
const SUF={uz:/^(?:lar|lari|larini|larni|larga|larda|lardan|larning|ning|ni|ga|ka|qa|da|dan|i|si|ini|sini|imiz|ingiz|im|ing|ish|ishi|ishni|dir|mi|lik|li|siz|chi|gan|moq)*$/,en:/^(?:s|es|ed|d|ing|ly|er|est)$/};
const nap=()=>new Promise(r=>setTimeout(r,0));
let VOC=null;
async function build(){const r=RR();if(!r.b)return null;const txt=await bookText();if(!txt.trim())return {empty:true};
  const UZW=O51().UZW||/[ўқғҳ]/,uzFn=O51().uzFn||(()=>null),uzLat=O51().uzLat||(x=>x);
  const isUz=UZW.test(txt.slice(0,80000))||/[ʻʼ]/.test(txt.slice(0,20000));
  const freq=new Map();(txt.match(/[\p{L}ʻʼ'’]{3,}/gu)||[]).forEach(t=>{const k=t.toLowerCase().replace(/[’']/g,"'");freq.set(k,(freq.get(k)||0)+1)});
  const top=[...freq.entries()].sort((a,b)=>b[1]-a[1]).slice(0,1600);
  const known=new Set();try{Object.values((LS.get('wnb',{})||{}).colls||{}).forEach(c=>(c.words||[]).forEach(x=>known.add(String(x.w).toLowerCase())))}catch(e){}
  const G=new Map();let i=0;
  for(const [w,c] of top){if(++i%150===0)await nap();
    const cyr=CYR.test(w);let lang,q=w;
    if(cyr){lang=(isUz||UZW.test(w))?'uz':'ru';if(lang==='uz')q=uzLat(w)}else{lang=isUz?'uz':'en'}
    if(lang==='uz'&&uzFn(q))continue;
    let res=null;try{res=lookup(q,lang)}catch(e){}
    if(!res&&!cyr&&lang==='uz'){try{res=lookup(q,'en');if(res)lang='en'}catch(e){}}
    if(!res)continue;if(res.ap){const L=String(res.lem||'').toLowerCase().replace(/[ʻʼ’']/g,"'"),Q=q.toLowerCase().replace(/[ʻʼ’']/g,"'");const sf=Q.startsWith(L)?Q.slice(L.length):null;if(L.length<3||sf==null||!(SUF[lang]||/^$/).test(sf))continue}const e0=res.a[0]||{};if(/^A1/.test(e0.lvl||''))continue;
    const key=lang+':'+res.lem;if(known.has(String(res.lem).toLowerCase())||known.has(w))continue;
    const g=G.get(key);if(g){g.n+=c;continue}
    const tg=({uz:['ru','en'],ru:['uz','en'],en:['uz','ru']})[lang];
    G.set(key,{w,lem:res.lem,lang,n:c,lvl:e0.lvl||'',tr:tg.map(k=>e0[k]).filter(Boolean).join(' · ')})}
  const list=[...G.values()].sort((a,b)=>b.n-a.n).slice(0,60);
  return {list,bid:r.b.id,title:r.b.title||r.b.name||T('Kitob')}}
function ensureScr(){if($('kvoc'))return;const s=document.createElement('section');s.id='kvoc';s.className='screen xs';
  s.innerHTML='<div class="top"><button class="ib" id="kvBack" aria-label="'+T('Orqaga')+'">'+svg('back')+'</button><h2>'+T('Kitob lugʻati')+'</h2></div><div class="scroll" id="kvB"></div>';
  document.body.appendChild(s);$('kvBack').onclick=()=>scr('kvoc',false);
  $('kvB').addEventListener('click',e=>{const row=e.target.closest('[data-i]');if(!row||!VOC)return;const it=VOC.list[+row.dataset.i];
    if(e.target.closest('input'))return;try{O51().cardFor(it.w,it.lang,'')}catch(x){}});
  try{i18Tree(s)}catch(e){}}
function render(){const B=$('kvB');if(!B||!VOC)return;const L=VOC.list;
  if(VOC.empty||!L.length){B.innerHTML='<div class="card2 emp56"><p>'+(VOC.empty?T('Kitobda matn topilmadi. Skanerlangan kitob boʻlsa, avval «OCR» bilan matnni aniqlang.'):T('Yangi soʻz topilmadi — kitobdagi soʻzlarning hammasi daftaringizda yoki juda oddiy.'))+'</p></div>';return}
  B.innerHTML='<p class="muted kvh noi18n">📖 '+esc(VOC.title)+' · '+L.length+' '+T('ta soʻz')+'</p>'+
    '<div class="rowb kvbt"><button class="tb pri" id="kvAll">📒 '+T('Belgilanganlarni daftarga')+'</button><button class="tb" id="kvTg">'+T('Hammasini belgilash')+'</button></div>'+
    '<ul class="kvl">'+L.map((x,i)=>'<li data-i="'+i+'"><input type="checkbox" checked aria-label="'+esc(x.w)+'"><div><b class="noi18n">'+esc(x.w)+(x.lem&&x.lem!==x.w.toLowerCase()?' <small>→ '+esc(x.lem)+'</small>':'')+'</b><span class="noi18n">'+esc(x.tr||'')+'</span></div><em class="noi18n">'+(x.lvl?'<i>'+esc(x.lvl)+'</i>':'')+'×'+x.n+'</em></li>').join('')+'</ul>';
  $('kvTg').onclick=()=>{const cb=[...B.querySelectorAll('.kvl input')];const all=cb.every(c=>c.checked);cb.forEach(c=>c.checked=!all)};
  $('kvAll').onclick=()=>{const sel=[...B.querySelectorAll('.kvl li')].filter(li=>li.querySelector('input').checked).map(li=>L[+li.dataset.i]);if(!sel.length){toast(T('Soʻz tanlanmagan'));return}
    const d=LS.get('wnb',null)||{colls:{}};if(!d.colls)d.colls={};let id=Object.keys(d.colls).find(k=>d.colls[k].bookId===VOC.bid);
    if(!id){id='c'+Date.now();d.colls[id]={title:VOC.title,bookId:VOC.bid,words:[],at:Date.now()}}const c=d.colls[id];let n=0;
    sel.forEach(x=>{const w=x.lang==='uz'||x.lang==='en'?x.lem:x.w;if(c.words.some(y=>String(y.w).toLowerCase()===String(w).toLowerCase()))return;c.words.push({w,l:x.lang,tr:x.tr,at:Date.now(),ctx:''});n++});
    c.at=Date.now();LS.set('wnb',d);toast('📒 '+n+' '+T('ta soʻz daftarga qoʻshildi'),T('Ochish'),()=>{scr('kvoc',false);try{O51().wnbOpen(id)}catch(e){}})}}
async function voc(){const r=RR();if(!r.b){toast(T('Avval kitobni oching'));return}ensureScr();scr('kvoc');const B=$('kvB');
  B.innerHTML='<p class="muted kvh">⏳ '+T('Kitob tahlil qilinmoqda…')+'</p>';
  if(!VOC||VOC.bid!==r.b.id||VOC.empty)VOC=await build();render();try{i18Tree($('kvoc'))}catch(e){}}

try{onBodyChange(()=>{hookCard();hookLat()})}catch(e){setInterval(()=>{hookCard();hookLat()},2000)}
try{const _b=App2.back;App2.back=function(){const s=$('kvoc');if(s&&s.classList.contains('on')&&!$('wcard')?.classList.contains('on')){scr('kvoc',false);return true}return _b.apply(this,arguments)}}catch(e){}
window.__o56={voc,toggleLat,isLat,canLat,applyLat,build};
const TR={'Hujjatda':['В документе','In document'],'Hujjatdan qidirish':['Искать в документе','Search in document'],'Kitob ochiq boʻlganda ishlaydi':['Работает, когда открыта книга','Works when a book is open'],
 'Lotin yozuvida':['Латиницей','In Latin script'],'Asl (kirill) yozuvda':['Исходной кириллицей','Original Cyrillic'],'Kitob lugʻati':['Словарь книги','Book vocabulary'],
 'Eng koʻp uchraydigan soʻzlar — tarjimasi bilan, bir bosishda daftarga':['Самые частые слова — с переводом, в тетрадь одним нажатием','Most frequent words — with translation, to the notebook in one tap'],
 'Lotin yozuvida oʻqish':['Читать латиницей','Read in Latin script'],'Kirill yozuvida oʻqish':['Читать кириллицей','Read in Cyrillic'],
 'Kitobda matn topilmadi. Skanerlangan kitob boʻlsa, avval «OCR» bilan matnni aniqlang.':['В книге нет текста. Если она отсканирована, сначала распознайте текст (OCR).','No text in the book. If it is scanned, run OCR first.'],
 'Yangi soʻz topilmadi — kitobdagi soʻzlarning hammasi daftaringizda yoki juda oddiy.':['Новых слов нет — все слова уже в тетради или слишком простые.','No new words — all are already in your notebook or very basic.'],
 'ta soʻz':['слов','words'],'Belgilanganlarni daftarga':['Отмеченные в тетрадь','Selected to notebook'],'Hammasini belgilash':['Отметить все','Select all'],'Soʻz tanlanmagan':['Слова не выбраны','No words selected'],
 'ta soʻz daftarga qoʻshildi':['слов добавлено в тетрадь','words added to the notebook'],'Ochish':['Открыть','Open'],'Avval kitobni oching':['Сначала откройте книгу','Open a book first'],
 'Kitob tahlil qilinmoqda…':['Анализ книги…','Analysing the book…'],'Kitob':['Книга','Book'],'Orqaga':['Назад','Back']};
try{for(const k in TR)if(!I18.map.has(k))I18.map.set(k,TR[k])}catch(e){}
})();
