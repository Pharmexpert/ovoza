/* ===================== v10.0 · ext51: Oʻquvchi lugʻat kartasi, Soʻz daftari, OCR, Oʻzbek manbalari, DjVu→PDF, boʻsh ekranlar, TalkBack, EPUB qaydlar eksporti ===================== */
(function(){
const T=s=>{try{return t18(s)}catch(e){return s}};
const O=()=>window.__o34||{},R=()=>O().R||{};
const nat=(f,...a)=>{try{return typeof N[f]==='function'?N[f](...a):undefined}catch(e){return undefined}};
const Lg=(k,d)=>LS.get(k,d),Sv=(k,v)=>LS.set(k,v);
const online=()=>{try{return typeof N.isOnline==='function'?N.isOnline()!==false:navigator.onLine!==false}catch(e){return true}};
const api=(p,b)=>{try{return window.__o49&&window.__o49.api?window.__o49.api(p,b):Promise.resolve(null)}catch(e){return Promise.resolve(null)}};
const bTitle=b=>b?(b.title||String(b.name||'').replace(/\.fb2\.zip$/i,'').replace(/\.[^.]+$/,'')):'';
const bExt=b=>{const e=String(b&&b.ext||'').toLowerCase();return e==='fb2.zip'?'fb2':e};
const uiL=()=>typeof uiLang==='string'?uiLang:'uz';
try{['wnb','ocrLang','srcs'].forEach(k=>{if(!BK_KEYS.includes(k))BK_KEYS.push(k)})}catch(e){}
/* elementga kuzatuvchi: element paydo boʻlganda bir marta bogʻlanadi (tsikl: fn faqat belgi yoʻq boʻlsa qoʻshadi) */
function watch(id,fn,o){o=o||{};const bound=new WeakSet();const bind=()=>{const el=$(id);if(!el||bound.has(el))return;bound.add(el);let t=0;new MutationObserver(()=>{clearTimeout(t);t=setTimeout(()=>{try{fn(el)}catch(e){}},o.d||60)}).observe(el,{childList:true,subtree:!!o.sub,attributes:!!o.attr,attributeFilter:o.attr?o.attr:undefined});try{fn(el)}catch(e){}};bind();onBodyChange(bind)}
const isW=c=>!!c&&/[\p{L}\p{M}\p{N}ʻʼ'’`ʻʼ-]/u.test(c);
const trimW=w=>String(w||'').replace(/^[-'’`ʼ]+|[-'’`]+$/g,'');
/* Oʻzbek kirill → lotin (lugʻat va tarjima lotin yozuvida) */
const UZC={'а':'a','б':'b','в':'v','г':'g','д':'d','ж':'j','з':'z','и':'i','й':'y','к':'k','л':'l','м':'m','н':'n','о':'o','п':'p','р':'r','с':'s','т':'t','у':'u','ф':'f','х':'x','ц':'ts','ч':'ch','ш':'sh','ъ':'ʼ','ь':'','э':'e','ю':'yu','я':'ya','ё':'yo','ў':'oʻ','қ':'q','ғ':'gʻ','ҳ':'h','ы':'i','щ':'sh'};
function uzLat(s){return String(s).replace(/[Ѐ-ӿ]/g,(c,i,str)=>{const lo=c.toLowerCase(),up=c!==lo;let r;
  if(lo==='е'){const pv=i?str[i-1]:'';r=(!pv||/[\s\-«"(аеёиоуэюяўАЕЁИОУЭЮЯЎъь]/.test(pv))?'ye':'e'}else r=UZC[lo];if(r==null)r=lo;
  return up&&r?r[0].toUpperCase()+r.slice(1):r})}
const UZW=/[ўқғҳЎҚҒҲ]/;
function wlang(w,bl,ctx){if(!/[Ѐ-ӿ]/.test(w)){const kt=document.getElementById('krText');if(kt&&kt.dataset.lat==='1')return 'uz'}if(/[Ѐ-ӿ]/.test(w)){if(UZW.test(w)||bl==='uz'||UZW.test(ctx||'')||(()=>{try{const t=(R().b&&document.getElementById('krText')||{}).textContent||'';return UZW.test(t.slice(0,4000))}catch(e){return false}})())return 'uz';return 'ru'}if(/[ʻʼʻʼ]/.test(w))return 'uz';if(bl==='uz'||bl==='en')return bl;try{if(lookup(w,'en'))return 'en'}catch(e){}return 'uz'}
/* Oʻzbek koʻmakchi/bogʻlovchi/yuklamalari — taxminiy moslik (masalan boʻyicha→boʻyi) oʻrniga aniq maʼno */
const UZF=(()=>{const P='koʻmakchi',C='bogʻlovchi',Y='yuklama',R2='ravish',O='olmosh';const a=[
['boʻyicha','по, согласно','on, according to, regarding',P],['uchun','для, ради','for',P],['bilan','с, вместе с','with',P],['haqida','о, об, про','about',P],['toʻgʻrisida','о, относительно','about, concerning',P],
['orqali','через, посредством','through, via',P],['sababli','из-за, по причине','because of, due to',P],['tufayli','благодаря, из-за','thanks to, due to',P],['kabi','как, подобно','like, such as',P],['singari','подобно, как','like, similar to',P],
['qadar','до, вплоть до','until, up to',P],['keyin','после, потом','after, then',P],['soʻng','после','after',P],['oldin','до, перед','before',P],['avval','сначала, прежде','first, before',P],['tomonidan','со стороны, кем','by (agent)',P],
['asosida','на основе','on the basis of',P],['doirasida','в рамках','within the framework of',P],['yuzasidan','по, относительно','concerning, on',P],['koʻra','согласно, по','according to',P],['nisbatan','по отношению к','relative to, compared to',P],
['qarshi','против','against',P],['ichida','внутри, в течение','inside, within',P],['ustida','на, над','on, over',P],['ostida','под','under',P],['oldida','перед','in front of',P],['orasida','среди, между','among, between',P],['davomida','в течение','during',P],
['va','и','and',C],['hamda','а также, и','and, as well as',C],['ham','тоже, и','also, too',Y],['yoki','или','or',C],['lekin','но','but',C],['ammo','однако, но','but, however',C],['biroq','однако','however',C],['chunki','потому что','because',C],
['agar','если','if',C],['shuning','поэтому (shuning uchun)','therefore (shuning uchun)',O],['shu','этот, тот','this, that',O],['bu','это, этот','this',O],['ushbu','данный, этот','this, the present',O],['oʻsha','тот самый','that (same)',O],['har','каждый','every, each',O],['barcha','все','all',O],['hamma','все, всё','all, everyone',O],
['ya’ni','то есть','that is, i.e.',C],['yaʼni','то есть','that is, i.e.',C],['emas','не (является)','not',Y],['edi','был(о)','was',Y],['ekan','оказывается','it turns out',Y],['esa','же, а','as for, whereas',Y],['faqat','только','only',R2],['yana','ещё, снова','again, more',R2],
['juda','очень','very',R2],['endi','теперь','now',R2],['hali','ещё, пока','still, yet',R2],['allaqachon','уже','already',R2],['hozir','сейчас','now',R2],['yil','год','year','ot'],['yilda','в году','in the year','ot'],['oyda','в месяце','in the month','ot']];
const m={};a.forEach(e=>{m[e[0].replace(/[ʻʼ’'`]/g,"'").toLowerCase()]={uz:e[0],ru:e[1],en:e[2],pos:e[3]}});return m})();
function uzFn(w){const k=String(w).replace(/[ʻʼ’'`]/g,"'").toLowerCase();const e=UZF[k];return e?{lem:norm(w),a:[e],ap:false,fn:true}:null}
/* Yakka soʻz tarjimasi: NLLB yakka soʻzda «gallyutsinatsiya» qilishi mumkin (komissiyalari → «Commission of the Republic of Kazakhstan»).
   Shuning uchun 2-til birinchi tarjima orqali (pivot) olinadi va haddan uzun natija tashlanadi. */
function trW(w,src,t,cb){const one=!/\s/.test(String(w).trim());const wc=v=>String(v||'').trim().split(/\s+/).length;const fine=v=>!one||wc(v)<=3;
  const fin=(st,v)=>cb(st==='ok'&&!fine(v)?'bad':st,v);const p=(TG[src]||[])[0];
  if(!one||!p||t===p){tr(w,src,t,fin,false);return}
  tr(w,src,p,(st,v)=>{if(st!=='ok'||!fine(v)){tr(w,src,t,fin,false);return}tr(String(v).replace(/[.!?]+$/,''),p,t,fin,false)},false)}
const TG={uz:['ru','en'],ru:['uz','en'],en:['uz','ru']},LN={uz:'UZ',ru:'RU',en:'EN'};
const LNAME={uz:'Oʻzbekcha',ru:'Ruscha',en:'Inglizcha'};

/* ===================== 1. Soʻz kartasi ===================== */
let WC=null,wcTok=0,wcHistory=[];
function ensureCard(){if($('wcard'))return;const d=document.createElement('div');d.id='wcard';d.className='wcs';
  d.innerHTML='<div class="wcb" role="dialog" aria-label="'+T('Soʻz kartasi')+'"><div class="wch" id="wcHandle" aria-hidden="true"></div>'+
   '<div class="wct"><button class="ib" id="wcSpk" aria-label="'+T('Talaffuz')+'">🔊</button><div><b id="wcW" class="noi18n"></b><small id="wcI" class="noi18n"></small></div><button class="ib" id="wcBack" aria-label="'+T('Oldingi soʻz')+'" style="display:none">‹</button><button class="ib" id="wcX" aria-label="'+T('Yopish')+'">✕</button></div>'+
   '<div class="wcbody" id="wcB"></div>'+
   '<div class="wca"><button class="tb" id="wcLib">📘 <span>'+T('Lugʻatga oʻtish')+'</span></button><button class="tb" id="wcNb">📒 <span>'+T('Soʻz daftariga')+'</span></button><button class="tb" id="wcNote">📝 <span>'+T('Izoh')+'</span></button></div></div>';
  document.body.appendChild(d);
  d.onclick=e=>{if(e.target===d)cardClose()};$('wcX').onclick=cardClose;
  $('wcSpk').onclick=()=>{if(WC)speakW(WC.w,WC.lang)};
  $('wcBack').onclick=()=>{const p=wcHistory.pop();if(p){cardFor(p.w,p.lang,p.ctx,true)}};
  $('wcLib').onclick=()=>{if(!WC)return;const q=WC.lem||WC.wq||WC.w;cardClose();try{navTo('lib');const qi=$('q');if(qi){qi.value=q;qi.dispatchEvent(new Event('input',{bubbles:true}))}}catch(e){toast(T('Lugʻat ochilmadi'))}};
  $('wcNb').onclick=()=>{if(!WC)return;nbAdd(WC)};
  $('wcNote').onclick=()=>{if(!WC)return;const r=R();const Q=window.__o37;if(!Q||!r.b){try{window.__libEdit(WC.w,WC.lang)}catch(e){}cardClose();return}
    const loc=r.kind==='pdf'?T('sahifa')+' '+(r.pg||''):((r.data&&r.data.chapters&&r.data.chapters[r.ch]||{}).t||'');
    const n=Q.bookNote(r.b,'<p><b>📘 '+esc(WC.w)+'</b>'+(WC.trs?' — '+esc(WC.trs):'')+'</p>'+(WC.ctx?'<blockquote class="qq">'+esc(WC.ctx)+'</blockquote>':'')+'<p class="qloc">— '+esc(loc)+'</p><p><br></p>');
    toast(T('Qaydga qoʻshildi'),T('Ochish'),()=>{if(n)Q.edit(n.id)});cardClose()};
  /* tortib kattalashtirish */
  const h=$('wcHandle');let y0=null,moved=false;const dn=e=>{y0=e.clientY;moved=false;try{h.setPointerCapture(e.pointerId)}catch(x){}};
  const mv=e=>{if(y0==null)return;const dy=e.clientY-y0;if(Math.abs(dy)>24){moved=true;if(dy<0)d.classList.add('full');else{if(d.classList.contains('full'))d.classList.remove('full');else if(dy>70){cardClose();y0=null}}}};
  const up=()=>{if(y0!=null&&!moved)d.classList.toggle('full');y0=null};
  h.addEventListener('pointerdown',dn);h.addEventListener('pointermove',mv);h.addEventListener('pointerup',up);h.addEventListener('pointercancel',()=>{y0=null});
  i18Tree(d)}
function cardClose(){const d=$('wcard');if(d){d.classList.remove('on');d.classList.remove('full')}WC=null;wcHistory=[];try{N.stopSpeak&&N.stopSpeak()}catch(e){}}
function speakW(w,lang){try{if(typeof say==='function')say(w,lang);else N.speak(w,lang)}catch(e){}}
/* 10.4 (Artemis testi): so'z turi va mavzu interfeys tilida — ilgari «noun · books and literature» inglizcha chiqardi */
const POS76={noun:['ot','сущ.','noun'],verb:['feʼl','глаг.','verb'],adjective:['sifat','прил.','adj.'],adverb:['ravish','нареч.','adv.'],'phrasal verb':['frazali feʼl','фраз. глаг.','phr. verb'],phrase:['ibora','фраза','phrase'],
 preposition:['koʻmakchi','предл.','prep.'],pronoun:['olmosh','мест.','pron.'],conjunction:['bogʻlovchi','союз','conj.'],determiner:['aniqlovchi','опред.','det.'],number:['son','числ.','num.'],exclamation:['undov','межд.','excl.'],'modal verb':['modal feʼl','мод. глаг.','modal']};
const posU=p=>{const v=POS76[p];return v?v[uiL()==='ru'?1:uiL()==='en'?2:0]:p};
const topU=t=>{try{const v=window.__o36&&window.__o36.TL&&window.__o36.TL[t];if(v)return uiL()==='ru'?v[1]:uiL()==='en'?t:v[0]}catch(x){}return t};
window.__o51pos=posU;window.__o51top=topU;
function entHtml(e,lang){const lv=e.lvl||'',pos=posU(e.pos||'');const ip=e.ipa||e.ph||'';
  const row=(k,v)=>v?'<div class="o"><i>'+LN[k]+'</i><span class="noi18n">'+esc(v)+'</span></div>':'';
  const ord=[lang].concat(TG[lang]||[]);
  let h='<div class="wce"><div class="wcl">'+(lv?'<b class="wlv">'+esc(lv)+'</b>':'')+(pos?'<span class="noi18n">'+esc(pos)+'</span>':'')+(ip?'<span class="noi18n">'+esc(ip)+'</span>':'')+(e.t?'<span class="noi18n">· '+esc(topU(e.t))+'</span>':'')+'</div>';
  ord.forEach(k=>{h+=row(k,e[k])});
  const xs=(e.x||[]).slice(0,2);if(xs.length){h+='<div class="wcx">'+xs.map((x,j)=>{const t=uiL()==='ru'?(e.xr&&e.xr[j]):(e.xu&&e.xu[j]);return '<p class="noi18n">'+esc(x).replace(/\*([^*]+)\*/g,'<b>$1</b>')+(t?'<br><span>'+esc(t)+'</span>':'')+'</p>'}).join('')+'</div>'}
  return h+'</div>'}
function altOf(r,lang){const out=[];if(r&&r.fn)return {syn:[],ant:[]};try{if(lang==='en'){const d=(typeof saData==='function'?saData():{})[r.lem];if(d){return {syn:(d[0]||[]).slice(0,8).map(x=>x[0]),ant:(d[1]||[]).slice(0,6).map(x=>x[0])}}
    if(typeof synLoad==='function')synLoad().forEach(g=>{if(g.some(t=>t.toLowerCase()===r.lem))g.forEach(t=>{if(t.toLowerCase()!==r.lem&&!out.includes(t))out.push(t)})});return {syn:out.slice(0,8),ant:[]}}
    r.a.forEach(e=>String(e[lang]||'').replace(/\([^)]*\)/g,' ').split(/[,;\/]/).map(x=>x.trim()).forEach(x=>{if(x&&x.toLowerCase()!==r.lem&&!out.includes(x)&&x.length<30)out.push(x)}))}catch(e){}return {syn:out.slice(0,8),ant:[]}}
function cardFor(w,lang,ctx,back){ensureCard();w=trimW(w);if(!w)return;const r=R();lang=lang||wlang(w,r.b&&r.b.lang,ctx);if(lang==='ru'&&UZW.test(w))lang='uz';const wq=(lang==='uz'&&/[Ѐ-ӿ]/.test(w))?uzLat(w):w;
  if(WC&&!back&&WC.w!==w)wcHistory.push({w:WC.w,lang:WC.lang,ctx:WC.ctx});if(wcHistory.length>8)wcHistory.shift();
  const tok=++wcTok;WC={w,wq,lang,ctx:ctx||'',trs:''};const d=$('wcard');$('wcW').textContent=w;$('wcBack').style.display=wcHistory.length?'':'none';
  let res=null;try{if(lang==='uz')res=uzFn(wq);if(!res&&!/\s/.test(wq))res=lookup(wq,lang)}catch(e){}
  const B=$('wcB');let h='';
  if(res){WC.lem=res.lem;const e0=res.a[0];WC.trs=(TG[lang]||[]).map(k=>e0[k]).filter(Boolean).join(' · ');
    $('wcI').innerHTML='<span class="wclang">'+LN[lang]+'</span>'+(wq!==w?'<span class="noi18n">'+esc(wq)+'</span> ':'')+(res.lem!==norm(wq)?'→ '+esc(res.lem)+' ':'')+(res.ap?'<span>· '+T('taxminiy moslik')+'</span>':'');
    h=res.a.slice(0,3).map(e=>entHtml(e,lang)).join('');
    const al=altOf(res,lang);if(al.syn.length||al.ant.length)h+='<div class="wcsa">'+(al.syn.length?'<small>'+T(lang==='en'?'Sinonimlar':'Boshqa variantlar')+'</small><div class="chips">'+al.syn.map(s=>'<button class="noi18n" data-w="'+esc(s)+'">'+esc(s)+'</button>').join('')+'</div>':'')+
      (al.ant.length?'<small>'+T('Antonimlar')+'</small><div class="chips">'+al.ant.map(s=>'<button class="noi18n" data-w="'+esc(s)+'">'+esc(s)+'</button>').join('')+'</div>':'')+'</div>'}
  else{$('wcI').innerHTML='<span class="wclang">'+LN[lang]+'</span>'+esc(T('Lugʻatda yoʻq'));
    const can=(()=>{try{return typeof tr==='function'&&(typeof N.hasMt!=='function'||N.hasMt())}catch(e){return false}})();
    h='<div class="wcnf" id="wcTr">'+(can?'⏳ '+T('Tarjima qilinmoqda…'):T('Bu soʻz ichki lugʻatda yoʻq. Toʻliq tarjima uchun oflayn tarjima modelini bir marta yuklab oling (≈895 MB, Wi-Fi tavsiya etiladi).')+'<br><button class="tb pri" id="wcMt" style="margin-top:10px">⬇ '+T('Tarjima modelini yuklash')+'</button>')+'</div>';
    setTimeout(()=>{const b=$('wcMt');if(b)b.onclick=()=>{try{dlStart('mt');toast(T('Tarjima modeli yuklanmoqda — Daftar boʻlimida jarayon koʻrinadi'))}catch(e){try{N.download('mt')}catch(x){}}}},0);
    if(wq!==w)$('wcI').innerHTML+=' · <span class="noi18n">'+esc(wq)+'</span>';
    if(can){const tg=TG[lang]||['uz','en'],got={};let n=0;
      tg.forEach(t=>{try{trW(wq,lang,t,(st,v)=>{if(tok!==wcTok||!WC)return;n++;if(st==='ok')got[t]=v;if(n>=tg.length||(st!=='ok'&&st!=='bad')){const box=$('wcTr');if(!box)return;const ks=Object.keys(got);
        if(ks.length){WC.trs=ks.map(k=>got[k]).join(' · ');box.outerHTML='<div class="wce"><div class="wcl"><span>🌐 '+T('Tarjima (oflayn)')+'</span></div>'+ks.map(k=>'<div class="o"><i>'+LN[k]+'</i><span class="noi18n">'+esc(got[k])+'</span></div>').join('')+'</div>'}
        else box.textContent=T('Lugʻatda yoʻq')}},false)}catch(e){n++}})}}
  if(ctx)h+='<div class="wcx" style="margin-left:0"><small>'+T('Matndan')+':</small><p class="noi18n">'+esc(ctx.slice(0,220))+'</p></div>';
  B.innerHTML=h;B.scrollTop=0;B.querySelectorAll('[data-w]').forEach(b=>b.onclick=()=>cardFor(b.dataset.w,lang,''));
  i18Tree(B);requestAnimationFrame(()=>d.classList.add('on'));try{vib&&vib(8)}catch(e){}}

/* --- matnli rejim: bosilgan soʻz --- */
function wordAtPoint(x,y){let r=null;try{if(document.caretRangeFromPoint)r=document.caretRangeFromPoint(x,y);else if(document.caretPositionFromPoint){const p=document.caretPositionFromPoint(x,y);if(p){r=document.createRange();r.setStart(p.offsetNode,p.offset)}}}catch(e){}
  if(!r||!r.startContainer||r.startContainer.nodeType!==3)return null;const n=r.startContainer,t=n.nodeValue,o=r.startOffset;let a=o,b=o;
  while(a>0&&isW(t[a-1]))a--;while(b<t.length&&isW(t[b]))b++;if(b<=a)return null;
  const w=trimW(t.slice(a,b));if(!w||!/\p{L}/u.test(w))return null;
  const rg=document.createRange();rg.setStart(n,a);rg.setEnd(n,b);const rects=[...rg.getClientRects()];
  if(rects.length&&!rects.some(rc=>x>=rc.left-6&&x<=rc.right+6&&y>=rc.top-4&&y<=rc.bottom+4))return null;
  const sn=n.parentElement&&n.parentElement.closest('.snt');return {node:n,a,b,w,ctx:sn?sn.textContent.trim():''}}
function underline(hit){try{const rg=document.createRange();rg.setStart(hit.node,hit.a);rg.setEnd(hit.node,hit.b);const sp=document.createElement('span');sp.className='wtap';rg.surroundContents(sp);
  setTimeout(()=>{const p=sp.parentNode;if(!p)return;while(sp.firstChild)p.insertBefore(sp.firstChild,sp);p.removeChild(sp);try{p.normalize()}catch(e){}},1500)}catch(e){}}
function textTap(e){const kr=$('kr');if(!kr||!kr.classList.contains('on')||kr.classList.contains('inking'))return;const r=R();if(!r.b||r.playing)return;
  if(window.getSelection&&String(getSelection()).trim())return;
  if(e.target.closest('img,a,button,.hln'))return;
  const hit=wordAtPoint(e.clientX,e.clientY);if(!hit)return;e.stopPropagation();e.preventDefault();
  underline(hit);cardFor(hit.w,null,hit.ctx)}
const hookText=()=>{const t=$('krText');if(!t||t.dataset.w51)return;t.dataset.w51=1;t.addEventListener('click',textTap,true)};
setTimeout(hookText,500);onBodyChange(hookText);

/* --- PDF: matn qatlamidagi soʻz (pdf.js getTextContent, sahifa koordinatasi) --- */
const PT=new Map();let ptQ=Promise.resolve();
function ptKey(p){const r=R();return (r.b?r.b.id:'')+':'+p}
function pdfItems(p){const r=R();if(!r.pdf||!r.b)return Promise.resolve(null);const k=ptKey(p);if(PT.has(k))return Promise.resolve(PT.get(k));
  const doc=r.pdf;return doc.getPage(p).then(pg=>pg.getTextContent().then(tc=>{const v=pg.getViewport({scale:1});const o={items:tc.items.filter(i=>i.str&&i.str.trim()),w:v.width,h:v.height,n:tc.items.length};if(PT.size>120)PT.clear();if(R().pdf===doc)PT.set(k,o);return o})).catch(()=>null)}
function pdfWordAt(o,el,x,y){const rc=el.getBoundingClientRect();if(!rc.width)return null;const k=rc.width/o.w,px=(x-rc.left)/k,uy=o.h-(y-rc.top)/k;
  /* 10.0: satrlar orasidagi boʻshliqqa bosilsa ham eng yaqin satr (balandlikning 0.7 qismigacha) olinadi */
  let best=null,bd=1e9;for(const it of o.items){const tr=it.transform||[1,0,0,1,0,0],fx=tr[4],fy=tr[5],h=it.height||Math.abs(tr[3])||10,w=it.width||0;if(!w)continue;
    if(px<fx-1||px>fx+w+1)continue;const d=uy<fy-h*.3?(fy-h*.3-uy):uy>fy+h*1.05?(uy-fy-h*1.05):0;if(d<bd&&d<=h*.7){bd=d;best=it}}
  for(const it of (best?[best]:[])){const tr=it.transform||[1,0,0,1,0,0],fx=tr[4],fy=tr[5],h=it.height||Math.abs(tr[3])||10,w=it.width||0;
    {const s=it.str,f=Math.max(0,Math.min(.999,(px-fx)/w));let i=Math.floor(f*s.length),a=i,b=i;
      while(a>0&&isW(s[a-1]))a--;while(b<s.length&&isW(s[b]))b++;const wd=trimW(s.slice(a,b));if(!wd||!/\p{L}/u.test(wd))return null;
      return {w:wd,ctx:s.trim(),rect:{left:(fx+(a/s.length)*w)*k,top:(o.h-fy-h)*k,width:((b-a)/s.length)*w*k,height:h*1.25*k}}}}return null}
function pdfUnderline(el,rc){const d=document.createElement('div');d.className='wtapp';d.style.cssText='left:'+rc.left+'px;top:'+rc.top+'px;width:'+rc.width+'px;height:'+rc.height+'px';el.appendChild(d);setTimeout(()=>d.remove(),1500)}
function pdfTap(e){const kr=$('kr');if(!kr||kr.classList.contains('inking'))return;const r=R();if(!r.b||r.kind!=='pdf'||r.txt||r.playing)return;
  if(window.getSelection&&String(getSelection()).trim())return;
  const oc=e.target.closest('.ocrl');if(oc){e.stopPropagation();cardFor(oc.textContent,null,oc.dataset.ctx||'');return}
  const el=e.target.closest('.pg');if(!el||!el.querySelector('canvas'))return;const p=+el.dataset.p,o=PT.get(ptKey(p));
  const go=o=>{if(!o)return false;const hit=pdfWordAt(o,el,e.clientX,e.clientY);if(!hit)return false;pdfUnderline(el,hit.rect);cardFor(hit.w,null,hit.ctx);return true};
  if(o){if(go(o)){e.stopPropagation();e.preventDefault()}return}
  pdfItems(p).then(go)}
const hookPdf=()=>{const t=$('krPdf');if(!t||t.dataset.w51)return;t.dataset.w51=1;t.addEventListener('click',pdfTap,true);
  /* sahifa chizilganda matn qatlamini oldindan olib qoʻyamiz + OCR qatlami */
  let tm=0;new MutationObserver(()=>{clearTimeout(tm);tm=setTimeout(()=>{t.querySelectorAll('.pg').forEach(el=>{if(!el.querySelector('canvas'))return;const p=+el.dataset.p;if(!PT.has(ptKey(p)))pdfItems(p).then(()=>pageCheck());ocrLayer(el,p)})},80)}).observe(t,{childList:true,subtree:true})};
setTimeout(hookPdf,500);onBodyChange(hookPdf);

/* --- tanlov paneliga «Lugʻat» --- */
const hookSel=()=>{const sb=$('selBar');if(!sb||sb.dataset.w51)return;sb.dataset.w51=1;const b=document.createElement('button');b.dataset.w='1';b.innerHTML='<span style="font-size:18px;line-height:18px">📖</span><span>'+T('Lugʻat')+'</span>';
  b.onmousedown=e=>e.preventDefault();b.onclick=()=>{const q=String(getSelection()||'').trim().replace(/\s+/g,' ');if(!q)return;const w=q.length>60?q.slice(0,60):q;try{getSelection().removeAllRanges()}catch(e){}sb.classList.remove('on');cardFor(w,/\s/.test(w)?wlang(w.split(' ')[0],R().b&&R().b.lang):null,'')};
  sb.insertBefore(b,sb.firstChild)};
setTimeout(hookSel,500);onBodyChange(hookSel);

/* ===================== 2. Soʻz daftari (LS 'wnb') ===================== */
function WNB(){const d=Lg('wnb',null);if(d&&d.colls)return d;return {colls:{}}}
function wnbSave(d){Sv('wnb',d)}
function wnbCount(){const d=WNB();return Object.values(d.colls).reduce((a,c)=>a+(c.words||[]).length,0)}
function nbAdd(wc){const d=WNB(),r=R(),bid=r.b?r.b.id:'',bt=r.b?bTitle(r.b):'';
  const colls=Object.entries(d.colls);const def=bid?colls.find(([id,c])=>c.bookId===bid):null;
  const items=[];if(bid)items.push([def?def[0]:'new:'+bid,'📖 '+bt,def?def[1].words.length+' '+T('ta soʻz'):T('Yangi toʻplam (kitob nomi bilan)')]);
  colls.filter(([id,c])=>!def||id!==def[0]).sort((a,b)=>(b[1].at||0)-(a[1].at||0)).forEach(([id,c])=>items.push([id,'📒 '+c.title,c.words.length+' '+T('ta soʻz')]));
  items.push(['new','➕ '+T('Yangi toʻplam')]);
  const put=id=>{const c=d.colls[id];if(c.words.some(x=>x.w.toLowerCase()===wc.w.toLowerCase())){toast(T('Bu soʻz toʻplamda bor'));return}
    c.words.push({w:wc.w,l:wc.lang,tr:wc.trs||'',at:Date.now(),ctx:(wc.ctx||'').slice(0,200)});c.at=Date.now();wnbSave(d);toast('📒 '+T('Soʻz daftariga qoʻshildi')+': '+wc.w,T('Ochish'),()=>wnbOpen(id));nbBadge()};
  const mk=(title,bookId)=>{const id='c'+Date.now();d.colls[id]={title,bookId:bookId||'',words:[],at:Date.now()};return id};
  if(items.length===1&&!bid){O().inSheet(T('Toʻplam nomi'),'',T('Masalan: Ingliz tili B1')).then(v=>{if(v&&v.trim())put(mk(v.trim()))});return}
  pickSheet(T('Qaysi toʻplamga?'),items,def?def[0]:null,k=>{if(k==='new'){O().inSheet(T('Toʻplam nomi'),'',T('Masalan: Ingliz tili B1')).then(v=>{if(v&&v.trim())put(mk(v.trim()))});return}
    if(k.startsWith('new:')){put(mk(bt,bid));return}put(k)})}
let wnbCur=null;
function ensureWnb(){if($('wnb'))return;const s=document.createElement('section');s.id='wnb';s.className='screen xs';
  s.innerHTML='<div class="top"><button class="ib" id="wnbBack" aria-label="'+T('Orqaga')+'">'+svg('back')+'</button><h2 id="wnbH">'+T('Soʻz daftari')+'</h2><button class="ib" id="wnbMore" aria-label="'+T('Amallar')+'">'+svg('more')+'</button></div><div class="scroll" id="wnbBody"></div>';
  document.body.appendChild(s);$('wnbBack').onclick=()=>{if(wnbCur){wnbCur=null;wnbRender()}else scr('wnb',false)};$('wnbMore').onclick=wnbMenu;i18Tree(s)}
function wnbOpen(id){ensureWnb();wnbCur=id||null;scr('wnb');wnbRender()}
function wnbRender(){const d=WNB(),B=$('wnbBody');
  if(!wnbCur){$('wnbH').textContent=T('Soʻz daftari');$('wnbMore').style.display='none';const C=Object.entries(d.colls).sort((a,b)=>(b[1].at||0)-(a[1].at||0));
    if(!C.length){B.innerHTML='<div class="wnbe"><div class="big">📒</div><b>'+T('Soʻz daftari boʻsh')+'</b><ol><li>'+T('Kutubxonada kitob oching')+'</li><li>'+T('Notanish soʻzga bir marta bosing — karta ochiladi')+'</li><li>'+T('«Soʻz daftariga» tugmasini bosing — soʻz kitob toʻplamiga tushadi')+'</li></ol><p>'+T('Keyin bu yerda: talaffuz, kartochka, diktovka mashqi va eksport.')+'</p><button class="tb pri" id="wnbGoLib">📚 <span>'+T('Kutubxonaga oʻtish')+'</span></button></div>';
      $('wnbGoLib').onclick=()=>{scr('wnb',false);try{navTo('kt')}catch(e){}};i18Tree(B);return}
    B.innerHTML='<p class="wnbh">'+C.length+' '+T('ta toʻplam')+' · '+wnbCount()+' '+T('ta soʻz')+'</p>'+C.map(([id,c])=>'<button class="wnbc" data-c="'+id+'"><span class="ri">'+(c.bookId?'📖':'📒')+'</span><div style="flex:1;min-width:0"><b class="noi18n">'+esc(c.title)+'</b><small>'+c.words.length+' '+T('ta soʻz')+(c.words.length?' · '+esc(c.words.slice(-3).map(w=>w.w).join(', ')):'')+'</small></div><span class="chev">›</span></button>').join('');
    B.querySelectorAll('[data-c]').forEach(b=>b.onclick=()=>{wnbCur=b.dataset.c;wnbRender()});i18Tree(B);return}
  const c=d.colls[wnbCur];if(!c){wnbCur=null;wnbRender();return}$('wnbH').textContent=c.title;$('wnbMore').style.display='';
  const W=c.words.slice().reverse();
  B.innerHTML='<div class="wnbt"><button class="tb" data-a="dc">✍️ <span>'+T('Diktovka mashqi')+'</span></button><button class="tb" data-a="fc">🃏 <span>'+T('Kartochka')+'</span></button><button class="tb" data-a="spk">🔊 <span>'+T('Hammasini tinglash')+'</span></button></div>'+
   (W.length?W.map((w,i)=>'<div class="wnbw" data-i="'+(c.words.length-1-i)+'"><button class="ib" data-a="say" aria-label="'+T('Talaffuz')+'">🔊</button><div><b class="noi18n">'+esc(w.w)+' <small style="display:inline;color:var(--accent)">'+LN[w.l]+'</small></b><small class="noi18n">'+esc(w.tr||'')+(w.ctx?'<br>«'+esc(w.ctx.slice(0,90))+'»':'')+'</small></div><button class="ib" data-a="card" aria-label="'+T('Karta')+'">📘</button><button class="ib" data-a="del" aria-label="'+T('Oʻchirish')+'">'+svg('trash')+'</button></div>').join(''):'<div class="wnbe"><div class="big">📒</div>'+T('Toʻplam boʻsh. Kitob oʻqiyotganda soʻzga bosing → «Soʻz daftariga».')+'</div>');
  B.querySelector('.wnbt').onclick=e=>{const b=e.target.closest('[data-a]');if(!b)return;const a=b.dataset.a;if(!c.words.length){toast(T('Toʻplam boʻsh'));return}
    if(a==='dc')nbDict(c);else if(a==='fc')nbCards(c);else if(a==='spk'){let i=0;const nx=()=>{if(i>=c.words.length)return;const w=c.words[i++];speakW(w.w,w.l);setTimeout(nx,1400)};nx()}};
  B.querySelectorAll('.wnbw').forEach(row=>row.onclick=e=>{const b=e.target.closest('[data-a]');const w=c.words[+row.dataset.i];if(!w)return;if(!b)return;
    if(b.dataset.a==='say')speakW(w.w,w.l);else if(b.dataset.a==='card')cardFor(w.w,w.l,w.ctx);
    else if(b.dataset.a==='del'){const old=c.words.slice();c.words.splice(+row.dataset.i,1);wnbSave(d);wnbRender();toast(T('Oʻchirildi'),T('Qaytarish'),()=>{c.words=old;wnbSave(d);wnbRender()})}});
  i18Tree(B)}
function wnbMenu(){const d=WNB(),c=d.colls[wnbCur];if(!c)return;
  pickSheet(c.title,[['ren',T('Nomini oʻzgartirish')],['exp',T('Eksport (TXT)')],['book',c.bookId&&O().BOOKS&&O().BOOKS()[c.bookId]?T('Kitobni ochish'):''],['del',T('Toʻplamni oʻchirish')]].filter(x=>x[1]),null,k=>{
    if(k==='ren')O().inSheet(T('Toʻplam nomi'),c.title,'').then(v=>{if(v&&v.trim()){c.title=v.trim();wnbSave(d);wnbRender()}});
    else if(k==='exp'){const t=c.title+'\n'+'='.repeat(Math.min(40,c.title.length))+'\n\n'+c.words.map(w=>w.w+' ['+LN[w.l]+']'+(w.tr?' — '+w.tr:'')+(w.ctx?'\n   «'+w.ctx+'»':'')).join('\n')+'\n\n— Ovoza · '+new Date().toLocaleDateString();
      try{if(N.exportFile)N.exportFile((c.title||'sozlar').replace(/[\\/:*?"<>|]+/g,'_')+'.txt',t);else nat('share',t);toast(T('Eksport qilindi'))}catch(e){toast(T('Saqlab boʻlmadi'))}}
    else if(k==='book'){scr('wnb',false);O().openBook(c.bookId)}
    else if(k==='del')askSheet(T('Toʻplam oʻchirilsinmi?'),c.title+' · '+c.words.length+' '+T('ta soʻz'),{ok:T('Oʻchirish'),danger:true}).then(y=>{if(!y)return;delete d.colls[wnbCur];wnbSave(d);wnbCur=null;wnbRender();nbBadge()})})}
/* mini mashqlar: diktovka (eshitib yozish) va kartochka */
function qScreen(title){let s=$('wnq');if(!s){s=document.createElement('section');s.id='wnq';s.className='screen xs';s.innerHTML='<div class="top"><button class="ib" id="wnqBack" aria-label="'+T('Orqaga')+'">'+svg('back')+'</button><h2 id="wnqH"></h2></div><div class="scroll wnbq" id="wnqB"></div>';document.body.appendChild(s);$('wnqBack').onclick=()=>{scr('wnq',false);try{N.stopSpeak&&N.stopSpeak()}catch(e){}}}
  $('wnqH').textContent=title;scr('wnq');return $('wnqB')}
function shuf(a){a=a.slice();for(let i=a.length-1;i>0;i--){const j=Math.random()*(i+1)|0;[a[i],a[j]]=[a[j],a[i]]}return a}
function nbDict(c){const en=c.words.filter(w=>w.l==='en');
  if(en.length>=3&&en.length===c.words.length&&typeof dcStart==='function'){try{dcStart(en.map(w=>({t:w.w,kind:'word',tr:w.tr||''})),c.title);return}catch(e){}}
  const q=shuf(c.words).slice(0,15);let i=0,ok=0,done=false;const B=qScreen('✍️ '+T('Diktovka')+' · '+c.title);
  const show=()=>{if(i>=q.length){B.innerHTML='<div class="card"><b>'+ok+' / '+q.length+'</b><small>'+T(ok===q.length?'Aʼlo! Hammasi toʻgʻri.':ok>=q.length*.6?'Yaxshi. Xato soʻzlarni yana tinglang.':'Sekin tinglab, yana urinib koʻring.')+'</small></div><div class="rowb"><button class="tb pri" id="wnqAgain">'+T('Yana')+'</button><button class="tb" id="wnqX">'+T('Yopish')+'</button></div>';
      $('wnqAgain').onclick=()=>nbDict(c);$('wnqX').onclick=()=>scr('wnq',false);return}
    const w=q[i];done=false;B.innerHTML='<p class="muted" style="margin:0 0 8px">'+(i+1)+' / '+q.length+' · '+T('toʻgʻri')+' '+ok+'</p><div class="card"><small>'+T('Soʻzni tinglang va yozing')+' · '+LN[w.l]+'</small><div class="rowb"><button class="tb" id="wnqPlay">🔊 <span>'+T('Tinglash')+'</span></button><button class="tb" id="wnqHint">💡 <span>'+T('Yordam')+'</span></button></div></div><input id="wnqIn" class="noi18n" autocapitalize="off" autocomplete="off" placeholder="…"><div class="fb" id="wnqFb"></div><div class="rowb"><button class="tb pri" id="wnqChk">'+T('Tekshirish')+'</button></div>';
    $('wnqPlay').onclick=()=>speakW(w.w,w.l);$('wnqHint').onclick=()=>{$('wnqFb').className='fb';$('wnqFb').textContent=(w.tr?w.tr+' · ':'')+w.w.replace(/\p{L}/gu,(c,j)=>j<2?c:'_')};
    const chk=()=>{if(done){i++;show();return}const v=$('wnqIn').value.trim().toLowerCase().replace(/[’ʼ`]/g,"'"),a=w.w.toLowerCase().replace(/[’ʼ`]/g,"'");if(!v){$('wnqIn').focus();return}done=true;const good=v===a;if(good)ok++;
      $('wnqFb').className='fb '+(good?'ok':'no');$('wnqFb').textContent=(good?'✓ '+T('Toʻgʻri'):'✗ '+T('Toʻgʻri yozilishi')+': '+w.w)+(w.tr?' — '+w.tr:'');$('wnqChk').textContent=T(i+1>=q.length?'Natija':'Keyingi');if(!good)speakW(w.w,w.l);i18Tree(B)};
    $('wnqChk').onclick=chk;$('wnqIn').addEventListener('keydown',e=>{if(e.key==='Enter'){e.preventDefault();chk()}});
    i18Tree(B);setTimeout(()=>{speakW(w.w,w.l);try{$('wnqIn').focus()}catch(e){}},250)};show()}
function nbCards(c){const q=shuf(c.words);let i=0,know=0,flip=false;const B=qScreen('🃏 '+T('Kartochka')+' · '+c.title);
  const show=()=>{if(i>=q.length){B.innerHTML='<div class="card"><b>'+know+' / '+q.length+'</b><small>'+T('bilaman')+'</small></div><div class="rowb"><button class="tb pri" id="wnqAgain">'+T('Yana')+'</button><button class="tb" id="wnqX">'+T('Yopish')+'</button></div>';$('wnqAgain').onclick=()=>nbCards(c);$('wnqX').onclick=()=>scr('wnq',false);return}
    const w=q[i];B.innerHTML='<p class="muted" style="margin:0 0 8px">'+(i+1)+' / '+q.length+'</p><button class="card" id="wnqCard" style="width:100%"><b class="noi18n">'+esc(flip?(w.tr||T('Tarjima yoʻq')):w.w)+'</b><small>'+(flip?T('Soʻz')+': '+esc(w.w):T('Bosing — tarjima'))+'</small>'+(flip&&w.ctx?'<small class="noi18n">«'+esc(w.ctx.slice(0,120))+'»</small>':'')+'</button><div class="rowb"><button class="tb" id="wnqNo">'+T('Bilmayman')+'</button><button class="tb" id="wnqSay">🔊</button><button class="tb pri" id="wnqYes">'+T('Bilaman')+'</button></div>';
    $('wnqCard').onclick=()=>{flip=!flip;show()};$('wnqSay').onclick=()=>speakW(w.w,w.l);$('wnqSay').setAttribute('aria-label',T('Talaffuz'));
    $('wnqYes').onclick=()=>{know++;i++;flip=false;show()};$('wnqNo').onclick=()=>{i++;flip=false;show()};i18Tree(B)};show()}
/* kirish nuqtalari: Lugʻat ekrani va Kutubxona sarlavhasi */
function nbBadge(){const b=$('wnbLibBtn');if(b)b.querySelector('small').textContent=wnbCount()+' '+T('ta soʻz')}
const hookLib=()=>{const lib=$('lib');if(!lib||$('wnbLibBtn'))return;const list=$('libList');if(!list)return;const b=document.createElement('button');b.className='row1';b.id='wnbLibBtn';b.style.cssText='border-top:0;padding:8px 16px';
  b.innerHTML='<span class="ri">📒</span><b>'+T('Kitoblardan')+'<small>'+wnbCount()+' '+T('ta soʻz')+'</small></b><span class="chev">›</span>';b.onclick=()=>wnbOpen();list.before(b);i18Tree(b);
};
const hookKt=()=>{const kt=document.querySelector('#kt .top');if(!kt||$('ktWnb'))return;const k=document.createElement('button');k.className='ib';k.id='ktWnb';k.setAttribute('aria-label',T('Soʻz daftari'));k.textContent='📒';k.onclick=()=>wnbOpen();const g=$('ktGs');if(g)g.before(k);else kt.appendChild(k)};
setTimeout(()=>{hookLib();hookKt()},600);onBodyChange(()=>{hookLib();hookKt()});

/* ===================== 3. OCR (Tesseract, Java koʻprigi N.ocrRun) ===================== */
const ocrAvail=()=>{try{return typeof N.ocrAvail==='function'&&!!N.ocrAvail()}catch(e){return false}};
const OL={uzb:'Oʻzbek (lotin)',uzb_cyrl:'Oʻzbek (kirill)',rus:'Русский',eng:'English'};
const OC={bid:'',data:{}};let ocrSeq=0;const OP={};let ocrBook=null;
function ocLoad(bid){if(OC.bid===bid)return OC.data;OC.bid=bid;let d={};try{d=JSON.parse(nat('load','ocr_'+bid+'.json')||'null')||Lg('ocr_'+bid,{})||{}}catch(e){d={}}OC.data=d;return d}
function ocSave(){try{if(typeof N.save==='function')N.save('ocr_'+OC.bid+'.json',JSON.stringify(OC.data));else Sv('ocr_'+OC.bid,OC.data)}catch(e){}}
function ocrText(bid,p){const d=ocLoad(bid);return d[p]?d[p].text||'':''}
setTimeout(()=>{if(!window.App)return;const o=window.App.onOcr;window.App.onOcr=function(ev,a,b){const f=OP[a];
  if(ev==='done'&&f){delete OP[a];let j=null;try{j=JSON.parse(b||'{}')}catch(e){}f.ok(j||{})}
  else if(ev==='error'&&f){delete OP[a];f.no(new Error(b||'OCR'))}
  else if(ev==='dl'){const pct=parseInt(b,10)||0;const w=OP['dl:'+a];if(pct>=100){if(w){delete OP['dl:'+a];w.ok()}toast(T('OCR tili oʻrnatildi')+': '+(OL[a]||a))}else toast(T('OCR tili yuklanmoqda')+' '+(OL[a]||a)+' · '+pct+'%')}
  else if(ev==='dlerror'){const w=OP['dl:'+a];if(w){delete OP['dl:'+a];w.no(new Error(b||'download'))}}
  else if(o)return o.apply(this,arguments)}},150);
function ocrLangs(){try{const j=JSON.parse(N.ocrLangs()||'{}');return {inst:j.installed||[],all:j.all||Object.keys(OL)}}catch(e){return {inst:[],all:Object.keys(OL)}}}
function ocrLangPick(){return new Promise(res=>{const L=ocrLangs(),cur=Lg('ocrLang','');const combos=[['uzb+eng','Oʻzbek (lotin) + English'],['rus+eng','Русский + English'],['uzb_cyrl+rus','Oʻzbek (kirill) + Русский']];
  const it=L.all.map(k=>[k,OL[k]||k,L.inst.includes(k)?'✓ '+T('oʻrnatilgan'):'⬇ '+T('yuklab olinadi (~10 MB)')]).concat(combos.map(c=>[c[0],c[1],c[0].split('+').every(x=>L.inst.includes(x))?'✓ '+T('oʻrnatilgan'):'⬇ '+T('yuklab olinadi')]));
  pickSheet(T('Matn tili (OCR)'),it,cur||null,async k=>{const need=k.split('+').filter(x=>!L.inst.includes(x));
    for(const l of need){if(!online()){toast(T('Til faylini yuklash uchun internet kerak'));res(null);return}toast(T('OCR tili yuklanmoqda')+': '+(OL[l]||l));
      try{await new Promise((ok,no)=>{OP['dl:'+l]={ok,no};try{N.ocrDownload(l)}catch(e){no(e)}setTimeout(()=>{if(OP['dl:'+l]){delete OP['dl:'+l];no(new Error('timeout'))}},180000)})}catch(e){toast(T('Til faylini yuklab boʻlmadi'));res(null);return}}
    Sv('ocrLang',k);res(k)})})}
async function pageJpeg(p,maxW){const r=R();const pg=await r.pdf.getPage(p),v0=pg.getViewport({scale:1}),v=pg.getViewport({scale:Math.min(4.2,(maxW||2480)/v0.width)});
  const c=document.createElement('canvas');c.width=Math.round(v.width);c.height=Math.round(v.height);await pg.render({canvasContext:c.getContext('2d'),viewport:v}).promise;const d=c.toDataURL('image/jpeg',.93),W=c.width,H=c.height;c.width=c.height=0;return {b64:d.replace(/^data:[^,]+,/,''),w:W,h:H}}
function ocrRunB64(b64,langs){return new Promise((ok,no)=>{const id='o'+(++ocrSeq);OP[id]={ok,no};try{N.ocrRun(id,b64,langs)}catch(e){delete OP[id];no(e)}setTimeout(()=>{if(OP[id]){delete OP[id];no(new Error('timeout'))}},240000)})}
async function ocrPage(p,langs,quiet){const r=R();if(!r.pdf||!r.b)return null;const bid=r.b.id;ocLoad(bid);
  const im=await pageJpeg(p,2480);const j=await ocrRunB64(im.b64,langs);
  const o={text:String(j.text||'').trim(),words:(j.words||[]).filter(w=>w&&w.t),w:j.w||im.w,h:j.h||im.h,at:Date.now()};
  if(OC.bid!==bid)ocLoad(bid);OC.data[p]=o;ocSave();
  document.querySelectorAll('#krPdf .pg[data-p="'+p+'"]').forEach(el=>ocrLayer(el,p,true));if(R().txt&&R().pg===p)ocrTextView();
  if(!quiet)toast(o.text?T('Matn aniqlandi')+' · '+T('sahifa')+' '+p+' · '+o.text.split(/\s+/).length+' '+T('soʻz'):T('Sahifada matn topilmadi'));pageCheck();return o}
function ocrLayer(el,p,force){const r=R();if(!r.b||r.kind!=='pdf')return;const d=ocLoad(r.b.id)[p];if(!d||!d.words||!d.words.length)return;
  const old=el.querySelector('.ocrlay');if(old&&!force)return;if(old)old.remove();if(!el.querySelector('canvas'))return;
  const W=d.w||1,H=d.h||1,k=el.clientWidth/W;const lay=document.createElement('div');lay.className='ocrlay';
  const lines=[];let cur=null;d.words.forEach(w=>{if(cur&&Math.abs(w.y-cur.y)<Math.max(4,(w.h||10)*.6)){cur.t.push(w.t);cur.y=(cur.y+w.y)/2}else{cur={y:w.y,t:[w.t]};lines.push(cur)}w._ln=cur});
  lay.innerHTML=d.words.map(w=>'<span class="ocrl noi18n" data-ctx="'+esc((w._ln?w._ln.t.join(' '):'')).replace(/"/g,'&quot;')+'" style="left:'+(w.x/W*100).toFixed(2)+'%;top:'+(w.y/H*100).toFixed(2)+'%;width:'+(w.w/W*100).toFixed(2)+'%;height:'+(w.h/H*100).toFixed(2)+'%;font-size:'+Math.max(6,w.h*k*.82).toFixed(1)+'px">'+esc(w.t)+'</span>').join('');
  d.words.forEach(w=>{delete w._ln});el.appendChild(lay)}
/* banner: joriy sahifa rasm boʻlsa */
let lastPg=0,banEl=null;
function ensureBan(){if(banEl&&banEl.isConnected)return banEl;const kr=$('kr'),w=$('krWrap');if(!kr||!w)return null;banEl=document.createElement('div');banEl.id='ocrBan';banEl.className='ocrban';banEl.setAttribute('role','status');
  banEl.innerHTML='<span>🖼 '+T('Bu sahifa rasm. Matnni aniqlaymi (OCR)?')+'</span><button class="tb pri" id="ocrGo">'+T('Aniqlash')+'</button><button class="tb" id="ocrAll">'+T('Butun kitob')+'</button><button class="ib" id="ocrX" aria-label="'+T('Yopish')+'">✕</button>';
  w.before(banEl);$('ocrGo').onclick=()=>ocrAsk(R().pg);$('ocrAll').onclick=()=>ocrWhole();$('ocrX').onclick=()=>{const r=R();if(r.b){Sv('ocrDis_'+r.b.id,1)}banEl.classList.remove('on')};
  if(!ocrAvail()){$('ocrGo').disabled=true;$('ocrGo').textContent=T('Faqat telefonda');$('ocrAll').disabled=true}i18Tree(banEl);return banEl}
function pageCheck(){const r=R();const b=ensureBan();if(!b)return;if(!r.b||r.kind!=='pdf'||r.txt||ocrBook){b.classList.remove('on');return}
  const p=r.pg,o=PT.get(ptKey(p));if(!o){b.classList.remove('on');return}const empty=o.n<3;const has=!!ocLoad(r.b.id)[p];
  /* muqova/rasm sahifalari: kitobning boshqa sahifalarida matn boʻlsa — bu skaner emas, banner chiqmaydi */
  let sv=SV.get(r.b.id);if(empty&&!has&&sv==null){sv='?';SV.set(r.b.id,sv);const N0=r.pages||1,id=r.b.id;
    const ps=[...new Set([2,3,Math.ceil(N0/2),N0-1,p+1].filter(x=>x>=1&&x<=N0&&x!==p))].slice(0,5);
    Promise.all(ps.map(x=>pdfItems(x))).then(a=>{SV.set(id,a.some(z=>z&&z.n>=20)?'text':'scan');pageCheck()}).catch(()=>SV.set(id,'scan'))}
  /* qisqa hujjatlar (≤20 bet, masalan xat + skaner ilova) — 2-betdan boshlab rasm sahifada ham taklif qilinadi */
  b.classList.toggle('on',empty&&!has&&(sv==='scan'||(sv==='text'&&p>1&&(r.pages||0)<=20))&&!Lg('ocrDis_'+r.b.id,0))}
const SV=new Map();
async function ocrAsk(p){if(!ocrAvail()){toast(T('OCR faqat telefonda ishlaydi'));return}const lang=Lg('ocrLang','')||await ocrLangPick();if(!lang)return;
  toast(T('Matn aniqlanmoqda…')+' · '+T('sahifa')+' '+p);try{await ocrPage(p,lang)}catch(e){toast(T('OCR xatosi')+': '+(e.message||e))}}
async function ocrWhole(){if(!ocrAvail()){toast(T('OCR faqat telefonda ishlaydi'));return}const r=R();if(!r.pdf||ocrBook)return;const lang=Lg('ocrLang','')||await ocrLangPick();if(!lang)return;
  ocrBook={stop:false,b:r.b,n:0};let bar=$('ocrBar');if(!bar){bar=document.createElement('div');bar.id='ocrBar';bar.className='ocrbar noi18n';bar.innerHTML='<div><div id="ocrBT"></div><div class="bar"><i id="ocrBP"></i></div></div><button class="tb" id="ocrBX">'+T('Toʻxtatish')+'</button>';document.body.appendChild(bar);$('ocrBX').onclick=()=>{if(ocrBook)ocrBook.stop=true}}
  bar.style.display='flex';pageCheck();const pages=r.pages;const doc=r.pdf;
  for(let p=1;p<=pages;p++){if(ocrBook.stop||R().pdf!==doc)break;$('ocrBT').textContent=T('OCR')+' · '+p+' / '+pages;$('ocrBP').style.width=Math.round(100*(p-1)/pages)+'%';
    try{const o=await pdfItems(p);if(o&&o.n>=3)continue;if(ocLoad(r.b.id)[p])continue;await ocrPage(p,lang,true);ocrBook.n++}catch(e){}}
  const n=ocrBook.n,st=ocrBook.stop;ocrBook=null;bar.style.display='none';toast((st?T('OCR toʻxtatildi'):T('Butun kitob aniqlandi'))+' · '+n+' '+T('sahifa'));pageCheck()}
function ocrTextView(){const r=R();if(!r.b||r.kind!=='pdf'||!r.txt)return;const t=ocrText(r.b.id,r.pg);if(!t)return;const box=$('krText');if(!box||box.querySelector('.snt')||box.dataset.ocrp===String(r.pg))return;
  box.dataset.ocrp=String(r.pg);box.innerHTML='<div class="muted" style="font-size:.8em;margin-bottom:6px">🔍 OCR · '+T('sahifa')+' '+r.pg+'</div>'+t.split(/\n\s*\n+/).map(x=>'<p>'+esc(x.replace(/\s*\n\s*/g,' '))+'</p>').join('');
  try{O().wrapSents(box)}catch(e){}}
watch('krText',()=>{const r=R();if(r.kind==='pdf'&&r.txt)ocrTextView();else{const b=$('krText');if(b)delete b.dataset.ocrp}},{d:120});
/* ovozli oʻqish: sahifada matn qatlami yoʻq, OCR bor → OCR matnini oʻqiymiz */
let ocrPlay=false;
function playOcr(p){const r=R();const t=ocrText(r.b.id,p);if(!t||typeof N.readStart!=='function')return false;let sents=[];try{sents=O().splitSent(t.replace(/\s*\n\s*/g,' ')).map(([a,b])=>t.replace(/\s*\n\s*/g,' ').slice(a,b).trim()).filter(Boolean)}catch(e){sents=t.split(/(?<=[.!?])\s+/)}
  if(!sents.length)return false;r.sents=sents;r.spans=[];r.cur=0;r.playing=true;ocrPlay=true;nat('setRate',O().SET&&O().SET.rate||1);N.readStart(JSON.stringify(sents),r.lang||'uz',0);try{O().rdBar()}catch(e){}return true}
const hookPlay=()=>{const b=$('krPlay');if(!b||b.dataset.w51)return;b.dataset.w51=1;b.addEventListener('click',e=>{const r=R();if(!r.b||r.kind!=='pdf'||r.txt||r.playing)return;const o=PT.get(ptKey(r.pg));if(o&&o.n>=3)return;if(ocrText(r.b.id,r.pg)&&playOcr(r.pg)){e.stopPropagation();e.preventDefault()}},true)};
setTimeout(hookPlay,500);onBodyChange(hookPlay);
setTimeout(()=>{if(!window.App)return;const o=window.App.onRead;window.App.onRead=function(ev,a){if(ocrPlay){const r=R();if(ev==='done'){ocrPlay=false;r.playing=false;try{O().rdBar()}catch(e){}if(!r.b)return;const S=O().SET||{};
      if(S.autoNext&&r.pg<r.pages){O().gotoPage(r.pg+1);setTimeout(()=>{const p=R().pg;const t=PT.get(ptKey(p));const go=()=>{const tt=PT.get(ptKey(p));if(!(tt&&tt.n>=3)&&ocrText(R().b.id,p))playOcr(p);else{try{$('krPlay').click()}catch(e){}}};if(t)go();else pdfItems(p).then(go)},400)}return}
      if(ev==='error'){ocrPlay=false}}
    return o?o.apply(this,arguments):undefined}},200);
/* sahifa oʻzgarganda tekshirish */
const hookScroll=()=>{const w=$('krWrap');if(!w||w.dataset.w51)return;w.dataset.w51=1;let t=0;w.addEventListener('scroll',()=>{clearTimeout(t);t=setTimeout(()=>{const r=R();if(r.pg!==lastPg){lastPg=r.pg;pageCheck();if(r.kind==='pdf'&&!PT.has(ptKey(r.pg)))pdfItems(r.pg).then(pageCheck)}},300)},{passive:true})};
setTimeout(hookScroll,500);onBodyChange(hookScroll);
/* OCR menyusi — sarlavhada 🔍 (faqat PDF) */
function ocrMenu(){const r=R();if(!r.b||r.kind!=='pdf')return;const d=ocLoad(r.b.id),n=Object.keys(d).length;
  const it=[['pg','🔍 '+T('Shu sahifani aniqlash'),T('sahifa')+' '+r.pg+(d[r.pg]?' · '+T('aniqlangan'):'')],['all','📚 '+T('Butun kitobni aniqlash'),T('Fonda, toʻxtatish mumkin')],['lang','🌐 '+T('Matn tili')+': '+(Lg('ocrLang','')||T('tanlanmagan'))]];
  if(n){it.push(['find','🔎 '+T('OCR matnidan qidirish'),n+' '+T('sahifa')],['note','📝 '+T('Matn sifatida Qaydlarga saqlash'),T('Joriy sahifa yoki butun kitob')],['clr','🗑 '+T('OCR keshini oʻchirish')])}
  if(!ocrAvail())it.unshift(['na','⚠️ '+T('OCR faqat telefonda ishlaydi')]);
  pickSheet('🔍 OCR',it,null,async k=>{if(k==='pg')ocrAsk(r.pg);else if(k==='all')ocrWhole();else if(k==='lang'){Sv('ocrLang','');await ocrLangPick()}
    else if(k==='find'){const v=await O().inSheet(T('OCR matnidan qidirish'),'',T('Soʻz yoki ibora'),false,T('Qidirish'));if(!v||!v.trim())return;const w=v.trim().toLowerCase(),res=[];
      Object.keys(d).map(Number).sort((a,b)=>a-b).forEach(p=>{const t=(d[p].text||'').replace(/\s+/g,' ');let i=t.toLowerCase().indexOf(w),c=0;while(i>=0&&c<4&&res.length<80){res.push({p,s:t.slice(Math.max(0,i-50),i+70)});i=t.toLowerCase().indexOf(w,i+w.length);c++}});
      if(!res.length){toast(T('Topilmadi'));return}pickSheet(T('Topildi')+': '+res.length,res.map((x,i)=>[String(i),'…'+x.s+'…',T('sahifa')+' '+x.p]),null,kk=>O().gotoPage(res[+kk].p))}
    else if(k==='note'){const Q=window.__o37;if(!Q)return;pickSheet(T('Qaydlarga saqlash'),[['cur',T('Joriy sahifa'),d[r.pg]?T('sahifa')+' '+r.pg:T('aniqlanmagan')],['all',T('Butun kitob'),n+' '+T('sahifa')]],null,kk=>{
      const ps=kk==='cur'?[r.pg]:Object.keys(d).map(Number).sort((a,b)=>a-b);const html=ps.filter(p=>d[p]&&d[p].text).map(p=>'<h3>🔍 OCR · '+T('sahifa')+' '+p+'</h3>'+d[p].text.split(/\n\s*\n+/).map(x=>'<p>'+esc(x)+'</p>').join('')).join('');
      if(!html){toast(T('Matn yoʻq'));return}const nn=Q.bookNote(r.b,html+'<p><br></p>');toast(T('Matn Qaydlarga yozildi'),T('Ochish'),()=>Q.edit(nn.id))})}
    else if(k==='clr')askSheet(T('OCR keshi oʻchirilsinmi?'),n+' '+T('sahifa'),{ok:T('Oʻchirish'),danger:true}).then(y=>{if(!y)return;OC.data={};ocSave();Sv('ocrDis_'+r.b.id,0);document.querySelectorAll('.ocrlay').forEach(x=>x.remove());pageCheck();toast(T('Oʻchirildi'))})})}
const hookOcrBtn=()=>{const k=$('kr');if(!k||$('krOcr'))return;const aa=$('krAi')||$('krInk')||$('krAa');if(!aa)return;const b=document.createElement('button');b.className='ib';b.id='krOcr';b.setAttribute('aria-label',T('Matnni aniqlash (OCR)'));b.innerHTML=IC.scan?svg('scan'):svg('eye');b.style.display='none';aa.before(b);b.onclick=ocrMenu;
  new MutationObserver(()=>{const r=R();b.style.display=r.b&&r.kind==='pdf'?'':'none';if(!k.classList.contains('on')){const bn=$('ocrBan');if(bn)bn.classList.remove('on')}}).observe(k,{attributes:true,attributeFilter:['class']})};
setTimeout(hookOcrBtn,700);onBodyChange(()=>setTimeout(hookOcrBtn,80));
/* qaydlardagi skanerlangan rasm → OCR */
document.addEventListener('click',e=>{const im=e.target.closest('#qeB img.qimg');if(!im)return;const qe=$('qe');if(!qe)return;let chip=$('qOcr');if(!chip){chip=document.createElement('button');chip.id='qOcr';chip.className='qocr';chip.type='button';qe.appendChild(chip)}
  chip.textContent='🔍 '+T(ocrAvail()?'Matnni aniqlash (OCR)':'OCR — faqat telefonda');chip.disabled=!ocrAvail();const r=im.getBoundingClientRect(),q=qe.getBoundingClientRect();chip.style.left=Math.max(8,r.left-q.left+8)+'px';chip.style.top=Math.max(8,r.top-q.top+8)+'px';chip.hidden=false;
  clearTimeout(chip._t);chip._t=setTimeout(()=>{chip.hidden=true},4000);
  chip.onmousedown=ev=>ev.preventDefault();chip.onclick=async()=>{chip.hidden=true;const lang=Lg('ocrLang','')||await ocrLangPick();if(!lang)return;toast(T('Matn aniqlanmoqda…'));
    try{const c=document.createElement('canvas'),s=Math.min(1,1600/Math.max(im.naturalWidth,im.naturalHeight));c.width=Math.round(im.naturalWidth*s);c.height=Math.round(im.naturalHeight*s);c.getContext('2d').drawImage(im,0,0,c.width,c.height);
      const j=await ocrRunB64(c.toDataURL('image/jpeg',.85).replace(/^data:[^,]+,/,''),lang);const t=String(j.text||'').trim();if(!t){toast(T('Sahifada matn topilmadi'));return}
      window.__o37.addHtml('<div class="qtr"><b>🔍 '+T('Aniqlangan matn')+'</b>'+t.split(/\n\s*\n+/).map(x=>'<p>'+esc(x)+'</p>').join('')+'</div>');toast(T('Matn qaydga qoʻshildi'))}catch(err){toast(T('OCR xatosi')+': '+(err.message||err))}}});

/* ===================== 4. «Oʻzbek manbalari» (Tarmoq tepasida) ===================== */
const DEF_SRC=[{id:'ziyonet',title:'ZiyoNET kutubxonasi',desc:'Oʻzbek adabiyoti, darsliklar, ilmiy adabiyot — bepul',url:'https://kutubxona.ziyonet.uz',kind:'web',lang:'uz',icon:'📚'},
 {id:'mutolaa',title:'Mutolaa',desc:'Oʻzbek tilidagi elektron kitoblar',url:'https://mutolaa.uz',kind:'web',lang:'uz',icon:'📖'},
 {id:'natlib',title:'Alisher Navoiy nomidagi Milliy kutubxona',desc:'Raqamli fond, nodir qoʻlyozmalar',url:'https://www.natlib.uz',kind:'web',lang:'uz',icon:'🏛️'},
 {id:'gutenberg',title:'Project Gutenberg',desc:'70 000+ bepul kitob (EPUB, ingliz tili)',url:'https://m.gutenberg.org/ebooks.opds/',kind:'opds',lang:'en',icon:'🌐'}];
let srcFetching=false;
function srcList(){const c=Lg('srcs',null);const list=c&&c.list&&c.list.length?c.list:DEF_SRC;
  if(online()&&(!c||Date.now()-(c.at||0)>864e5)&&!srcFetching){srcFetching=true;api('/sources?lang='+uiL()).then(r=>{srcFetching=false;if(r&&r.ok&&Array.isArray(r.sources)&&r.sources.length){Sv('srcs',{at:Date.now(),list:r.sources});const box=$('uzSrc');if(box){box.remove();srcInject()}}else if(r&&r.ok)Sv('srcs',{at:Date.now(),list:[]})}).catch(()=>{srcFetching=false})}
  return list}
function srcOpen(s){if(s.kind==='opds'){opdsOpen(s.url,s.title);return}
  if(typeof N.webOpen==='function'){try{N.webOpen(s.url,s.title);return}catch(e){}}
  if(typeof N.openUrl==='function'){nat('openUrl',s.url);return}try{window.open(s.url,'_blank')}catch(e){}}
function opdsOpen(u,t){if(O().opdsOpen){O().opdsOpen(u,t);return}const B=$('ktBody');if(!B)return;
  const row=[...B.querySelectorAll('[data-c]')].find(r=>{const s=r.querySelector('small');return s&&s.textContent.trim()===u});if(row){row.click();return}
  const add=$('ktOpAdd');if(!add){toast(T('Bu funksiya faqat telefonda ishlaydi'));return}add.click();
  setTimeout(()=>{const v=$('lbInV');if(!v){return}v.value=u;$('lbInOk').click();setTimeout(()=>{const rows=B.querySelectorAll('[data-c]');const last=rows[rows.length-1];if(last)last.click()},200)},350)}
function srcInject(){const B=$('ktBody');if(!B||$('uzSrc'))return;const S=O().SET;if(!S||S.tab!=='net')return;const first=B.firstElementChild;if(!first)return;
  if(!(first.classList.contains('sub')||first.classList.contains('ktempty')))return;
  const list=srcList();const box=document.createElement('div');box.id='uzSrc';box.className='uzsrc';
  box.innerHTML='<h4>🇺🇿 '+T('Oʻzbek manbalari')+'</h4>'+list.map((s,i)=>'<button class="row1" data-s="'+i+'"><span class="ri">'+(s.icon||'📚')+'</span><b class="noi18n">'+esc(s.title)+'<small>'+esc(s.desc||s.url)+(s.kind==='opds'?' · OPDS':'')+'</small></b><span class="chev">›</span></button>').join('')+
   (online()?'':'<p class="srcoff">'+T('Oflayn: roʻyxat keshdan')+'</p>')+'<h4>🌐 '+T('Onlayn kataloglar')+'</h4>';
  box.querySelectorAll('[data-s]').forEach(b=>b.onclick=()=>srcOpen(list[+b.dataset.s]));B.prepend(box);i18Tree(box)}
watch('ktBody',srcInject,{d:40});
setTimeout(()=>{if(!window.App)return;const o=window.App.onWeb;window.App.onWeb=function(ev,j){if(ev==='download'){let b=null;try{b=JSON.parse(j)}catch(e){}if(b&&b.id&&O().addBooks){O().addBooks([b]);toast(T('Kutubxonaga qoʻshildi')+': '+(b.title||b.name||''),T('Ochish'),()=>O().openBook(b.id));ktRefresh()}return}
  if(ev==='closed'){ktRefresh();return}return o?o.apply(this,arguments):undefined}},200);
function ktRefresh(){const kt=$('kt');if(!kt||!kt.classList.contains('on'))return;const b=$('ktTabs')&&$('ktTabs').querySelector('[aria-selected="true"]');if(b)b.click()}

/* ===================== 5. DjVu → PDF (server) ===================== */
function djvuBtn(){const r=R();const ext=$('krExt');if(!ext||!r.b||bExt(r.b)!=='djvu'||$('djvuConv'))return;const b=document.createElement('button');b.className='tb';b.id='djvuConv';b.style.marginTop='8px';b.innerHTML='☁️ <span>'+T('PDF ga aylantirish (server, 1–3 daq)')+'</span>';
  ext.after(document.createElement('br'),b);b.onclick=()=>djvuConvert(r.b)}
watch('krText',djvuBtn,{d:80});
let cvBusy=null;
function djvuConvert(b){if(!online()){toast(T('Internet kerak'));return}if(typeof N.libConvert!=='function'){toast(T('Bu funksiya ilovaning yangi versiyasida ishlaydi'));return}if(cvBusy){toast(T('Konvertatsiya davom etmoqda…'));return}
  cvBusy=b;toast(T('Serverga yuborilmoqda… 1–3 daqiqa'));try{N.libConvert(b.uri)}catch(e){cvBusy=null;toast(T('Xatolik')+': '+(e.message||e))}}
setTimeout(()=>{if(!window.App)return;const o=window.App.onLib;window.App.onLib=function(ev,j){if(ev==='convert'){let r=null;try{r=JSON.parse(j||'{}')}catch(e){}const src=cvBusy;cvBusy=null;
    if(!r||!r.ok){toast(T('PDF ga aylantirib boʻlmadi')+(r&&r.err?': '+r.err:''));return}const nb=Object.assign({ext:'pdf',added:Date.now()},r);delete nb.ok;if(!nb.name)nb.name=(src?bTitle(src):'kitob')+'.pdf';if(src&&!nb.title)nb.title=bTitle(src);
    if(O().addBooks){O().addBooks([nb]);toast(T('PDF tayyor — kutubxonaga qoʻshildi'),T('Ochish'),()=>O().openBook(nb.id));if(R().b&&src&&R().b.id===src.id)O().openBook(nb.id);ktRefresh()}return}
    if(ev==='progress'){toast(T('Konvertatsiya')+' · '+(j||''));return}return o?o.apply(this,arguments):undefined}},200);

/* ===================== 6. Boʻsh ekranlar ===================== */
const TPL=[['diary','📔 '+'Kundalik','<h2>📔 '+T('Kundalik')+'</h2><p><b>'+new Date().toLocaleDateString()+'</b></p><p>'+T('Bugun…')+'</p><p><br></p>'],
 ['meet','🤝 '+'Uchrashuv','<h2>🤝 '+T('Uchrashuv')+'</h2><p><b>'+T('Ishtirokchilar')+':</b> </p><p><b>'+T('Qarorlar')+':</b></p><ul><li></li></ul><p><b>'+T('Vazifalar')+':</b></p><ul><li></li></ul>'],
 ['todo','☑️ '+'Vazifalar','<h2>☑️ '+T('Vazifalar')+'</h2><ul class="qchk"><li>'+T('Birinchi vazifa')+'</li><li></li></ul>'],
 ['idea','💡 '+'Gʻoya','<h2>💡 '+T('Gʻoya')+'</h2><p>'+T('Nima')+': </p><p>'+T('Nega muhim')+': </p><p>'+T('Birinchi qadam')+': </p>'],
 ['book','📖 '+'Kitob xulosasi','<h2>📖 '+T('Kitob xulosasi')+'</h2><p><b>'+T('Kitob')+':</b> </p><p><b>'+T('Asosiy fikrlar')+':</b></p><ul><li></li></ul><p><b>'+T('Iqtiboslar')+':</b></p><blockquote class="qq"></blockquote>']];
function emptyKt(B){const e=B.querySelector('.ktempty');if(!e||e.querySelector('.e51'))return;const S=O().SET;if(!S||S.tab!=='all')return;if(!e.textContent.includes(T('Kutubxona boʻsh')))return;
  const d=document.createElement('div');d.className='e51';d.innerHTML='<div class="big" aria-hidden="true">📚</div><div class="rowb"><button class="tb pri" id="e51Add">'+T('Birinchi kitobni qoʻshing')+' →</button><button class="tb" id="e51Src">🇺🇿 <span>'+T('Oʻzbek manbalari')+'</span></button></div>';
  e.prepend(d);$('e51Add').onclick=()=>{const a=$('ktAdd');if(a)a.click()};$('e51Src').onclick=()=>{const t=$('ktTabs')&&$('ktTabs').querySelector('[data-k="net"]');if(t)t.click()};i18Tree(d)}
watch('ktBody',emptyKt,{d:50});
function emptyQd(B){const e=B.querySelector('.qdempty');if(!e||e.querySelector('.e51'))return;if(!/Hozircha qayd yoʻq|Заметок пока нет|No notes yet/.test(e.textContent))return;
  const d=document.createElement('div');d.className='e51';d.innerHTML='<div class="rowb"><button class="tb pri" id="e51New">✍️ <span>'+T('Birinchi qaydni yarating')+'</span></button></div><p class="muted" style="margin:10px 0 2px;font-size:.8rem">'+T('yoki shablondan')+':</p><div class="tpl">'+TPL.map(t=>'<button data-t="'+t[0]+'">'+t[1].replace(/^(\S+) (.*)$/,(m,ic,tx)=>ic+' '+T(tx))+'</button>').join('')+'</div>';
  e.appendChild(d);$('e51New').onclick=()=>{const n=$('qdNew');if(n)n.click()};d.querySelectorAll('[data-t]').forEach(b=>b.onclick=()=>{const t=TPL.find(x=>x[0]===b.dataset.t);const n=$('qdNew');if(!n)return;n.click();setTimeout(()=>{try{window.__o37.addHtml(t[2])}catch(e){}},350)})}
watch('qdBody',emptyQd,{d:50});
function emptyAu(B){if(B.querySelector('.e51')||B.querySelector('.aui'))return;const p=B.querySelector('p.sub');if(!p)return;const d=document.createElement('div');d.className='e51';d.innerHTML='<div class="big" aria-hidden="true">🎧</div><div class="rowb"><button class="tb pri" id="e51Dict">🎙 <span>'+T('Diktovkani boshlang')+'</span></button></div>';
  p.after(d);$('e51Dict').onclick=()=>{try{navTo('main')}catch(e){}setTimeout(()=>{try{const m=$('mic');if(m&&typeof state!=='undefined'&&state==='idle')m.click()}catch(e){}},300)};i18Tree(d)}
watch('auBody',emptyAu,{d:50});

/* ===================== 7. TalkBack: matnsiz tugmalarga aria-label ===================== */
const ICL={back:'Orqaga',plus:'Qoʻshish',search:'Qidirish',gear:'Sozlamalar',more:'Yana',x:'Yopish',share:'Ulashish',share2:'Ulashish',trash:'Oʻchirish',copy:'Nusxalash',pen:'Yozish',play:'Ijro',pause:'Pauza',stop:'Toʻxtatish',speaker:'Tinglash',mic:'Mikrofon',mic2:'Talaffuz',
 download:'Yuklab olish',upload:'Yuklash',refresh:'Yangilash',star:'Saralangan',bookmark:'Xatchoʻp',bookmarkPlus:'Xatchoʻp qoʻshish',toc:'Mundarija',font:'Shrift',zoomIn:'Kattalashtirish',zoomOut:'Kichraytirish',prevT:'Oldingi',nextT:'Keyingi',next:'Keyingi',skip:'Oʻtkazib yuborish',
 check:'Tasdiqlash',chk:'Belgilash',eye:'Koʻrsatish',lang:'Til',list:'Roʻyxat',cards:'Kartochkalar',grad:'Oʻrganish',book:'Lugʻat',bookOpen:'Oʻqish',bookPlus:'Kitob qoʻshish',library:'Kutubxona',folder:'Papka',folderPlus:'Papka qoʻshish',globe:'Tarmoq',headset:'Audio',
 doc:'Hujjat',notes:'Qaydlar',note:'Qayd',hl:'Belgilash',paste:'Joylash',info:'Maʼlumot',rows:'Roʻyxat koʻrinishi',tiles:'Toʻr koʻrinishi',sort:'Saralash',tag:'Teg',cloud:'Bulut',undo:'Bekor qilish',redo:'Qaytarish',eraser:'Oʻchirgich',img:'Rasm',cam:'Kamera',scan:'Skaner',
 music:'Audio',palette:'Rang',sticker:'Stiker',table:'Jadval',pdf:'PDF',lasso:'Tanlash',menu:'Menyu',kbd:'Klaviatura',txt:'Matn',tcol:'Matn rangi',read:'Oʻqish',turtle:'Sekin',target:'Maqsad',backup:'Zaxira',user:'Profil',chart:'Natijalar',timer:'Vaqt',flag:'Bayroq',bell:'Eslatma',
 award:'Yutuq',flame:'Seriya',rule:'Grammatika',repeat:'Takrorlash',vibe:'Tebranish',cert:'Sertifikat',trophy:'Kubok',clock:'Vaqt',punct:'Tinish belgilari',open:'Ochish',spark:'AI yordamchi',expand:'Kengaytirish',wifi:'Onlayn',wifiOff:'Oflayn',grid:'Bosh menyu'};
let icIdx=null;function icKey(){if(icIdx)return icIdx;icIdx=new Map();try{const t=document.createElement('div');for(const k in IC){t.innerHTML=svg(k);icIdx.set(t.firstChild.innerHTML.replace(/\s+/g,''),k)}}catch(e){}return icIdx}
function a11y(root){const idx=icKey();(root||document).querySelectorAll('button:not([aria-label]):not([aria-labelledby])').forEach(b=>{if(b.textContent.trim()||b.getAttribute('title'))return;const s=b.querySelector('svg');if(!s)return;const k=idx.get(s.innerHTML.replace(/\s+/g,''));
  const l=k&&ICL[k]?T(ICL[k]):(b.id?b.id.replace(/([a-z])([A-Z])/g,'$1 $2'):T('Tugma'));b.setAttribute('aria-label',l)})}
let a11yT=0;const a11yRun=()=>{clearTimeout(a11yT);a11yT=setTimeout(()=>{try{a11y()}catch(e){}},200)};
setTimeout(a11yRun,900);onBodyChange(a11yRun);document.addEventListener('click',a11yRun,true);
new MutationObserver(ms=>{if(ms.some(m=>m.target.classList&&m.target.classList.contains('on')))a11yRun()}).observe(document.body,{attributes:true,attributeFilter:['class'],subtree:true});

/* ===================== 8. EPUB/matnli kitob: qaydlar bilan HTML eksport ===================== */
function parsedOf(b){return new Promise((ok,no)=>{if(typeof N.libParse!=='function'){no(new Error(T('Bu funksiya faqat telefonda ishlaydi')));return}const req='x51'+Date.now();window.__libWait=window.__libWait||{};
  window.__libWait[req]=(st,msg)=>{if(st!=='ok'){no(new Error(msg||'parse'));return}try{ok(JSON.parse(N.libParsed(b.uri)))}catch(e){no(e)}};N.libParse(b.uri,b.name||'kitob',req)})}
function inkPng(strokes){if(!strokes||!strokes.length)return '';let maxY=0;strokes.forEach(s=>{if(s.t==='tx')maxY=Math.max(maxY,s.p[1]+80);else for(let i=1;i<s.p.length;i+=3)maxY=Math.max(maxY,s.p[i])});const W=1000,H=Math.min(6000,Math.ceil(maxY)+30);
  const c=document.createElement('canvas');c.width=W;c.height=H;const g=c.getContext('2d');g.fillStyle='#fff';g.fillRect(0,0,W,H);
  strokes.forEach(s=>{g.save();if(s.t==='tx'){g.font='500 30px Golos,system-ui,sans-serif';g.fillStyle='#FFF4B8';g.strokeStyle=s.c||'#E5484D';g.lineWidth=2;const w=Math.min(460,g.measureText(s.s||'').width+24);g.fillRect(s.p[0],s.p[1],w,46);g.strokeRect(s.p[0],s.p[1],w,46);g.fillStyle='#1C1C1C';g.fillText((s.s||'').split('\n')[0],s.p[0]+12,s.p[1]+32);g.restore();return}
    const p=s.p;if(!p||p.length<3){g.restore();return}g.globalAlpha=s.a==null?1:s.a;g.strokeStyle=s.c||'#E5484D';g.lineWidth=s.w||3;g.lineCap=s.t==='hl'?'butt':'round';g.lineJoin='round';if(s.t==='hl')g.globalCompositeOperation='multiply';
    g.beginPath();g.moveTo(p[0],p[1]);for(let i=3;i<p.length;i+=3)g.lineTo(p[i],p[i+1]);if(p.length===3)g.lineTo(p[0]+.1,p[1]);g.stroke();g.restore()});
  try{return c.toDataURL('image/png')}catch(e){return ''}}
async function notesHtml(b){const d=await parsedOf(b);const all=(O().NOTES&&O().NOTES())||[];const notes=all.filter(n=>n.bid===b.id&&n.c!=='bm');
  let ink={};try{const o=window.__o39;const r=R();if(o&&r.b&&r.b.id===b.id)ink=o.INK();else ink=JSON.parse(N.load('ink_'+b.id+'.json')||'{}')}catch(e){ink={}}
  const r=R();const keep={sents:r.sents,spans:r.spans,cur:r.cur};let nHl=0,nInk=0;
  const chs=(d.chapters||[]).map((c,ci)=>{const div=document.createElement('div');div.innerHTML=c.h||'';div.querySelectorAll('img').forEach(im=>{const p=im.dataset.res;if(p&&!im.src){const u=nat('libRes',b.uri,b.name,p);if(u&&/^data:/.test(u))im.src=u;else im.remove()}});
    const N_=notes.filter(n=>n.ch===ci);if(N_.length){try{O().wrapSents(div)}catch(e){}
      N_.forEach(n=>{nHl++;for(let i=n.si;i<=n.ei;i++)div.querySelectorAll('.snt[data-s="'+i+'"]').forEach(sp=>{const m=document.createElement('mark');m.className='hl-'+(n.c||'y');m.title=n.note||'';while(sp.firstChild)m.appendChild(sp.firstChild);sp.appendChild(m);if(i===n.ei&&n.note){const sup=document.createElement('sup');sup.className='nt';sup.textContent='✎ '+n.note;sp.appendChild(sup)}})})}
    const strokes=ink['c'+ci];let inkH='';if(strokes&&strokes.length){const png=inkPng(strokes);if(png){nInk++;inkH='<figure class="ink"><img src="'+png+'" alt="'+T('Qoʻlyozma qatlami')+'"><figcaption>✍️ '+T('Qoʻlyozma qatlami')+' — '+esc(c.t||T('Bob')+' '+(ci+1))+'</figcaption></figure>'}}
    return '<section class="ch" id="ch'+ci+'"><h2>'+esc(c.t||T('Bob')+' '+(ci+1))+'</h2>'+div.innerHTML+inkH+'</section>'}).join('');
  Object.assign(r,keep);
  const html='<!doctype html><html lang="'+(b.lang||'uz')+'"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+esc(bTitle(b))+' — '+T('qaydlar bilan')+'</title>'+
   '<style>body{font-family:Georgia,serif;max-width:760px;margin:0 auto;padding:20px;line-height:1.6;color:#1d1d1b;background:#fbfaf6}h1{font-size:1.6em}h2{font-size:1.25em;margin-top:2em}mark{padding:0 2px;border-radius:3px}mark.hl-y{background:#fde68a}mark.hl-g{background:#bbf7d0}mark.hl-b{background:#bfdbfe}mark.hl-p{background:#fbcfe8}sup.nt{font-size:.75em;color:#9a3412;margin-left:4px;font-family:system-ui,sans-serif}figure.ink{margin:1em 0}figure.ink img{max-width:100%;border:1px solid #ddd}figcaption{font-size:.8em;color:#666}nav a{margin-right:10px}img{max-width:100%}.meta{color:#666;font-size:.9em}</style></head><body>'+
   '<h1>'+esc(bTitle(b))+'</h1><p class="meta">'+(b.author?esc(b.author)+' · ':'')+nHl+' '+T('belgilash')+' · '+nInk+' '+T('qoʻlyozmali bob')+' · Ovoza · '+new Date().toLocaleDateString()+'</p>'+
   '<nav>'+(d.chapters||[]).map((c,i)=>'<a href="#ch'+i+'">'+esc(c.t||T('Bob')+' '+(i+1))+'</a>').join('')+'</nav>'+chs+'</body></html>';
  return {html,nHl,nInk}}
const b64utf=s=>{try{return btoa(unescape(encodeURIComponent(s)))}catch(e){return btoa(s)}};
async function exportNotes(b,mode){toast(T('Fayl tayyorlanmoqda…'));try{const r=await notesHtml(b);const nm=(bTitle(b)||'kitob').replace(/[^\p{L}\p{N}_. -]+/gu,'_').slice(0,80)+'_qaydlar.html';
    if(mode==='save'&&N.saveB64)N.saveB64(nm,'text/html',b64utf(r.html));else if(mode!=='save'&&N.shareB64)N.shareB64(nm.normalize('NFKD').replace(/[^A-Za-z0-9_.-]+/g,'_'),nm.replace(/\.html$/,''),b64utf(r.html));else if(N.exportFile)N.exportFile(nm,r.html);else{toast(T('Bu funksiya faqat telefonda ishlaydi'));return}
    toast(T('Tayyor')+': '+r.nHl+' '+T('belgilash')+' · HTML')}catch(e){toast(T('Eksport qilib boʻlmadi')+': '+(e.message||e))}}
setTimeout(()=>{const o47=window.__o47;if(!o47||o47._w51)return;o47._w51=1;const _sh=o47.share;o47.share=function(b){const isPdf=/pdf/i.test(b.ext||'')||/\.pdf$/i.test(b.name||'');const ext=bExt(b);
    if(isPdf||ext==='djvu'||ext==='cbz')return _sh.apply(this,arguments);const all=(O().NOTES&&O().NOTES())||[];const has=all.some(n=>n.bid===b.id&&n.c!=='bm');let inkN=0;try{inkN=Object.values(JSON.parse(N.load('ink_'+b.id+'.json')||'{}')).filter(v=>v&&v.length).length}catch(e){}
    if(!has&&!inkN)return _sh.apply(this,arguments);const orig=()=>{if(N.shareUri&&b.uri)nat('shareUri',b.uri,b.title||b.name);else nat('share',b.title||b.name)};
    pickSheet(T('Faylni yuborish'),[['html',T('Qaydlar bilan (HTML)'),T('Boblar, belgilashlar, izohlar va qoʻlyozma — bitta HTML fayl')],['save',T('Qaydlar bilan saqlash'),T('Telefon xotirasiga yoki Google Diskka')],['orig',T('Asl fayl'),T('Qaydlarsiz')]],null,k=>{if(k==='html')exportNotes(b,'share');else if(k==='save')exportNotes(b,'save');else orig()})}},900);

/* --- orqaga tugmasi va Escape --- */
if(typeof App2.back==='function'){const _b=App2.back;App2.back=function(){const c=$('wcard');if(c&&c.classList.contains('on')){cardClose();return true}
  if($('wnq')&&$('wnq').classList.contains('on')&&!document.querySelector('#pkSheet.on')){scr('wnq',false);return true}
  if($('wnb')&&$('wnb').classList.contains('on')&&!document.querySelector('#pkSheet.on,#lbIn.on,#askSheet.on')){if(wnbCur){wnbCur=null;wnbRender()}else scr('wnb',false);return true}
  return _b.apply(this,arguments)}}
document.addEventListener('keydown',e=>{if(e.key==='Escape')cardClose()});
try{HUB.push(['book','Soʻz daftari',()=>wnbOpen(),()=>wnbCount()+' ta soʻz'])}catch(e){}

const TR={'Bu soʻz ichki lugʻatda yoʻq. Toʻliq tarjima uchun oflayn tarjima modelini bir marta yuklab oling (≈895 MB, Wi-Fi tavsiya etiladi).':['Этого слова нет во встроенном словаре. Для полного перевода один раз загрузите офлайн-модель перевода (≈895 МБ, лучше по Wi-Fi).','This word is not in the built-in dictionary. For full translation, download the offline translation model once (≈895 MB, Wi-Fi recommended).'],'Tarjima modelini yuklash':['Загрузить модель перевода','Download translation model'],'Tarjima modeli yuklanmoqda — Daftar boʻlimida jarayon koʻrinadi':['Модель перевода загружается — прогресс виден в разделе «Тетрадь»','Translation model is downloading — progress is shown in Notebook'],'Soʻz kartasi':['Карточка слова','Word card'],'Talaffuz':['Произношение','Pronounce'],'Oldingi soʻz':['Предыдущее слово','Previous word'],'Yopish':['Закрыть','Close'],'Lugʻatga oʻtish':['Открыть в словаре','Open in dictionary'],'Soʻz daftariga':['В словарик','To word notebook'],'Izoh':['Заметка','Note'],
 'Lugʻat ochilmadi':['Не удалось открыть словарь','Could not open the dictionary'],'Qaydga qoʻshildi':['Добавлено в заметку','Added to note'],'Ochish':['Открыть','Open'],'sahifa':['стр.','page'],'taxminiy moslik':['приблизительное совпадение','approximate match'],'Sinonimlar':['Синонимы','Synonyms'],'Boshqa variantlar':['Другие варианты','Other variants'],'Antonimlar':['Антонимы','Antonyms'],
 'Lugʻatda yoʻq':['Нет в словаре','Not in the dictionary'],'Tarjima qilinmoqda…':['Перевод…','Translating…'],'Lugʻatda yoʻq. Tarjima moduli oʻrnatilmagan.':['Нет в словаре. Модуль перевода не установлен.','Not in the dictionary. Translation module not installed.'],'Tarjima (oflayn)':['Перевод (офлайн)','Translation (offline)'],'Matndan':['Из текста','From the text'],'Lugʻat':['Словарь','Dictionary'],
 'ta soʻz':['слов','words'],'Yangi toʻplam (kitob nomi bilan)':['Новый набор (по названию книги)','New set (named after the book)'],'Yangi toʻplam':['Новый набор','New set'],'Bu soʻz toʻplamda bor':['Это слово уже в наборе','This word is already in the set'],'Soʻz daftariga qoʻshildi':['Добавлено в словарик','Added to the word notebook'],'Toʻplam nomi':['Название набора','Set name'],'Masalan: Ingliz tili B1':['Например: Английский B1','E.g. English B1'],'Qaysi toʻplamga?':['В какой набор?','Which set?'],
 'Orqaga':['Назад','Back'],'Soʻz daftari':['Словарик из книг','Word notebook'],'Amallar':['Действия','Actions'],'Soʻz daftari boʻsh':['Словарик пуст','Word notebook is empty'],'Kutubxonada kitob oching':['Откройте книгу в библиотеке','Open a book in the Library'],'Notanish soʻzga bir marta bosing — karta ochiladi':['Нажмите на незнакомое слово — откроется карточка','Tap an unknown word — a card opens'],
 '«Soʻz daftariga» tugmasini bosing — soʻz kitob toʻplamiga tushadi':['Нажмите «В словарик» — слово попадёт в набор книги','Tap “To word notebook” — the word goes to the book’s set'],'Keyin bu yerda: talaffuz, kartochka, diktovka mashqi va eksport.':['Затем здесь: произношение, карточки, диктант и экспорт.','Then here: pronunciation, flashcards, dictation and export.'],'Kutubxonaga oʻtish':['В библиотеку','Go to Library'],
 'ta toʻplam':['наборов','sets'],'Diktovka mashqi':['Диктант','Dictation'],'Kartochka':['Карточки','Flashcards'],'Hammasini tinglash':['Прослушать все','Listen to all'],'Karta':['Карточка','Card'],'Oʻchirish':['Удалить','Delete'],'Toʻplam boʻsh. Kitob oʻqiyotganda soʻzga bosing → «Soʻz daftariga».':['Набор пуст. Во время чтения нажмите на слово → «В словарик».','The set is empty. While reading, tap a word → “To word notebook”.'],'Toʻplam boʻsh':['Набор пуст','Set is empty'],
 'Qaytarish':['Вернуть','Undo'],'Nomini oʻzgartirish':['Переименовать','Rename'],'Eksport (TXT)':['Экспорт (TXT)','Export (TXT)'],'Kitobni ochish':['Открыть книгу','Open the book'],'Toʻplamni oʻchirish':['Удалить набор','Delete set'],'Eksport qilindi':['Экспортировано','Exported'],'Saqlab boʻlmadi':['Не удалось сохранить','Could not save'],'Toʻplam oʻchirilsinmi?':['Удалить набор?','Delete the set?'],
 'Diktovka':['Диктант','Dictation'],'Aʼlo! Hammasi toʻgʻri.':['Отлично! Всё верно.','Excellent! All correct.'],'Yaxshi. Xato soʻzlarni yana tinglang.':['Хорошо. Прослушайте ошибочные слова ещё раз.','Good. Listen to the missed words again.'],'Sekin tinglab, yana urinib koʻring.':['Прослушайте медленно и попробуйте снова.','Listen slowly and try again.'],'Yana':['Ещё раз','Again'],'toʻgʻri':['верно','correct'],
 'Soʻzni tinglang va yozing':['Прослушайте слово и напишите','Listen to the word and type it'],'Tinglash':['Слушать','Listen'],'Yordam':['Подсказка','Hint'],'Tekshirish':['Проверить','Check'],'Toʻgʻri':['Верно','Correct'],'Toʻgʻri yozilishi':['Правильно','Correct spelling'],'Natija':['Результат','Result'],'Keyingi':['Далее','Next'],'bilaman':['знаю','known'],'Tarjima yoʻq':['Нет перевода','No translation'],'Soʻz':['Слово','Word'],'Bosing — tarjima':['Нажмите — перевод','Tap for translation'],'Bilmayman':['Не знаю','Don’t know'],'Bilaman':['Знаю','Know'],
 'Kitoblardan':['Из книг','From books'],'OCR tili oʻrnatildi':['Язык OCR установлен','OCR language installed'],'OCR tili yuklanmoqda':['Загрузка языка OCR','Downloading OCR language'],'oʻrnatilgan':['установлен','installed'],'yuklab olinadi (~10 MB)':['будет загружен (~10 МБ)','will be downloaded (~10 MB)'],'yuklab olinadi':['будет загружен','will be downloaded'],'Matn tili (OCR)':['Язык текста (OCR)','Text language (OCR)'],
 'Til faylini yuklash uchun internet kerak':['Для загрузки языка нужен интернет','Internet is needed to download the language'],'Til faylini yuklab boʻlmadi':['Не удалось загрузить язык','Could not download the language'],'Matn aniqlandi':['Текст распознан','Text recognised'],'soʻz':['слов','words'],'Sahifada matn topilmadi':['Текст на странице не найден','No text found on the page'],
 'Bu sahifa rasm. Matnni aniqlaymi (OCR)?':['Эта страница — изображение. Распознать текст (OCR)?','This page is an image. Recognise the text (OCR)?'],'Aniqlash':['Распознать','Recognise'],'Butun kitob':['Вся книга','Whole book'],'Faqat telefonda':['Только на телефоне','Phone only'],'OCR faqat telefonda ishlaydi':['OCR работает только на телефоне','OCR works only on the phone'],'Matn aniqlanmoqda…':['Распознаю текст…','Recognising text…'],'OCR xatosi':['Ошибка OCR','OCR error'],
 'Toʻxtatish':['Остановить','Stop'],'OCR toʻxtatildi':['OCR остановлен','OCR stopped'],'Butun kitob aniqlandi':['Вся книга распознана','Whole book recognised'],'Shu sahifani aniqlash':['Распознать эту страницу','Recognise this page'],'aniqlangan':['распознана','recognised'],'Butun kitobni aniqlash':['Распознать всю книгу','Recognise the whole book'],'Fonda, toʻxtatish mumkin':['В фоне, можно остановить','In the background, can be stopped'],
 'Matn tili':['Язык текста','Text language'],'tanlanmagan':['не выбран','not set'],'OCR matnidan qidirish':['Поиск по тексту OCR','Search OCR text'],'Matn sifatida Qaydlarga saqlash':['Сохранить как текст в заметки','Save as text to Notes'],'Joriy sahifa yoki butun kitob':['Текущая страница или вся книга','Current page or whole book'],'OCR keshini oʻchirish':['Очистить кэш OCR','Clear OCR cache'],'Soʻz yoki ibora':['Слово или фраза','Word or phrase'],'Qidirish':['Поиск','Search'],'Topilmadi':['Не найдено','Not found'],'Topildi':['Найдено','Found'],
 'Qaydlarga saqlash':['Сохранить в заметки','Save to Notes'],'Joriy sahifa':['Текущая страница','Current page'],'aniqlanmagan':['не распознана','not recognised'],'Matn yoʻq':['Нет текста','No text'],'Matn Qaydlarga yozildi':['Текст записан в заметки','Text saved to Notes'],'OCR keshi oʻchirilsinmi?':['Очистить кэш OCR?','Clear the OCR cache?'],'Oʻchirildi':['Удалено','Deleted'],'Matnni aniqlash (OCR)':['Распознать текст (OCR)','Recognise text (OCR)'],'OCR — faqat telefonda':['OCR — только на телефоне','OCR — phone only'],
 'Aniqlangan matn':['Распознанный текст','Recognised text'],'Matn qaydga qoʻshildi':['Текст добавлен в заметку','Text added to the note'],'Oʻzbek manbalari':['Узбекские источники','Uzbek sources'],'Oflayn: roʻyxat keshdan':['Офлайн: список из кэша','Offline: list from cache'],'Onlayn kataloglar':['Онлайн-каталоги','Online catalogs'],'Bu funksiya faqat telefonda ishlaydi':['Эта функция работает только на телефоне','This feature works only on the phone'],'Kutubxonaga qoʻshildi':['Добавлено в библиотеку','Added to library'],
 'PDF ga aylantirish (server, 1–3 daq)':['Конвертировать в PDF (сервер, 1–3 мин)','Convert to PDF (server, 1–3 min)'],'Internet kerak':['Нужен интернет','Internet required'],'Bu funksiya ilovaning yangi versiyasida ishlaydi':['Функция работает в новой версии приложения','This works in the new app version'],'Konvertatsiya davom etmoqda…':['Конвертация уже идёт…','Conversion in progress…'],'Serverga yuborilmoqda… 1–3 daqiqa':['Отправка на сервер… 1–3 минуты','Uploading to the server… 1–3 minutes'],'Xatolik':['Ошибка','Error'],
 'PDF ga aylantirib boʻlmadi':['Не удалось конвертировать в PDF','Could not convert to PDF'],'PDF tayyor — kutubxonaga qoʻshildi':['PDF готов — добавлен в библиотеку','PDF ready — added to the library'],'Konvertatsiya':['Конвертация','Conversion'],'Kundalik':['Дневник','Diary'],'Bugun…':['Сегодня…','Today…'],'Uchrashuv':['Встреча','Meeting'],'Ishtirokchilar':['Участники','Participants'],'Qarorlar':['Решения','Decisions'],'Vazifalar':['Задачи','Tasks'],'Birinchi vazifa':['Первая задача','First task'],
 'Gʻoya':['Идея','Idea'],'Nima':['Что','What'],'Nega muhim':['Почему важно','Why it matters'],'Birinchi qadam':['Первый шаг','First step'],'Kitob xulosasi':['Конспект книги','Book summary'],'Kitob':['Книга','Book'],'Asosiy fikrlar':['Главные мысли','Key ideas'],'Iqtiboslar':['Цитаты','Quotes'],'Birinchi kitobni qoʻshing':['Добавьте первую книгу','Add your first book'],'Kutubxona boʻsh':['Библиотека пуста','Library is empty'],
 'Birinchi qaydni yarating':['Создайте первую заметку','Create your first note'],'yoki shablondan':['или из шаблона','or from a template'],'Hozircha qayd yoʻq':['Пока нет заметок','No notes yet'],'Diktovkani boshlang':['Начните диктовку','Start dictation'],'Tugma':['Кнопка','Button'],'Qoʻlyozma qatlami':['Слой рукописи','Ink layer'],'Bob':['Глава','Chapter'],'qaydlar bilan':['с заметками','with notes'],'belgilash':['выделений','highlights'],'qoʻlyozmali bob':['глав с рукописью','chapters with ink'],
 'Fayl tayyorlanmoqda…':['Файл готовится…','Preparing the file…'],'Tayyor':['Готово','Done'],'Eksport qilib boʻlmadi':['Не удалось экспортировать','Could not export'],'Faylni yuborish':['Отправить файл','Send file'],'Qaydlar bilan (HTML)':['С заметками (HTML)','With notes (HTML)'],'Boblar, belgilashlar, izohlar va qoʻlyozma — bitta HTML fayl':['Главы, выделения, заметки и рукопись — один HTML-файл','Chapters, highlights, notes and ink — one HTML file'],
 'Qaydlar bilan saqlash':['Сохранить с заметками','Save with notes'],'Telefon xotirasiga yoki Google Diskka':['В память телефона или на Google Диск','To phone storage or Google Drive'],'Asl fayl':['Исходный файл','Original file'],'Qaydlarsiz':['Без заметок','Without notes'],'Oʻzbekcha':['Узбекский','Uzbek'],'Ruscha':['Русский','Russian'],'Inglizcha':['Английский','English']};
const TR2={'Qoʻshish':['Добавить','Add'],'Sozlamalar':['Настройки','Settings'],'Yana':['Ещё','More'],'Ulashish':['Поделиться','Share'],'Nusxalash':['Копировать','Copy'],'Yozish':['Написать','Write'],'Ijro':['Воспроизвести','Play'],'Pauza':['Пауза','Pause'],'Mikrofon':['Микрофон','Microphone'],'Yuklab olish':['Скачать','Download'],'Yuklash':['Загрузить','Upload'],'Yangilash':['Обновить','Refresh'],
 'Saralangan':['Избранное','Favorites'],'Xatchoʻp':['Закладка','Bookmark'],'Xatchoʻp qoʻshish':['Добавить закладку','Add bookmark'],'Mundarija':['Оглавление','Contents'],'Shrift':['Шрифт','Font'],'Kattalashtirish':['Увеличить','Zoom in'],'Kichraytirish':['Уменьшить','Zoom out'],'Oldingi':['Назад','Previous'],'Oʻtkazib yuborish':['Пропустить','Skip'],'Tasdiqlash':['Подтвердить','Confirm'],'Belgilash':['Отметить','Mark'],'Koʻrsatish':['Показать','Show'],'Til':['Язык','Language'],
 'Roʻyxat':['Список','List'],'Kartochkalar':['Карточки','Cards'],'Oʻrganish':['Учить','Study'],'Oʻqish':['Чтение','Reading'],'Kitob qoʻshish':['Добавить книгу','Add book'],'Kutubxona':['Библиотека','Library'],'Papka':['Папка','Folder'],'Papka qoʻshish':['Добавить папку','Add folder'],'Tarmoq':['Сеть','Network'],'Audio':['Аудио','Audio'],'Hujjat':['Документ','Document'],'Qaydlar':['Заметки','Notes'],'Qayd':['Заметка','Note'],'Joylash':['Вставить','Paste'],'Maʼlumot':['Сведения','Info'],
 'Roʻyxat koʻrinishi':['Вид списком','List view'],'Toʻr koʻrinishi':['Вид сеткой','Grid view'],'Saralash':['Сортировка','Sort'],'Teg':['Тег','Tag'],'Bulut':['Облако','Cloud'],'Bekor qilish':['Отменить','Undo'],'Oʻchirgich':['Ластик','Eraser'],'Rasm':['Изображение','Image'],'Kamera':['Камера','Camera'],'Skaner':['Сканер','Scanner'],'Rang':['Цвет','Colour'],'Stiker':['Стикер','Sticker'],'Jadval':['Таблица','Table'],'Tanlash':['Выделить','Select'],'Menyu':['Меню','Menu'],'Klaviatura':['Клавиатура','Keyboard'],'Matn':['Текст','Text'],'Matn rangi':['Цвет текста','Text colour'],
 'Sekin':['Медленно','Slow'],'Maqsad':['Цель','Goal'],'Zaxira':['Резервная копия','Backup'],'Profil':['Профиль','Profile'],'Natijalar':['Результаты','Results'],'Vaqt':['Время','Time'],'Bayroq':['Флаг','Flag'],'Eslatma':['Напоминание','Reminder'],'Yutuq':['Достижение','Achievement'],'Seriya':['Серия','Streak'],'Grammatika':['Грамматика','Grammar'],'Takrorlash':['Повторение','Review'],'Tebranish':['Вибрация','Vibration'],'Sertifikat':['Сертификат','Certificate'],'Kubok':['Кубок','Trophy'],'Tinish belgilari':['Пунктуация','Punctuation'],'AI yordamchi':['ИИ-помощник','AI assistant'],'Kengaytirish':['Развернуть','Expand'],'Onlayn':['Онлайн','Online'],'Oflayn':['Офлайн','Offline'],'Bosh menyu':['Главное меню','Main menu']};
try{for(const k in TR)if(!I18.map.has(k))I18.map.set(k,TR[k]);for(const k in TR2)if(!I18.map.has(k))I18.map.set(k,TR2[k])}catch(e){}
try{I18PRE.ru.push([/^(\d+) ta soʻz$/,'$1 слов']);I18PRE.en.push([/^(\d+) ta soʻz$/,'$1 words'])}catch(e){}
window.__o51={ocrRunB64,ocrLangPick,uzLat,UZW,uzFn,cardFor,cardClose,wordAtPoint,pdfItems,pdfWordAt,WNB,nbAdd,wnbOpen,ocrPage,ocrAsk,ocrWhole,ocrText,ocrLayer,ocLoad,pageCheck,srcList,srcInject,srcOpen,djvuConvert,notesHtml,exportNotes,a11y,TPL,nav:t=>navTo(t),trk:()=>trkOpen(),set:()=>setOpen(),bk:()=>BK_KEYS.slice(),state:()=>({WC,ocrPlay,ocrBook:!!ocrBook})};
})();
