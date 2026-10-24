/* ext71 (10.2.2): «Aniqlashtirish» — oxirgi diktovka yozuvini (rozilik bilan) Ovoza serveriga yuborib, aniqroq model (BuzzASR,
   Whisper-large-v3 asosida) bilan qayta tanitish. Bepul navbat: 1 daqiqa yozuv ≈ 1–3 daqiqada. Audio qayta ishlangach serverda oʻchiriladi.
   Faqat oʻzbekcha. Natija: «Butun matnni almashtirish» yoki «Nusxa olish». */
(function(){
const T=s=>{try{return t18(s)}catch(e){return s}};
let LAST=null,busy=false;
function hook(){try{const A=window.App,_s=A.onAuSaved;if(_s&&_s.__o71)return;const f=function(id,src){if(src==='dict')LAST={id,lang:(typeof recLang!=='undefined'?recLang:'uz'),at:Date.now()};return _s&&_s.apply(this,arguments)};f.__o71=1;A.onAuSaved=f}catch(e){}}
hook();setTimeout(hook,0);setTimeout(hook,1500);  /* App2 (Object.assign) ext fayllaridan keyin ishlaydi */
function O(){return window.__o49||{}}
function start(){
  if(busy){toast(T('Aniqlashtirish davom etmoqda…'));return}
  if(!N.sttRefine){toast(T('Ilovani yangilang'));return}
  if(!LAST){toast(T('Avval diktovka qiling (diktovka yozuvi saqlanishi yoqilgan boʻlishi kerak)'));return}
  if(LAST.lang!=='uz'){toast(T('Hozircha faqat oʻzbekcha diktovka uchun'));return}
  pickSheet(T('Aniqlashtirish'),[
    ['go','✨ '+T('Serverda aniqroq qayta tanish'),T('Oxirgi diktovka yozuvi Ovoza serveriga yuboriladi va kuchliroq model bilan qayta taniladi. Bepul navbat: 1 daqiqa yozuv ≈ 1–3 daqiqa. Yozuv tanilgach serverdan oʻchiriladi.')],
    ['no',T('Bekor qilish'),'']],null,k=>{if(k!=='go')return;busy=true;N.sttRefine(LAST.id,O().dev?O().dev():'',LAST.lang);toast(T('Yuborildi — navbatda'))})}
App.onRefine=function(st,p){
  if(st==='queued'||st==='run'){const b=document.getElementById('sttRef');if(b)b.classList.add('on');
    if(st==='run')toast(T('Qayta tanilmoqda…'));else if(+p>1)toast(T('Navbatda')+': '+p);return}
  busy=false;const b=document.getElementById('sttRef');if(b)b.classList.remove('on');
  if(st==='err'){toast(T('Aniqlashtirib boʻlmadi')+': '+({busy:T('server band, birozdan keyin urinib koʻring'),rate:T('bugungi chegara tugadi'),long:T('yozuv juda uzun (12 daqiqagacha)')}[p]||p));return}
  if(st==='done'){let t=String(p||'').trim();if(!t){toast(T('Matn topilmadi'));return}
    try{if(window.__uzPost)t=window.__uzPost.post(t,{itn:LS.get('itn',true),punct:LS.get('punct',true)})}catch(e){}
    const short=t.length>400?t.slice(0,400)+'…':t;
    pickSheet(T('Aniqlashtirilgan matn'),[['rep','✅ '+T('Butun matnni almashtirish'),short],['copy','📋 '+T('Nusxa olish'),''],['no',T('Bekor qilish'),'']],null,k=>{
      if(k==='rep'){const tx=document.getElementById('text');if(tx){tx.value=t;try{texts[cur]=t;store();label()}catch(e){}toast(T('Matn almashtirildi'))}}
      else if(k==='copy'){try{N.copy(t);toast(T('Nusxa olindi'))}catch(e){}}})}};
function inject(){if(!ON)return;const p=document.getElementById('sttFix')||document.getElementById('punct');if(!p||document.getElementById('sttRef'))return;
  const b=document.createElement('button');b.className='fb';b.id='sttRef';b.innerHTML='<span>'+T('Aniqlashtirish')+'</span>';p.after(b);b.onclick=start}
/* Tugma faqat server «yoqilgan» deb javob bersa koʻrinadi (tezroq server ulangach APK siz yoqiladi) */
let ON=false;async function gate(){try{const r=await (O().api?O().api('/stt_refine_on'):null);ON=!!(r&&r.on)}catch(e){ON=false}
  if(ON){inject();setTimeout(inject,900)}else{const b=document.getElementById('sttRef');if(b)b.remove()}}
setTimeout(gate,1200);
const M={'Aniqlashtirish':['Уточнить','Refine'],'Aniqlashtirish davom etmoqda…':['Уточнение выполняется…','Refining in progress…'],'Ilovani yangilang':['Обновите приложение','Please update the app'],
 'Avval diktovka qiling (diktovka yozuvi saqlanishi yoqilgan boʻlishi kerak)':['Сначала надиктуйте (сохранение записи диктовки должно быть включено)','Dictate first (saving dictation recordings must be on)'],
 'Hozircha faqat oʻzbekcha diktovka uchun':['Пока только для узбекской диктовки','Uzbek dictation only for now'],'Serverda aniqroq qayta tanish':['Точнее распознать на сервере','Re-recognize more accurately on the server'],
 'Oxirgi diktovka yozuvi Ovoza serveriga yuboriladi va kuchliroq model bilan qayta taniladi. Bepul navbat: 1 daqiqa yozuv ≈ 1–3 daqiqa. Yozuv tanilgach serverdan oʻchiriladi.':['Последняя запись диктовки отправляется на сервер Ovoza и распознаётся более точной моделью. Бесплатная очередь: 1 минута записи ≈ 1–3 минуты. После распознавания запись удаляется с сервера.','Your last dictation recording is sent to the Ovoza server and re-recognized with a stronger model. Free queue: 1 minute of audio ≈ 1–3 minutes. The recording is deleted from the server after processing.'],
 'Bekor qilish':['Отмена','Cancel'],'Yuborildi — navbatda':['Отправлено — в очереди','Sent — queued'],'Qayta tanilmoqda…':['Распознаётся…','Recognizing…'],'Navbatda':['В очереди','Queued'],
 'Aniqlashtirib boʻlmadi':['Не удалось уточнить','Could not refine'],'server band, birozdan keyin urinib koʻring':['сервер занят, попробуйте позже','server busy, try again later'],'bugungi chegara tugadi':['дневной лимит исчерпан','daily limit reached'],
 'yozuv juda uzun (12 daqiqagacha)':['запись слишком длинная (до 12 минут)','recording too long (up to 12 minutes)'],'Matn topilmadi':['Текст не найден','No text found'],'Aniqlashtirilgan matn':['Уточнённый текст','Refined text'],
 'Butun matnni almashtirish':['Заменить весь текст','Replace the whole text'],'Nusxa olish':['Копировать','Copy'],'Matn almashtirildi':['Текст заменён','Text replaced'],'Nusxa olindi':['Скопировано','Copied']};
try{for(const k in M)I18.map.set(k,M[k])}catch(e){}
window.__o71={start,gate,last:()=>LAST,on:()=>ON};
})();
