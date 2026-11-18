/* 10.3.2 · ext78: oʻzbek kirill interfeysi (taklif L2, 31.10.2026).
   Ichki til «uz» boʻlib qoladi (kontent, lugʻat, TTS oʻzgarmaydi); faqat interfeys matnlari koʻrsatilayotganda
   lotindan kirillga oʻgiriladi. Foydalanuvchi matni (I18SKIP: daftar, kitob matni, misollar) tegilmaydi.
   Inglizcha soʻzlar (lugʻat sarlavhalari), qisqartmalar (PDF, A1, PRO) va brendlar oʻgirilmaydi.
   Sozlama: LS 'uiCyr' (true/false). Tanlash: Sozlamalar → Ilova tili → «Ўзбекча (кирилл)». */
(function(){
let uzCyr=!!LS.get('uiCyr',false);
const AP1=/[ʻ‘`']/,AP=/[ʻʼ‘’`']/;
const M={a:'а',b:'б',d:'д',f:'ф',g:'г',h:'ҳ',i:'и',j:'ж',k:'к',l:'л',m:'м',n:'н',o:'о',p:'п',q:'қ',r:'р',s:'с',t:'т',u:'у',v:'в',x:'х',y:'й',z:'з',c:'с',w:'в'};
const VOW=/[aeiouаеиоуўэёюяoʻ]/i;
const ABBR=new Set(['EPUB','DOCX','HTML','IELTS','CEFR','TOEFL','JSON','HTTP','HTTPS','MOBI','DJVU','UTMOS','ONNX','VOSK','NLLB','UNESCO','UNICEF','ISBN','OPDS']);
/* inglizcha soʻz belgilari: undosh+y+undosh, ph/ee/ck/ght, -tion */
const ENPAT=/[bdfghjklmnpqrstvxz]y(?:[bdfghjklmnpqrstvxz]|$)|ph|ee|ck|tion$|ght/i;  /* th/oo/ou — oʻzbekchada ham bor (sath, inshoot, noutbuk) */
const ENFN=/(^|\s)(and|the|of|with|for|from|your|this|that)(\s|$)/i;
const BRAND=new Set(['google','play','drive','telegram','youtube','android','gemini','claude','vosk','whatsapp','instagram','facebook','gmail','chrome','windows','iphone','ios','english','premium','ielts','cefr','toefl','oxford','cambridge']);
let ENX=null;
const UZF=new Set(['professional','oyoq','toʻy','boy','tayyor','ishlaydi']);
function enSet(){if(ENX)return ENX;ENX=new Set();try{baseLoad();(base||[]).forEach(e=>{const w=String(e&&e.en||'').toLowerCase();if(/^[a-z]+$/.test(w))ENX.add(w)})}catch(e){}
  /* oʻzbekcha UI soʻzlari bilan ustma-ust tushganlar (men, bor, top…) oʻgiriladi */
  try{const uz=new Set(['ham','men','bor','top','son','tom','tun','kun','bet','sut','dam','yer','bob','jon','ot','ol','oy','bu','u','yo','tor','bo','pul','tog','soy','kim','nima','sen','biz','siz','bil','bol','qol','tan','ter','tik','tish','yol','ana','mana','pan','dan','pas','bas','sir','mol','non','nur','bel','gul','tol']);for(const k in I18D)String(k).toLowerCase().split(/[^a-zʻʼ]+/).forEach(w=>w&&uz.add(w));uz.forEach(w=>ENX.delete(w))}catch(e){}
  return ENX}
function word(w){
  if(w.length>1&&w===w.toUpperCase()){                      /* PDF, PRO, TXT — qoladi; AVTO, SERTIFIKAT — oʻgiriladi */
    if(w.length<4||ABBR.has(w)||(w.match(/[AEIOU]/g)||[]).length<2)return w;return word(w.toLowerCase()).toUpperCase()}
  if(/[a-z][A-Z]/.test(w))return w;                         /* YouTube, iPhone */
  const lw=w.toLowerCase().replace(/[ʼ’'`‘ʻ]/g,'');
  if(/c(?!h)|w/i.test(w)||BRAND.has(lw)||ENPAT.test(lw)&&!UZF.has(lw)||enSet().has(lw)&&!UZF.has(lw))return w;
  let o='',i=0;const L=w.toLowerCase();
  while(i<w.length){const c=L[i],n=L[i+1]||'',src=w[i];let r='',k=1;
    if((c==='o'||c==='g')&&AP1.test(n)){r=c==='o'?'ў':'ғ';k=2}
    else if(c==='s'&&n==='h'){r='ш';k=2}
    else if(c==='c'&&n==='h'){r='ч';k=2}
    else if(c==='k'&&n==='h'){r='х';k=2}  /* Akmalkhodja → Акмалходжа (inglizcha «kh» = oʻzbekcha «x») */
    else if(c==='y'&&n==='o'&&!AP1.test(L[i+2]||'')){r='ё';k=2}
    else if(c==='y'&&n==='u'){r='ю';k=2}
    else if(c==='y'&&n==='a'){r='я';k=2}
    else if(c==='y'&&n==='e'){r='е';k=2}
    else if(c==='e'){const p=i?L[i-1]:'';r=(!p||/[aeiou]/.test(p))?'э':'е'}
    else if(AP.test(c)){r=i&&i<w.length-1?'ъ':src}
    else r=M[c]||src;
    o+=src!==c&&src.toLowerCase()===c?r.toUpperCase():r;i+=k}
  return o}
function cyr(s){if(!s||!/[A-Za-z]/.test(s))return s;
  /* « · », « — » bilan ajratilgan boʻlaklar: inglizcha boʻlak (and/the/of…) oʻgirilmaydi */
  if(/\s[·—|]\s/.test(s))return s.split(/(\s[·—|]\s)/).map((p,i)=>i%2?p:cyr1(p)).join('');return cyr1(s)}
function cyr1(s){if(!s||!/[A-Za-z]/.test(s))return s;if(ENFN.test(s)&&!/[ʻʼ]/.test(s))return s;
  return s.replace(/[A-Za-z][A-Za-zʻʼ‘’`']*/g,(m,off)=>{const a=s[off-1]||'',z=s[off+m.length]||'';if(/\d/.test(z)||/\d/.test(a)||/[.@\/:_]/.test(a)&&/\S/.test(s[off-2]||'')||/^[.@\/_]\w/.test(s.slice(off+m.length,off+m.length+2))||/^:\/\//.test(s.slice(off+m.length)))return m;let tail='';while(m.length>1&&AP.test(m[m.length-1])&&!/[og]/i.test(m[m.length-2])){tail=m[m.length-1]+tail;m=m.slice(0,-1)}return word(m)+tail})}
/* t18 ustiga: oʻzbek UI + kirill rejimi → transliteratsiya */
const _t18=t18;
t18=function(s){if(uzCyr&&uiLang==='uz')return cyr(s);return _t18(s)};
function apply(){i18Seen=true;i18Tree(document.body)}
function setCyr(on){uzCyr=!!on;LS.set('uiCyr',uzCyr);document.documentElement.lang=uzCyr?'uz-Cyrl':uiLang;apply();try{N.setUiLang&&N.setUiLang(uzCyr?'uzc':uiLang)}catch(e){}}
/* setUiLang('uzc') → uz + kirill; boshqa til → kirill oʻchadi */
try{const _sul=setUiLang;setUiLang=function(L){if(L==='uzc'){const r=uiLang!=='uz'?_sul('uz'):null;setCyr(true);return r}
  if(uzCyr){uzCyr=false;LS.set('uiCyr',false)}const r=_sul(L);if(L==='uz')apply();return r};if(window.__o8)window.__o8.setUiLang=setUiLang}catch(e){}
const cur=()=>uzCyr&&uiLang==='uz'?'uzc':uiLang;
/* Til tanlash oynalariga kirill varianti */
try{const _ps=pickSheet;pickSheet=function(ttl,items,c,cb){if(ttl==='Ilova tili'&&Array.isArray(items)&&!items.some(x=>x[0]==='uzc')){items=items.slice();
    const i=items.findIndex(x=>x[0]==='uz');items.splice(i+1,0,['uzc','Ўзбекча (кирилл)']);c=cur()}
  return _ps.call(this,ttl,items,c,cb)}}catch(e){}
/* Sozlamalardagi chip qatori (#setUi) va onboarding (#onbLg) */
/* Artemis 10.5.0 topilmasi: kirill rejimida «Илова тили» qatori qiymati «Oʻzbekcha» koʻrinardi */
function rowFix(){const e=document.querySelector('#sgLang em');if(!e)return;const want=uzCyr&&uiLang==='uz'?'Ўзбекча (кирилл)':null;
  if(want&&e.textContent!==want){e.dataset.o78=e.textContent;e.textContent=want}else if(!want&&e.dataset.o78){e.textContent=e.dataset.o78;delete e.dataset.o78}}
function chipFix(){rowFix();const box=document.getElementById('setUi')||null;
  [box,document.getElementById('onbLg')].forEach(b=>{if(!b||b.querySelector('[data-u="uzc"],[data-l="uzc"]'))return;
    const uz=b.querySelector('[data-u="uz"],[data-l="uz"]');if(!uz)return;const nb=uz.cloneNode(true);
    if(nb.dataset.u)nb.dataset.u='uzc';else nb.dataset.l='uzc';
    const bb=nb.querySelector('b'),sm=nb.querySelector('small');if(bb){bb.textContent='Ўзбекча';if(sm)sm.textContent='Ўзбек кирилл'}else nb.textContent='Ўзбекча (кирилл)';
    nb.classList.add('noi18n');uz.after(nb);
    const sel=cur();b.querySelectorAll('button').forEach(x=>{const k=x.dataset.u||x.dataset.l;if(!k)return;const on=k===sel;x.setAttribute('aria-pressed',on);x.classList.toggle('on',on)})})}
try{new MutationObserver(()=>chipFix()).observe(document.body,{childList:true,subtree:true})}catch(e){}
if(uzCyr)setTimeout(()=>{document.documentElement.lang='uz-Cyrl';apply()},0);
window.__o78={cyr,word,setCyr,isCyr:()=>uzCyr,cur};
})();
