/* ===================== 11.12 · ext106: Katta lugʻat — uch tilli kross-havolalar =====================
   Akmal (21.11.2026): «Katta lugʻatda matnlar va misollardagi soʻzlarga 3 tilda oʻzaro kross-havolalar: soʻz ustiga bosganda
   lugʻatga, rus va oʻzbek tarjimasi soʻziga bosganda — oʻsha tildagi lugʻatga».
   • Taʼrif va misollardagi har bir inglizcha soʻz → shu soʻzning Katta lugʻat kartasi (shakli boʻlsa — asosiy soʻz ham chiqadi).
   • UZ va RU tarjimalardagi, misol tarjimalaridagi soʻzlar → teskari qidiruv: oʻzbekcha/ruscha soʻzning inglizcha mosliklari.
   • Lugʻat roʻyxatidagi (15 ming) va Katta lugʻat ekranidagi kartalarda ishlaydi; «Orqaga» — oldingi soʻzga. */
(function(){
const S=f=>{try{return f()}catch(e){return null}};
const T=s=>{try{return t18(s)}catch(e){return s}};
const EN=/[A-Za-z][A-Za-z'’-]*[A-Za-z]|[A-Za-z]/g;
const UZW=/[A-Za-zʻʼ'’ЀЁ-ӿ][A-Za-zʻʼ'’ЀЁ-ӿ-]*/g;
const STOP=new Set(['a','an','the','of','to','in','on','at','is','it','be','or','and','as','by','for','i','e','g','s','va','bilan','uchun','ham','yoki','и','в','на','с','по','к','о','а','не','из','для','от']);
function wrap(node,re,lang){const t=node.nodeValue;if(!t||!/\S/.test(t))return;re.lastIndex=0;let m,last=0,frag=null;
  while((m=re.exec(t))){const w=m[0].replace(/^['’-]+|['’-]+$/g,'');if(w.length<2||STOP.has(w.toLowerCase()))continue;
    frag=frag||document.createDocumentFragment();if(m.index>last)frag.appendChild(document.createTextNode(t.slice(last,m.index)));
    const s=document.createElement('span');s.className='xw xw-'+lang;s.dataset.w=w;s.dataset.l=lang;s.textContent=m[0];frag.appendChild(s);last=m.index+m[0].length}
  if(!frag)return;if(last<t.length)frag.appendChild(document.createTextNode(t.slice(last)));node.parentNode.replaceChild(frag,node)}
function walk(el,lang,skip){if(!el)return;const tw=document.createTreeWalker(el,NodeFilter.SHOW_TEXT,{acceptNode:n=>{const p=n.parentElement;
    if(!p||p.closest('button,.xw,i,.lxt,.lxmtx,small,.lxi'+(skip?','+skip:'')))return NodeFilter.FILTER_REJECT;return NodeFilter.FILTER_ACCEPT}});
  const ns=[];while(tw.nextNode())ns.push(tw.currentNode);ns.forEach(n=>wrap(n,lang==='en'?EN:UZW,lang))}
function linkify(li){if(!li||li.dataset.xl)return;li.dataset.xl='1';
  li.querySelectorAll('.lxp ol>li').forEach(x=>walk(x,'en'));
  li.querySelectorAll('.lxx').forEach(x=>walk(x,'en','.lxr,.lxu'));
  li.querySelectorAll('.lxx .lxu').forEach(x=>walk(x,'uz'));li.querySelectorAll('.lxx .lxr').forEach(x=>walk(x,'ru'));
  li.querySelectorAll(':scope>.o').forEach(o=>{const tag=(o.querySelector(':scope>i')||{}).textContent||'';if(/^UZ/.test(tag))walk(o,'uz');else if(/^RU/.test(tag)){walk(o,'ru');o.classList.add('ru106')}});
  if(!li.querySelector('.xl106h')){const h=document.createElement('p');h.className='xl106h';h.textContent=T('Soʻzni bosing — maʼnosi ochiladi');const row=li.querySelector(':scope>.row');if(row)row.before(h);else li.appendChild(h)}
  const ru=li.querySelector('.ru106');if(ru&&ru.textContent.length>140){ru.classList.add('clip106');ru.title=T('Toʻliq koʻrish uchun bosing')}}
/* bosish: kartadagi soʻz */
document.addEventListener('click',e=>{const x=e.target.closest&&e.target.closest('.xw');
  if(!x){const r=e.target.closest&&e.target.closest('.clip106');if(r){r.classList.remove('clip106');e.stopPropagation()}return}
  e.stopPropagation();e.preventDefault();S(()=>vib(8));const w=x.dataset.w,l=x.dataset.l,o=window.__o97;if(!o)return;
  if(l==='en'){if(o.state&&document.getElementById('big97')&&document.getElementById('big97').classList.contains('on'))o.word(w.toLowerCase());else{o.bigOpen('');setTimeout(()=>o.word(w.toLowerCase()),60)}}
  else{const v=w.toLowerCase().replace(/[ʻʼ'’]/g,m=>m==='ʼ'?'ʼ':'ʻ');o.bigOpen(v)}},true);
/* yangi kartalar paydo boʻlganda */
let q=0;S(()=>new MutationObserver(()=>{clearTimeout(q);q=setTimeout(()=>document.querySelectorAll('li.lx90:not([data-xl])').forEach(li=>S(()=>linkify(li))),30)}).observe(document.body,{childList:true,subtree:true}));
const TR={'Toʻliq koʻrish uchun bosing':['Нажмите, чтобы раскрыть','Tap to expand'],'Soʻzni bosing — maʼnosi ochiladi':['Нажмите на слово — откроется его значение','Tap a word to open its meaning']};
try{for(const k in TR)if(!I18.map.has(k))I18.map.set(k,TR[k])}catch(e){}
window.__o106={linkify,walk};
})();
