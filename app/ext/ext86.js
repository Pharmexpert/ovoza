/* 10.7 · ext86: «Jonli subtitr» (31.10.2026) — atrofdagi nutq ekranda katta harflar bilan uzluksiz chiqadi.
   Eshitishi zaif foydalanuvchilar, maʼruza va yigʻilishlar uchun. Yuqori kontrast (qora fon, oq matn), shrift oʻlchami A−/A+,
   til: oʻzbek/rus/ingliz. Tanish toʻxtasa — oʻzi qayta boshlanadi. «Saqlash» — butun matn Qaydlarga. Daftar matniga tegilmaydi.
   Kirish: Bosh menyu tezkor tugmasi (til oʻrganmaydiganlarda) va «Barcha boʻlimlar» plitkasi. */
(function(){
const safe=f=>{try{return f()}catch(e){}};
const T=s=>{try{return t18(s)}catch(e){return s}};
const TR={'Jonli subtitr':['Живые субтитры','Live captions'],'Gapirilgan soʻzlar shu yerda katta harflar bilan chiqadi':['Сказанное появится здесь крупным шрифтом','Speech appears here in large letters'],
 'Tinglanmoqda':['Слушаю','Listening'],'Toʻxtatildi':['Остановлено','Stopped'],'Davom ettirish':['Продолжить','Resume'],'Toʻxtatish':['Стоп','Stop'],'Saqlash':['Сохранить','Save'],
 'Subtitr Qaydlarga saqlandi':['Субтитры сохранены в Заметки','Captions saved to Notes'],'Atrofdagi nutq — katta harflarda':['Речь вокруг — крупным шрифтом','Speech around you — in large letters']};
try{for(const k in TR)if(!I18.map.has(k))I18.map.set(k,TR[k])}catch(e){}
const LN={uz:'Oʻzbekcha',ru:'Русский',en:'English'};
const C={on:false,want:false,lang:LS.get('cap86L','uz'),fs:LS.get('cap86F',40),lines:[],live:'',t0:0};
const el=id=>document.getElementById(id);
function ensure(){if(el('cap86'))return;const s=document.createElement('section');s.id='cap86';s.className='screen cap86';s.setAttribute('aria-label',T('Jonli subtitr'));
  s.innerHTML='<div class="c86top"><button type="button" class="ib" id="c86x" aria-label="'+esc(T('Yopish'))+'">✕</button><b>'+esc(T('Jonli subtitr'))+'</b><button type="button" class="c86l noi18n" id="c86lang"></button></div>'+
   '<div class="c86txt" id="c86t" aria-live="polite"></div>'+
   '<div class="c86bar"><button type="button" class="c86b" id="c86m" aria-label="A−">A−</button><button type="button" class="c86go" id="c86go"></button><button type="button" class="c86b" id="c86p" aria-label="A+">A+</button><button type="button" class="c86b" id="c86s">'+svg('bookmarkPlus')+'<span>'+esc(T('Saqlash'))+'</span></button></div>';
  document.body.appendChild(s);
  el('c86x').onclick=close;el('c86go').onclick=()=>C.want?stop():start();
  el('c86m').onclick=()=>{C.fs=Math.max(24,C.fs-6);LS.set('cap86F',C.fs);paint()};el('c86p').onclick=()=>{C.fs=Math.min(72,C.fs+6);LS.set('cap86F',C.fs);paint()};
  el('c86lang').onclick=()=>pickSheet(T('Til'),Object.keys(LN).map(k=>[k,LN[k]]),C.lang,k=>{const was=C.want;if(was)stop();C.lang=k;LS.set('cap86L',k);paint();if(was)setTimeout(start,300)});
  el('c86s').onclick=saveNote}
function paint(){const s=el('cap86');if(!s)return;const t=el('c86t');t.style.fontSize=C.fs+'px';
  const body=C.lines.slice(-30).map(x=>'<p>'+esc(x)+'</p>').join('')+(C.live?'<p class="live86">'+esc(C.live)+'</p>':'');
  t.innerHTML=body||'<p class="ph">'+esc(T('Gapirilgan soʻzlar shu yerda katta harflar bilan chiqadi'))+'</p>';t.scrollTop=t.scrollHeight;
  el('c86lang').textContent=LN[C.lang]+' ▾';const g=el('c86go');g.classList.toggle('rec',C.want);g.innerHTML=svg(C.want?'stop':'mic')+'<span>'+esc(T(C.want?'Toʻxtatish':'Davom ettirish'))+'</span>'}
function open(){ensure();scr('cap86');paint();safe(()=>vib(12));start()}
function close(){stop();scr('cap86',false)}
function start(){const onl=N.isOnline&&N.isOnline();if(!onl&&N.hasModel&&!N.hasModel(C.lang)){toast(T('Internetsiz tanish uchun nutq modeli kerak'));return}
  try{N.stopSpeak()}catch(e){}C.want=true;C.on=true;C.t0=Date.now();paint();try{N.start(C.lang,!onl)}catch(e){C.want=false;C.on=false;paint()}}
function stop(){if(!C.want)return;C.want=false;C.on=false;C.mute=Date.now()+1500;try{N.stop()}catch(e){}if(C.live){C.lines.push(C.live);C.live=''}paint()}
function saveNote(){const all=C.lines.concat(C.live?[C.live]:[]);if(!all.length){toast(T('Hali hech narsa aytilmadi'));return}
  const Q=window.__o37;if(Q&&Q.edit){close();setTimeout(()=>{try{Q.edit(null,{title:'💬 '+T('Jonli subtitr')+' · '+new Date().toLocaleString(),html:all.map(x=>'<p>'+esc(x)+'</p>').join('')});Q.dirty&&Q.dirty();toast(T('Subtitr Qaydlarga saqlandi'))}catch(e){}},150)}}
setTimeout(()=>{const A=window.App;if(!A)return;const oP=A.onPartial,oR=A.onResult,oS=A.onState;
  A.onPartial=function(j){if(C.on){C.live=parse(j,'partial');paint();return}if(!C.want&&C.mute>Date.now())return;return oP&&oP.apply(this,arguments)};
  A.onResult=function(j){if(C.on){const t=parse(j,'text').trim();if(t){C.lines.push(t);C.live='';paint()}return}if(!C.want&&C.mute>Date.now())return;return oR&&oR.apply(this,arguments)};
  A.onState=function(s,msg){const S=el('cap86');if(S&&S.classList.contains('on')&&(C.on||C.want||C.mute>Date.now())){
      if(s==='denied'){C.want=false;C.on=false;toast(T('Mikrofonga ruxsat berilmadi'))}
      else if(s==='error'&&C.want){setTimeout(()=>{if(C.want)safe(()=>N.start(C.lang,!(N.isOnline&&N.isOnline())))},700)}
      else if(s==='idle'&&C.want){setTimeout(()=>{if(C.want)safe(()=>N.start(C.lang,!(N.isOnline&&N.isOnline())))},250)}  /* uzluksiz: tanish toʻxtasa qayta boshlanadi */
      paint();return}
    return oS&&oS.apply(this,arguments)}},900);
window.__o86={open,close,start,stop,state:()=>C};
})();
