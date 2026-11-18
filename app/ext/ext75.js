/* 10.4 · ext75: Ovoza ilovalar oilasi — mahsulot qobigʻi.
   Bitta kod bazasidan bir nechta ilova (products/<id>.json → window.OVZ_PRODUCT, ext/build.py qoʻshadi):
   1) pastki panel (TABS) va ildiz boʻlimlar — base kodda OVZ_PRODUCT.tabs dan olinadi (build.py patchi);
   2) bosh ekran plitkalari (HUB) — faqat mahsulotga tegishlilari qoladi;
   3) ishga tushganda mahsulotning boshlangʻich boʻlimi ochiladi (onboarding tugagach ham);
   4) Profil → «Ovoza oilasi»: oiladagi boshqa ilovalar va Play havolalari (kompleks Ovozada ham).
   Kompleks Ovoza (id=ovoza) uchun 1–3 hech narsani oʻzgartirmaydi. */
(function(){
const T=s=>{try{return t18(s)}catch(e){return s}};
const safe=f=>{try{return f()}catch(e){return null}};
const P=window.OVZ_PRODUCT||{id:'ovoza',package:'uz.ovoza',label:'Ovoza'};
const ME=P.id||'ovoza';
document.documentElement.dataset.product=ME;
/* Google bilan kirish har bir paket (va imzo) uchun Google Cloud'da alohida OAuth mijozini talab qiladi —
   sozlanmaguncha oila ilovalarida tugma yashiriladi (products/<id>.json: googleSignIn:true bilan yoqiladi) */
if(ME!=='ovoza'&&P.googleSignIn!==true)document.documentElement.classList.add('nog75');
const FAMILY=[
 {id:'ovoza',pkg:'uz.ovoza',name:'Ovoza',ic:'🎙️',d:'Yozish, oʻqish va oʻrganish — hammasi bitta joyda'},
 {id:'reader',pkg:'uz.ovoza.reader',name:'Ovoza Reader',ic:'📚',d:'Kitob va hujjatlarni oʻzbekcha ovoz bilan tinglash'},
 {id:'english',pkg:'uz.ovoza.english',name:'Ovoza English',ic:'🇬🇧',d:'Ingliz tili kuniga 10 daqiqada'},
 {id:'diary',pkg:'uz.ovoza.diary',name:'Ovoza Diary',ic:'📔',d:'Kundalikni gapirib yozish'}];
const play=pkg=>'https://play.google.com/store/apps/details?id='+pkg;
/* 2) bosh ekran plitkalari */
function hubFilter(){if(!Array.isArray(P.hub)||typeof HUB==='undefined')return;const keep=new Set(P.hub);
  for(let i=HUB.length-1;i>=0;i--)if(!keep.has(HUB[i][1]))HUB.splice(i,1)}
/* 3) boshlangʻich boʻlim */
let started=false;
function goStart(){if(started||!P.start)return;const onb=$('onb');if(onb&&onb.classList.contains('on'))return;started=true;
  safe(()=>{if(P.start==='qd'&&window.__o37&&window.__o37.qdOpen){navTo('qd');window.__o37.qdOpen()}else navTo(P.start)});
  /* 11.8: Diary — ochilishi bilan yozish ekrani (mikrofon) tayyor turadi */
  if(P.start==='main'){const z=()=>safe(()=>{document.querySelectorAll('section.on').forEach(x=>scr(x.id,false))});z();setTimeout(z,400)}}
/* maqsadlar: onboarding oldindan mahsulotga mos tanlansin */
function purposes(){if(!Array.isArray(P.purposes))return;safe(()=>{const p=LS.get('profile',{})||{};if(!p.purposes||!p.purposes.length){p.purposes=P.purposes.slice();LS.set('profile',p);try{prof.purposes=p.purposes}catch(e){}}})}
/* 4) Ovoza oilasi */
function familySheet(){const others=FAMILY.filter(f=>f.id!==ME);
  if(typeof pickSheet!=='function'){safe(()=>N.openUrl(play(others[0].pkg)));return}
  pickSheet(T('Ovoza oilasi'),others.map(f=>[f.id,f.ic+' '+f.name,T(f.d)]),null,id=>{const f=FAMILY.find(x=>x.id===id);if(f)safe(()=>N.openUrl(play(f.pkg)))})}
try{const _pr=pfRender;pfRender=function(){const r=_pr.apply(this,arguments);
  try{const B=$('pfBody');if(B&&!$('pfFam75')){const b=document.createElement('button');b.className='pfqr';b.id='pfFam75';b.dataset.q='family';
    b.innerHTML='<span aria-hidden="true">🧩</span><span><b>'+T('Ovoza oilasi')+'</b><small>'+(ME==='ovoza'?T('Reader, English, Diary — yengil ilovalar'):FAMILY.filter(f=>f.id!==ME).map(f=>f.name).join(', '))+'</small></span>';
    b.onclick=familySheet;const help=B.querySelector('[data-q="help"]');if(help)help.insertAdjacentElement('beforebegin',b);else B.appendChild(b)}}catch(e){}
  return r}}catch(e){}
/* tab ikonalari: panel index.base.html oxirida quriladi — u paytda baʼzi ikonalar (notes, library...) hali yoʻq;
   ext75 ikona modullaridan keyin ishga tushadi, shuning uchun panel ikonalarini qayta chizamiz */
function tabIcons(){const bar=document.getElementById('tabbar');if(!bar||!Array.isArray(P.tabs))return false;let done=true;
  P.tabs.forEach(([t,ic])=>{const b=bar.querySelector('button[data-t="'+t+'"] .tbi');if(b){const h=svg(ic);if(b.innerHTML!==h)b.innerHTML=h}else done=false});return done}
if(ME!=='ovoza'){hubFilter();purposes();safe(tabIcons);
  /* yangi ilovada toʻliq Ovoza'ning «Nima yangi?» tarixi koʻrsatilmaydi */
  safe(()=>LS.set('newsSeen',window.__o44.NEWS[0][0]));
  let n=0;const it=setInterval(()=>{if(safe(tabIcons)||++n>40)clearInterval(it)},80);
  setTimeout(goStart,450);
  const mo=new MutationObserver(()=>{if(!started)goStart();else mo.disconnect()});
  safe(()=>mo.observe(document.body,{subtree:true,attributes:true,attributeFilter:['class']}))}
const TR={'Ovoza oilasi':['Семейство Ovoza','Ovoza family'],'Reader, English, Diary — yengil ilovalar':['Reader, English, Diary — лёгкие приложения','Reader, English, Diary — lightweight apps'],
 'Yozish, oʻqish va oʻrganish — hammasi bitta joyda':['Писать, читать и учиться — всё в одном','Write, read and learn — all in one place'],
 'Kitob va hujjatlarni oʻzbekcha ovoz bilan tinglash':['Слушать книги и документы на узбекском','Listen to books and documents in Uzbek'],
 'Ingliz tili kuniga 10 daqiqada':['Английский за 10 минут в день','English in 10 minutes a day'],'Kundalikni gapirib yozish':['Дневник голосом','Keep a diary by voice'],
 'Kundalik':['Дневник','Diary'],'Yozish':['Запись','Write']};
try{for(const k in TR)I18.map.set(k,TR[k])}catch(e){}
window.__o75={P,FAMILY,familySheet,goStart,tabIcons,product:ME,nav:t=>navTo(t),hub:()=>typeof HUB!=='undefined'?HUB.map(h=>h[1]):null};
})();
