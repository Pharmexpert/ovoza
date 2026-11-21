/* ===================== 10.1.4 · ext64: panel (ovoza.cloud/ovoza) bilan doimiy sinxronlik =====================
   1) Sozlamalar ilova fonda boʻlib qaytganda ham yangilanadi (≥30 daq), ikki nusxa (pro/cfg va cfg10) bitta manbadan.
   2) Murojaatga javob: qaytganda (≥15 daq) tekshiriladi — javob boʻlsa darhol xabar.
   3) Paneldagi «Yangiliklar» — endi 🔔 markazida (ext65), alohida oyna ochilmaydi.
   4) Eng kichik versiya (minCode) — eski versiyada yangilash oynasi har safar chiqadi.
   5) Funksiya bayroqlari: window.feat(k); hozircha Google bilan kirish tugmasi va yangiliklar. */
(function(){
const T=s=>{try{return t18(s)}catch(e){return s}};
const Lg=(k,d)=>{try{const v=LS.get(k,null);return v==null?d:v}catch(e){return d}};
const Ls=(k,v)=>{try{LS.set(k,v)}catch(e){}};
const lang=()=>{try{return uiLangNow()}catch(e){return (typeof uiLang!=='undefined'&&uiLang)||'uz'}};
let CFG=Lg('cfg10',{})||{};
window.feat=k=>{const f=(CFG&&CFG.features)||{};return f[k]!==false};
function apply(c){if(!c||typeof c!=='object')return;CFG=Object.assign({},c,{loadedAt:Date.now()});Ls('cfg10',CFG);
  try{if(c.googleClientId&&N.googleClient)N.googleClient(c.googleClientId)}catch(e){}
  gate();minCheck();setTimeout(news,2500)}
/* App.onPro('config') — Java Pro.config natijasi; ext45 ham shu yerdan oladi */
try{const _p=App.onPro;App.onPro=function(k,j){try{if(k==='config'){const o=typeof j==='string'?JSON.parse(j):j;apply(o)}}catch(e){}return _p&&_p.apply(this,arguments)}}catch(e){}
let lastCfg=Date.now(),lastSup=0;
function refresh(force){const now=Date.now();if(!force&&now-lastCfg<30*60e3)return;lastCfg=now;try{if(N.cfgRefresh)N.cfgRefresh()}catch(e){}}
/* 2) murojaat javoblari */
async function sup(force){const now=Date.now();if(!force&&now-lastSup<15*60e3)return;lastSup=now;const o=window.__o49;if(!o||!o.api||Lg('pingOff',false))return;
  let prof={};try{prof=Lg('profile',{})||{}}catch(e){}
  const r=await o.api('/ping',{dev:o.dev(),ver:o.ver(),lang:lang(),ch:o.ch(),app:(o.pid?o.pid():((window.OVZ_PRODUCT&&OVZ_PRODUCT.id)||'ovoza')),mode:Lg('mode','')||prof.mode||'',purposes:(prof.purposes||[]).join(',')});
  if(r&&r.ok&&r.support_unread>0&&Lg('supNote',0)!==r.support_unread){Ls('supNote',r.support_unread);
    try{toast(T('Murojaatingizga javob keldi'),T('Ochish'),()=>{try{o.supOpen()}catch(e){}})}catch(e){}}}
document.addEventListener('visibilitychange',()=>{if(document.hidden)return;refresh(false);sup(false);minCheck()});
/* 3) panel yangiliklari — 10.1.5 dan boshlab faqat 🔔 Bildirishnomalar markazida (ext65); bu yerda oyna ochilmaydi */
function news(){}
/* 4) majburiy yangilanish */
let minShown=0;
function minCheck(){const mc=+(CFG.minCode||0);let code=0;try{code=+N.appCode()||0}catch(e){}
  if(!mc||!code||code>=mc||Date.now()-minShown<10*60e3||window.__askOpen)return;minShown=Date.now();
  askSheet(T('Ilovani yangilang'),T('Bu versiya eskirgan. Toʻgʻri ishlashi uchun Google Play’da yangilang.'),{ok:T('Yangilash'),cancel:T('Keyinroq')})
    .then(y=>{if(y){try{N.openUrl('https://play.google.com/store/apps/details?id='+(N.appPackage?N.appPackage():'uz.ovoza'))}catch(e){}}})}
/* 5) bayroqlar */
function gate(){try{const g=$('onbG');if(g)g.style.display=window.feat('google')?'':'none'}catch(e){}}
new MutationObserver(()=>{if($('onbG')&&!window.feat('google'))gate()}).observe(document.body,{childList:true,subtree:true});
setTimeout(()=>{gate();minCheck();news();sup(true)},15000);
const TR={'Ilovani yangilang':['Обновите приложение','Please update the app'],'Bu versiya eskirgan. Toʻgʻri ishlashi uchun Google Play’da yangilang.':['Эта версия устарела. Обновите её в Google Play для корректной работы.','This version is outdated. Please update it on Google Play.'],
 'Yangilash':['Обновить','Update'],'Keyinroq':['Позже','Later'],'Batafsil':['Подробнее','Details'],'Yaxshi':['Хорошо','OK'],'Yopish':['Закрыть','Close'],'Yangilik':['Новость','News'],
 'Murojaatingizga javob keldi':['Пришёл ответ на ваше обращение','You have a reply to your request'],'Ochish':['Открыть','Open']};
try{for(const k in TR)I18.map.set(k,TR[k])}catch(e){}
window.__o64={apply,refresh,sup,news,minCheck,cfg:()=>CFG};
})();
