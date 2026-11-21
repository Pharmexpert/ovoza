/* ===================== 11.13 · ext122: Reader — bir bosishda tarjima va uyqu taymerini kengaytirish =====================
   Akmal tasdiqlagan takliflar (21.11.2026).
   1) Bir bosishda tarjima: matnli kitobda soʻzga bosilganda kichik oyna (≤ 300 ms, internetsiz): kichik lugʻat (asosiy baza +
      shaxsiy lugʻat), keyin Katta lugʻat (ext90 __o90.lookup / __o90r.revLookup). Shu soʻzga ikkinchi bosish (yoki «Katta lugʻat»)
      — Katta lugʻat ekrani (__o97.bigOpen). «Batafsil» — avvalgi toʻliq soʻz kartasi (ext51: Soʻz daftari, izoh, tarjima modeli).
      PDF sahifasidagi soʻzlar avvalgidek toʻliq karta bilan ochiladi.
   2) Uyqu taymeri (mavjud: ext57 + Java PlaybackService, ext87 tugmasi #krSlp87) kengaytirildi: tugmada qolgan vaqt va
      «bob oxirigacha» holati koʻrinadi (aria-label bilan), faol taymerda oynada «+15 daqiqa» va qolgan vaqt. Toʻxtash — Java da aniq. */
