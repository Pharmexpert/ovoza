/* 10.5 · ext83: S10 «Meʼyoriy hujjatlar oʻquvchisi» (31.10.2026, Akmal tasdiqlagan).
   Kitob/hujjat oʻquvchisida «Mundarija» tugmasi: matnda boʻlim, bob, modda, paragraf sarlavhalari (≥ 3 ta) topilsa —
   «Hujjat tuzilmasi» roʻyxati chiqadi (masalan: «I BOB. UMUMIY QOIDALAR», «5-modda. Asosiy tushunchalar», «Статья 12»).
   Tanlansa — shu joyga oʻtiladi, sarlavha belgilanadi va xohlasangiz shu moddadan ovozli oʻqish boshlanadi.
   Lex.uz dan yuklangan DOCX/PDF/HTML, kodekslar, farmakopeya maqolalari uchun. Hammasi qurilmada, internetsiz. */
(function(){
const safe=f=>{try{return f()}catch(e){}};
const T=s=>{try{return t18(s)}catch(e){return s}};
const TR={'Hujjat tuzilmasi':['Структура документа','Document structure'],'Boblar (mundarija)':['Главы (оглавление)','Chapters (contents)'],
 'Shu joydan oʻqish':['Читать отсюда','Read from here'],'Bob':['Глава','Chapter'],'sahifa':['стр.','p.'],'Tuzilma aniqlanmoqda…':['Определяю структуру…','Detecting structure…']};
try{for(const k in TR)if(!I18.map.has(k))I18.map.set(k,TR[k])}catch(e){}
/* sarlavha naqshlari: oʻzbek (lotin/kirill), rus, ingliz */
const NB='(?![\\p{L}])';
const H=[
 new RegExp("^(?:[IVXLC]+|\\d+)\\s*[-–.]?\\s*(?:bo['ʻ‘’]?lim|бўлим|раздел|section|part)"+NB,'iu'),
 new RegExp("^(?:[IVXLC]+|\\d+)\\s*[-–.]?\\s*(?:bob|боб|глава|chapter)"+NB,'iu'),
 new RegExp("^(?:bob|боб|глава|chapter|bo['ʻ‘’]?lim|бўлим|раздел)\\s+(?:[IVXLC]+|\\d+)"+NB,'iu'),
 new RegExp("^\\d+\\s*[-–]\\s*(?:modda|модда)"+NB,'iu'),
 new RegExp("^(?:статья|article|modda|модда)\\s+\\d+",'iu'),
 /^§\s*\d+|^\d+\s*[-–]\s*§/];
const LV=t=>/bo['ʻ‘’]?lim|бўлим|раздел|section|part/i.test(t)?0:/bob|боб|глава|chapter/i.test(t)?1:2;
function isHead(t){t=t.trim();if(t.length<3||t.length>220)return false;return H.some(r=>r.test(t))}
function scanText(){const O=window.__o34;const R=O&&O.R;if(!R||!R.data||!R.data.chapters)return [];const out=[];
  R.data.chapters.forEach((c,ci)=>{const d=document.createElement('div');d.innerHTML=String(c.h||'').replace(/<img[^>]*>/gi,'');
    d.querySelectorAll('p,h1,h2,h3,h4,h5,h6,li,div').forEach(el=>{if(el.children.length&&el.querySelector('p,div,li'))return;const t=(el.textContent||'').replace(/\s+/g,' ').trim();
      if(isHead(t))out.push({ch:ci,t:t.slice(0,140),lv:LV(t)})})});
  return out}
async function scanPdf(){const O=window.__o34;const R=O&&O.R;if(!R||R.kind!=='pdf'||!O.pageText)return [];const out=[];const n=Math.min(R.pages||0,400);
  for(let p=1;p<=n;p++){let t='';try{t=await O.pageText(p)}catch(e){}
    String(t).split(/\n|(?<=[.:;])\s{2,}/).forEach(line=>{const s=line.replace(/\s+/g,' ').trim();if(isHead(s))out.push({pg:p,t:s.slice(0,140),lv:LV(s)})})}
  return out}
let cache={id:'',list:null};
async function heads(){const O=window.__o34;const R=O&&O.R;if(!R||!R.b)return [];const id=R.b.id+'|'+(R.kind||'');if(cache.id===id&&cache.list)return cache.list;
  const list=R.kind==='pdf'?await scanPdf():scanText();cache={id,list};return list}
function goTo(h,read){const O=window.__o34;const R=O.R;
  if(h.pg){O.gotoPage(h.pg);return}
  O.showCh(h.ch,{frac:0});setTimeout(()=>{const key=h.t.slice(0,40).toLowerCase();const i=R.sents.findIndex(s=>String(s).toLowerCase().replace(/\s+/g,' ').includes(key.slice(0,24)));
    if(i>=0&&R.spans[i]&&R.spans[i][0]){R.spans[i][0].scrollIntoView({block:'start'});R.spans[i].forEach(s=>{s.classList.add('found');setTimeout(()=>s.classList.remove('found'),2500)});
      if(read)safe(()=>O.play(i));else toast(T('Shu joydan oʻqish')+'?',T('Oʻqish'),()=>safe(()=>O.play(i)))}},120)}
async function sheet(orig){const O=window.__o34;const R=O.R;if(R.kind==='pdf')toast(T('Tuzilma aniqlanmoqda…'));const L=await heads();
  /* faqat meʼyoriy hujjatlarda (modda/статья/§ ≥ 3): oddiy kitobda odatiy mundarija qoladi */
  if(L.filter(h=>h.lv===2).length<3){orig&&orig();return}
  const it=[['_toc','📑 '+T('Boblar (mundarija)'),'']].concat(L.map((h,i)=>[String(i),(h.lv===0?'':h.lv===1?'  ':'    ')+h.t,h.pg?T('sahifa')+' '+h.pg:((R.data&&R.data.chapters[h.ch]&&R.data.chapters[h.ch].t)||'')]));
  pickSheet(T('Hujjat tuzilmasi')+' · '+L.length,it,null,k=>{if(k==='_toc'){orig&&orig();return}goTo(L[+k],false)})}
/* «Mundarija» tugmasini kengaytirish */
function hook(){const b=document.getElementById('krToc');if(!b||b.dataset.x83)return;b.dataset.x83='1';const orig=b.onclick;
  b.onclick=function(e){const self=this,args=arguments;sheet(()=>orig&&orig.apply(self,args))}}
try{new MutationObserver(()=>{if(document.getElementById('krToc')&&!document.getElementById('krToc').dataset.x83)hook()}).observe(document.body,{childList:true,subtree:true})}catch(e){}
setTimeout(hook,800);
try{if(!I18.map.has('Oʻqish'))I18.map.set('Oʻqish',['Читать','Read'])}catch(e){}
window.__o83={isHead,scanText,heads,sheet,goTo};
})();
