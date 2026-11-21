/* ===================== 11.12 · ext110: Ovoza Diary — toʻliq kalendar (Google, Samsung, Outlook bilan) =====================
   Akmal (21.11.2026): «Ovoza Diary da kalendar jozibali va Google, Microsoft va boshqa kalendarlar bilan sinxronizatsiya qilishim
   va ularning funksionalligini toʻliq taʼminlashi kerak».
   • Telefonga ulangan barcha kalendarlar (CalendarContract): Google, Samsung, Microsoft Exchange/Outlook, CalDAV — oʻqish va yozish;
     oʻzgarish telefon kalendariga yoziladi, Google/Microsoft serveriga provayder oʻzi sinxronlaydi.
   • Oylik koʻrinish: kunlarda rangli voqea chiziqlari, kundalik yozuvlari va kayfiyat; surib oy almashtirish; «Bugun».
   • Kun jadvali: voqealar (vaqt, rang, kalendar, joy) + kundalik yozuvlari; tez qoʻshish.
   • Voqea: nomi, kun boʻyi, boshlanish/tugash, joy, kalendar, eslatma, takrorlash (kunlik, haftalik, ish kunlari, oylik, yillik), izoh;
     tahrirlash, oʻchirish, «Kalendar ilovasida ochish» (taklif qilinganlar, video havola kabi qoʻshimchalar uchun), «Kundalikka yozish».
   • Kalendarlar: koʻrsatish/yashirish, «Hozir sinxronlash», «Hisob qoʻshish (Google, Microsoft)». */
