/* ===================== 11.13 · ext121: «Bugun takrorlash» — saqlangan soʻzlar uchun oraliqli takrorlash =====================
   Akmal tasdiqlagan taklif (21.11.2026): English, Reader va Ovoza. Foydalanuvchi oʻzi saqlagan soʻzlar:
   • «Lugʻatimga qoʻshish» (oʻz yozuvlari — lib.json), • Reader «Soʻz daftari» (LS 'wnb'), • shaxsiy lugʻat (LS 'myLex', ext74).
   Oraliqlar: 1, 3, 7, 14, 30 kun («Bilaman» — keyingi bosqich, «Yana» — boshidan: ertaga va shu mashgʻulot oxirida yana bir bor).
   Holat LS 'srs121' {kalit:{l:bosqich,d:muddat}}; oʻz yozuvlari uchun muddat lib dagi due bilan ham sinxronlanadi (setP),
   shuning uchun asosiy FSRS «Takrorlash» bilan ikki marta soʻralmaydi. Kuniga ≤ 30 ta.
   Eslatma: mavjud «Kunlik eslatma» (N.setReminder, Sozlamalar → Bildirishnomalar) — shu ekrandan vaqtini tanlash mumkin;
   bildirishnoma matnida takrorlanadigan soʻzlar soni; bosilganda (screen=review) shu ekran ochiladi. Internetsiz ishlaydi. */
