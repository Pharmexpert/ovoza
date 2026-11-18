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
/* 11.9: «Audiolar» pleyeri — gapga bosilsa oʻsha joy ijro etiladi (avvaldan); endi ✎ bilan eshitib turib tuzatish mumkin */
try{const _ap=apOpen;apOpen=function(id){const r=_ap.apply(this,arguments);safe(()=>{if(!N.auEditSeg)return;const segs=(AU.meta&&AU.meta.segments)||[];
  $('apTx').querySelectorAll('.seg2').forEach(d=>{if(d.querySelector('.segEd'))return;const i=+d.dataset.i;const b=document.createElement('button');b.className='ib segEd';b.type='button';
    b.setAttribute('aria-label',T('Gapni tuzatish'));b.innerHTML=svg('pen');b.onclick=e=>{e.stopPropagation();const s=segs[i];if(!s)return;try{N.auSeek(s.t0);N.auPlay()}catch(x){}
      const pr=askInput(T('Gapni tuzatish'),s.text||'');const ai=$('askIn');if(ai)ai.maxLength=4000; /* uzun gap 120 belgidan oshishi mumkin */
      pr.then(t=>{if(t==null)return;t=String(t).trim();if(!t||t===s.text)return;
        if(N.auEditSeg(AU.cur,i,t)){s.text=t;AU.meta.text=segs.map(x=>x.text).join(' ');const sm=d.querySelector('small');d.textContent='';if(sm)d.appendChild(sm);d.appendChild(document.createTextNode(t));d.appendChild(b);toast(T('Tuzatish saqlandi'))}
        else toast(T('Saqlab boʻlmadi'))})};d.appendChild(b)})});return r}}catch(e){}
const TR={'Tugallanmagan diktovka tiklandi':['Восстановлен незавершённый текст диктовки','Unfinished dictation was restored'],'Gapni tuzatish':['Исправить предложение','Correct the sentence'],'Tuzatish saqlandi':['Исправление сохранено','Correction saved'],'Saqlab boʻlmadi':['Не удалось сохранить','Could not save']};
try{for(const k in TR)I18.map.set(k,TR[k])}catch(e){}
/* 11.9: vidjet va tezkor sozlamalar tugmasi (screen=rec) — yozish ekrani ochiladi va mikrofon yoqiladi */
function rec(){safe(()=>{document.querySelectorAll('section.on').forEach(x=>scr(x.id,false));navTo('main')});
  setTimeout(()=>safe(()=>{if(state==='idle'||state==='error')$('mic').click()}),700)}
setTimeout(()=>{if(window.__st0==='rec')rec();const A=window.App;if(!A)return;const o=A.onOpen;A.onOpen=function(sc){if(sc==='rec'){rec();return}return o&&o.apply(this,arguments)}},600);
window.__o93={snap,clear,ap:id=>apOpen(id),rec};
})();