(function(){
const PID=(window.OVZ_PRODUCT&&OVZ_PRODUCT.id)||'ovoza';if(PID!=='diary')return;
const T=s=>{try{return t18(s)}catch(e){return s}};
const S=f=>{try{return f()}catch(e){return null}};
const E=s=>{try{return esc(s)}catch(e){return String(s==null?'':s)}};
const Q=()=>window.__o37||null;
const MON=['Yanvar','Fevral','Mart','Aprel','May','Iyun','Iyul','Avgust','Sentabr','Oktabr','Noyabr','Dekabr'];
const MONg=['yanvar','fevral','mart','aprel','may','iyun','iyul','avgust','sentabr','oktabr','noyabr','dekabr'];
const WD=['Du','Se','Ch','Pa','Ju','Sh','Ya'],WDL=['Yakshanba','Dushanba','Seshanba','Chorshanba','Payshanba','Juma','Shanba'];
const MOOD=['😞','😕','😐','🙂','😄'];
const dk=d=>d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0');
const pd=k=>{const [y,m,d]=k.split('-').map(Number);return new Date(y,m-1,d)};
const hm=t=>{const d=new Date(t);return String(d.getHours()).padStart(2,'0')+':'+String(d.getMinutes()).padStart(2,'0')};
const has=()=>typeof N!=='undefined'&&!!N.calList;
const perm=()=>has()&&!!S(()=>N.calPerm());
let V={m:new Date(new Date().getFullYear(),new Date().getMonth(),1),sel:dk(new Date()),ev:[],cals:[],key:''};
const hidden=()=>new Set((S(()=>LS.get('cal110hide',[]))||[]).map(String));
function cals(){V.cals=perm()?(S(()=>JSON.parse(N.calList()||'[]'))||[]):[];return V.cals}
function load(){if(!perm()){V.ev=[];return}const a=new Date(V.m.getFullYear(),V.m.getMonth(),1-7),b=new Date(V.m.getFullYear(),V.m.getMonth()+1,8);
  const H=hidden(),ids=cals().filter(c=>!H.has(String(c.id))).map(c=>c.id).join(',');
  V.ev=ids?(S(()=>JSON.parse(N.calEvents(a.getTime(),b.getTime(),ids)||'[]'))||[]):[]}
function notes(){const q=Q();if(!q)return[];return (S(()=>q.DB().notes)||[]).filter(n=>!n.trash)}
/* voqea qaysi kunlarga tegishli (koʻp kunlik ham) */
function days(e){const out=[];let s=new Date(e.begin),en=new Date(Math.max(e.end-1,e.begin));
  if(e.allDay){s=new Date(new Date(e.begin).getUTCFullYear(),new Date(e.begin).getUTCMonth(),new Date(e.begin).getUTCDate());const x=new Date(Math.max(e.end-1,e.begin));en=new Date(x.getUTCFullYear(),x.getUTCMonth(),x.getUTCDate())}
  const d=new Date(s.getFullYear(),s.getMonth(),s.getDate());for(let i=0;i<62&&d<=en;i++){out.push(dk(d));d.setDate(d.getDate()+1)}return out}
function index(){const M=new Map(),put=(k,x)=>(M.get(k)||M.set(k,{ev:[],nt:[]}).get(k));V.ev.forEach(e=>days(e).forEach(k=>put(k).ev.push(e)));
  notes().forEach(n=>put(dk(new Date(n.created||n.updated||Date.now()))).nt.push(n));return M}
function grid(){const M=index(),y=V.m.getFullYear(),mo=V.m.getMonth(),first=new Date(y,mo,1),start=(first.getDay()+6)%7,today=dk(new Date());
  let h='<div class="c110g" role="grid">';for(let i=0;i<42;i++){const d=new Date(y,mo,1-start+i),k=dk(d),x=M.get(k)||{ev:[],nt:[]},out=d.getMonth()!==mo,sun=d.getDay()===0;
    const bars=x.ev.slice(0,3).map(e=>'<i style="--c:'+E(e.color||'#3B82F6')+'"></i>').join('')+(x.nt.length&&x.ev.length<3?'<i class="nt"></i>':'');
    const more=x.ev.length+(x.nt.length?1:0)-3;const md=x.nt.find(n=>n.mood);
    h+='<button type="button" role="gridcell" class="c110d'+(out?' out':'')+(k===today?' now':'')+(k===V.sel?' sel':'')+(sun?' sun':'')+'" data-d="'+k+'" aria-label="'+d.getDate()+' '+E(T(MONg[d.getMonth()]))+(x.ev.length?', '+x.ev.length+' '+E(T('voqea')):'')+'">'+
      '<b>'+d.getDate()+'</b>'+(md?'<em>'+MOOD[md.mood-1]+'</em>':'')+'<span class="bars">'+bars+(more>0?'<small>+'+more+'</small>':'')+'</span></button>'}
  return h+'</div>'}
function agenda(){const M=index(),x=M.get(V.sel)||{ev:[],nt:[]},d=pd(V.sel);
  const ev=x.ev.slice().sort((a,b)=>(b.allDay-a.allDay)||a.begin-b.begin);
  let h='<div class="c110a"><div class="c110ah"><b>'+d.getDate()+'</b><span>'+E(T(WDL[d.getDay()]))+'<small>'+E(T(MONg[d.getMonth()]))+' '+d.getFullYear()+'</small></span></div>';
  if(!ev.length&&!x.nt.length)h+='<p class="c110e muted">'+E(T('Bu kunda reja va yozuv yoʻq'))+'</p>';
  ev.forEach((e,i)=>{h+='<button type="button" class="c110i" data-e="'+i+'"><span class="t">'+(e.allDay?E(T('Kun boʻyi')):hm(e.begin)+'<small>'+hm(e.end)+'</small>')+'</span><i style="--c:'+E(e.color||'#3B82F6')+'"></i><span class="x"><b class="noi18n">'+E(e.title||T('(nomsiz)'))+'</b><small class="noi18n">'+E([e.calName,e.loc].filter(Boolean).join(' · '))+(e.rrule?' · ↻':'')+'</small></span></button>'});
  x.nt.forEach(n=>{h+='<button type="button" class="c110i nt" data-n="'+E(n.id)+'"><span class="t">'+hm(n.created||n.updated||0)+'</span><i></i><span class="x"><b class="noi18n">'+(n.mood?MOOD[n.mood-1]+' ':'')+E(n.title||T('Nomsiz qayd'))+'</b><small>'+E(T('Kundalik yozuvi'))+'</small></span></button>'});
  h+='<div class="c110q"><input type="text" id="c110qi" maxlength="200" placeholder="'+E(d.getDate()+'-'+T(MONg[d.getMonth()])+'ga qoʻshish')+'"><button type="button" class="ib" id="c110qa" aria-label="'+E(T('Voqea qoʻshish'))+'">'+S(()=>svg('plus'))+'</button></div>';
  return h+'</div>'}
function permCard(){if(!has())return '';if(perm())return '';
  return '<div class="c110p"><b>'+E(T('Google, Samsung va Outlook kalendarlaringiz shu yerda'))+'</b><p>'+E(T('Ruxsat bersangiz, telefoningizdagi barcha kalendarlar koʻrinadi; qoʻshgan voqealaringiz ular bilan avtomatik sinxronlanadi.'))+'</p><button type="button" class="tb pri" id="c110pa">'+E(T('Ruxsat berish'))+'</button></div>'}
function render(){const qd=document.getElementById('qd');if(!qd)return;const sc=qd.querySelector('.scroll')||qd;let c=document.getElementById('cal110');
  if(!c){c=document.createElement('div');c.id='cal110';const old=document.getElementById('dCalWrap');if(old&&old.parentNode===sc)sc.insertBefore(c,old);else sc.insertBefore(c,sc.firstChild)}
  load();const y=V.m.getFullYear(),mo=V.m.getMonth();
  c.innerHTML='<div class="c110h"><button type="button" class="ib" id="c110p" aria-label="'+E(T('Oldingi oy'))+'">‹</button><h3>'+E(T(MON[mo]))+' <span>'+y+'</span></h3><button type="button" class="ib" id="c110n" aria-label="'+E(T('Keyingi oy'))+'">›</button>'+
    '<span class="sp"></span><button type="button" class="tb sm" id="c110t">'+E(T('Bugun'))+'</button>'+(has()?'<button type="button" class="ib" id="c110c" aria-label="'+E(T('Kalendarlar'))+'">'+S(()=>svg('gear'))+'</button>':'')+'</div>'+
    permCard()+'<div class="c110w">'+WD.map((w,i)=>'<span'+(i===6?' class="sun"':'')+'>'+E(T(w))+'</span>').join('')+'</div>'+grid()+agenda();
  bind(c);S(()=>i18Tree(c));S(()=>window.__o101&&__o101.decorate())}
function bind(c){const q=id=>c.querySelector('#'+id);
  q('c110p').onclick=()=>shift(-1);q('c110n').onclick=()=>shift(1);
  q('c110t').onclick=()=>{const t=new Date();V.m=new Date(t.getFullYear(),t.getMonth(),1);V.sel=dk(t);render()};
  if(q('c110c'))q('c110c').onclick=calSheet;if(q('c110pa'))q('c110pa').onclick=()=>S(()=>N.calAsk());
  c.querySelectorAll('.c110d').forEach(b=>b.onclick=()=>{const k=b.dataset.d,d=pd(k);V.sel=k;if(d.getMonth()!==V.m.getMonth())V.m=new Date(d.getFullYear(),d.getMonth(),1);S(()=>vib(6));render()});
  const ev=index().get(V.sel)||{ev:[]};const evs=ev.ev.slice().sort((a,b)=>(b.allDay-a.allDay)||a.begin-b.begin);
  c.querySelectorAll('.c110i[data-e]').forEach(b=>b.onclick=()=>editor(evs[+b.dataset.e]));
  c.querySelectorAll('.c110i[data-n]').forEach(b=>b.onclick=()=>S(()=>Q().edit(b.dataset.n)));
  const qi=q('c110qi'),add=()=>{const t=(qi.value||'').trim();editor(null,t)};q('c110qa').onclick=add;qi.onkeydown=e=>{if(e.key==='Enter'){e.preventDefault();add()}};
  const g=c.querySelector('.c110g');let x0=0,y0=0;g.addEventListener('touchstart',e=>{x0=e.touches[0].clientX;y0=e.touches[0].clientY},{passive:true});
  g.addEventListener('touchend',e=>{const dx=e.changedTouches[0].clientX-x0,dy=e.changedTouches[0].clientY-y0;if(Math.abs(dx)>60&&Math.abs(dx)>Math.abs(dy)*1.4)shift(dx<0?1:-1)},{passive:true})}
function shift(n){V.m=new Date(V.m.getFullYear(),V.m.getMonth()+n,1);const s=pd(V.sel);if(s.getMonth()!==V.m.getMonth())V.sel=dk(new Date(V.m.getFullYear(),V.m.getMonth(),Math.min(s.getDate(),28)));
  const c=document.getElementById('cal110');if(c){c.classList.remove('sl-l','sl-r');void c.offsetWidth;c.classList.add(n>0?'sl-l':'sl-r')}render()}
/* ---------- voqea muharriri ---------- */
const REM=[[-1,'Yoʻq'],[0,'Vaqtida'],[5,'5 daqiqa oldin'],[10,'10 daqiqa oldin'],[15,'15 daqiqa oldin'],[30,'30 daqiqa oldin'],[60,'1 soat oldin'],[1440,'1 kun oldin']];
const REP=[['','Takrorlanmaydi'],['FREQ=DAILY','Har kuni'],['FREQ=WEEKLY;BYDAY=MO,TU,WE,TH,FR','Ish kunlari (Du–Ju)'],['FREQ=WEEKLY','Har hafta'],['FREQ=MONTHLY','Har oy'],['FREQ=YEARLY','Har yil']];
const ymd=t=>dk(new Date(t)),utcYmd=t=>{const d=new Date(t);return d.getUTCFullYear()+'-'+String(d.getUTCMonth()+1).padStart(2,'0')+'-'+String(d.getUTCDate()).padStart(2,'0')};
function editor(e,title){if(!has()){toast(T('Ilovaning yangi versiyasi kerak'));return}if(!perm()){S(()=>N.calAsk());return}
  const W=cals().filter(c=>c.writable);if(!W.length){toast(T('Yozish mumkin boʻlgan kalendar topilmadi — Google yoki Microsoft hisobini qoʻshing'));return}
  const now=new Date(),sd=pd(V.sel);if(!e){const h=V.sel===dk(now)?now.getHours()+1:9;sd.setHours(h,0,0,0)}
  const b=e?e.begin:sd.getTime(),en=e?e.end:b+3600000,all=e?e.allDay:false,rem=e?S(()=>N.calRemind(e.id)):10,rr=e?(e.rrule||''):'';
  const defCal=e?e.cal:(S(()=>LS.get('cal110def',null))||(W.find(c=>c.primary&&/google/i.test(c.type))||W.find(c=>c.primary)||W[0]).id);
  let m=document.getElementById('ev110');if(m)m.remove();m=document.createElement('div');m.id='ev110';m.className='ev110';m.setAttribute('role','dialog');m.setAttribute('aria-modal','true');
  const opt=(L,v)=>L.map(([k,t])=>'<option value="'+E(k)+'"'+(String(k)===String(v)?' selected':'')+'>'+E(T(t))+'</option>').join('');
  m.innerHTML='<div class="ev110b"><div class="ev110h"><button type="button" class="tb" id="evX">'+E(T('Bekor qilish'))+'</button><b>'+E(T(e?'Voqea':'Yangi voqea'))+'</b><button type="button" class="tb pri" id="evS">'+E(T('Saqlash'))+'</button></div>'+
   '<input class="evT" id="evT" maxlength="200" placeholder="'+E(T('Nomi'))+'" value="'+E(e?e.title||'':title||'')+'">'+
   '<label class="evR"><span>'+E(T('Kun boʻyi'))+'</span><input type="checkbox" id="evA"'+(all?' checked':'')+'></label>'+
   '<div class="evR2"><span>'+E(T('Boshlanishi'))+'</span><input type="date" id="evSd" value="'+(all?utcYmd(b):ymd(b))+'"><input type="time" id="evSt" value="'+hm(b)+'"></div>'+
   '<div class="evR2"><span>'+E(T('Tugashi'))+'</span><input type="date" id="evEd" value="'+(all?utcYmd(Math.max(en-1,b)):ymd(en))+'"><input type="time" id="evEt" value="'+hm(en)+'"></div>'+
   '<label class="evR"><span>'+E(T('Joy'))+'</span><input type="text" id="evL" maxlength="200" value="'+E(e&&e.loc||'')+'"></label>'+
   '<label class="evR"><span>'+E(T('Kalendar'))+'</span><select id="evC">'+W.map(c=>'<option value="'+c.id+'"'+(String(c.id)===String(defCal)?' selected':'')+'>'+E(c.name+(c.account&&c.account!==c.name?' · '+c.account:''))+'</option>').join('')+'</select></label>'+
   '<label class="evR"><span>'+E(T('Eslatma'))+'</span><select id="evM">'+opt(REM,rem==null?10:rem)+'</select></label>'+
   '<label class="evR"><span>'+E(T('Takrorlash'))+'</span><select id="evP">'+opt(REP,REP.some(x=>x[0]===rr)?rr:'')+(rr&&!REP.some(x=>x[0]===rr)?'<option value="'+E(rr)+'" selected>'+E(T('Maxsus'))+'</option>':'')+'</select></label>'+
   '<textarea id="evD" rows="3" placeholder="'+E(T('Izoh'))+'">'+E(e&&e.desc||'')+'</textarea>'+
   (e&&e.rrule?'<p class="muted evN">'+E(T('Takrorlanuvchi voqea — oʻzgarish butun seriyaga tegishli'))+'</p>':'')+
   '<div class="evF">'+(e?'<button type="button" class="tb" id="evO">'+E(T('Kalendar ilovasida ochish'))+'</button>':'')+'<button type="button" class="tb" id="evJ">'+E(T('Kundalikka yozish'))+'</button>'+(e?'<button type="button" class="tb dng" id="evDel">'+E(T('Oʻchirish'))+'</button>':'')+'</div></div>';
  document.body.appendChild(m);requestAnimationFrame(()=>m.classList.add('on'));
  const g=id=>m.querySelector('#'+id),close=()=>{m.classList.remove('on');setTimeout(()=>m.remove(),200)};
  const syncAll=()=>{const a=g('evA').checked;g('evSt').hidden=a;g('evEt').hidden=a};syncAll();g('evA').onchange=syncAll;
  g('evSd').onchange=()=>{if(g('evEd').value<g('evSd').value)g('evEd').value=g('evSd').value};
  g('evX').onclick=close;m.onclick=ev=>{if(ev.target===m)close()};
  g('evS').onclick=()=>{const t=g('evT').value.trim();if(!t){g('evT').focus();toast(T('Nomini yozing'));return}const a=g('evA').checked;
    let B,En;if(a){const [y,mo,d]=g('evSd').value.split('-').map(Number),[y2,mo2,d2]=g('evEd').value.split('-').map(Number);B=Date.UTC(y,mo-1,d);En=Date.UTC(y2,mo2-1,d2)+86400000}
    else{B=new Date(g('evSd').value+'T'+(g('evSt').value||'09:00')).getTime();En=new Date(g('evEd').value+'T'+(g('evEt').value||'10:00')).getTime();if(!(En>B))En=B+3600000}
    if(!(B>0)){toast(T('Sanani tekshiring'));return}
    const o={cal:+g('evC').value,title:t,begin:B,end:En,allDay:a,loc:g('evL').value.trim(),desc:g('evD').value.trim(),rrule:g('evP').value,remind:+g('evM').value};if(e)o.id=e.id;
    const id=S(()=>N.calSave(JSON.stringify(o)));if(!(id>0)){toast(T('Saqlab boʻlmadi — kalendarga yozish ruxsatini tekshiring'));return}
    S(()=>LS.set('cal110def',o.cal));S(()=>vib(15));close();S(()=>N.calSync());V.sel=a?utcYmd(B):ymd(B);const d=pd(V.sel);V.m=new Date(d.getFullYear(),d.getMonth(),1);render();toast(T(e?'Voqea yangilandi':'Voqea qoʻshildi'))};
  if(g('evDel'))g('evDel').onclick=async()=>{const y=await askSheet(T('Voqea oʻchirilsinmi?'),(e.rrule?T('Takrorlanuvchi voqeaning barcha takrorlari oʻchadi.')+' ':'')+T('U Google yoki Microsoft kalendaridan ham oʻchadi.'),{ok:T('Oʻchirish'),danger:true});
    if(!y)return;S(()=>N.calDelete(e.id));close();S(()=>N.calSync());render();toast(T('Voqea oʻchirildi'))};
  if(g('evO'))g('evO').onclick=()=>S(()=>N.calOpen(e.id,e.begin));
  g('evJ').onclick=()=>{const t=g('evT').value.trim()||T('Yozuv');close();S(()=>Q().edit(null,{title:t,html:'<p>'+E(new Date(pd(V.sel)).toLocaleDateString())+(g('evL').value?' · '+E(g('evL').value):'')+'</p><p><br></p>'}))};
  setTimeout(()=>{if(!e)S(()=>g('evT').focus())},250)}
/* ---------- kalendarlar roʻyxati ---------- */
function calSheet(){if(!perm()){S(()=>N.calAsk());return}const L=cals(),H=hidden();
  let m=document.getElementById('cl110');if(m)m.remove();m=document.createElement('div');m.id='cl110';m.className='ev110';
  const groups={};L.forEach(c=>{const k=c.account||T('Telefon');(groups[k]=groups[k]||[]).push(c)});
  m.innerHTML='<div class="ev110b"><div class="ev110h"><span></span><b>'+E(T('Kalendarlar'))+'</b><button type="button" class="tb pri" id="clX">'+E(T('Tayyor'))+'</button></div>'+
    Object.keys(groups).map(a=>'<h5 class="noi18n">'+E(a)+'</h5>'+groups[a].map(c=>'<label class="clR"><i style="--c:'+E(c.color)+'"></i><span class="noi18n">'+E(c.name)+'</span>'+(c.writable?'':'<small>'+E(T('faqat koʻrish'))+'</small>')+'<input type="checkbox" data-c="'+c.id+'"'+(H.has(String(c.id))?'':' checked')+'></label>').join('')).join('')+
    (L.length?'':'<p class="muted">'+E(T('Telefonda kalendar topilmadi.'))+'</p>')+
    '<div class="evF"><button type="button" class="tb" id="clS">'+E(T('Hozir sinxronlash'))+'</button><button type="button" class="tb" id="clA">'+E(T('Hisob qoʻshish (Google, Microsoft)'))+'</button></div>'+
    '<p class="muted clH">'+E(T('Microsoft Outlook kalendari: Outlook ilovasi → Sozlamalar → hisob → «Kalendarlarni sinxronlash» yoqilsa, shu yerda koʻrinadi.'))+'</p></div>';
  document.body.appendChild(m);requestAnimationFrame(()=>m.classList.add('on'));
  m.querySelectorAll('[data-c]').forEach(x=>x.onchange=()=>{const h=hidden();x.checked?h.delete(x.dataset.c):h.add(x.dataset.c);S(()=>LS.set('cal110hide',[...h]))});
  const close=()=>{m.classList.remove('on');setTimeout(()=>m.remove(),200);render()};m.querySelector('#clX').onclick=close;m.onclick=ev=>{if(ev.target===m)close()};
  m.querySelector('#clS').onclick=()=>{S(()=>N.calSync());toast(T('Sinxronlash soʻraldi — bir necha soniyada yangilanadi'));setTimeout(render,4000)};
  m.querySelector('#clA').onclick=()=>S(()=>N.calAddAccount())}
/* ---------- hayot sikli ---------- */
const qdOn=()=>{const q=document.getElementById('qd');return !!(q&&q.classList.contains('on'))};
setTimeout(()=>S(()=>{const A=window.App;const o=A.onCalPerm;A.onCalPerm=function(st){if(st==='ok'){S(()=>N.calSync());toast(T('Kalendarlar ulandi'))}else toast(T('Ruxsat berilmadi — kalendarlar koʻrinmaydi'));render();return o&&o.apply(this,arguments)}}),400);
let q0=0;S(()=>new MutationObserver(()=>{if(!qdOn()||document.getElementById('cal110'))return;clearTimeout(q0);q0=setTimeout(()=>S(render),50)}).observe(document.body,{childList:true,subtree:true,attributes:true,attributeFilter:['class']}));
document.addEventListener('visibilitychange',()=>{if(!document.hidden&&qdOn())setTimeout(()=>S(render),300)});
S(()=>{if(typeof App2!=='undefined'&&typeof App2.back==='function'){const _b=App2.back;App2.back=function(){for(const id of ['ev110','cl110']){const m=document.getElementById(id);if(m){m.classList.remove('on');setTimeout(()=>m.remove(),200);if(id==='cl110')render();return true}}return _b.apply(this,arguments)}}});
const TR={'Yanvar':['Январь','January'],'Fevral':['Февраль','February'],'Mart':['Март','March'],'Aprel':['Апрель','April'],'May':['Май','May'],'Iyun':['Июнь','June'],'Iyul':['Июль','July'],'Avgust':['Август','August'],'Sentabr':['Сентябрь','September'],'Oktabr':['Октябрь','October'],'Noyabr':['Ноябрь','November'],'Dekabr':['Декабрь','December'],
 'Du':['Пн','Mo'],'Se':['Вт','Tu'],'Ch':['Ср','We'],'Pa':['Чт','Th'],'Ju':['Пт','Fr'],'Sh':['Сб','Sa'],'Ya':['Вс','Su'],
 'Yakshanba':['Воскресенье','Sunday'],'Dushanba':['Понедельник','Monday'],'Seshanba':['Вторник','Tuesday'],'Chorshanba':['Среда','Wednesday'],'Payshanba':['Четверг','Thursday'],'Juma':['Пятница','Friday'],'Shanba':['Суббота','Saturday'],
 'voqea':['событий','events'],'Bu kunda reja va yozuv yoʻq':['В этот день нет планов и записей','No plans or entries on this day'],'Kun boʻyi':['Весь день','All day'],'(nomsiz)':['(без названия)','(untitled)'],
 'Kundalik yozuvi':['Запись дневника','Diary entry'],'Voqea qoʻshish':['Добавить событие','Add event'],'Google, Samsung va Outlook kalendarlaringiz shu yerda':['Ваши календари Google, Samsung и Outlook — здесь','Your Google, Samsung and Outlook calendars, here'],
 'Ruxsat bersangiz, telefoningizdagi barcha kalendarlar koʻrinadi; qoʻshgan voqealaringiz ular bilan avtomatik sinxronlanadi.':['С разрешением здесь будут видны все календари телефона; ваши события будут синхронизироваться с ними автоматически.','With permission, all calendars on your phone appear here, and events you add sync with them automatically.'],
 'Ruxsat berish':['Разрешить','Allow'],'Bugun':['Сегодня','Today'],'Kalendarlar':['Календари','Calendars'],'Oldingi oy':['Предыдущий месяц','Previous month'],'Keyingi oy':['Следующий месяц','Next month'],
 'Voqea':['Событие','Event'],'Yangi voqea':['Новое событие','New event'],'Nomi':['Название','Title'],'Boshlanishi':['Начало','Starts'],'Tugashi':['Конец','Ends'],'Joy':['Место','Location'],'Kalendar':['Календарь','Calendar'],
 'Eslatma':['Напоминание','Reminder'],'Takrorlash':['Повтор','Repeat'],'Izoh':['Примечание','Notes'],'Yoʻq':['Нет','None'],'Vaqtida':['В момент события','At the time'],'5 daqiqa oldin':['За 5 минут','5 minutes before'],
 '10 daqiqa oldin':['За 10 минут','10 minutes before'],'15 daqiqa oldin':['За 15 минут','15 minutes before'],'30 daqiqa oldin':['За 30 минут','30 minutes before'],'1 soat oldin':['За 1 час','1 hour before'],'1 kun oldin':['За 1 день','1 day before'],
 'Takrorlanmaydi':['Не повторять','Does not repeat'],'Har kuni':['Каждый день','Every day'],'Ish kunlari (Du–Ju)':['По будням (Пн–Пт)','Weekdays (Mon–Fri)'],'Har hafta':['Каждую неделю','Every week'],'Har oy':['Каждый месяц','Every month'],'Har yil':['Каждый год','Every year'],'Maxsus':['Особый','Custom'],
 'Takrorlanuvchi voqea — oʻzgarish butun seriyaga tegishli':['Повторяющееся событие — изменение применится ко всей серии','Recurring event — changes apply to the whole series'],
 'Kalendar ilovasida ochish':['Открыть в приложении календаря','Open in the calendar app'],'Kundalikka yozish':['Записать в дневник','Write in the diary'],'Oʻchirish':['Удалить','Delete'],
 'Nomini yozing':['Введите название','Enter a title'],'Sanani tekshiring':['Проверьте дату','Check the date'],'Saqlab boʻlmadi — kalendarga yozish ruxsatini tekshiring':['Не удалось сохранить — проверьте разрешение на календарь','Could not save — check calendar permission'],
 'Voqea yangilandi':['Событие обновлено','Event updated'],'Voqea qoʻshildi':['Событие добавлено','Event added'],'Voqea oʻchirilsinmi?':['Удалить событие?','Delete the event?'],
 'Takrorlanuvchi voqeaning barcha takrorlari oʻchadi.':['Будут удалены все повторения события.','All repeats of the event will be deleted.'],'U Google yoki Microsoft kalendaridan ham oʻchadi.':['Оно удалится и из календаря Google или Microsoft.','It will also be removed from the Google or Microsoft calendar.'],
 'Voqea oʻchirildi':['Событие удалено','Event deleted'],'Yozish mumkin boʻlgan kalendar topilmadi — Google yoki Microsoft hisobini qoʻshing':['Нет календаря для записи — добавьте аккаунт Google или Microsoft','No writable calendar — add a Google or Microsoft account'],
 'Tayyor':['Готово','Done'],'faqat koʻrish':['только просмотр','view only'],'Telefonda kalendar topilmadi.':['На телефоне нет календарей.','No calendars on this phone.'],'Hozir sinxronlash':['Синхронизировать сейчас','Sync now'],
 'Hisob qoʻshish (Google, Microsoft)':['Добавить аккаунт (Google, Microsoft)','Add account (Google, Microsoft)'],
 'Microsoft Outlook kalendari: Outlook ilovasi → Sozlamalar → hisob → «Kalendarlarni sinxronlash» yoqilsa, shu yerda koʻrinadi.':['Календарь Microsoft Outlook: в приложении Outlook → Настройки → аккаунт → включите «Синхронизировать календари», и он появится здесь.','Microsoft Outlook calendar: in the Outlook app → Settings → account → turn on “Sync calendars” and it appears here.'],
 'Sinxronlash soʻraldi — bir necha soniyada yangilanadi':['Синхронизация запрошена — обновится через несколько секунд','Sync requested — it will refresh in a few seconds'],'Kalendarlar ulandi':['Календари подключены','Calendars connected'],
 'Ruxsat berilmadi — kalendarlar koʻrinmaydi':['Разрешение не дано — календари не видны','Permission denied — calendars are hidden'],'Telefon':['Телефон','Phone'],'Yozuv':['Запись','Entry']};
try{for(const k in TR)if(!I18.map.has(k))I18.map.set(k,TR[k])}catch(e){}
window.__o110={render,editor,calSheet,state:()=>V,index,days};
})();