(function(){
const PID=(window.OVZ_PRODUCT&&OVZ_PRODUCT.id)||'ovoza';
const T=s=>{try{return t18(s)}catch(e){return s}};
const S=f=>{try{return f()}catch(e){return null}};
const A=s=>String(s==null?'':s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const $$=id=>document.getElementById(id);
const O34=()=>window.__o34||{},R=()=>O34().R||{},O51=()=>window.__o51||{};
const LN={uz:'UZ',ru:'RU',en:'EN'},TG={uz:['ru','en'],ru:['uz','en'],en:['uz','ru']};
/* ================= 1. bir bosishda tarjima ================= */
const tapOn=()=>S(()=>LS.get('tap122',true))!==false;
function guess(w){const b=(R().b&&R().b.lang)||'';const cyr=/[Ѐ-ӿ]/.test(w);
  if(cyr)return (/[ўқғҳ]/i.test(w)||b==='uz')?'uz':'ru';if(/[ʻʼ]/.test(w))return 'uz';if(b==='en'||b==='uz')return b;
  if(S(()=>lookup(w,'en')))return 'en';return 'uz'}
function quick(w){const lg=guess(w);const wq=lg==='uz'&&/[Ѐ-ӿ]/.test(w)?(S(()=>O51().uzLat(w))||w):w;let lines=[],lem=wq,ap=false,src='';
  let res=null;if(lg==='uz')res=S(()=>O51().uzFn(wq));if(!res)res=S(()=>lookup(wq,lg));
  if(res&&res.a&&res.a[0]){const e=res.a[0];lem=res.lem||wq;ap=!!res.ap;lines=TG[lg].map(k=>[k,e[k]]).filter(x=>x[1]);src='small'}
  if(!lines.length&&lg==='en'){const r=(S(()=>window.__o90.lookup(wq.toLowerCase(),1))||[])[0];
    if(r&&String(r.w).toLowerCase()===wq.toLowerCase()){const uz=(r.uz&&r.uz[0])||r.um||r.ut||'',ru=(r.ru&&r.ru[0])||r.rm||'';lines=[['uz',uz],['ru',ru]].filter(x=>x[1]);lem=r.w;src='big'}}
  if(!lines.length&&lg!=='en'){const row=(S(()=>window.__o90r.revLookup(wq))||[])[0];if(row&&row[0]===0&&row[2]&&row[2].length){lines=[['en',row[2].slice(0,3).join(', ')]];src='big'}}
  return {w,wq,lg,lem,lines,ap,src}}
let P=null;
function closePop(){const d=$$('tp122');if(d)d.remove();P=null}
function bigGo(q){closePop();S(()=>window.__o125&&__o125.count('reader_tap_big'));const o=window.__o97;if(!o||!o.bigOpen){S(()=>O51().cardFor(q.w,q.lg,q.ctx));return}
  o.bigOpen(q.lg==='en'?q.lem:q.wq);if(q.lg==='en'){const r=(S(()=>window.__o90.lookup(String(q.lem).toLowerCase(),1))||[])[0];if(r&&String(r.w).toLowerCase()===String(q.lem).toLowerCase())S(()=>o.word(r.w))}}
function show(hit){const t0=performance.now();const q=quick(hit.w);q.ctx=hit.ctx;closePop();P=q;
  const d=document.createElement('div');d.id='tp122';d.className='tp122';d.setAttribute('role','dialog');d.setAttribute('aria-label',T('Tarjima')+': '+hit.w);
  d.innerHTML='<div class="tph"><b class="noi18n">'+A(q.lem&&q.lem!==hit.w?hit.w+' → '+q.lem:hit.w)+'</b><small class="noi18n">'+LN[q.lg]+'</small>'+
     '<button type="button" class="ib" id="tpSay" aria-label="'+A(T('Tinglash'))+'">'+S(()=>svg('speaker'))+'</button><button type="button" class="ib" id="tpX" aria-label="'+A(T('Yopish'))+'">✕</button></div>'+
   (q.lines.length?'<ul class="tpl">'+q.lines.map(([k,v])=>'<li><i class="noi18n">'+LN[k]+'</i><span class="noi18n">'+A(v)+'</span></li>').join('')+'</ul>'+(q.ap?'<p class="tpn">'+A(T('taxminiy moslik'))+'</p>':'')
     :'<p class="tpn">'+A(T('Kichik lugʻatda topilmadi — «Batafsil» da tarjima qilish mumkin'))+'</p>')+
   '<div class="tpa"><button type="button" class="tb" id="tpMore">'+A(T('Batafsil'))+'</button><button type="button" class="tb pri" id="tpBig">'+S(()=>svg('book'))+'<span>'+A(T('Katta lugʻat'))+'</span></button></div>';
  document.body.appendChild(d);
  /* joylashuv: soʻz ustida (joy boʻlsa), aks holda ostida */
  const rc=hit.rect||{top:innerHeight/2,bottom:innerHeight/2,left:16};const h=d.offsetHeight;let top=rc.top-h-10;if(top<64)top=Math.min(innerHeight-h-8,rc.bottom+10);d.style.top=Math.max(8,top)+'px';
  $$('tpX').onclick=closePop;$$('tpSay').onclick=()=>S(()=>say(q.lem||q.wq,q.lg));
  $$('tpMore').onclick=()=>{closePop();S(()=>O51().cardFor(hit.w,q.lg,hit.ctx))};$$('tpBig').onclick=()=>bigGo(q);
  S(()=>i18Tree(d));d.dataset.ms=String(Math.round(performance.now()-t0));S(()=>window.__o125&&__o125.count('reader_tap'));return d}
function rectOf(hit){try{const r=document.createRange();r.setStart(hit.node,hit.a);r.setEnd(hit.node,hit.b);return r.getBoundingClientRect()}catch(e){return null}}
document.addEventListener('click',e=>{const pop=$$('tp122');if(pop&&pop.contains(e.target))return;
  const kr=$$('kr');if(!kr||!kr.classList.contains('on')||kr.classList.contains('inking')){if(pop)closePop();return}
  const txt=$$('krText');if(!txt||!txt.contains(e.target)||!tapOn()){if(pop)closePop();return}
  const r=R();if(!r.b||r.playing||(window.getSelection&&String(getSelection()).trim())||e.target.closest('img,a,button,.hln,.ocrl')){if(pop)closePop();return}
  const hit=S(()=>O51().wordAtPoint(e.clientX,e.clientY));if(!hit){if(pop)closePop();return}
  e.stopPropagation();e.preventDefault();
  if(P&&pop&&String(P.w).toLowerCase()===String(hit.w).toLowerCase()){bigGo(P);return}   /* ikkinchi bosish — Katta lugʻat */
  hit.rect=rectOf(hit);show(hit)},true);
document.addEventListener('scroll',()=>{if($$('tp122'))closePop()},true);
/* lugʻatni oldindan isitish: kitob ochilganda (birinchi bosish ≤ 300 ms boʻlishi uchun) */
let warm=false;const warmUp=()=>{if(warm)return;warm=true;const f=()=>{S(()=>baseLoad());S(()=>lookup('the','en'));S(()=>lookup('kitob','uz'))};(window.requestIdleCallback||setTimeout)(f,{timeout:1500})};
S(()=>new MutationObserver(()=>{const kr=$$('kr');if(kr&&kr.classList.contains('on'))warmUp();else if($$('tp122'))closePop()}).observe(document.body,{subtree:true,attributes:true,attributeFilter:['class']}));
/* ================= 2. uyqu taymeri ================= */
const eoc=()=>S(()=>window.__o57.sleepLabel())===T('Bob oxirida');
const left=()=>+(S(()=>N.sleepLeft())||0);
function btn(){const b=$$('krSlp87');if(!b)return;const m=Math.ceil(left()/60000),e=eoc();
  const lab=T('Uyqu taymeri')+': '+(e?T('bob oxirida toʻxtaydi'):m>0?m+' '+T('daqiqa qoldi'):T('oʻchiq'));if(b.getAttribute('aria-label')!==lab)b.setAttribute('aria-label',lab);
  b.classList.toggle('on',m>0||e);const has=b.querySelector('.e122');if(e&&!has)b.insertAdjacentHTML('beforeend','<span class="e122" aria-hidden="true">'+A(T('bob'))+'</span>');else if(!e&&has)has.remove()}
setInterval(()=>{const kr=$$('kr');if(kr&&kr.classList.contains('on'))S(btn)},1000);
function wrapSheet(){const o=window.__o57;if(!o||o.__w122)return false;const orig=o.sleepSheet;o.__w122=1;
  o.sleepSheet=function(){const real=pickSheet;const ms=left(),e=eoc();
    pickSheet=function(t,opts,cur,cb){pickSheet=real;let L=opts.slice();
      if(ms>0){L.unshift(['p15','+15 '+T('daqiqa'),T('Hozirgi taymerga qoʻshish')])}
      const m=Math.ceil(ms/60000);const title=t+(ms>0?' · '+m+' '+T('daqiqa qoldi'):e?' · '+T('bob oxirida'):'');
      const cur2=e?'eoc':(L.find(x=>+x[0]===m)||[])[0]||null;
      return real.call(this,title,L,cur2,k=>{if(k==='p15'){S(()=>N.sleepTimer(m+15));toast('⏲ '+(m+15)+' '+T('daqiqadan keyin toʻxtaydi'));S(btn);return}cb(k);setTimeout(()=>S(btn),50)})};
    try{return orig.apply(this,arguments)}finally{pickSheet=real}};return true}
if(!wrapSheet()){let n=0;const it=setInterval(()=>{if(wrapSheet()||++n>30)clearInterval(it)},200)}
/* «Orqaga» — tarjima oynasi */
S(()=>{if(typeof App2!=='undefined'&&typeof App2.back==='function'){const _b=App2.back;App2.back=function(){if($$('tp122')){closePop();return true}return _b.apply(this,arguments)}}});
const TR={'Tarjima':['Перевод','Translation'],'Tinglash':['Прослушать','Listen'],'Yopish':['Закрыть','Close'],'taxminiy moslik':['приблизительное совпадение','approximate match'],
 'Kichik lugʻatda topilmadi — «Batafsil» da tarjima qilish mumkin':['Нет в малом словаре — перевести можно в «Подробнее»','Not in the small dictionary — translate it under “More”'],
 'Batafsil':['Подробнее','More'],'Katta lugʻat':['Большой словарь','Big dictionary'],'Uyqu taymeri':['Таймер сна','Sleep timer'],'bob oxirida toʻxtaydi':['остановится в конце главы','stops at end of chapter'],
 'daqiqa qoldi':['мин осталось','min left'],'oʻchiq':['выключен','off'],'bob':['глава','ch.'],'daqiqa':['мин','min'],'Hozirgi taymerga qoʻshish':['Добавить к текущему таймеру','Add to the current timer'],
 'bob oxirida':['в конце главы','at end of chapter'],'daqiqadan keyin toʻxtaydi':['мин — затем остановка','min — then stops']};
try{for(const k in TR)if(!I18.map.has(k))I18.map.set(k,TR[k])}catch(e){}
window.__o122={quick,show,closePop,bigGo,btn,wrapSheet};
})();
