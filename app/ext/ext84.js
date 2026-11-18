/* 10.6 · ext84: shaxsiylashtirilgan kunlik reja va seriya, bosh ekran va Profilni unifikatsiya (31.10.2026, Akmal topshirig'i).
   1) Seriya (🔥) endi faqat til oʻrganish emas — diktovka, kitob tinglash/oʻqish, qayd, suhbat tarjimoni ham «faol kun» hisoblanadi.
   2) Kunlik reja foydalanuvchi maqsadlariga qarab tuziladi (onboarding: profile.purposes):
        dict → «Diktovka», read/audio → «Kitob: 10 daqiqa», notes/work → «Qayd», til oʻrganish maqsadlari → mavjud oʻquv vazifalari (eng keraklilari).
      Maqsad tanlanmagan boʻlsa — soʻnggi 30 kundagi faoliyatdan aniqlanadi.
   3) Bosh ekran: orb va pastki menyu bilan takrorlanadigan katta plitkalar (Diktovka/Kutubxona/Lugʻat) olib tashlandi;
      oʻrganmaydigan foydalanuvchida «Bilim indeksi» va «Darajangizni aniqlang» koʻrsatilmaydi.
   4) Profil: takrorlar birlashtirildi — ikkinchi statistika qatori (vaqt, darslar, seriya), «Marralar» (Nishonlar bilan bir xil),
      XP izohi olib tashlandi; oʻquv kartalari bitta «Oʻrganish» boʻlimiga yigʻildi va oʻrganmaydigan foydalanuvchida yashiriladi. */
