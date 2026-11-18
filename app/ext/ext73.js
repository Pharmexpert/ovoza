/* 10.3: «Ovoza ayol ovozi» / «Ovoza erkak ovozi» — tijorat ruxsatli oflayn ovozlar.
   Premium MP3 (audiokitob, hujjatdan audio) faqat tijorat ruxsatli ovoz bilan yaratiladi:
   joriy oflayn ovoz Ovozxat UZ v2 yoki MMS (notijorat litsenziya) boʻlsa — yuklab olingan ayol/erkak ovoziga oʻtiladi,
   yuklanmagan boʻlsa — yuklab olish taklif qilinadi. Server roʻyxatida yangi ovozlar hali boʻlmasa — oʻzgarishsiz ishlaydi. */
(function(){
const T=s=>{try{return t18(s)}catch(e){return s}};
const VOICES=['fem','male'];
const listed=v=>{try{return !!(N.uzVoiceInfo&&+N.uzVoiceInfo(v))}catch(e){return false}};
const ready=v=>{try{return !!(N.uzVoiceReady&&N.uzVoiceReady(v))}catch(e){return false}};
const engine=()=>{try{return N.uzEngine?N.uzEngine():''}catch(e){return ''}};
function commercial(){const e=engine();return e==='fem'||e==='male'||e==='base'}
/** true — davom etish mumkin; false — foydalanuvchiga ovoz yuklash taklif qilindi. */
function ensure(){
  try{const P=window.__pro;if(P&&P.payOn()&&!P.isPro())return true}catch(e){}  // toʻlov oynasi avval chiqadi
  if(!N.uzVoiceDownload||commercial())return true;
  const av=VOICES.filter(listed);if(!av.length)return true;
  const r=av.find(ready);
  if(r){N.setUzOfflineModel(r);toast(T('Audio uchun tijorat ruxsatli ovoz yoqildi')+': '+T(r==='fem'?'Ovoza ayol ovozi':'Ovoza erkak ovozi'));return true}
  try{pickSheet(T('Audio uchun ovoz'),av.map(v=>[v,T(v==='fem'?'Ovoza ayol ovozi':'Ovoza erkak ovozi'),'≈'+Math.round(+N.uzVoiceInfo(v)/1048576)+' MB · '+T('bir marta yuklab olinadi, keyin internetsiz ishlaydi')]),null,k=>{N.uzVoiceDownload(k);toast(T(k==='fem'?'Ovoza ayol ovozi':'Ovoza erkak ovozi')+': '+T('yuklanmoqda')+'… '+T('tugagach, qayta bosing'))})}catch(e){return true}
  return false;
}
function wrap(){
  try{if(typeof docPick==='function'&&!docPick.__v73){const d=docPick;docPick=function(){if(!ensure())return;return d.apply(this,arguments)};docPick.__v73=1}}catch(e){}
}
wrap();setTimeout(wrap,400);
const TR={'Audio uchun tijorat ruxsatli ovoz yoqildi':['Для аудио включён голос с коммерческой лицензией','Commercially licensed voice enabled for audio'],
 'Audio uchun ovoz':['Голос для аудио','Voice for audio'],
 'bir marta yuklab olinadi, keyin internetsiz ishlaydi':['загружается один раз, потом работает без интернета','downloaded once, then works offline'],
 'tugagach, qayta bosing':['после загрузки нажмите ещё раз','tap again when done']};
try{for(const k in TR)I18.map.set(k,TR[k])}catch(e){}
window.__v73={ensure,commercial};
})();
