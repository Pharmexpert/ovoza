/* ===================== 11.11 · ext103: «Katta tugmali tinglash» — koʻrish qiyin boʻlganlar, haydovchi va keksalar uchun =====================
   Akmal tasdiqlagan burilishli taklif (21.11.2026). Kitob ochiq turganda (Reader va Ovoza «Kutubxona»):
   • ekranning katta qismi — joriy gap (yirik shrift, yuqori kontrast), ostida uchta ulkan tugma: oldingi gap · ijro/pauza · keyingi gap;
     tezlik, uyqu taymeri va yopish;
   • imo-ishora: chapga/oʻngga surish — keyingi/oldingi gap, ikki marta urish — ijro/pauza; har amal tebranish bilan tasdiqlanadi;
   • TalkBack uchun har tugmaning yorligʻi va joriy gap «aria-live» orqali oʻqiladi;
   • Sozlamada «Kitob ochilganda oʻzi yoqilsin» — doimiy foydalanuvchilar uchun.
   Ijro mantiqi oʻzgarmaydi: tugmalar kitob panelidagi mavjud tugmalarni (#krPlay, #krSPrev, #krSNext, #krRate) bosadi. */
(function(){
const T=s=>{try{return t18(s)}catch(e){return s}};
const S=f=>{try{return f()}catch(e){return null}};
const PR=window.OVZ_PRODUCT||{};if(PR.tabs&&!PR.tabs.some(x=>x[0]==='kt'))return;
const R=()=>S(()=>window.__o34.R)||{};
const clk=id=>{const b=document.getElementById(id);if(b){b.click();return true}return false};
const krOn=()=>{const k=document.getElementById('kr');return !!(k&&k.classList.contains('on'))};
const isOn=()=>{const s=document.getElementById('lis103');return !!(s&&s.classList.contains('on'))};
function ensure(){if(document.getElementById('lis103'))return;const s=document.createElement('section');s.id='lis103';s.className='lis103';s.setAttribute('role','dialog');s.setAttribute('aria-label',T('Katta tugmali tinglash'));
  s.innerHTML='<div class="l3top"><button type="button" class="l3x" id="l3Close" aria-label="'+esc(T('Yopish'))+'">✕</button><b id="l3Book" class="noi18n"></b><span id="l3Pos" class="noi18n"></span></div>'+
   '<div class="l3txt noi18n" id="l3Txt" aria-live="polite"></div>'+
   '<div class="l3row"><button type="button" class="l3b" id="l3Prev" aria-label="'+esc(T('Oldingi gap'))+'">⏮</button><button type="button" class="l3b l3p" id="l3Play" aria-label="'+esc(T('Ijro'))+'">▶</button><button type="button" class="l3b" id="l3Next" aria-label="'+esc(T('Keyingi gap'))+'">⏭</button></div>'+
   '<div class="l3row sm"><button type="button" class="l3s" id="l3Rate" aria-label="'+esc(T('Tezlik'))+'"></button><button type="button" class="l3s" id="l3Slp" aria-label="'+esc(T('Uyqu taymeri'))+'">⏲ '+esc(T('Taymer'))+'</button></div>'+
   '<p class="l3h">'+esc(T('Chapga surish — keyingi gap, oʻngga — oldingi, ikki marta urish — pauza'))+'</p>';
  document.body.appendChild(s);
  const v=ms=>S(()=>vib(ms));
  s.querySelector('#l3Close').onclick=()=>{v(15);close()};
  s.querySelector('#l3Play').onclick=()=>{v(25);clk('krPlay');setTimeout(paint,250)};
  s.querySelector('#l3Prev').onclick=()=>{v(12);clk('krSPrev');setTimeout(paint,250)};
  s.querySelector('#l3Next').onclick=()=>{v(12);clk('krSNext');setTimeout(paint,250)};
  s.querySelector('#l3Rate').onclick=()=>{v(10);clk('krRate');setTimeout(paint,150)};
  s.querySelector('#l3Slp').onclick=()=>{v(10);if(!clk('krSlp87'))S(()=>window.__o57.sleepSheet())};
  /* imo-ishoralar */
  const tx=s.querySelector('#l3Txt');let x0=0,y0=0,t0=0,lastTap=0;
  tx.addEventListener('touchstart',e=>{const t=e.touches[0];x0=t.clientX;y0=t.clientY;t0=Date.now()},{passive:true});
  tx.addEventListener('touchend',e=>{const t=e.changedTouches[0],dx=t.clientX-x0,dy=t.clientY-y0;
    if(Math.abs(dx)>60&&Math.abs(dx)>Math.abs(dy)*1.5&&Date.now()-t0<800){(dx<0?s.querySelector('#l3Next'):s.querySelector('#l3Prev')).click();return}
    if(Math.abs(dx)<12&&Math.abs(dy)<12){const now=Date.now();if(now-lastTap<350){s.querySelector('#l3Play').click();lastTap=0}else lastTap=now}},{passive:true});
  S(()=>i18Tree(s))}
let tick=0;
function paint(){if(!isOn())return;const r=R(),b=r.b||{};const i=r.cur>=0?r.cur:0,n=(r.sents||[]).length;
  const tx=document.getElementById('l3Txt'),t=n?String(r.sents[Math.min(i,n-1)]||''):T('Ijroni bosing — kitob oʻqila boshlaydi');if(tx.textContent!==t)tx.textContent=t;
  document.getElementById('l3Book').textContent=String(b.title||b.name||'').slice(0,60);
  document.getElementById('l3Pos').textContent=n?(i+1)+' / '+n:'';
  const p=document.getElementById('l3Play');p.textContent=r.playing?'❚❚':'▶';p.setAttribute('aria-label',T(r.playing?'Pauza':'Ijro'));p.classList.toggle('on',!!r.playing);
  const rt=document.getElementById('krRate');document.getElementById('l3Rate').textContent=(rt?rt.textContent:'1×')}
function open(){ensure();const s=document.getElementById('lis103');s.classList.add('on');paint();clearInterval(tick);tick=setInterval(()=>{if(!krOn()){close();return}paint()},400);
  setTimeout(()=>S(()=>document.getElementById('l3Play').focus()),120)}
function close(){const s=document.getElementById('lis103');if(s)s.classList.remove('on');clearInterval(tick)}
/* kitob panelida kirish tugmasi */
function addBtn(){const bar=document.querySelector('#krBar .rdctl');if(!bar||document.getElementById('krBig103'))return;
  const b=document.createElement('button');b.type='button';b.id='krBig103';b.className='tb sm';b.textContent='Aa';b.setAttribute('aria-label',T('Katta tugmali tinglash'));b.title=T('Katta tugmali tinglash');
  b.onclick=()=>{S(()=>vib(10));open()};bar.insertBefore(b,bar.firstChild)}
let wasKr=false;
S(()=>new MutationObserver(()=>{S(addBtn);const k=krOn();if(k&&!wasKr&&S(()=>LS.get('lis103auto',false)))setTimeout(open,400);if(!k&&wasKr)close();wasKr=k}).observe(document.body,{childList:true,subtree:true,attributes:true,attributeFilter:['class']}));
/* telefonning «Orqaga» tugmasi */
S(()=>{if(typeof App2!=='undefined'&&typeof App2.back==='function'){const _b=App2.back;App2.back=function(){if(isOn()){close();return true}return _b.apply(this,arguments)}}});
/* Sozlamalar → Ovoz va oʻqish */
function setRow(){const g=document.getElementById('stg_voice');if(!g||document.getElementById('lis103Sw'))return;const on=!!S(()=>LS.get('lis103auto',false));
  const b=document.createElement('button');b.type='button';b.className='row1';b.id='lis103Sw';b.setAttribute('role','switch');b.setAttribute('aria-checked',String(on));
  b.innerHTML='<span class="ri" aria-hidden="true">'+S(()=>svg('eye'))+'</span><b>'+T('Katta tugmali tinglash')+'<small>'+T('Kitob ochilganda oʻzi yoqilsin — koʻrish qiyin boʻlsa yoki yoʻlda')+'</small></b><span class="tgl'+(on?' on':'')+'" aria-hidden="true"></span>';
  b.onclick=()=>{const v=!S(()=>LS.get('lis103auto',false));S(()=>LS.set('lis103auto',v));b.setAttribute('aria-checked',String(v));b.querySelector('.tgl').classList.toggle('on',v);S(()=>vib(10))};
  g.appendChild(b)}
S(()=>new MutationObserver(()=>{if(document.getElementById('stg_voice')&&!document.getElementById('lis103Sw'))S(setRow)}).observe(document.body,{childList:true,subtree:true}));
const TR={'Katta tugmali tinglash':['Прослушивание с крупными кнопками','Large-button listening'],'Oldingi gap':['Предыдущее предложение','Previous sentence'],'Keyingi gap':['Следующее предложение','Next sentence'],
 'Ijro':['Воспроизвести','Play'],'Pauza':['Пауза','Pause'],'Tezlik':['Скорость','Speed'],'Uyqu taymeri':['Таймер сна','Sleep timer'],'Taymer':['Таймер','Timer'],'Yopish':['Закрыть','Close'],
 'Chapga surish — keyingi gap, oʻngga — oldingi, ikki marta urish — pauza':['Свайп влево — следующее предложение, вправо — предыдущее, двойное касание — пауза','Swipe left for the next sentence, right for the previous, double-tap to pause'],
 'Ijroni bosing — kitob oʻqila boshlaydi':['Нажмите воспроизведение — книга начнёт читаться','Press play — the book will start reading'],
 'Kitob ochilganda oʻzi yoqilsin — koʻrish qiyin boʻlsa yoki yoʻlda':['Включать при открытии книги — если трудно видеть или в дороге','Turn on when a book opens — for low vision or on the road']};
try{for(const k in TR)if(!I18.map.has(k))I18.map.set(k,TR[k])}catch(e){}
window.__o103={open,close,paint,isOn};
})();
