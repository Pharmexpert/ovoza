/* ext69 (10.2.1): «Xatoni belgilash» — diktovkadan soʻng foydalanuvchi tuzatgan matnni (asl tanilgan matn bilan juftlikda)
   rozilik bilan Ovoza serveriga yuborish (/api/stt_fix). Ovoz yozuvi yuborilmaydi. Juftliklar nutqni tanish va tinish belgilari
   modellarini yaxshilash uchun ishlatiladi. Yuborish faqat foydalanuvchi bosganda. */
(function(){
const T=s=>{try{return t18(s)}catch(e){return s}};
const RAW=[];  // joriy diktovkadagi asl (qayta ishlanmagan) natijalar: {lang, raw, out}
try{const A=window.App,_r=A.onResult;A.onResult=function(j){let raw='';try{raw=JSON.parse(j).text||''}catch(e){}
  const r=_r.apply(this,arguments);if(raw){RAW.push({lang:(typeof recLang!=='undefined'?recLang:''),raw});if(RAW.length>200)RAW.shift()}return r}}catch(e){}
function O(){return window.__o49||{}}
async function send(){
  const o=O();if(!o.api){toast(T('Server bilan aloqa yoʻq'));return}
  const fixed=String((document.getElementById('text')||{}).value||'').trim();
  if(!RAW.length){toast(T('Avval diktovka qiling, keyin matnni tuzating va yuboring'));return}
  if(fixed.length<3){toast(T('Matn boʻsh'));return}
  const lang=RAW[RAW.length-1].lang||'uz';
  const raw=RAW.filter(x=>x.lang===lang).map(x=>x.raw).join(' ');
  const r=await o.api('/stt_fix',{dev:o.dev(),lang,raw:raw.slice(-6000),fixed:fixed.slice(-6000),ver:o.ver&&o.ver(),eng:(typeof engine!=='undefined'?engine:'')});
  if(r&&r.ok){RAW.length=0;toast(T('Rahmat! Tuzatishingiz yuborildi — nutqni tanish yaxshilanishiga yordam beradi'))}
  else toast(T('Yuborib boʻlmadi')+(r&&r.err==='rate'?': '+T('bugun juda koʻp yuborildi'):''))}
function ask(){
  pickSheet(T('Xatoni belgilash'),[
    ['send','📤 '+T('Tuzatilgan matnni yuborish'),T('Asl tanilgan matn va siz tuzatgan matn Ovoza serveriga yuboriladi. Ovoz yozuvi yuborilmaydi. Faqat nutqni tanishni yaxshilash uchun ishlatiladi.')],
    ['no',T('Bekor qilish'),'']],null,k=>{if(k==='send')send()})}
function inject(){const p=document.getElementById('punct');if(!p||document.getElementById('sttFix'))return;
  const b=document.createElement('button');b.className='fb';b.id='sttFix';b.innerHTML='<span>'+T('Xatoni belgilash')+'</span>';
  b.title=T('Tuzatilgan matnni yuborish');p.after(b);b.onclick=ask}
inject();setTimeout(inject,800);
const T69={'Xatoni belgilash':['Отметить ошибку','Report a mistake'],'Tuzatilgan matnni yuborish':['Отправить исправленный текст','Send the corrected text'],
  'Asl tanilgan matn va siz tuzatgan matn Ovoza serveriga yuboriladi. Ovoz yozuvi yuborilmaydi. Faqat nutqni tanishni yaxshilash uchun ishlatiladi.':['Распознанный текст и ваш исправленный текст будут отправлены на сервер Ovoza. Аудиозапись не отправляется. Используется только для улучшения распознавания речи.','The recognized text and your corrected text are sent to the Ovoza server. No audio is sent. Used only to improve speech recognition.'],
  'Bekor qilish':['Отмена','Cancel'],'Avval diktovka qiling, keyin matnni tuzating va yuboring':['Сначала надиктуйте, затем исправьте текст и отправьте','Dictate first, then correct the text and send it'],
  'Matn boʻsh':['Текст пуст','The text is empty'],'Rahmat! Tuzatishingiz yuborildi — nutqni tanish yaxshilanishiga yordam beradi':['Спасибо! Исправление отправлено — это поможет улучшить распознавание','Thank you! Your correction was sent — it helps improve recognition'],
  'Yuborib boʻlmadi':['Не удалось отправить','Could not send'],'bugun juda koʻp yuborildi':['сегодня отправлено слишком много','too many sent today']};
try{for(const k in T69)I18.map.set(k,T69[k])}catch(e){}
window.__o69={send,ask,RAW};
})();