(function(){
const safe=f=>{try{return f()}catch(e){}};
const T=s=>{try{return t18(s)}catch(e){return s}};
const TR={'Diktovka':['Диктовка','Dictation'],'Kitob: 10 daqiqa':['Книга: 10 минут','Book: 10 minutes'],'Qayd yozish':['Написать заметку','Write a note'],
 'Suhbat tarjimoni':['Переводчик беседы','Conversation translator'],'Oʻrganish':['Обучение','Learning'],'Eng uzun seriya':['Самая длинная серия','Longest streak'],
 'Diktovka: bajarildi':['Диктовка: выполнено','Dictation: done'],'Diktovka: bir marta gapiring':['Диктовка: скажите что-нибудь','Dictation: speak once'],
 'Kitob: bajarildi':['Книга: выполнено','Book: done'],'Qayd: bajarildi':['Заметка: выполнено','Note: done']};
try{for(const k in TR)if(!I18.map.has(k))I18.map.set(k,TR[k])}catch(e){}
const LEARN=['en','ru','uz','vocab','ielts','pron','gram','school'];
const A=()=>LS.get('act84',{});
function mark(k,v){const a=A(),d=dkey();const o=a[d]=a[d]||{};o[k]=(o[k]||0)+(v||1);
  const ks=Object.keys(a).sort();while(ks.length>400)delete a[ks.shift()];LS.set('act84',a)}
const purposes=()=>{try{const p=(LS.get('profile',{})||{}).purposes;return Array.isArray(p)?p:[]}catch(e){return []}};
function learnedRecently(){try{const now=Date.now();for(let i=0;i<30;i++){const s=stats[dkey(new Date(now-i*864e5))];if(s&&(s.n||s.r||s.k||s.d||s.g||s.rd||s.il||s.ks))return true}}catch(e){}return false}
function learner(){const p=purposes();if(p.length)return p.some(x=>LEARN.includes(x));return learnedRecently()}
function uses(k){const p=purposes();if(p.length)return p.includes(k);const a=A();return Object.values(a).some(o=>o[k])}
/* --- faoliyat qayd etish --- */
safe(()=>{const m=document.getElementById('mic');if(m)new MutationObserver(()=>{if(m.classList.contains('listening'))mark('dict')}).observe(m,{attributes:true,attributeFilter:['class']})});
setInterval(()=>{if(document.hidden)return;safe(()=>{const R=window.__o34&&__o34.R;if(R&&R.playing)mark('read',30)});
  safe(()=>{const kr=document.getElementById('kr');if(kr&&kr.classList.contains('on')&&!(window.__o34&&__o34.R&&__o34.R.playing))mark('read',30)})},30000);
safe(()=>{new MutationObserver(()=>{const qe=document.getElementById('qe');if(qe&&qe.classList.contains('on')&&!qe.dataset.m84){qe.dataset.m84='1';mark('notes')}else if(qe&&!qe.classList.contains('on'))delete qe.dataset.m84;
  const cv=document.getElementById('cv81');if(cv&&cv.classList.contains('on')&&!cv.dataset.m84){cv.dataset.m84='1';mark('conv')}else if(cv&&!cv.classList.contains('on'))delete cv.dataset.m84}).observe(document.body,{subtree:true,attributes:true,attributeFilter:['class']})});
/* --- seriya: istalgan foydali faoliyat --- */
const _streak=streak;
function activeOn(d){const k=dkey(d);const s=stats[k];if(s&&(s.n||s.r||s.k||s.d||s.g||s.rd||s.il))return true;const o=A()[k];return !!(o&&(o.dict||o.words||o.read>=60||o.notes||o.conv))}
streak=function(){let n=0,d=new Date();if(!activeOn(d))d=new Date(d-864e5);let g=0;while(activeOn(d)&&g++<4000){n++;d=new Date(d-864e5)}return Math.max(n,safe(()=>_streak())||0)};
function longest(){const a=A();const days=new Set(Object.keys(a).filter(k=>{const o=a[k];return o.dict||o.words||o.read>=60||o.notes||o.conv}));
  try{Object.keys(stats).forEach(k=>{const s=stats[k];if(s&&(s.n||s.r||s.k||s.d||s.g||s.rd||s.il))days.add(k)})}catch(e){}
  const L=[...days].sort();let best=0,cur=0,prev=null;L.forEach(k=>{const t=Date.parse(k);cur=prev!=null&&Math.round((t-prev)/864e5)===1?cur+1:1;best=Math.max(best,cur);prev=t});return best}
/* --- shaxsiy kunlik reja --- */
const _plan=todayPlan;
todayPlan=function(){const o=A()[dkey()]||{},out=[];
  if(uses('dict')||!purposes().length&&!learner())out.push({id:'u_dict',n:'Diktovka',ok:!!(o.dict||o.words),t:(o.dict||o.words)?T('Diktovka: bajarildi'):T('Diktovka: bir marta gapiring'),go:()=>safe(()=>window.__o80.startDict())});
  if(uses('read')||uses('audio'))out.push({id:'u_read',n:'Kitob',ok:(o.read||0)>=600,t:(o.read||0)>=600?T('Kitob: bajarildi'):T('Kitob: 10 daqiqa')+' · '+Math.floor((o.read||0)/60)+' / 10',go:()=>safe(()=>navTo('kt'))});
  if(uses('notes')||uses('work'))out.push({id:'u_note',n:'Qayd',ok:!!o.notes,t:o.notes?T('Qayd: bajarildi'):T('Qayd yozish'),go:()=>safe(()=>navTo('qd'))});
  if(learner()){let L=safe(()=>_plan())||[];const p=purposes();
    if(p.length&&!p.includes('gram'))L=L.filter(x=>x.id!=='gr');if(p.length&&!p.includes('pron'))L=L.filter(x=>x.id!=='pr');
    if(p.length&&!p.includes('ielts')&&!p.includes('school'))L=L.filter(x=>x.id!=='ks'||p.includes('en'));
    L=L.filter(x=>x.id!=='min');out.push(...L.slice(0,Math.max(2,6-out.length)))}
  if(!out.length)out.push({id:'u_dict',n:'Diktovka',ok:!!(o.dict||o.words),t:(o.dict||o.words)?T('Diktovka: bajarildi'):T('Diktovka: bir marta gapiring'),go:()=>safe(()=>window.__o80.startDict())});
  return out};
/* --- bosh ekran va Profilni tozalash --- */
function hubTidy(){const H=document.getElementById('hub');if(!H)return;safe(tileTag);const L=learner();
  H.classList.toggle('nolearn84',!L);H.classList.add('tidy84');
  H.querySelectorAll('#hubSum .sec').forEach(x=>{if(/Darajangizni aniqlang|Даражангизни|Определите|Find your level/i.test(x.textContent))x.classList.add('plc84')})}
function head(c){const h=c.querySelector('h3,h4,b');return h?h.textContent.trim():''}
function pfTidy(){const P=document.getElementById('pf');if(!P||!P.classList.contains('on'))return;const sc=P.querySelector('.scroll')||P;const L=learner();
  const cards=[...sc.children];
  cards.forEach(c=>{const t=(c.innerText||'').trim();
    if(c.classList.contains('pfg')&&/Oʻquv vaqti|Darslar|Joriy seriya/.test(t))c.classList.add('hid84');
    if(c.classList.contains('card2')&&/^Marralar/.test(head(c)||t))c.classList.add('hid84');
    if(c.classList.contains('muted')&&/^XP:/.test(t))c.classList.add('hid84');
    const learn=c.classList.contains('pfpl')||c.id==='pfGrow'||c.id==='pfCert'||c.classList.contains('wk')||/^(Kurslarim|Erkin tezlikda)/.test(head(c)||t)||c.classList.contains('pfg')&&/Yod olingan/.test(t)||/^☕/.test(t);
    if(learn)c.classList.add('learn84');c.classList.toggle('hid84l',learn&&!L)});
  ['pfSes','pfLb'].forEach(id=>{const e=document.getElementById(id);if(e)e.classList.toggle('hid84',!L)});
  /* oʻquv kartalari bitta «Oʻrganish» sarlavhasi ostida */
  if(L){const first=sc.querySelector('.learn84:not(.hid84)');if(first&&!sc.querySelector('#lrnH84')){const h=document.createElement('h4');h.id='lrnH84';h.className='sec84';h.textContent=T('Oʻrganish');first.before(h)}
    const ls=[...sc.querySelectorAll('.learn84')];const anchor=sc.querySelector('#lrnH84');if(anchor){let at=anchor;ls.forEach(x=>{if(at.nextElementSibling!==x)at.after(x);at=x})}}
  else{const h=sc.querySelector('#lrnH84');if(h)h.remove()}
  /* «Bugun» kartasiga eng uzun seriya */
  const td=sc.querySelector('.pftd p.muted');if(td&&!td.dataset.l84){td.dataset.l84='1';const b=longest();if(b>1)td.insertAdjacentText('beforeend',' · '+T('Eng uzun seriya')+': '+b)}}
let tq=0;try{new MutationObserver(()=>{clearTimeout(tq);tq=setTimeout(()=>{safe(hubTidy);safe(pfTidy)},60)}).observe(document.body,{childList:true,subtree:true})}catch(e){}
setTimeout(()=>{safe(hubTidy);safe(pfTidy)},500);

/* Bosh ekran plitkalari: takrorlar (pastki menyu / orb / sarlavhadagi tugmalar) yashiriladi; oʻrganmaydiganlarga oʻquv plitkalari oʻrniga bitta «Oʻrganish» */
const DUP=['Matnni ovoz bilan oʻqish','Kutubxona','Lugʻat','Ovozli daftar','Profil','Sozlamalar'];
const LRN=['Kurs (darslik)','Takrorlash','Mashqlar','Diktant','Talaffuz','Grammatika','Oʻqish','IELTS','Daraja testi','Bilim oʻsishi','Soʻz daftari'];
function tileTag(){const t=document.getElementById('hubTiles');if(!t)return;let H=null;try{H=HUB}catch(e){}if(!H)return;const L=learner();
  [...t.children].forEach((b,i)=>{if(!b.classList.contains('tile'))return;const nm=H[i]&&H[i][1];if(!nm)return;b.dataset.k84=nm;
    const hide=DUP.includes(nm)||(!L&&LRN.includes(nm));b.classList.toggle('hid84t',hide)})}
try{const _hr=hubRender;hubRender=function(){const r=_hr.apply(this,arguments);safe(tileTag);return r}}catch(e){}
window.__o84={tileTag,learner,uses,mark,streak:()=>streak(),longest,plan:()=>todayPlan(),A,pfTidy,hubTidy};
})();
