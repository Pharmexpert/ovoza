/* ===================== 11.9 · ext93: diktovka — tugallanmagan nutqni har 10 soniyada saqlash =====================
   Tanilgan gaplar (natija) va qoʻlda yozilgan matn allaqachon darhol saqlanadi (texts → LS). Bu modul qolgan boʻshliqni yopadi:
   uzun, toʻxtovsiz gapirilganda tanuvchi hali «yakuniy» natija bermagan qism (#live) ham har 10 soniyada LS 'dictLive' ga yoziladi.
   Ilova yopilib qolsa yoki telefon oʻchsa — keyingi ochilishda shu qism matn oxiriga qaytariladi va xabar chiqadi. */
(function(){
const T=s=>{try{return t18(s)}catch(e){return s}};
const safe=f=>{try{return f()}catch(e){return null}};
function snap(){if(state!=='listening'&&state!=='starting'){return}
  const p=(live&&live.textContent||'').trim();const prev=LS.get('dictLive',null);
  if(!p){return}if(prev&&prev.t===p)return;LS.set('dictLive',{l:recLang,t:p,ts:Date.now()})}
setInterval(()=>safe(snap),10000);
/* yakuniy natija kelsa yoki yozish toʻxtasa — saqlangan qism endi kerak emas */
function clear(){try{localStorage.removeItem('dictLive')}catch(e){}}
setTimeout(()=>{const A=window.App;if(!A)return;
  const r=A.onResult,st=A.onState;
  A.onResult=function(){const x=r?r.apply(this,arguments):null;clear();return x};
  A.onState=function(s){const x=st?st.apply(this,arguments):null;if(s==='idle'||s==='error')setTimeout(()=>{if(state==='idle')clear()},1500);return x}},0);
/* ochilishda tiklash */
setTimeout(()=>safe(()=>{const d=LS.get('dictLive',null);if(!d||!d.t)return;clear();
  const l=d.l||cur,old=(texts[l]||'').trim();if(old.endsWith(d.t))return;
  const t=(typeof fmt==='function'?(()=>{const keep=recLang;recLang=l;try{return fmt(d.t)}finally{recLang=keep}})():d.t)||d.t;
  texts[l]=old?old+(/\n$/.test(old)?'':' ')+t:t;store();if(l===cur){text.value=texts[l];try{label()}catch(e){}}
  toast(T('Tugallanmagan diktovka tiklandi'))}),1200);
const TR={'Tugallanmagan diktovka tiklandi':['Восстановлен незавершённый текст диктовки','Unfinished dictation was restored']};
try{for(const k in TR)I18.map.set(k,TR[k])}catch(e){}
window.__o93={snap,clear};
})();
