/* ===================== v8.5 · ext32: xotirani tejash va ovoz yoʻqligi haqida aniq yoʻl-yoʻriq ===================== */
(function(){
/* 1) Yopilgan «Lugʻat» (~4 700 element) va soʻz oynasi (~3 800 element) roʻyxatlari bir muddatdan keyin xotiradan boʻshatiladi.
      Ekran qayta ochilganda roʻyxat boʻsh boʻlsa — qayta chiziladi (orqaga qaytish buzilmaydi). */
const FREE=[['exs','exList',15000,()=>{if(exStack.length)exRender()}],['lib','libList',45000,()=>libRender()]];
window.__free={};
FREE.forEach(([sid,lid,ms,re])=>{const s=$(sid);if(!s)return;let t=null,cleared=false;
  const f=window.__free[sid]={clear(){const l=$(lid);if(l&&l.childElementCount){l.textContent='';cleared=true}},get cleared(){return cleared}};
  new MutationObserver(()=>{const on=s.classList.contains('on');
    if(!on){if(!t)t=setTimeout(()=>{t=null;if(!s.classList.contains('on'))f.clear()},ms)}
    else{if(t){clearTimeout(t);t=null}if(cleared){cleared=false;const l=$(lid);if(l&&!l.childElementCount){try{re()}catch(e){}}}}
  }).observe(s,{attributes:true,attributeFilter:['class']})});
/* 2) Telefonda kerakli til ovozi yoki ovozli oʻqish xizmati yoʻq — xabar ichida «Sozlash» tugmasi TTS sozlamalarini ochadi */
const LN={uz:'oʻzbek',ru:'rus',en:'ingliz'};
const go=()=>{try{if(N.openTtsSettings)N.openTtsSettings();else toast('Bu funksiya ilovaning yangi versiyasida ishlaydi')}catch(e){}};
setTimeout(()=>{const o=App.onTts;App.onTts=function(s,m){
  if(s==='nolang'&&m!=='uz'){toast('Telefonda '+(LN[m]||'')+' tili ovozi oʻrnatilmagan','Sozlash',go);return}
  if(s==='error'&&/xizmati topilmadi/.test(m||'')){toast(m,'Sozlash',go);return}
  return o&&o.apply(this,arguments)}},60);
const T={'Sozlash':['Настроить','Settings'],'Telefonda ovozli oʻqish xizmati topilmadi':['На телефоне не найдена служба синтеза речи','No text-to-speech service found on the phone'],'Sozlamalarni ochib boʻlmadi':['Не удалось открыть настройки','Could not open settings']};
for(const k in T)I18.map.set(k,T[k]);
I18PRE.ru.push([/Telefonda (oʻzbek|rus|ingliz) tili ovozi oʻrnatilmagan/g,(a,l)=>'На телефоне не установлен голос: '+({'oʻzbek':'узбекский','rus':'русский','ingliz':'английский'})[l]]);
I18PRE.en.push([/Telefonda (oʻzbek|rus|ingliz) tili ovozi oʻrnatilmagan/g,(a,l)=>'No '+({'oʻzbek':'Uzbek','rus':'Russian','ingliz':'English'})[l]+' voice is installed on the phone']);
})();
