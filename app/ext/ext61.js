/* ===================== 10.1.3 · ext61: oʻzbekcha oflayn ovozning yangi versiyasini taklif qilish (yuklab olganlarga) ===================== */
(function(){
const T=s=>{try{return t18(s)}catch(e){return s}};
const get=(k,d)=>{try{const v=LS.get(k,null);return v==null?d:v}catch(e){return d}};
const put=(k,v)=>{try{LS.set(k,v)}catch(e){}};
let upd=false,mb=29,asked=false,checked=0;
const onbOn=()=>{const o=$('onb');return !!(o&&o.classList.contains('on'))};
function check(){if(!N.uzUpdCheck||!navigator.onLine)return;const now=Date.now();if(now-checked<6*3600e3)return;checked=now;try{N.uzUpdCheck()}catch(e){}}
function start(){upd=false;asked=true;if(!N.uzDownload)return;try{N.uzDownload()}catch(e){return}toast(T('Oʻzbekcha ovoz yangilanmoqda')+' (≈'+mb+' MB)…')}
async function offer(force){if(!upd||(!force&&asked))return;
  if(!force&&(onbOn()||window.__askOpen||+get('uzUpdLater',0)>Date.now())){if(onbOn())setTimeout(()=>offer(false),20000);return}
  asked=true;
  const y=await askSheet(T('Oʻzbekcha ovoz yangilandi'),
    T('Yangi versiyada ovoz tiniqroq, soʻzlar aniqroq talaffuz qilinadi.')+'\n\n'+T('Hajmi')+' ≈'+mb+' MB, '+T('bir marta yuklanadi (Wi-Fi tavsiya etiladi). Yuklanib boʻlguncha hozirgi ovoz ishlab turadi.'),
    {ok:T('Yangilash'),cancel:T('Keyinroq')});
  if(y)start();else put('uzUpdLater',Date.now()+3*864e5)}
window.App=window.App||{};
App.onUzUpd=function(v,m){upd=v==='1';mb=Math.max(1,+m||29);if(upd)setTimeout(()=>offer(false),1500);try{uzRow()}catch(e){}};
try{const _d=App.onUzDl;App.onUzDl=function(st){if(st==='done')upd=false;if(st==='err')checked=0;return _d&&_d.apply(this,arguments)}}catch(e){}
/* Sozlamalardagi holat matni va oʻzbekcha ovoz oynasi: yangilanish boʻlsa — avval shuni taklif qiladi */
try{const _us=uzStatus;uzStatus=function(){return upd?T('Yangi versiya bor')+' · ≈'+mb+' MB':_us()}}catch(e){}
try{const _uS=uzSheet;uzSheet=function(){if(upd){offer(true);return}return _uS()}}catch(e){}
setTimeout(check,9000);window.addEventListener('online',()=>setTimeout(check,3000));
document.addEventListener('visibilitychange',()=>{if(!document.hidden)check()});
const TR={'Oʻzbekcha ovoz yangilandi':['Узбекский голос обновлён','Uzbek voice updated'],
 'Yangi versiyada ovoz tiniqroq, soʻzlar aniqroq talaffuz qilinadi.':['В новой версии голос чище, слова произносятся точнее.','The new version sounds clearer and pronounces words more accurately.'],
 'Hajmi':['Размер','Size'],'bir marta yuklanadi (Wi-Fi tavsiya etiladi). Yuklanib boʻlguncha hozirgi ovoz ishlab turadi.':['загружается один раз (лучше по Wi-Fi). До окончания загрузки работает текущий голос.','downloaded once (Wi-Fi recommended). The current voice keeps working until it finishes.'],
 'Yangilash':['Обновить','Update'],'Keyinroq':['Позже','Later'],'Yangi versiya bor':['Есть новая версия','Update available'],'Oʻzbekcha ovoz yangilanmoqda':['Узбекский голос обновляется','Updating the Uzbek voice']};
try{for(const k in TR)I18.map.set(k,TR[k])}catch(e){}
window.__o61={offer,check,state:()=>({upd,mb,asked})};
})();
