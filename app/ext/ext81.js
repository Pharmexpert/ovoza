/* 10.5 · ext81: S1 «Jonli suhbat tarjimoni» (31.10.2026, Akmal tasdiqlagan super taklif).
   Telefon stolda turadi: ekranning pastki yarmi — sizniki (masalan, oʻzbekcha), yuqori yarmi 180° burilgan — suhbatdoshniki
   (ruscha yoki inglizcha). Har kim oʻz mikrofonini bosib gapiradi → gap tanilgach yozuv toʻxtaydi → tarjima qilinadi →
   suhbatdosh tomonida katta harflar bilan chiqadi va ovozda oʻqiladi. Navbat bilan ishlaydi (oʻz ovozini eshitib qolmaydi).
   Dvigatellar mavjudlari: N.start/N.stop (nutq), tr() (tarjima), N.speak (ovoz). Suhbat Qaydlarga matn sifatida saqlanadi. */
(function(){
const safe=f=>{try{return f()}catch(e){}};
const T=s=>{try{return t18(s)}catch(e){return s}};
const LN={uz:'Oʻzbekcha',ru:'Русский',en:'English'};
const TR={'Suhbat tarjimoni':['Переводчик беседы','Conversation translator'],'Gapirish uchun bosing':['Нажмите, чтобы говорить','Tap to speak'],
 'Tinglayapman…':['Слушаю…','Listening…'],'Tarjima qilinmoqda…':['Перевожу…','Translating…'],'Suhbatni saqlash':['Сохранить беседу','Save conversation'],
 'Suhbat Qaydlarga saqlandi':['Беседа сохранена в Заметки','Conversation saved to Notes'],'Hali hech narsa aytilmadi':['Пока ничего не сказано','Nothing has been said yet'],
 'Tarjima qilib boʻlmadi':['Не удалось перевести','Could not translate'],'Internetsiz tanish uchun nutq modeli kerak':['Для работы без интернета нужна речевая модель','A speech model is needed to work offline'],
 'Suhbat':['Беседа','Conversation'],'Til':['Язык','Language'],'Matn nusxalandi':['Текст скопирован','Text copied'],
 'Tarjima uchun oflayn tarjima modeli kerak (≈895 MB, bir marta, Wi-Fi tavsiya etiladi)':['Для перевода нужна офлайн-модель (≈895 МБ, один раз, лучше по Wi-Fi)','Translation needs the offline model (≈895 MB, once, Wi-Fi recommended)'],'Yuklab olish':['Скачать','Download'],'Tarjima modeli yuklanmoqda — Daftar ekranida jarayon koʻrinadi':['Модель перевода загружается — прогресс на экране Тетради','Translation model is downloading — progress is shown in Notebook'],
 'Siz':['Вы','You'],'Suhbatdosh':['Собеседник','Partner'],
 'Tillarni almashtirish':['Поменять языки','Swap languages'],'Yopish':['Закрыть','Close']};
try{for(const k in TR)if(!I18.map.has(k))I18.map.set(k,TR[k])}catch(e){}
const C={on:false,who:null,a:LS.get('cv81a','uz'),b:LS.get('cv81b','ru'),log:[],buf:'',busy:false};
const other=w=>w==='a'?'b':'a';
function el(id){return document.getElementById(id)}
function ensure(){if(el('cv81'))return;const s=document.createElement('section');s.id='cv81';s.className='screen cv81';s.setAttribute('aria-label',T('Suhbat tarjimoni'));
  s.innerHTML='<div class="cvh cvb" data-w="b"><div class="cvbar"><span class="cvw">'+esc(T('Suhbatdosh'))+'</span><button type="button" class="cvl" data-w="b"></button></div><p class="cvt" aria-live="polite"></p><p class="cvs"></p>'+
   '<button type="button" class="cvm" data-w="b"><span class="cvmi"></span><span class="cvml"></span></button></div>'+
   '<div class="cvmid"><button type="button" class="ib" id="cv81x" aria-label="'+esc(T('Yopish'))+'">✕</button><button type="button" class="ib" id="cv81sw" aria-label="'+esc(T('Tillarni almashtirish'))+'">⇅</button><button type="button" class="ib" id="cv81sv" aria-label="'+esc(T('Suhbatni saqlash'))+'">💾</button></div>'+
   '<div class="cvh cva" data-w="a"><div class="cvbar"><span class="cvw">'+esc(T('Siz'))+'</span><button type="button" class="cvl" data-w="a"></button></div><p class="cvt" aria-live="polite"></p><p class="cvs"></p>'+
   '<button type="button" class="cvm" data-w="a"><span class="cvmi"></span><span class="cvml"></span></button></div>';
  document.body.appendChild(s);
  s.querySelectorAll('.cvm').forEach(b=>b.onclick=()=>tap(b.dataset.w));
  s.querySelectorAll('.cvl').forEach(b=>b.onclick=()=>pickLang(b.dataset.w));
  el('cv81x').onclick=close;el('cv81sw').onclick=()=>{const x=C.a;C.a=C.b;C.b=x;paint()}  /* 10.6: almashtirish saqlanmaydi — keyingi safar oʻz tomoningiz yana oʻzbekcha */;el('cv81sv').onclick=saveNote}
function save(){LS.set('cv81a',C.a);LS.set('cv81b',C.b)}
function lang(w){return w==='a'?C.a:C.b}
function paint(){const s=el('cv81');if(!s)return;['a','b'].forEach(w=>{const h=s.querySelector('.cvh[data-w="'+w+'"]'),L=lang(w);
    h.querySelector('.cvl').textContent=LN[L]+' ▾';h.querySelector('.cvl').classList.add('noi18n');
    const m=h.querySelector('.cvm'),on=C.on&&C.who===w;m.classList.toggle('rec',on);m.disabled=C.busy||!!C.wait||(C.on&&C.who!==w);
    const wt=!!(C.wait&&C.wait.who===w);
    m.querySelector('.cvml').textContent=on?tIn(L,'Tinglayapman…'):(wt?tIn(L,'Tarjima qilinmoqda…'):tIn(L,'Gapirish uchun bosing'));m.classList.add('noi18n');
    m.querySelector('.cvmi').innerHTML=svg(on?'stop':'mic')})}
/* har yarmidagi yozuvlar oʻsha tomonning tilida */
const TL={'Gapirish uchun bosing':{uz:'Gapirish uchun bosing',ru:'Нажмите, чтобы говорить',en:'Tap to speak'},'Tinglayapman…':{uz:'Tinglayapman…',ru:'Слушаю…',en:'Listening…'},'Tarjima qilinmoqda…':{uz:'Tarjima qilinmoqda…',ru:'Перевожу…',en:'Translating…'}};
function tIn(L,k){const v=TL[k]&&TL[k][L];if(L==='uz'&&v)return T(v);return v||T(k)}
function pickLang(w){pickSheet(T('Til'),Object.keys(LN).filter(k=>k!==lang(other(w))).map(k=>[k,LN[k]]),lang(w),k=>{if(w==='a')C.a=k;else C.b=k;save();paint()})}
function open(){ensure();C.buf='';C.a=LS.get('cv81a','uz');C.b=LS.get('cv81b','ru');if(C.a===C.b)C.b=C.a==='ru'?'uz':'ru';
  /* suhbat qayta ochilganda davom etadi; 30 daqiqadan eski boʻlsa — yangi suhbat */
  const last=C.log.length?C.log[C.log.length-1].at:0;if(!last||Date.now()-last>30*60e3){C.log=[];['a','b'].forEach(w=>{const h=el('cv81').querySelector('.cvh[data-w="'+w+'"]');h.querySelector('.cvt').textContent='';h.querySelector('.cvs').textContent=''})}
  paint();scr('cv81');safe(()=>vib(12))}
function close(){if(C.on)stop();try{N.stopSpeak()}catch(e){}scr('cv81',false)}
function tap(w){if(C.busy)return;if(C.on){if(C.who===w)stop();return}
  const L=lang(w),onl=N.isOnline&&N.isOnline();if(!onl&&N.hasModel&&!N.hasModel(L)){toast(T('Internetsiz tanish uchun nutq modeli kerak'));return}
  try{N.stopSpeak()}catch(e){}C.on=true;C.who=w;C.buf='';paint();safe(()=>vib(15));
  const h=el('cv81').querySelector('.cvh[data-w="'+w+'"]');h.querySelector('.cvs').textContent='';
  try{N.start(L,!onl)}catch(e){C.on=false;paint();toast(T('Mikrofonni ishga tushirib boʻlmadi'))}}
/* 11.17: brauzerda nutq serverda tanilgani uchun natija N.stop() dan KEYIN keladi (telefonda
   esa oldin). Shuning uchun buf boʻsh boʻlsa kechikkan natijani kutamiz — 10 soniyagacha. */
function stop(){if(!C.on)return;const w=C.who,t=C.buf.trim();C.on=false;C.mute=Date.now()+1500;try{N.stop()}catch(e){}
  if(t){C.wait=null;paint();deliver(w,t);return}
  C.wait={who:w,until:Date.now()+10000};paint();
  clearTimeout(C.wt);C.wt=setTimeout(()=>{if(C.wait){C.wait=null;paint()}},10200)}
function deliver(w,t,retry){const o=other(w),src=lang(w),dst=lang(o),S=el('cv81');
  S.querySelector('.cvh[data-w="'+w+'"] .cvs').textContent=t;
  /* Artemis 10.5.0 (D4): yozuv tarjimadan OLDIN jurnalga qoʻshiladi — tarjima kechiksa yoki xato boʻlsa ham suhbat saqlanadi */
  const ent=retry||{w,src,dst,t,tr:'',at:Date.now()};if(!retry)C.log.push(ent);
  const tgt=S.querySelector('.cvh[data-w="'+o+'"] .cvt');tgt.textContent=tIn(dst,'Tarjima qilinmoqda…');C.busy=true;paint();
  const done=(ok,out)=>{C.busy=false;
    if(ok==='ok'&&out){ent.tr=out;tgt.textContent=out;tgt.classList.remove('err81');try{N.speak(out,dst)}catch(e){}}
    else if((ok==='skip'||ok==='fail')&&(ent.try||0)<2){ent.try=(ent.try||0)+1;setTimeout(()=>deliver(w,t,ent),400);return}
    else{showErr(tgt,out)}paint()};
  if(N.hasMt&&!N.hasMt()){C.busy=false;showErr(tgt,'nomodel');paint();return}
  try{tr(t,src,dst,(ok,out)=>done(ok,out),false)}catch(e){done('err','')}}
function showErr(tgt,why){tgt.classList.add('err81');
  if(why==='nomodel'||/model/i.test(String(why||''))){tgt.innerHTML='<span class="e81">'+esc(T('Tarjima uchun oflayn tarjima modeli kerak (≈895 MB, bir marta, Wi-Fi tavsiya etiladi)'))+'</span> <button type="button" class="tb sm pri" id="cv81dl">'+esc(T('Yuklab olish'))+'</button>';
    const b=document.getElementById('cv81dl');if(b)b.onclick=()=>{try{dlStart('mt')}catch(e){try{N.download('mt')}catch(_){}}toast(T('Tarjima modeli yuklanmoqda — Daftar ekranida jarayon koʻrinadi'))};return}
  tgt.innerHTML='<span class="e81">'+esc(T('Tarjima qilib boʻlmadi'))+(why?' ('+esc(String(why).slice(0,80))+')':'')+'</span>'}
function saveNote(){if(!C.log.length){toast(T('Hali hech narsa aytilmadi'));return}
  const html=C.log.map(x=>'<p><b>'+esc(LN[x.src])+':</b> '+esc(x.t)+(x.tr?'<br><b>'+esc(LN[x.dst])+':</b> '+esc(x.tr):'')+'</p>').join('');
  const Q=window.__o37;if(Q&&Q.edit){close();setTimeout(()=>{try{Q.edit(null,{title:T('Suhbat')+' · '+new Date().toLocaleDateString(),html});Q.dirty&&Q.dirty();toast(T('Suhbat Qaydlarga saqlandi'))}catch(e){}},150);return}
  try{N.copy(C.log.map(x=>x.t+' — '+x.tr).join('\n'));toast(T('Matn nusxalandi'))}catch(e){}}
/* nutq hodisalari: suhbat rejimi faol boʻlsa Daftarga emas, shu yerga */
setTimeout(()=>{const A=window.App;if(!A)return;const oP=A.onPartial,oR=A.onResult,oS=A.onState;
  A.onPartial=function(j){if(!C.on&&C.mute>Date.now())return;if(C.on){const p=parse(j,'partial');const h=el('cv81').querySelector('.cvh[data-w="'+C.who+'"] .cvs');if(h)h.textContent=(C.buf+' '+p).trim();return}return oP&&oP.apply(this,arguments)};
  A.onResult=function(j){
    if(!C.on&&C.wait&&Date.now()<C.wait.until){            /* 11.17: toʻxtatgandan keyin kelgan natija */
      const w=C.wait.who,t=parse(j,'text').trim();C.wait=null;clearTimeout(C.wt);paint();
      if(t)deliver(w,t);else toast(T('Hech narsa eshitilmadi'));return}
    if(!C.on&&C.mute>Date.now())return;
    if(C.on){const t=parse(j,'text').trim();if(t){C.buf=(C.buf+' '+t).trim();stop()}return}
    return oR&&oR.apply(this,arguments)};
  A.onState=function(s,msg){const S=el('cv81');if(S&&S.classList.contains('on')&&(C.on||C.who)){
      if(s==='denied'){C.on=false;toast(T('Mikrofonga ruxsat berilmadi'))}else if(s==='error'&&C.on){C.on=false;toast(msg||T('Nutqni tanishda xato'))}
      else if(s==='idle'&&C.on){stop()}paint();return}
    return oS&&oS.apply(this,arguments)}},700);
window.__o81={open,close,tap,stop,deliver,state:()=>C};
})();
