/* 11.0 · ext87: «Ovozli hamroh» (01.11.2026, Akmal tasdiqlagan V-toʻplam).
   V5) Bosh ekran orbi holatni koʻrsatadi: bugungi reja bajarilishi orb atrofida halqa boʻlib toʻladi, ostida 🔥 seriya.
       Hamma vazifa bajarilsa — halqa toʻliq va orb yengil porlaydi. Matnsiz, bir qarashda.
   V2) «Bugungi xulosa» — kechqurun (18:00 dan) bosh ekranda bitta karta: diktovka (soʻz), tinglash/oʻqish (daqiqa),
       qaydlar, suhbat, seriya va ertangi eslatmalar. «Qaydga saqlash» — kun yakuni kundalikka; «Yopish» — bugunga yashiriladi.
   V8) Uyqu taymeri kitob oʻqish panelida bitta tugma (⏲) — qolgan daqiqalar koʻrinadi; kechasi (22:00–04:00) oʻqish
       boshlanganda bir marta taklif qilinadi. Taymer oxirida ovoz sekin pasayadi (PlaybackService, FADE).
   Hisob: Daftar diktovkasi soʻzlari act84[kun].words ga yoziladi (faqat Daftar natijalari — fmt() orqali). */
(function(){
const safe=f=>{try{return f()}catch(e){}};
const T=s=>{try{return t18(s)}catch(e){return s}};
const TR={'Bugungi xulosa':['Итоги дня','Today’s summary'],'Diktovka':['Диктовка','Dictation'],'soʻz':['слов','words'],'Tinglash va oʻqish':['Слушание и чтение','Listening and reading'],
 'daqiqa':['мин','min'],'Qaydlar':['Заметки','Notes'],'Suhbat tarjimoni':['Переводчик беседы','Conversation translator'],'Seriya':['Серия','Streak'],'kun':['дн.','days'],
 'Ertaga':['Завтра','Tomorrow'],'Qaydga saqlash':['Сохранить в заметки','Save to notes'],'Yopish':['Закрыть','Close'],'Kun yakuni':['Итоги дня','Day summary'],
 'Bugun hali hech narsa qilinmadi — bir daqiqalik diktovka seriyani saqlaydi':['Сегодня ещё ничего — минута диктовки сохранит серию','Nothing yet today — one minute of dictation keeps your streak'],
 'Boshlash':['Начать','Start'],'Kun yakuni Qaydlarga saqlandi':['Итоги дня сохранены в заметки','Day summary saved to notes'],
 'Bugungi reja':['План на сегодня','Today’s plan'],'kunlik seriya':['дн. подряд','day streak'],'Uyqu taymeri':['Таймер сна','Sleep timer'],
 'Uyqu taymeri qoʻyilsinmi?':['Поставить таймер сна?','Set a sleep timer?'],'30 daqiqa':['30 минут','30 minutes'],'⏲ 30 daqiqadan keyin ovoz sekin pasayib toʻxtaydi':['⏲ Через 30 минут звук плавно стихнет','⏲ In 30 minutes the sound will fade out'],
 'Barcha vazifalar bajarildi':['Все задачи выполнены','All tasks done'],
 'Audio (MP3) qilish':['Сделать аудио (MP3)','Make audio (MP3)'],'Ovozda oʻqib, MP3 fayl yaratiladi — Telegram va boshqa ilovalarga ulashish mumkin':['Текст будет прочитан вслух и сохранён в MP3 — можно отправить в Telegram и другие приложения','The text is read aloud and saved as MP3 — share it to Telegram and other apps'],
 'Qayd boʻsh':['Заметка пуста','The note is empty'],'oflayn':['офлайн','offline'],'onlayn':['онлайн','online'],'Qayd':['Заметка','Note']};
try{for(const k in TR)if(!I18.map.has(k))I18.map.set(k,TR[k])}catch(e){}
const el=id=>document.getElementById(id);
const A=()=>safe(()=>LS.get('act84',{}))||{};
function bump(k,v){safe(()=>{const a=LS.get('act84',{}),d=dkey();const o=a[d]=a[d]||{};o[k]=(o[k]||0)+v;LS.set('act84',a)})}
/* --- Daftar diktovkasi: soʻzlar soni (fmt faqat Daftar natijasida chaqiriladi) --- */
try{const _f=fmt;fmt=function(s){const r=_f.apply(this,arguments);const n=(String(r||'').match(/\S+/g)||[]).length;if(n)bump('words',n);return r}}catch(e){}

/* ================= V5: orb halqasi ================= */
function planState(){const pl=safe(()=>todayPlan())||[];const done=pl.filter(p=>p.ok).length;return {done,total:pl.length,st:safe(()=>streak())||0}}
const RC=2*Math.PI*95;
function ring(){const o=el('orb80');if(!o)return;const P=planState();const f=P.total?Math.min(1,P.done/P.total):0;
  let r=o.querySelector('.r87');
  if(!r){o.insertAdjacentHTML('afterbegin','<svg class="r87" viewBox="0 0 200 200" aria-hidden="true"><circle class="r87t" cx="100" cy="100" r="95"/><circle class="r87p" cx="100" cy="100" r="95" stroke-dasharray="'+RC.toFixed(1)+'" stroke-dashoffset="'+RC.toFixed(1)+'"/></svg>');r=o.querySelector('.r87')}
  const p=r.querySelector('.r87p'),off=(RC*(1-f)).toFixed(1);if(p.getAttribute('stroke-dashoffset')!==off)p.setAttribute('stroke-dashoffset',off);
  o.classList.toggle('full87',P.total>0&&P.done>=P.total);
  let b=o.querySelector('.s87');const bt=P.st>0?'🔥 '+P.st:'';
  if(!b){b=document.createElement('span');b.className='s87 noi18n';o.appendChild(b)}if(b.textContent!==bt)b.textContent=bt;b.hidden=!bt;
  let sr=o.querySelector('.sr87');if(!sr){sr=document.createElement('span');sr.className='sr79 sr87';o.appendChild(sr)}
  const st=T('Bugungi reja')+': '+P.done+'/'+P.total+(P.st?' · '+P.st+' '+T('kunlik seriya'):'');if(sr.textContent!==st)sr.textContent=st}

/* ================= V2: Bugungi xulosa ================= */
const evening=()=>{const h=new Date().getHours();return h>=18||h<3};
function tomorrow(){try{const all=JSON.parse(N.noteReminders?N.noteReminders():'{}');const d=new Date();d.setDate(d.getDate()+1);d.setHours(0,0,0,0);const a=d.getTime(),b=a+864e5;
  return Object.keys(all).filter(k=>!/^__/.test(k)).map(k=>all[k]).filter(x=>x&&x.t>=a&&x.t<b&&(x.title||x.body)).sort((x,y)=>x.t-y.t).slice(0,3)}catch(e){return []}}
function notesToday(){try{const Q=window.__o37;if(!Q||!Q.DB)return 0;let D=Q.DB();if(!D&&Q.load){Q.load();D=Q.DB()}if(!D||!D.notes)return 0;const t0=new Date();t0.setHours(0,0,0,0);
  return D.notes.filter(n=>!n.trash&&(n.updated||0)>=t0.getTime()).length}catch(e){return 0}}
function stats(){const o=A()[dkey()]||{};return {w:o.words||0,rd:Math.floor((o.read||0)/60),nt:notesToday(),cv:o.conv||0,st:safe(()=>streak())||0,tm:tomorrow()}}
const hm=t=>{const d=new Date(t);return String(d.getHours()).padStart(2,'0')+':'+String(d.getMinutes()).padStart(2,'0')};
function sumHtml(S,withSt){const rows=[];if(withSt&&S.st)rows.push(['🔥',T('Seriya'),S.st+' '+T('kun')]);
  if(S.w)rows.push(['🎙',T('Diktovka'),S.w+' '+T('soʻz')]);
  if(S.rd)rows.push(['🎧',T('Tinglash va oʻqish'),S.rd+' '+T('daqiqa')]);
  if(S.nt)rows.push(['📝',T('Qaydlar'),String(S.nt)]);
  if(S.cv)rows.push(['💬',T('Suhbat tarjimoni'),String(S.cv)]);
  return rows}
function card(){const H=el('hubSum');if(!H)return;const k=dkey();let c=el('sum87');
  if(!evening()||LS.get('sum87','')===k){if(c)c.remove();return}
  const S=stats(),rows=sumHtml(S),empty=!(S.w||S.rd||S.nt||S.cv);
  const key=JSON.stringify([S,typeof uiLang!=='undefined'?uiLang:'',safe(()=>__o78.isCyr())]);if(c&&c.dataset.k===key&&H.firstElementChild===c)return;
  if(!c){c=document.createElement('div');c.id='sum87';c.className='sec sum87'}c.dataset.k=key;
  c.innerHTML='<h4>'+svg('award')+esc(T('Bugungi xulosa'))+'</h4>'+
   (empty?'<p>'+esc(T('Bugun hali hech narsa qilinmadi — bir daqiqalik diktovka seriyani saqlaydi'))+'</p>':
    '<div class="s87g">'+rows.map(r=>'<div class="s87r"><span class="s87i" aria-hidden="true">'+r[0]+'</span><span class="s87l">'+esc(r[1])+'</span><b class="noi18n">'+esc(r[2])+'</b></div>').join('')+'</div>')+
   (S.tm.length?'<p class="s87t"><b>'+esc(T('Ertaga'))+':</b> '+S.tm.map(x=>'<span class="noi18n">'+hm(x.t)+' — '+esc(String(x.title||x.body).replace(/^🔔\s*/,'').slice(0,60))+'</span>').join('; ')+'</p>':'')+
   '<div class="rowb">'+(empty?'<button type="button" class="tb pri grow" id="s87go">'+svg('mic')+'<span>'+esc(T('Boshlash'))+'</span></button>':'<button type="button" class="tb grow" id="s87save">'+svg('bookmarkPlus')+'<span>'+esc(T('Saqlash'))+'</span></button>')+
   '<button type="button" class="tb grow" id="s87x">'+esc(T('Yopish'))+'</button></div>';
  if(H.firstElementChild!==c)H.insertBefore(c,H.firstChild);
  el('s87x').onclick=()=>{LS.set('sum87',k);c.remove()};
  const g=el('s87go');if(g)g.onclick=()=>safe(()=>window.__o80.startDict());
  const sv=el('s87save');if(sv)sv.onclick=()=>save(S)}
function save(S){const Q=window.__o37;if(!Q||!Q.edit)return;const d=new Date();
  const html='<ul>'+sumHtml(S,true).map(r=>'<li>'+r[0]+' '+esc(r[1])+': <b>'+esc(r[2])+'</b></li>').join('')+'</ul>'+
   (S.tm.length?'<p><b>'+esc(T('Ertaga'))+':</b></p><ul>'+S.tm.map(x=>'<li>'+hm(x.t)+' — '+esc(String(x.title||x.body).replace(/^🔔\s*/,''))+'</li>').join('')+'</ul>':'')+'<p><br></p>';
  LS.set('sum87',dkey());const c=el('sum87');if(c)c.remove();
  setTimeout(()=>{try{Q.edit(null,{title:'🌙 '+T('Kun yakuni')+' · '+d.toLocaleDateString(),html});Q.dirty&&Q.dirty();toast(T('Kun yakuni Qaydlarga saqlandi'))}catch(e){}},120)}

/* ================= V8: uyqu taymeri — oʻqish panelida ================= */
function slpBtn(){const bar=document.querySelector('#krBar .rdctl');if(!bar)return;let b=el('krSlp87');
  if(!b){b=document.createElement('button');b.type='button';b.id='krSlp87';b.className='tb sm slp87';b.setAttribute('aria-label',T('Uyqu taymeri'));
    b.onclick=()=>safe(()=>window.__o57.sleepSheet());const ref=el('krRate');if(ref)ref.after(b);else bar.appendChild(b)}
  let m=0;try{m=Math.ceil((+N.sleepLeft()||0)/60000)}catch(e){}const h=svg('timer')+(m>0?'<span class="noi18n">'+m+'</span>':'');if(b.dataset.h!==h){b.dataset.h=h;b.innerHTML=h}b.classList.toggle('on',m>0)}
function nightOffer(){const h=new Date().getHours();if(!(h>=22||h<4))return;if(LS.get('slp87','')===dkey())return;let left=0;try{left=+N.sleepLeft()||0}catch(e){}if(left>0||!N.sleepTimer)return;
  LS.set('slp87',dkey());toast('⏲ '+T('Uyqu taymeri qoʻyilsinmi?'),T('30 daqiqa'),()=>{try{N.sleepTimer(30);toast(T('⏲ 30 daqiqadan keyin ovoz sekin pasayib toʻxtaydi'));slpBtn()}catch(e){}})}
let wasPlay=false;
function readerTick(){const kr=el('kr');if(!kr||!kr.classList.contains('on'))return;slpBtn();const p=el('krPlay'),on=!!(p&&p.classList.contains('on'));if(on&&!wasPlay)nightOffer();wasPlay=on}

/* ================= yangilash ================= */
function hubOn(){const h=el('hub');return h&&h.classList.contains('on')}
function tick(){if(document.hidden)return;if(hubOn()){safe(ring);safe(card)}safe(readerTick)}
let q=0,wasHub=false;try{new MutationObserver(()=>{clearTimeout(q);q=setTimeout(()=>{const hb=hubOn();if(hb&&!wasHub){safe(ring);safe(card)}wasHub=hb;if(hb){const o=el('orb80');if(o&&!o.querySelector('.r87'))safe(ring);if(evening()&&!el('sum87')&&LS.get('sum87','')!==dkey())safe(card)}
  if(el('krBar')&&!el('krSlp87'))safe(slpBtn);const p=el('krPlay');if(p){const on=p.classList.contains('on');if(on&&!wasPlay)safe(nightOffer);wasPlay=on}},120)}).observe(document.body,{childList:true,subtree:true,attributes:true,attributeFilter:['class']})}catch(e){}
setInterval(tick,15000);setTimeout(tick,700);document.addEventListener('visibilitychange',()=>setTimeout(tick,200));
window.__o87={today:()=>A()[dkey()]||{},ring,card,stats,save,slpBtn,nightOffer,planState,tomorrow};
})();
