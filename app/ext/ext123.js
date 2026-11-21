/* ===================== 11.13 · ext123: Ovoza English — kunlik 10 daqiqalik reja va talaffuz natijalari tarixi =====================
   Akmal tasdiqlagan taklif (21.11.2026).
   1) Bosh ekranda «Bugungi reja · 10 daqiqa» kartasi (ext53 dagi «Bugungi dars» bloki oʻrnida): 5 ta yangi soʻz,
      1 ta talaffuz mashqi (ext100 __o100.start — 5 ta oʻrganilayotgan soʻz), 1 ta tinglash mashqi (diktant, 5 ta soʻz);
      har birida ✓ belgisi, umumiy holat «2/3». Bajarilganini kunlik statistika (stats: n+k, pr, d) koʻrsatadi.
   2) «Talaffuz natijalari»: har bir talaffuz urinishi bahosi (prScore, ext100 ishonch bilan) kunlar boʻyicha saqlanadi
      (LS 'prh123' {sana:[yigʻindi, soni]}, 180 kun, zaxiraga kiradi); oxirgi 14 kun ustunli diagrammasi, haftalik oʻrtacha
      (4 hafta), oldingi haftaga nisbatan oʻzgarish, qiyin soʻzlar va ularni mashq qilish. */
(function(){
const PID=(window.OVZ_PRODUCT&&OVZ_PRODUCT.id)||'ovoza';
const T=s=>{try{return t18(s)}catch(e){return s}};
const S=f=>{try{return f()}catch(e){return null}};
const A=s=>String(s==null?'':s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const $$=id=>document.getElementById(id);
const dk=d=>{d=d||new Date();return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0')};
const addD=(d,n)=>{const x=new Date(d.getFullYear(),d.getMonth(),d.getDate());x.setDate(x.getDate()+n);return x};
try{if(!BK_KEYS.includes('prh123'))BK_KEYS.push('prh123')}catch(e){}
/* ---------------- talaffuz bahosini yozish (barcha mahsulotlarda — Talaffuz mashqi bor joyda) ---------------- */
const H=()=>S(()=>LS.get('prh123',{}))||{};
function record(p,day){if(!(p>=0))return;const h=H(),k=day||dk();const v=h[k]||[0,0];v[0]+=Math.max(0,Math.min(100,Math.round(p)));v[1]++;h[k]=v;
  const ks=Object.keys(h).sort();while(ks.length>180)delete h[ks.shift()];S(()=>LS.set('prh123',h))}
try{const _pd=prDone;prDone=function(heard){const r=_pd.apply(this,arguments);S(()=>{const it=pr.q[pr.i];if(it&&heard){const s=prScore(it.t,heard);if(s&&s.p!=null)record(s.p)}});return r}}catch(e){}
function series(n){const out=[],h=H(),t=new Date();for(let i=n-1;i>=0;i--){const d=addD(t,-i),v=h[dk(d)];out.push({d,avg:v&&v[1]?Math.round(v[0]/v[1]):null,n:v?v[1]:0})}return out}
function avgOf(L){let s=0,n=0;L.forEach(x=>{if(x.n){s+=x.avg*x.n;n+=x.n}});return n?Math.round(s/n):null}
function weeks(k){const out=[];const all=series(7*k);for(let i=0;i<k;i++){const L=all.slice(i*7,i*7+7);out.push({from:L[0].d,to:L[6].d,avg:avgOf(L),n:L.reduce((a,x)=>a+x.n,0)})}return out}
if(PID!=='english'&&PID!=='ovoza'){window.__o123={record,series,weeks};return}
/* ---------------- natijalar ekrani ---------------- */
function ensure(){if($$('prh123'))return;const s=document.createElement('section');s.id='prh123';s.className='screen xs prh123';s.setAttribute('aria-label',T('Talaffuz natijalari'));
  s.innerHTML='<div class="top"><button type="button" class="ib" id="phBack" aria-label="'+A(T('Orqaga'))+'">'+S(()=>svg('back'))+'</button><h2>'+A(T('Talaffuz natijalari'))+'</h2></div><div class="scroll" id="phBody"></div>';
  document.body.appendChild(s);$$('phBack').onclick=close}
function open(){ensure();render();scr('prh123');S(()=>window.__o125&&__o125.count('en_pron_history'))}
function close(){scr('prh123',false)}
function chart(L){const W=340,Hh=140,P=22,bw=(W-P)/L.length;let g='';
  [50,75,100].forEach(v=>{const y=Hh-v/100*(Hh-16);g+='<line x1="'+P+'" x2="'+W+'" y1="'+y+'" y2="'+y+'" class="gl"/><text x="0" y="'+(y+4)+'" class="ax">'+v+'</text>'});
  L.forEach((x,i)=>{const X=P+i*bw;if(x.avg!=null){const h=Math.max(3,x.avg/100*(Hh-16));g+='<rect x="'+(X+3)+'" y="'+(Hh-h)+'" width="'+(bw-6)+'" height="'+h+'" rx="4" class="'+(x.avg>=75?'b1':x.avg>=50?'b2':'b3')+'"/><text x="'+(X+bw/2)+'" y="'+(Hh-h-4)+'" class="vl">'+x.avg+'</text>'}
    else g+='<rect x="'+(X+3)+'" y="'+(Hh-3)+'" width="'+(bw-6)+'" height="3" rx="1.5" class="b0"/>';
    g+='<text x="'+(X+bw/2)+'" y="'+(Hh+14)+'" class="dl">'+x.d.getDate()+'</text>'});
  const desc=L.filter(x=>x.avg!=null).map(x=>x.d.getDate()+': '+x.avg+'%').join(', ')||T('maʼlumot yoʻq');
  return '<svg class="ph123c" viewBox="0 0 '+W+' '+(Hh+20)+'" role="img" aria-label="'+A(T('Oxirgi 14 kun')+' — '+desc)+'">'+g+'</svg>'}
function render(){const B=$$('phBody');if(!B)return;const L=series(14),w=weeks(4),a7=avgOf(L.slice(7)),a0=avgOf(L.slice(0,7));const hard=S(()=>window.__o100.hardList())||[];
  const tot=L.reduce((s,x)=>s+x.n,0);
  B.innerHTML='<div class="ph123k"><div><b class="noi18n">'+(a7==null?'—':a7+'%')+'</b><span>'+A(T('Oxirgi 7 kun oʻrtacha'))+'</span>'+
     (a7!=null&&a0!=null?'<small class="'+(a7>=a0?'up':'dn')+'">'+(a7>=a0?'▲ +':'▼ ')+(a7-a0)+' '+A(T('oldingi haftaga nisbatan'))+'</small>':'')+'</div>'+
     '<div><b class="noi18n">'+L.slice(7).reduce((s,x)=>s+x.n,0)+'</b><span>'+A(T('urinish (7 kun)'))+'</span></div></div>'+
   '<h4>'+A(T('Oxirgi 14 kun'))+'</h4>'+(tot?chart(L):'<p class="muted">'+A(T('Hali natija yoʻq. Talaffuz mashqini bajaring — har bir urinish bahosi shu yerda saqlanadi.'))+'</p>')+
   '<h4>'+A(T('Haftalik oʻrtacha'))+'</h4><ul class="ph123w">'+w.slice().reverse().map((x,i)=>'<li><span>'+A(i===0?T('Shu hafta (7 kun)'):x.from.getDate()+'.'+String(x.from.getMonth()+1).padStart(2,'0')+' – '+x.to.getDate()+'.'+String(x.to.getMonth()+1).padStart(2,'0'))+'</span><span class="bar"><i style="width:'+(x.avg||0)+'%"></i></span><b class="noi18n">'+(x.avg==null?'—':x.avg+'%')+'</b></li>').join('')+'</ul>'+
   (hard.length?'<h4>'+A(T('Qiyin soʻzlaringiz'))+'</h4><p class="noi18n ph123h">'+A(hard.slice(0,10).join(', '))+'</p><button type="button" class="tb pri ph123b" id="phHard">'+S(()=>svg('mic2'))+'<span>'+A(T('Qiyin soʻzlarni mashq qilish'))+'</span></button>':'')+
   '<button type="button" class="tb ph123b" id="phGo">'+S(()=>svg('mic2'))+'<span>'+A(T('Talaffuz mashqi'))+'</span></button>';
  if($$('phHard'))$$('phHard').onclick=()=>{close();S(()=>window.__o100.start(hard.map(w=>({t:w,kind:'word',tr:''})),T('Qiyin soʻzlar')))};
  $$('phGo').onclick=()=>{close();prGo()};S(()=>i18Tree(B))}
/* ---------------- kunlik reja kartasi ---------------- */
function words5(){return (S(()=>{baseLoad();return base.filter(e=>stOf(e)===1&&e.en&&!/\s/.test(e.en)).slice(-5)})||[]).map(e=>({t:e.en,kind:'word',tr:e.uz||''}))}
function prGo(){const w=words5();if(w.length>=3)S(()=>window.__o100.start(w,T('Bugungi talaffuz')));else S(()=>prStart())}
function liGo(){const w=(S(()=>{baseLoad();return base.filter(e=>stOf(e)===1&&e.en).slice(-5)})||[]);if(w.length>=3)S(()=>dcStart(w.map(e=>({t:e.en,kind:'word',tr:e.uz||'',e})),T('Bugungi tinglash')));else S(()=>dcStart())}
function plan(){const s=S(()=>dayS())||{},h=H()[dk()];const nw=(s.n||0)+(s.k||0),pn=Math.max(s.pr||0,h?h[1]:0),dn=s.d||0;
  return [{id:'w5',t:'5 ta yangi soʻz',sub:Math.min(nw,5)+'/5',ok:nw>=5,ic:'grad',go:()=>{S(()=>studyRender());S(()=>scr('study'))}},
          {id:'pr',t:'Talaffuz mashqi',sub:Math.min(pn,5)+'/5 '+T('soʻz'),ok:pn>=5,ic:'mic2',go:prGo},
          {id:'li',t:'Tinglash: diktant',sub:Math.min(dn,5)+'/5 '+T('soʻz'),ok:dn>=5,ic:'headset',go:liGo}]}
function card(){if(PID!=='english')return;const hub=$$('hub');if(!hub||!hub.classList.contains('on'))return;const sc=hub.querySelector('.scroll');if(!sc)return;
  const L=plan(),d=L.filter(x=>x.ok).length;let c=$$('pl123');
  if(!c){c=document.createElement('div');c.id='pl123';c.className='pl123';c.setAttribute('role','region');c.setAttribute('aria-label',T('Bugungi reja · 10 daqiqa'));const top=$$('hubTop'),hero=$$('hero80');
    if(top&&top.parentNode===sc)sc.insertBefore(c,top);else if(hero&&hero.parentNode===sc)hero.after(c);else sc.insertBefore(c,sc.firstChild)}
  const html='<div class="pl123h"><b>'+A(T('Bugungi reja · 10 daqiqa'))+'</b><span class="noi18n">'+d+'/'+L.length+'</span></div><ul>'+L.map((x,i)=>'<li><button type="button" class="pl123i'+(x.ok?' ok':'')+'" data-i="'+i+'" aria-label="'+A(T(x.t)+': '+(x.ok?T('bajarildi'):x.sub))+'">'+
      '<span class="ck" aria-hidden="true">'+(x.ok?'✓':S(()=>svg(x.ic)))+'</span><span class="tx"><b>'+A(T(x.t))+'</b><small>'+A(x.ok?T('bajarildi'):x.sub)+'</small></span><span class="chev" aria-hidden="true">›</span></button></li>').join('')+'</ul>'+
    '<button type="button" class="pl123r" id="pl123h">'+S(()=>svg('chart'))+'<span>'+A(T('Talaffuz natijalari'))+'</span></button>';
  if(c.dataset.h!==html){c.dataset.h=html;c.innerHTML=html;c.querySelectorAll('[data-i]').forEach(b=>b.onclick=()=>{S(()=>vib(10));const x=plan()[+b.dataset.i];S(()=>window.__o125&&__o125.count('en_plan_'+x.id));x.go()});$$('pl123h').onclick=open;S(()=>i18Tree(c))}}
if(PID==='english'){document.documentElement.classList.add('pl123on');
  let mq=0;S(()=>new MutationObserver(()=>{if(mq)return;mq=setTimeout(()=>{mq=0;S(card)},120)}).observe(document.body,{childList:true,subtree:true,attributes:true,attributeFilter:['class']}));
  setTimeout(()=>S(card),900);document.addEventListener('visibilitychange',()=>{if(!document.hidden)setTimeout(()=>S(card),300)})}
S(()=>{if(typeof App2!=='undefined'&&typeof App2.back==='function'){const _b=App2.back;App2.back=function(){const s=$$('prh123');if(s&&s.classList.contains('on')&&!document.querySelector('.modal.on,#pkSheet.on')){close();return true}return _b.apply(this,arguments)}}});
const TR={'Talaffuz natijalari':['Результаты произношения','Pronunciation results'],'Orqaga':['Назад','Back'],'Oxirgi 14 kun':['Последние 14 дней','Last 14 days'],'maʼlumot yoʻq':['нет данных','no data'],
 'Oxirgi 7 kun oʻrtacha':['Среднее за 7 дней','7-day average'],'oldingi haftaga nisbatan':['к прошлой неделе','vs last week'],'urinish (7 kun)':['попыток (7 дней)','attempts (7 days)'],
 'Hali natija yoʻq. Talaffuz mashqini bajaring — har bir urinish bahosi shu yerda saqlanadi.':['Результатов пока нет. Выполните упражнение — оценка каждой попытки сохранится здесь.','No results yet. Do a pronunciation exercise — every attempt’s score is saved here.'],
 'Haftalik oʻrtacha':['Среднее по неделям','Weekly average'],'Shu hafta (7 kun)':['Эта неделя (7 дней)','This week (7 days)'],'Qiyin soʻzlaringiz':['Ваши трудные слова','Your difficult words'],
 'Qiyin soʻzlarni mashq qilish':['Тренировать трудные слова','Practise difficult words'],'Talaffuz mashqi':['Упражнение на произношение','Pronunciation exercise'],'Qiyin soʻzlar':['Трудные слова','Difficult words'],
 'Bugungi talaffuz':['Произношение на сегодня','Today’s pronunciation'],'Bugungi tinglash':['Аудирование на сегодня','Today’s listening'],'5 ta yangi soʻz':['5 новых слов','5 new words'],'soʻz':['слов','words'],
 'Tinglash: diktant':['Аудирование: диктант','Listening: dictation'],'Bugungi reja · 10 daqiqa':['План на сегодня · 10 минут','Today’s plan · 10 minutes'],'bajarildi':['выполнено','done']};
try{for(const k in TR)if(!I18.map.has(k))I18.map.set(k,TR[k])}catch(e){}
window.__o123={record,series,weeks,open,close,plan,card};
})();
