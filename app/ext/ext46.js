/* ===================== v8.9 · ext46: Profil 2.0 — bugungi holat, mening ishlarim, maʼlumotlar xavfsizligi, tezkor sozlamalar ===================== */
(function(){
const T=s=>{try{return t18(s)}catch(e){return s}};
const safe=f=>{try{return f()}catch(e){return null}};
function ring(p,lbl){const r=26,c=2*Math.PI*r,o=c*(1-Math.max(0,Math.min(1,p)));
  return '<svg class="pfring" viewBox="0 0 64 64" aria-hidden="true"><circle cx="32" cy="32" r="'+r+'" class="rb"/><circle cx="32" cy="32" r="'+r+'" class="rf" stroke-dasharray="'+c.toFixed(1)+'" stroke-dashoffset="'+o.toFixed(1)+'"/><text x="32" y="37" text-anchor="middle">'+lbl+'</text></svg>'}
function today(){const plan=safe(()=>todayPlan())||[],done=plan.filter(x=>x.ok).length,xp=safe(()=>xpOf(dayS()))||0,due=safe(()=>dueN())||0,st=safe(()=>streak())||0;
  const lrn=safe(()=>window.__o84.learner())!==false;
  const meta=(lrn?xp+' XP · ':'')+'🔥 '+st+' '+T('kun')+(lrn&&due?' · '+due+' '+T('ta soʻz takrorlashni kutmoqda'):'');
  return '<div class="card2 pftd"><div class="pftdh">'+ring(plan.length?done/plan.length:0,done+'/'+plan.length)+'<div><h3>'+T('Bugun')+'</h3><p class="muted">'+meta+'</p></div></div>'+
   '<div class="pfplan">'+plan.map((x,i)=>'<button data-pi="'+i+'" class="'+(x.ok?'ok':'')+'"><span aria-hidden="true">'+(x.ok?'✓':'○')+'</span>'+esc(T(x.n))+'</button>').join('')+'</div></div>'}
function works(){
  const qd=safe(()=>{const o=window.__o37;o.load();return o.DB().notes.filter(n=>!n.trash)})||[];
  const lastQ=qd.slice().sort((a,b)=>(b.updated||0)-(a.updated||0))[0];
  const B=safe(()=>window.__o34.BOOKS())||{},nb=Object.keys(B).length,st=LS.get('lbState',{}),rid=(st.recent||[]).find(id=>B[id]),rb=rid&&B[rid],rp=rid&&st.prog&&st.prog[rid]||{};
  const au=safe(()=>JSON.parse(N.auList&&N.auList()||'[]'))||[],dur=au.reduce((a,x)=>a+(x.dur||0),0);
  const own=safe(()=>lib.length)||0,known=safe(()=>{const ls=lvStats();return LV.reduce((a,L)=>a+ls[L].k,0)})||0;
  const pw46=(window.OVZ_PRODUCT||{}).works;const tile=(k,ic,t,big,sub)=>Array.isArray(pw46)&&!pw46.includes(k)?'':'<button class="pfw" data-w="'+k+'"><span class="pfwi" aria-hidden="true">'+ic+'</span><b>'+big+'</b><span>'+T(t)+'</span><small>'+sub+'</small></button>';
  return '<div class="card2"><h3>'+T('Mening ishlarim')+'</h3><div class="pfws">'+
    tile('qd','📝','Qaydlar',qd.length,lastQ?esc((lastQ.title||T('Nomsiz qayd')).slice(0,28)):T('Hali yoʻq'))+
    tile('kt','📚','Kutubxona',nb,rb?T('Davom etish')+': '+esc((rb.title||rb.name||'').slice(0,22))+(rp.pg?' · '+rp.pg+'-'+T('bet'):''):T('Kitob qoʻshing'))+
    tile('au','🎧','Audiolar',au.length,dur?Math.round(dur/60000)+' '+T('daq'):T('Hali yoʻq'))+
    (safe(()=>window.__o84.learner())!==false
      ? tile('dic','🔤','Lugʻat',known,T('yod olingan')+(own?' · '+own+' '+T('oʻzimniki'):''))
      : tile('dic','🔤','Lugʻat',own||known,own?T('soʻz')+(T('oʻzimniki')?' · '+T('oʻzimniki'):''):T('soʻz qidirish')))+'</div></div>'}
function safety(){const bk=localStorage.getItem('bkFile'),sn=safe(()=>N.syncName&&N.syncName())||'',so=+(localStorage.getItem('syncOk')||0);
  const okk=!!(sn||bk);
  return '<div class="card2 pfsafe'+(okk?' ok':'')+'"><h3>'+(okk?'🛡️ ':'⚠️ ')+T('Maʼlumotlaringiz')+'</h3><p class="muted">'+
   (sn?T('Sinxron fayl')+': <b class="noi18n">'+esc(sn)+'</b>'+(so?' · '+new Date(so).toLocaleString():''):T('Sinxron fayl ulanmagan — telefon yoʻqolsa, qaydlar va lugʻat tiklanmaydi.'))+
   (bk?'<br>'+T('Oxirgi zaxira fayli')+': '+esc(bk):'')+'</p><div class="rowb wrap"><button class="tb'+(okk?'':' pri')+'" id="pfBk">'+T('Zaxira va sinxron')+'</button></div></div>'}
function quick(){const L={uz:'Oʻzbekcha',ru:'Русский',en:'English'}[typeof uiLang!=='undefined'?uiLang:'uz']||'';
  const rows=[['lang','🌐','Ilova tili',L],['theme','🌓','Mavzu',''],['voice','🔊','Ovoz va oʻqish',''],['rem','🔔','Eslatmalar',''],['priv','🔒','Maxfiylik',''],['help','💬','Yordam va xato hisoboti','']];
  return '<div class="card2 pfq"><h3>'+T('Sozlamalar')+'</h3>'+rows.map(r=>'<button class="pfqr" data-q="'+r[0]+'"><span aria-hidden="true">'+r[1]+'</span><b>'+T(r[2])+'</b><small class="noi18n">'+esc(r[3])+'</small>'+svg('next')+'</button>').join('')+'</div>'}
function go(k){scr('pf',false);
  if(k==='qd'){try{navTo('qd')}catch(e){}window.__o37.qdOpen()}else if(k==='kt'){try{navTo('kt')}catch(e){}window.__o34.ktOpen()}
  else if(k==='au'){try{auOpen()}catch(e){}}else if(k==='dic'){$('openLib').click()}}
function setScroll(sel){setOpen();setTimeout(()=>{const el=typeof sel==='function'?sel():$(sel);if(el){el.scrollIntoView({block:'center'});el.classList.add('pfhl');setTimeout(()=>el.classList.remove('pfhl'),1600)}},120)}
try{const _pr=pfRender;pfRender=function(){const r=_pr.apply(this,arguments);try{const B=$('pfBody'),h=B.querySelector('.pfh');if(!h)return r;
  h.insertAdjacentHTML('afterend',today()+works()+safety());B.insertAdjacentHTML('beforeend',quick());
  B.querySelectorAll('[data-pi]').forEach(b=>b.onclick=()=>{const p=safe(()=>todayPlan())||[];const x=p[+b.dataset.pi];if(x&&x.go){scr('pf',false);x.go()}});
  B.querySelectorAll('[data-w]').forEach(b=>b.onclick=()=>go(b.dataset.w));
  $('pfBk').onclick=()=>{scr('pf',false);setScroll(()=>$('syncSec')||($('bkNow')&&$('bkNow').closest('.sec')))};
  B.querySelectorAll('[data-q]').forEach(b=>b.onclick=()=>{const q=b.dataset.q;scr('pf',false);
    if(q==='rem')setScroll('remOn');else if(q==='priv'){setOpen();setTimeout(()=>{const x=document.querySelector('#abPriv,[data-k="privacy"]');if(x)x.click()},150)}
    else if(q==='help'){setScroll(()=>$('dgSec')||document.querySelector('#set .sec:last-of-type'))}else setOpen()});
  i18Tree(B)}catch(e){try{console.error('pf2',e)}catch(x){}}return r}}catch(e){}
const TR={'Bugun':['Сегодня','Today'],'Ismingizni kiriting':['Введите имя','Enter your name'],'kun':['дн.','days'],'ta soʻz takrorlashni kutmoqda':['слов ждут повторения','words due for review'],'Mening ishlarim':['Мои материалы','My work'],
 'Hali yoʻq':['Пока нет','None yet'],'Davom etish':['Продолжить','Continue'],'bet':['стр.','p.'],'Kitob qoʻshing':['Добавьте книгу','Add a book'],'daq':['мин','min'],'yod olingan':['выучено','learned'],'oʻzimniki':['своих','own'],'soʻz':['слов','words'],'soʻz qidirish':['поиск слов','look up words'],
 'Maʼlumotlaringiz':['Ваши данные','Your data'],'Sinxron fayl ulanmagan — telefon yoʻqolsa, qaydlar va lugʻat tiklanmaydi.':['Файл синхронизации не подключён — при потере телефона заметки и словарь не восстановить.','No sync file — if the phone is lost, notes and vocabulary cannot be restored.'],
 'Oxirgi zaxira fayli':['Последняя резервная копия','Last backup file'],'Zaxira va sinxron':['Резервная копия и синхронизация','Backup and sync'],'Sozlamalar':['Настройки','Settings'],'Ilova tili':['Язык приложения','App language'],'Mavzu':['Тема','Theme'],
 'Ovoz va oʻqish':['Голос и чтение','Voice and reading'],'Eslatmalar':['Напоминания','Reminders'],'Maxfiylik':['Конфиденциальность','Privacy'],'Yordam va xato hisoboti':['Помощь и отчёт об ошибке','Help and error report'],'Qaydlar':['Заметки','Notes'],'Kutubxona':['Библиотека','Library'],'Audiolar':['Аудио','Audio'],'Lugʻat':['Словарь','Dictionary']};
try{for(const k in TR)if(!I18.map.has(k))I18.map.set(k,TR[k])}catch(e){}
})();
