/* ===================== 11.13 · ext120: Ovoza Diary — haftalik xulosa =====================
   Akmal tasdiqlagan taklif (21.11.2026). Har dushanba 09:00 da telefon bildirishnomasi (mavjud qayd eslatmasi mexanizmi:
   N.noteRemind, id «wk120_0…3» — keyingi 4 dushanba, ilova har ochilganda qayta rejalashtiriladi). Bosilganda — xulosa ekrani.
   Bildirishnomaga ruxsat boʻlmasa ham: haftaning birinchi ochilishida Kundalik ekranida «Oʻtgan hafta xulosasi» kartasi.
   Xulosa: yozuvlar soni (oldingi haftaga nisbatan), kayfiyat taqsimoti (5 daraja) va oʻrtachasi, faol kunlar, kalendar voqealari
   soni, eng koʻp ishlatilgan #teglar; «Qaydga saqlash». Hammasi telefonda hisoblanadi, internetsiz. */
(function(){
const PID=(window.OVZ_PRODUCT&&OVZ_PRODUCT.id)||'ovoza';if(PID!=='diary')return;
const T=s=>{try{return t18(s)}catch(e){return s}};
const S=f=>{try{return f()}catch(e){return null}};
const A=s=>String(s==null?'':s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const $$=id=>document.getElementById(id);
const DAY=864e5,MOOD=['😞','😕','😐','🙂','😄'],MOODN=['Yomon','Past','Oʻrtacha','Yaxshi','Aʼlo'];
const WDS=['Du','Se','Ch','Pa','Ju','Sh','Ya'];
const MONg=['yanvar','fevral','mart','aprel','may','iyun','iyul','avgust','sentabr','oktabr','noyabr','dekabr'];
const monday=d=>{const x=new Date(d.getFullYear(),d.getMonth(),d.getDate());const k=(x.getDay()+6)%7;x.setDate(x.getDate()-k);return x};
const wkey=d=>{const m=monday(d);return m.getFullYear()+'-'+String(m.getMonth()+1).padStart(2,'0')+'-'+String(m.getDate()).padStart(2,'0')};
const addD=(d,n)=>{const x=new Date(d.getTime());x.setDate(x.getDate()+n);return x};
const Q=()=>window.__o37||null;
const notes=()=>{const q=Q();return (S(()=>q.DB().notes)||[]).filter(n=>!n.trash)};
function events(a,b){if(!S(()=>N.calPerm()))return null;const L=S(()=>JSON.parse(N.calList()||'[]'))||[];const hid=new Set((S(()=>LS.get('cal110hide',[]))||[]).map(String));
  const ids=L.filter(c=>c.visible!==false&&!hid.has(String(c.id))).map(c=>c.id);if(!ids.length)return [];return S(()=>JSON.parse(N.calEvents(a,b,ids.join(','))||'[]'))||[]}
/* bir hafta xulosasi (start — dushanba) */
function summary(start){const a=start.getTime(),b=addD(start,7).getTime();const L=notes().filter(n=>{const t=n.created||n.updated||0;return t>=a&&t<b});
  const prevN=notes().filter(n=>{const t=n.created||n.updated||0;return t>=a-7*DAY&&t<a}).length;
  const mood=[0,0,0,0,0];L.forEach(n=>{if(n.mood>=1&&n.mood<=5)mood[n.mood-1]++});const mN=mood.reduce((x,y)=>x+y,0);const avg=mN?mood.reduce((s,c,i)=>s+c*(i+1),0)/mN:0;
  const tags=new Map();L.forEach(n=>(S(()=>window.__o101.tagsOf(n))||[]).forEach(t=>tags.set(t,(tags.get(t)||0)+1)));
  const days=[0,0,0,0,0,0,0];L.forEach(n=>{const t=new Date(n.created||n.updated);days[(t.getDay()+6)%7]++});
  const ev=events(a,b);
  return {start,end:addD(start,6),n:L.length,prevN,mood,mN,avg,tags:[...tags.entries()].sort((x,y)=>y[1]-x[1]).slice(0,5),days,ev:ev==null?null:ev.length,evAll:ev}}
const range=s=>s.start.getDate()+(s.start.getMonth()!==s.end.getMonth()?' '+T(MONg[s.start.getMonth()]):'')+' – '+s.end.getDate()+' '+T(MONg[s.end.getMonth()]);
/* ---------------- ekran ---------------- */
let W=null;
function ensure(){if($$('wk120'))return;const s=document.createElement('section');s.id='wk120';s.className='screen xs wk120';s.setAttribute('aria-label',T('Haftalik xulosa'));
  s.innerHTML='<div class="top"><button type="button" class="ib" id="wkBack" aria-label="'+A(T('Orqaga'))+'">'+S(()=>svg('back'))+'</button><h2>'+A(T('Haftalik xulosa'))+'</h2></div><div class="scroll" id="wkBody"></div>';
  document.body.appendChild(s);$$('wkBack').onclick=close}
function open(start){ensure();W=start?monday(start):addD(monday(new Date()),-7);render();scr('wk120');S(()=>LS.set('wk120seen',wkey(new Date())));S(()=>window.__o125&&__o125.count('diary_week_summary'));const c=$$('wk120c');if(c)c.remove()}
function close(){scr('wk120',false)}
function render(){const B=$$('wkBody');if(!B)return;const s=summary(W),cur=monday(new Date());const isCur=W.getTime()===cur.getTime();
  const mx=Math.max(1,...s.mood),dmx=Math.max(1,...s.days);const diff=s.n-s.prevN;
  B.innerHTML='<div class="wk120n"><button type="button" class="ib" id="wkPrev" aria-label="'+A(T('Oldingi hafta'))+'">‹</button><b>'+A(range(s))+(isCur?' <small>'+A(T('(joriy hafta)'))+'</small>':'')+'</b>'+
     '<button type="button" class="ib" id="wkNext" aria-label="'+A(T('Keyingi hafta'))+'"'+(isCur?' disabled':'')+'>›</button></div>'+
   '<div class="wk120g"><div class="wk120k"><b class="noi18n">'+s.n+'</b><span>'+A(T('yozuv'))+'</span><small>'+(diff===0?A(T('oldingi haftadek')):(diff>0?'+':'')+diff+' '+A(T('oldingi haftaga nisbatan')))+'</small></div>'+
     '<div class="wk120k"><b class="noi18n">'+(s.ev==null?'—':s.ev)+'</b><span>'+A(T('voqea'))+'</span><small>'+A(T(s.ev==null?'kalendarga ruxsat yoʻq':'kalendarda'))+'</small></div>'+
     '<div class="wk120k"><b class="noi18n">'+(s.mN?MOOD[Math.round(s.avg)-1]+' '+s.avg.toFixed(1).replace('.',','):'—')+'</b><span>'+A(T('kayfiyat'))+'</span><small>'+A(s.mN?T('oʻrtacha')+' · '+s.mN+' '+T('ta belgi'):T('belgilanmagan'))+'</small></div></div>'+
   '<h4>'+A(T('Kayfiyat taqsimoti'))+'</h4>'+(s.mN?'<ul class="wk120m" aria-label="'+A(T('Kayfiyat taqsimoti'))+'">'+s.mood.map((c,i)=>'<li><span class="e" aria-hidden="true">'+MOOD[i]+'</span><span class="l">'+A(T(MOODN[i]))+'</span><span class="bar"><i style="width:'+Math.round(100*c/mx)+'%"></i></span><b class="noi18n">'+c+'</b></li>').join('')+'</ul>'
     :'<p class="muted wk120e">'+A(T('Bu haftada kayfiyat belgilanmagan. Yozuvni ochib, yuqoridagi 5 ta belgidan birini tanlang.'))+'</p>')+
   '<h4>'+A(T('Faol kunlar'))+'</h4><div class="wk120d">'+s.days.map((c,i)=>'<span class="'+(c?'on':'')+'" aria-label="'+A(T(WDS[i])+': '+c)+'"><i style="height:'+(c?Math.max(14,Math.round(48*c/dmx)):4)+'px"></i><small>'+A(T(WDS[i]))+'</small></span>').join('')+'</div>'+
   '<h4>'+A(T('Eng koʻp teglar'))+'</h4>'+(s.tags.length?'<div class="wk120t">'+s.tags.map(([t,c])=>'<span class="noi18n">'+A(t)+' <b>×'+c+'</b></span>').join('')+'</div>':'<p class="muted wk120e">'+A(T('Teg yoʻq. Yozuvda #ish, #oila kabi teglar yozing.'))+'</p>')+
   (s.n?'<button type="button" class="tb wk120s" id="wkSave">'+S(()=>svg('notes'))+'<span>'+A(T('Xulosani Kundalikka saqlash'))+'</span></button>':'');
  $$('wkPrev').onclick=()=>{W=addD(W,-7);render()};$$('wkNext').onclick=()=>{if(!isCur){W=addD(W,7);render()}};
  if($$('wkSave'))$$('wkSave').onclick=()=>save(s);S(()=>i18Tree(B))}
function save(s){const q=Q();if(!q)return;const li=x=>'<li>'+x+'</li>';
  const html='<ul>'+li(A(T('Yozuvlar'))+': <b>'+s.n+'</b>')+(s.ev!=null?li(A(T('Voqealar'))+': <b>'+s.ev+'</b>'):'')+(s.mN?li(A(T('Kayfiyat'))+': '+MOOD[Math.round(s.avg)-1]+' '+s.avg.toFixed(1)):'')+
    (s.tags.length?li(A(T('Teglar'))+': '+s.tags.map(([t,c])=>A(t)+' ×'+c).join(', ')):'')+'</ul><p><br></p>';
  close();setTimeout(()=>{S(()=>q.edit(null,{title:'📅 '+T('Haftalik xulosa')+' · '+range(s),html}));S(()=>q.dirty&&q.dirty());toast(T('Xulosa Kundalikka saqlandi'))},150)}
/* ---------------- bildirishnoma: keyingi 4 dushanba 09:00 ---------------- */
const on=()=>S(()=>LS.get('wk120on',true))!==false;
function schedule(){if(!N.noteRemind)return;const m=monday(new Date());
  for(let i=0;i<4;i++){let t=addD(m,7*(i+1));t.setHours(9,0,0,0);
    S(()=>N.noteRemind('wk120_'+i,on()?T('Haftalik xulosa tayyor'):'',on()?T('Oʻtgan hafta: yozuvlar, kayfiyat, voqealar va teglar — koʻrish uchun bosing'):'',on()?t.getTime():0))}}
setTimeout(()=>S(schedule),2500);document.addEventListener('visibilitychange',()=>{if(document.hidden)S(schedule)});
setTimeout(()=>S(()=>{const Ap=window.App;const o=Ap.onOpen;Ap.onOpen=function(sc){if(sc&&/^note:wk120_/.test(String(sc))){setTimeout(()=>open(),200);return}return o&&o.apply(this,arguments)}}),900);
/* ---------------- ilova ichidagi karta (haftaning birinchi ochilishi) ---------------- */
function card(){const cal=$$('cal110');if(!cal)return;let go=$$('wk120go');
  if(!go){go=document.createElement('button');go.type='button';go.id='wk120go';go.className='row1 wk120go';go.onclick=()=>open();cal.after(go)}
  const h='<span class="ri" aria-hidden="true">'+S(()=>svg('chart'))+'</span><b>'+A(T('Haftalik xulosa'))+'<small>'+A(T('Kayfiyat, yozuvlar, voqealar va teglar'))+'</small></b><span class="chev" aria-hidden="true">›</span>';if(go.dataset.h!==h){go.dataset.h=h;go.innerHTML=h;S(()=>i18Tree(go))}
  if(S(()=>LS.get('wk120seen',''))===wkey(new Date())||$$('wk120c'))return;
  const s=summary(addD(monday(new Date()),-7));if(!s.n&&!s.ev)return;
  const c=document.createElement('div');c.id='wk120c';c.className='wk120c';c.setAttribute('role','region');c.setAttribute('aria-label',T('Oʻtgan hafta xulosasi'));
  c.innerHTML='<button type="button" class="wk120co" id="wkCo"><b>'+A(T('Oʻtgan hafta xulosasi tayyor'))+'</b><small>'+s.n+' '+A(T('yozuv'))+(s.ev?' · '+s.ev+' '+A(T('voqea')):'')+(s.mN?' · '+MOOD[Math.round(s.avg)-1]:'')+'</small></button>'+
    '<button type="button" class="ib" id="wkCx" aria-label="'+A(T('Yopish'))+'">✕</button>';
  cal.before(c);$$('wkCo').onclick=()=>open();$$('wkCx').onclick=()=>{S(()=>LS.set('wk120seen',wkey(new Date())));c.remove()};S(()=>i18Tree(c))}
let mq=0;S(()=>new MutationObserver(()=>{if(mq)return;mq=requestAnimationFrame(()=>{mq=0;const q=$$('qd');if(q&&q.classList.contains('on'))S(card)})}).observe(document.body,{childList:true,subtree:true,attributes:true,attributeFilter:['class']}));
/* ---------------- Sozlamalar → Bildirishnomalar ---------------- */
function setHook(){const g=$$('stg_ntf');if(!g||$$('wk120sw'))return;
  g.insertAdjacentHTML('beforeend','<button type="button" class="row1" id="wk120sw" role="switch" aria-checked="'+on()+'"><span class="ri" aria-hidden="true">'+S(()=>svg('chart'))+'</span><b>'+A(T('Haftalik xulosa'))+'<small>'+A(T('Har dushanba 09:00 da — kayfiyat, yozuvlar, voqealar'))+'</small></b><span class="tgl'+(on()?' on':'')+'" aria-hidden="true"></span></button>');
  const b=$$('wk120sw');b.onclick=()=>{const v=!on();S(()=>LS.set('wk120on',v));b.setAttribute('aria-checked',String(v));b.querySelector('.tgl').classList.toggle('on',v);S(schedule);S(()=>vib(10));
    toast(T(v?'Haftalik xulosa dushanba kunlari keladi':'Haftalik xulosa bildirishnomasi oʻchirildi'))};S(()=>i18Tree(b))}
try{const _sr=setRender;setRender=function(){const r=_sr.apply(this,arguments);S(setHook);return r}}catch(e){}
S(()=>{if(typeof App2!=='undefined'&&typeof App2.back==='function'){const _b=App2.back;App2.back=function(){const s=$$('wk120');if(s&&s.classList.contains('on')&&!document.querySelector('.modal.on,#pkSheet.on')){close();return true}return _b.apply(this,arguments)}}});
const TR={'Haftalik xulosa':['Итоги недели','Weekly summary'],'Orqaga':['Назад','Back'],'Oldingi hafta':['Предыдущая неделя','Previous week'],'Keyingi hafta':['Следующая неделя','Next week'],
 '(joriy hafta)':['(текущая неделя)','(this week)'],'yozuv':['записей','entries'],'oldingi haftadek':['как на прошлой неделе','same as last week'],'oldingi haftaga nisbatan':['к прошлой неделе','vs last week'],
 'voqea':['событий','events'],'kalendarga ruxsat yoʻq':['нет доступа к календарю','no calendar access'],'kalendarda':['в календаре','in calendar'],'kayfiyat':['настроение','mood'],'oʻrtacha':['в среднем','average'],
 'ta belgi':['отметок','marks'],'belgilanmagan':['не отмечено','not marked'],'Kayfiyat taqsimoti':['Распределение настроения','Mood distribution'],
 'Yomon':['Плохо','Bad'],'Past':['Неважно','Low'],'Oʻrtacha':['Средне','Okay'],'Yaxshi':['Хорошо','Good'],'Aʼlo':['Отлично','Great'],
 'Bu haftada kayfiyat belgilanmagan. Yozuvni ochib, yuqoridagi 5 ta belgidan birini tanlang.':['На этой неделе настроение не отмечено. Откройте запись и выберите один из 5 значков вверху.','No mood marked this week. Open an entry and pick one of the 5 icons at the top.'],
 'Faol kunlar':['Активные дни','Active days'],'Du':['Пн','Mo'],'Se':['Вт','Tu'],'Ch':['Ср','We'],'Pa':['Чт','Th'],'Ju':['Пт','Fr'],'Sh':['Сб','Sa'],'Ya':['Вс','Su'],
 'Eng koʻp teglar':['Частые теги','Top tags'],'Teg yoʻq. Yozuvda #ish, #oila kabi teglar yozing.':['Тегов нет. Пишите в записях теги вроде #работа, #семья.','No tags. Write tags like #work, #family in entries.'],
 'Xulosani Kundalikka saqlash':['Сохранить итоги в дневник','Save summary to the diary'],'Yozuvlar':['Записи','Entries'],'Voqealar':['События','Events'],'Kayfiyat':['Настроение','Mood'],'Teglar':['Теги','Tags'],
 'Xulosa Kundalikka saqlandi':['Итоги сохранены в дневник','Summary saved to the diary'],'Haftalik xulosa tayyor':['Итоги недели готовы','Your weekly summary is ready'],
 'Oʻtgan hafta: yozuvlar, kayfiyat, voqealar va teglar — koʻrish uchun bosing':['Прошлая неделя: записи, настроение, события и теги — нажмите, чтобы посмотреть','Last week: entries, mood, events and tags — tap to view'],
 'Kayfiyat, yozuvlar, voqealar va teglar':['Настроение, записи, события и теги','Mood, entries, events and tags'],'Oʻtgan hafta xulosasi':['Итоги прошлой недели','Last week summary'],
 'Oʻtgan hafta xulosasi tayyor':['Итоги прошлой недели готовы','Last week’s summary is ready'],'Yopish':['Закрыть','Close'],
 'Har dushanba 09:00 da — kayfiyat, yozuvlar, voqealar':['Каждый понедельник в 09:00 — настроение, записи, события','Every Monday at 09:00 — mood, entries, events'],
 'Haftalik xulosa dushanba kunlari keladi':['Итоги недели будут приходить по понедельникам','Weekly summary will arrive on Mondays'],'Haftalik xulosa bildirishnomasi oʻchirildi':['Уведомление об итогах недели выключено','Weekly summary notification turned off']};
try{for(const k in TR)if(!I18.map.has(k))I18.map.set(k,TR[k])}catch(e){}
window.__o120={open,close,summary,schedule,monday,wkey,card};
})();