(function(){
const PID=(window.OVZ_PRODUCT&&OVZ_PRODUCT.id)||'ovoza';if(PID==='diary')return;
const T=s=>{try{return t18(s)}catch(e){return s}};
const S=f=>{try{return f()}catch(e){return null}};
const A=s=>String(s==null?'':s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const $$=id=>document.getElementById(id);
const IV=[1,3,7,14,30],D1=864e5,CAP=30;
const st=()=>S(()=>LS.get('srs121',{}))||{};
const nz=s=>String(s||'').toLowerCase().replace(/[ʻʼ’‘`']/g,"'").trim();
try{if(!BK_KEYS.includes('srs121'))BK_KEYS.push('srs121')}catch(e){}
/* ---------- saqlangan soʻzlar ---------- */
function items(){const out=[],seen=new Set();const add=x=>{const id=x.l+':'+nz(x.w);if(!x.w||seen.has(id))return;seen.add(id);out.push(x)};
  S(()=>lib.forEach(e=>{if(!e||e.lvl)return;const w=e.en||e.uz||e.ru;const l=e.en?'en':e.uz?'uz':'ru';const tr=[l!=='uz'&&e.uz,l!=='ru'&&e.ru,l!=='en'&&e.en].filter(Boolean).join(' · ');
    add({k:'u:'+(e.ts||e.en),w,l,tr,ctx:String(e.note||'').split('\n')[0].slice(0,160),src:'lib',e,at:e.ts||0})}));
  S(()=>{const d=LS.get('wnb',null);if(d&&d.colls)Object.values(d.colls).forEach(c=>(c.words||[]).forEach(x=>add({k:'n:'+x.l+':'+nz(x.w),w:x.w,l:x.l||'en',tr:x.tr||'',ctx:x.ctx||'',src:'wnb',at:x.at||0})))});
  S(()=>(LS.get('myLex',[])||[]).forEach(e=>{const l=e.src||'uz',w=e[l];add({k:'m:'+e.id,w,l,tr:['uz','ru','en'].filter(x=>x!==l&&e[x]).map(x=>e[x]).join(' · '),ctx:'',src:'my',at:e.at||0})}));
  return out}
function stateOf(x,S0){const s=(S0||st())[x.k];if(s)return s;if(x.src==='lib'&&x.e&&x.e.due>0)return {l:Math.max(0,Math.min(5,(x.e.box||1)-1)),d:x.e.due};return {l:0,d:(x.at||0)+D1}}
function due(){const now=Date.now(),S0=st();return items().filter(x=>stateOf(x,S0).d<=now).sort((a,b)=>stateOf(a,S0).d-stateOf(b,S0).d)}
const dayK=()=>{const d=new Date();return d.getFullYear()+'-'+(d.getMonth()+1)+'-'+d.getDate()};
function doneToday(){const v=S(()=>LS.get('srs121day',null));return v&&v.d===dayK()?v.n:0}
function dueToday(){return Math.max(0,Math.min(due().length,CAP-doneToday()))}
const ivTxt=n=>n===1?T('ertaga'):n+' '+T('kun');
function grade(x,known){const S0=st(),cur=stateOf(x,S0);const l=known?Math.min(IV.length,cur.l+1):0;const days=IV[Math.max(0,l-1)];const d=Date.now()+days*D1;
  S0[x.k]={l,d};S(()=>LS.set('srs121',S0));
  if(x.src==='lib'&&x.e)S(()=>setP(x.e,1,Math.max(1,l),d));
  const k=dayK(),v=S(()=>LS.get('srs121day',null));S(()=>LS.set('srs121day',{d:k,n:(v&&v.d===k?v.n:0)+1}));
  S(()=>bump('r'));S(()=>window.__o125&&__o125.count(known?'srs_known':'srs_again'));return days}
/* ---------- takrorlash ekrani ---------- */
let R=null;
function ensure(){if($$('srs121'))return;const s=document.createElement('section');s.id='srs121';s.className='screen xs srs121';s.setAttribute('aria-label',T('Bugun takrorlash'));
  s.innerHTML='<div class="top"><button type="button" class="ib" id="srBack" aria-label="'+A(T('Orqaga'))+'">'+S(()=>svg('back'))+'</button><h2>'+A(T('Bugun takrorlash'))+'</h2><span class="srN noi18n" id="srN" aria-live="polite"></span></div><div class="scroll" id="srBody"></div>';
  document.body.appendChild(s);$$('srBack').onclick=close}
function open(){ensure();const q=due().slice(0,Math.max(0,CAP-doneToday()));R={q,i:0,show:false,again:new Set(),n:q.length,ok:0};scr('srs121');paint();S(()=>vib(8));S(()=>window.__o125&&__o125.count('srs_open'))}
function close(){scr('srs121',false);S(card)}
function paint(){const B=$$('srBody');if(!B||!R)return;const x=R.q[R.i];const nEl=$$('srN');if(nEl)nEl.textContent=x?(Math.min(R.i+1,R.q.length)+'/'+R.q.length):'';
  if(!x){const tomorrow=items().filter(y=>{const s=stateOf(y);return s.d>Date.now()&&s.d<=Date.now()+D1}).length;const rm=S(()=>rem)||{on:false,h:20,m:0};
    B.innerHTML='<div class="sr121done"><div class="ok" aria-hidden="true">✓</div><h3>'+A(T(R.n?'Bugungi takrorlash tugadi':'Bugun takrorlanadigan soʻz yoʻq'))+'</h3>'+
      (R.n?'<p>'+A(T('Takrorlandi'))+': <b class="noi18n">'+R.n+'</b> · '+A(T('bilganlar'))+': <b class="noi18n">'+R.ok+'</b></p>':'<p>'+A(T('Soʻzlarni Lugʻatdan yoki kitob oʻqiyotganda saqlang — ular 1, 3, 7, 14 va 30 kundan keyin takrorlanadi.'))+'</p>')+
      '<p class="muted">'+A(T('Ertaga'))+': <b class="noi18n">'+tomorrow+'</b> '+A(T('ta soʻz'))+'</p></div>'+
      '<div class="sr121rem"><label class="sr121sw"><span>'+A(T('Har kuni eslatish'))+'</span><input type="checkbox" id="srRemOn"'+(rm.on?' checked':'')+' aria-label="'+A(T('Har kuni eslatish'))+'"></label>'+
      '<label class="sr121t"><span>'+A(T('Vaqti'))+'</span><input type="time" id="srRemT" value="'+String(rm.h).padStart(2,'0')+':'+String(rm.m).padStart(2,'0')+'" aria-label="'+A(T('Eslatma vaqti'))+'"></label></div>'+
      '<button type="button" class="tb pri sr121b" id="srClose">'+A(T('Yopish'))+'</button>';
    $$('srClose').onclick=close;const save=()=>{const [h,m]=($$('srRemT').value||'20:00').split(':').map(Number);const v={on:$$('srRemOn').checked,h:h||0,m:m||0};S(()=>{rem=v});S(()=>LS.set('rem',v));
      S(()=>N.setReminder&&N.setReminder(v.on,v.h,v.m));S(()=>remText());toast(v.on?T('Har kuni eslatiladi')+': '+$$('srRemT').value:T('Eslatma oʻchirildi'))};
    $$('srRemOn').onchange=save;$$('srRemT').onchange=save;S(()=>i18Tree(B));return}
  const s=stateOf(x),nx=IV[Math.min(IV.length,s.l+1)-1];
  B.innerHTML='<div class="sr121c"><div class="sr121w"><small class="noi18n">'+A(String(x.l).toUpperCase())+'</small><b class="noi18n" id="srW">'+A(x.w)+'</b>'+
     '<button type="button" class="ib" id="srSay" aria-label="'+A(T('Tinglash')+': '+x.w)+'">'+S(()=>svg('speaker'))+'</button></div>'+
     (R.show?'<div class="sr121a" id="srA"><p class="noi18n">'+A(x.tr||T('(tarjima saqlanmagan)'))+'</p>'+(x.ctx?'<p class="ctx noi18n">'+A(x.ctx)+'</p>':'')+'</div>':'')+'</div>'+
   (R.show?'<div class="sr121g"><button type="button" class="tb sr121x" id="srAgain"><b>'+A(T('Yana'))+'</b><small>'+A(ivTxt(1))+'</small></button>'+
      '<button type="button" class="tb pri sr121k" id="srKnow"><b>'+A(T('Bilaman'))+'</b><small>'+A(ivTxt(nx))+'</small></button></div>'
     :'<button type="button" class="tb pri sr121b" id="srShow">'+A(T('Javobni koʻrsatish'))+'</button>')+
   '<p class="muted sr121h">'+A(T('Oraliqlar: 1, 3, 7, 14, 30 kun. Internetsiz ishlaydi.'))+'</p>';
  $$('srSay').onclick=()=>S(()=>say(x.w,x.l));
  if($$('srShow'))$$('srShow').onclick=()=>{R.show=true;paint();S(()=>$$('srKnow').focus())};
  if($$('srKnow'))$$('srKnow').onclick=()=>{grade(x,true);R.ok++;next()};
  if($$('srAgain'))$$('srAgain').onclick=()=>{grade(x,false);if(!R.again.has(x.k)){R.again.add(x.k);R.q.push(x)}next()};
  S(()=>i18Tree(B))}
function next(){R.i++;R.show=false;S(()=>vib(8));paint()}
/* ---------- bosh ekran kartasi ---------- */
function card(){const host=PID==='reader'?$$('kt'):$$('hub');if(!host||!host.classList.contains('on'))return;const sc=host.querySelector('.scroll')||host;
  const n=dueToday();let c=$$('srs121c');if(!n){if(c)c.remove();return}
  if(!c){c=document.createElement('button');c.type='button';c.id='srs121c';c.className='srs121c';c.onclick=open;const h=$$('hero80');if(h&&h.parentNode===sc)h.after(c);else sc.insertBefore(c,sc.firstChild)}
  const html='<span class="ri" aria-hidden="true">'+S(()=>svg('cards'))+'</span><b>'+A(T('Bugun takrorlash'))+'<small><span class="noi18n">'+n+'</span> '+A(T('ta saqlangan soʻz · 1 daqiqa'))+'</small></b><span class="chev" aria-hidden="true">›</span>';
  if(c.dataset.h!==html){c.dataset.h=html;c.innerHTML=html;c.setAttribute('aria-label',T('Bugun takrorlash')+': '+n);S(()=>i18Tree(c))}}
let mq=0;S(()=>new MutationObserver(()=>{if(mq)return;mq=setTimeout(()=>{mq=0;S(card)},150)}).observe(document.body,{childList:true,subtree:true,attributes:true,attributeFilter:['class']}));
setTimeout(()=>S(card),1200);
/* ---------- eslatma matni va bildirishnomadan ochish ---------- */
function pushText(){S(()=>{const n=dueToday();if(n&&N.setReminderText)N.setReminderText(T('Bugun takrorlash')+': '+n+' '+T('ta soʻz'),T('Saqlagan soʻzlaringizni takrorlash vaqti keldi — bir daqiqa kifoya.'))})}
/* asosiy remText (3 s da va fonga oʻtganda) dan keyin — takrorlanadigan soʻz boʻlsa matn shu bilan almashtiriladi */
try{const _rt=remText;remText=function(){const r=_rt.apply(this,arguments);pushText();return r}}catch(e){}
setTimeout(pushText,3300);document.addEventListener('visibilitychange',()=>{if(document.hidden)pushText()});
function fromNotif(){if(dueToday())open();else S(()=>hubOpen())}
setTimeout(()=>S(()=>{const Ap=window.App;const o=Ap.onOpen;Ap.onOpen=function(sc){if(sc==='review'){setTimeout(fromNotif,150);return}return o&&o.apply(this,arguments)}}),950);
setTimeout(()=>S(()=>{if(N.startScreen&&N.startScreen()==='review')fromNotif()}),900);
S(()=>{if(typeof App2!=='undefined'&&typeof App2.back==='function'){const _b=App2.back;App2.back=function(){const s=$$('srs121');if(s&&s.classList.contains('on')&&!document.querySelector('.modal.on,#pkSheet.on')){close();return true}return _b.apply(this,arguments)}}});
const TR={'Bugun takrorlash':['Повторить сегодня','Review today'],'Orqaga':['Назад','Back'],'ertaga':['завтра','tomorrow'],'kun':['дн.','days'],
 'Bugungi takrorlash tugadi':['Повторение на сегодня завершено','Today’s review is done'],'Bugun takrorlanadigan soʻz yoʻq':['Сегодня нечего повторять','Nothing to review today'],
 'Takrorlandi':['Повторено','Reviewed'],'bilganlar':['знаю','known'],
 'Soʻzlarni Lugʻatdan yoki kitob oʻqiyotganda saqlang — ular 1, 3, 7, 14 va 30 kundan keyin takrorlanadi.':['Сохраняйте слова из словаря или при чтении — они повторятся через 1, 3, 7, 14 и 30 дней.','Save words from the dictionary or while reading — they come back after 1, 3, 7, 14 and 30 days.'],
 'Ertaga':['Завтра','Tomorrow'],'ta soʻz':['слов','words'],'Har kuni eslatish':['Напоминать каждый день','Remind me daily'],'Vaqti':['Время','Time'],'Eslatma vaqti':['Время напоминания','Reminder time'],
 'Yopish':['Закрыть','Close'],'Har kuni eslatiladi':['Ежедневное напоминание','Daily reminder'],'Eslatma oʻchirildi':['Напоминание выключено','Reminder turned off'],
 'Tinglash':['Прослушать','Listen'],'(tarjima saqlanmagan)':['(перевод не сохранён)','(no translation saved)'],'Yana':['Ещё раз','Again'],'Bilaman':['Знаю','I know it'],
 'Javobni koʻrsatish':['Показать ответ','Show answer'],'Oraliqlar: 1, 3, 7, 14, 30 kun. Internetsiz ishlaydi.':['Интервалы: 1, 3, 7, 14, 30 дней. Работает без интернета.','Intervals: 1, 3, 7, 14, 30 days. Works offline.'],
 'ta saqlangan soʻz · 1 daqiqa':['сохранённых слов · 1 минута','saved words · 1 minute'],
 'Saqlagan soʻzlaringizni takrorlash vaqti keldi — bir daqiqa kifoya.':['Пора повторить сохранённые слова — хватит одной минуты.','Time to review your saved words — one minute is enough.']};
try{for(const k in TR)if(!I18.map.has(k))I18.map.set(k,TR[k])}catch(e){}
window.__o121={items,due,dueToday,grade,open,close,card,IV,stateOf};
})();
