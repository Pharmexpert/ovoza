/* ===================== v10.0 · ext52: Haftalik statistika va «Kamchiligim qayerda» · Kontent paketlari (lugʻat, matn, yangiliklar) ===================== */
(function(){
const T=s=>{try{return t18(s)}catch(e){return s}};
const Lg=(k,d)=>LS.get(k,d),Sv=(k,v)=>LS.set(k,v);
const nat=(f,...a)=>{try{return typeof N[f]==='function'?N[f](...a):undefined}catch(e){return undefined}};
const api=(p,b)=>{try{return window.__o49&&window.__o49.api?window.__o49.api(p,b):Promise.resolve(null)}catch(e){return Promise.resolve(null)}};
const online=()=>{try{return typeof N.isOnline==='function'?N.isOnline()!==false:navigator.onLine!==false}catch(e){return true}};
const pc=(a,b)=>b?Math.round(100*a/b):0;
const wkKey=d=>{d=d||new Date();const x=new Date(d);x.setDate(x.getDate()-((x.getDay()+6)%7));return x.getFullYear()+'-'+String(x.getMonth()+1).padStart(2,'0')+'-'+String(x.getDate()).padStart(2,'0')};
try{['packs','packsAt','wkSum','statsWk'].forEach(k=>{if(!BK_KEYS.includes(k))BK_KEYS.push(k)})}catch(e){}

/* ===================== 1. Haftalik statistika va tahlil ===================== */
function agg(days){const o={xp:0,words:0,d:0,dOk:0,g:0,gOk:0,pr:0,prOk:0,rq:0,rqOk:0,rd:0,r:0,t:0,act:0,ks:0};
  days.forEach(x=>{const s=x.s||{};o.xp+=xpOf(s);o.words+=(s.n||0)+(s.k||0);['d','dOk','g','gOk','pr','prOk','rq','rqOk','rd','r','t','ks'].forEach(k=>o[k]+=s[k]||0);if(xpOf(s)>0)o.act++});o.min=Math.round(o.t/60);return o}
function prevDays(n,off){const out=[];for(let i=n+off-1;i>=off;i--){const d=new Date(Date.now()-i*DAY);out.push({d,k:dkey(d),s:dayS(d)})}return out}
function go(fn){return ()=>{try{scr('trk',false)}catch(e){}try{fn()}catch(e){toast(T('Boʻlimni ochib boʻlmadi'))}}}
/** Kamchiliklar roʻyxati: [{ic,t,sub,act,label,ok}] */
function weak(A,n){const W=[];const LVs=typeof LV!=='undefined'?LV:['A1','A2','B1','B2','C1','C2'];
  const err={d:A.d-A.dOk,g:A.g-A.gOk,pr:A.pr-A.prOk,rq:A.rq-A.rqOk};const NM={d:'Diktant',g:'Grammatika',pr:'Talaffuz',rq:'Oʻqish savollari'};
  const worst=Object.keys(err).filter(k=>err[k]>0).sort((a,b)=>err[b]-err[a])[0];
  if(worst)W.push({ic:'⚠️',t:T('Eng koʻp xato')+': '+T(NM[worst]),sub:err[worst]+' '+T('ta xato')+' / '+A[worst]+' · '+n+' '+T('kun'),act:{d:()=>dcStart(),g:()=>grOpen(),pr:()=>prStart(),rq:()=>rdOpen()}[worst],label:'Mashq qilish'});
  if(A.d>=5&&pc(A.dOk,A.d)<75)W.push({ic:'✍️',t:T('Diktant aniqligi')+' '+pc(A.dOk,A.d)+'%',sub:T('Maqsad: 90%. Sekin («toshbaqa») tinglab yozing.'),act:()=>dcStart(),label:'Diktant'});
  if(A.pr>=5&&pc(A.prOk,A.pr)<75)W.push({ic:'🎤',t:T('Talaffuz balli')+' '+pc(A.prOk,A.pr)+'%',sub:T('Soʻzni avval tinglang, soʻng takrorlang.'),act:()=>prStart(),label:'Talaffuz'});
  if(A.g>=5&&pc(A.gOk,A.g)<75)W.push({ic:'📘',t:T('Grammatika')+' '+pc(A.gOk,A.g)+'%',sub:T('Qoidani qayta oʻqib, mashqni takrorlang.'),act:()=>grOpen(),label:'Grammatika'});
  try{const ls=lvStats(),tg=typeof goals!=='undefined'&&goals.target||'B2',ti=LVs.indexOf(tg);let wl=null,wv=2;
    LVs.forEach((L,i)=>{if(i>ti)return;const o=ls[L];if(!o||!o.tot)return;const v=(o.k+o.l*.5)/o.tot;if(o.l>0&&v<wv){wv=v;wl=L}});
    if(wl)W.push({ic:'🅰',t:T('Eng zaif daraja')+': '+wl,sub:ls[wl].k+' / '+ls[wl].tot+' '+T('yod olingan')+' · '+ls[wl].l+' '+T('oʻrganilmoqda'),act:()=>{try{stSc.lv=wl;LS.set('stSc',stSc)}catch(e){}navTo('lib');setTimeout(()=>$('libStudy').click(),120)},label:'Oʻrganish'})}catch(e){}
  try{const du=dueN();if(du>=15)W.push({ic:'🔁',t:T('Kam takrorlangan soʻzlar')+': '+du,sub:T('Takrorlash kechiksa, soʻzlar unutiladi.'),act:()=>{navTo('lib');setTimeout(()=>$('libCards').click(),120)},label:'Takrorlash'})}catch(e){}
  if(n>=7&&A.act<4)W.push({ic:'📅',t:T('Muntazamlik')+': '+A.act+' / '+n+' '+T('kun'),sub:T('Har kuni 10 daqiqa — haftada 4+ kun.'),act:()=>navTo('hub'),label:'Bugungi reja'});
  if(A.rd===0&&n>=7)W.push({ic:'📖',t:T('Bu davrda matn oʻqilmagan'),sub:T('Oʻqish tezligi va soʻz boyligi uchun haftada 2 matn.'),act:()=>rdOpen(),label:'Oʻqish'});
  if(!W.length)W.push({ic:'✅',t:T('Jiddiy kamchilik yoʻq'),sub:T('Shu surʼatda davom eting!'),ok:true});return W}
let per=Lg('wk52per',7);
function cardHtml(){const n=per,D=lastDays(n),P=prevDays(n,n),A=agg(D),B=agg(P),ar=(a,b)=>!b&&!a?'':'<em class="'+(a>=b?'up':'dn')+'">'+(a>=b?'↑':'↓')+' '+Math.abs(b?Math.round(100*(a-b)/b):100)+'%</em>';
  const W=weak(A,n);const pts=D.map((x,i)=>[i,xpOf(x.s)]);
  return '<div class="sec wk52" id="wk52"><div class="wkh"><h4 style="margin:0">'+svg('chart')+T('Haftalik statistika')+'</h4><div class="chips" id="wk52p"><button data-p="7" aria-pressed="'+(n===7)+'">7 '+T('kun')+'</button><button data-p="30" aria-pressed="'+(n===30)+'">30 '+T('kun')+'</button></div></div>'+
   '<div class="wkg"><div class="wkk"><b>'+A.xp+'</b><span>XP</span>'+ar(A.xp,B.xp)+'</div><div class="wkk"><b>'+A.words+'</b><span>'+T('soʻz')+'</span>'+ar(A.words,B.words)+'</div><div class="wkk"><b>'+A.min+'′</b><span>'+T('daqiqa')+'</span>'+ar(A.min,B.min)+'</div><div class="wkk"><b>'+A.act+'/'+n+'</b><span>'+T('faol kun')+'</span>'+ar(A.act,B.act)+'</div></div>'+
   (typeof lineSvg==='function'?lineSvg(pts,320,64):'')+
   '<p class="muted" style="font-size:.8rem;margin:4px 0 8px">'+T('Diktant')+' '+pc(A.dOk,A.d)+'% ('+A.d+') · '+T('Talaffuz')+' '+pc(A.prOk,A.pr)+'% ('+A.pr+') · '+T('Grammatika')+' '+pc(A.gOk,A.g)+'% ('+A.g+') · '+T('Oʻqish')+' '+A.rd+' · '+T('Darslar')+' '+A.ks+'</p>'+
   '<h4 style="margin:6px 0 2px">🎯 '+T('Kamchiligim qayerda')+'</h4>'+W.map((w,i)=>'<div class="wkw'+(w.ok?' ok':'')+'"><span class="ic" aria-hidden="true">'+w.ic+'</span><div><b>'+esc(w.t)+'</b><small>'+esc(w.sub)+'</small></div>'+(w.act?'<button class="tb" data-w="'+i+'">'+T(w.label||'Mashq qilish')+'</button>':'')+'</div>').join('')+
   wkSumHtml()+'</div>'}
function wkSumHtml(){const Wk=lastDays(7),A=agg(Wk),P=agg(prevDays(7,7));if(!P.xp&&!A.xp)return '';
  return '<div class="wksum">📬 <b>'+T('Haftalik xulosa')+'</b>: '+T('oʻtgan hafta')+' '+P.xp+' XP, '+P.words+' '+T('soʻz')+', '+P.min+' '+T('daqiqa')+' · '+T('bu hafta')+' '+A.xp+' XP. '+(A.xp>=P.xp?T('Oʻsish bor — davom eting!'):T('Biroz sekinlashdi — bugun 10 daqiqa ajrating.'))+'</div>'}
function inject(){const B=$('trkBody');if(!B||$('wk52'))return;const c=document.createElement('div');c.innerHTML=cardHtml();const el=c.firstElementChild;B.prepend(el);
  $('wk52p').onclick=e=>{const b=e.target.closest('button');if(!b)return;per=+b.dataset.p;Sv('wk52per',per);el.remove();inject()};
  const W=weak(agg(lastDays(per)),per);el.querySelectorAll('[data-w]').forEach(b=>b.onclick=go(W[+b.dataset.w].act));i18Tree(el)}
try{const _tr=trkRender;trkRender=function(){const r=_tr.apply(this,arguments);try{inject()}catch(e){try{console.error('wk52',e)}catch(x){}}return r}}catch(e){}
/* dushanba: haftalik xulosa (bir marta) */
function monday(){try{const d=new Date();if(d.getDay()!==1)return;const k=wkKey(d);if(Lg('wkSum','')===k)return;const P=agg(prevDays(7,7));if(!P.xp)return;Sv('wkSum',k);
  toast('📬 '+T('Haftalik xulosa')+': '+P.xp+' XP · '+P.words+' '+T('soʻz')+' · '+P.min+' '+T('daqiqa'),T('Natijalar'),()=>{try{trkOpen()}catch(e){}})}catch(e){}}
/* anonim yuborish (faqat ping yoqilgan boʻlsa), haftada bir */
async function sendStats(){if(Lg('pingOff',false)||!online())return;const k=wkKey();if(Lg('statsWk','')===k)return;const o49=window.__o49;if(!o49||!o49.api)return;
  const days=prevDays(7,0).map(x=>{const s=x.s||{};return {d:x.k,xp:xpOf(s),min:Math.round((s.t||0)/60),words:(s.n||0)+(s.k||0),dict:s.d||0,read:s.rd||0,err:{d:(s.d||0)-(s.dOk||0),g:(s.g||0)-(s.gOk||0),pr:(s.pr||0)-(s.prOk||0)}}});
  const r=await o49.api('/stats',{dev:o49.dev?o49.dev():'',week:{k,days}});if(r&&r.ok)Sv('statsWk',k)}
setTimeout(()=>{monday();sendStats()},12000);

/* ===================== 2. Kontent paketlari ===================== */
const PK={list:[],at:0};
const inst=()=>Lg('packs',{});
function pkLoad(id){try{return JSON.parse(nat('load','pack_'+id+'.json')||'null')||Lg('pack_'+id,null)}catch(e){return null}}
function pkStore(id,j){try{if(typeof N.save==='function'&&N.save('pack_'+id+'.json',JSON.stringify(j)))return}catch(e){}Sv('pack_'+id,j)}
function pkDrop(id){try{if(typeof N.save==='function')N.save('pack_'+id+'.json','')}catch(e){}try{localStorage.removeItem('pack_'+id)}catch(e){}}
const LVs=()=>typeof LV!=='undefined'?LV:['A1','A2','B1','B2','C1','C2'];
/* lugʻat paketlari asosiy `base` massiviga qoʻshiladi (kalit pk:<id>:<i> — progress prog.json da saqlanadi) */
let pkDictCache=null;
function dictEntries(){if(pkDictCache)return pkDictCache;const out=[];const I=inst();Object.keys(I).forEach(id=>{if(I[id].kind!=='dict')return;const j=pkLoad(id);if(!j||!Array.isArray(j.entries))return;
  j.entries.forEach((e,i)=>{if(!e||!e.en)return;const x=Object.assign({},e);x.lvl=LVs().includes(x.lvl)?x.lvl:'B1';x.k='pk:'+id+':'+i;x.t=x.t||j.topic||'pack';x.pk=id;if(x.ex&&!x.x){x.x=x.ex;delete x.ex}x.x=Array.isArray(x.x)?x.x:[];out.push(x)})});return pkDictCache=out}
function reindex(){try{IDX=null}catch(e){}try{XR=null}catch(e){}try{base=null}catch(e){}pkDictCache=null;try{baseLoad()}catch(e){}try{dueCount()}catch(e){}}
try{const _bl=baseLoad;baseLoad=function(){const had=!!base;const r=_bl.apply(this,arguments);if(!had||!r._pk52){try{const E=dictEntries();if(E.length){const have=new Set(r.filter(e=>e.pk).map(e=>e.k));E.forEach(e=>{if(!have.has(e.k))r.push(e)})}}catch(e){}try{Object.defineProperty(r,'_pk52',{value:1,enumerable:false,configurable:true})}catch(e){}}return r}}catch(e){}
async function pkCheck(force){const d=new Date().toISOString().slice(0,10);if(!force&&Lg('packsDay','')===d)return null;if(!online())return null;
  const r=await api('/packs?since='+(Lg('packsAt',0)||0));if(!r||!r.ok||!Array.isArray(r.packs))return null;Sv('packsDay',d);PK.list=r.packs;PK.at=Date.now();
  const I=inst();const fresh=r.packs.filter(p=>p&&p.id&&(!I[p.id]||String(I[p.id].ver)!==String(p.ver)));Sv('packsNew',fresh);
  if(fresh.length&&!force)toast('📦 '+T('Yangi kontent')+': '+fresh.length+' '+T('ta paket'),T('Koʻrish'),()=>pkSheet());return fresh}
async function pkInstall(p){if(!online()){toast(T('Internet kerak'));return false}toast(T('Yuklab olinmoqda')+': '+(p.title||p.id));
  const j=await api(p.url||('/pack/'+p.id+'.json'));if(!j||!j.kind){toast(T('Paketni yuklab boʻlmadi'));return false}
  const I=inst();let n=0;
  if(j.kind==='dict'){const E=(j.entries||[]).filter(e=>e&&e.en&&(e.uz||e.ru));n=E.length;pkStore(p.id,{kind:'dict',entries:E,topic:j.topic||p.title});I[p.id]={ver:p.ver,kind:'dict',title:p.title||p.id,n,at:Date.now()};Sv('packs',I);reindex()}
  else if(j.kind==='text'){const items=(j.items||[]).filter(x=>x&&x.text);const ids=[];const o34=window.__o34;
    for(const it of items){const m=nat('libSaveText',it.title||p.title||'matn',it.text);if(m&&o34&&o34.addBooks){try{const b=JSON.parse(m);b.title=it.title||p.title;if(it.lang)b.lang=it.lang;o34.addBooks([b]);ids.push(b.id);n++}catch(e){}}}
    if(!n&&!items.length){toast(T('Paket boʻsh'));return false}if(!n){toast(T('Matnlarni saqlab boʻlmadi — faqat telefonda'));return false}
    I[p.id]={ver:p.ver,kind:'text',title:p.title||p.id,n,books:ids,at:Date.now()};Sv('packs',I)}
  else if(j.kind==='news'){const o44=window.__o44;const items=(j.items||[]).map(x=>[x.icon||'📰',x.title||'',x.text||'',x.id||'']);n=items.length;
    if(o44&&o44.NEWS&&n){const v=String(j.ver||p.ver||p.id);if(!o44.NEWS.some(x=>x[0]===v))o44.NEWS.unshift([v,items]);pkStore(p.id,{kind:'news',ver:v,items:j.items||[]});try{o44.newsShow(true)}catch(e){}}
    I[p.id]={ver:p.ver,kind:'news',title:p.title||p.id,n,at:Date.now()};Sv('packs',I)}
  else if(j.kind==='course'){pkStore(p.id,j);I[p.id]={ver:p.ver,kind:'course',title:p.title||p.id,n:(j.items||j.lessons||[]).length,at:Date.now()};Sv('packs',I)}
  else{toast(T('Nomaʼlum paket turi')+': '+j.kind);return false}
  Sv('packsAt',Math.max(Lg('packsAt',0)||0,Math.floor(Date.now()/1000)));Sv('packsNew',(Lg('packsNew',[])||[]).filter(x=>x.id!==p.id));
  toast('✅ '+T('Oʻrnatildi')+': '+(p.title||p.id)+' · '+n);try{if($('pf')&&$('pf').classList.contains('on'))pfRender()}catch(e){}return true}
function pkRemove(id){const I=inst(),p=I[id];if(!p)return;
  if(p.kind==='text'&&p.books&&window.__o34){const B=window.__o34.BOOKS();p.books.forEach(b=>{if(B[b]){if(/^file:/.test(B[b].uri||''))nat('libDeleteLocal',B[b].uri);delete B[b]}});try{window.__o34.addBooks([])}catch(e){}}
  if(p.kind==='news'&&window.__o44&&window.__o44.NEWS){const v=String((pkLoad(id)||{}).ver||p.ver||id);const i=window.__o44.NEWS.findIndex(x=>x[0]===v);if(i>=0)window.__o44.NEWS.splice(i,1)}
  delete I[id];Sv('packs',I);pkDrop(id);if(p.kind==='dict')reindex();toast(T('Paket oʻchirildi')+': '+p.title)}
/* roʻyxat varagʻi (Profil → Yangi kontent, Sozlamalar → Kontent paketlari) */
function pkSheet(){let sh=$('pkS52');if(!sh){sh=document.createElement('div');sh.id='pkS52';sh.className='pksh';document.body.appendChild(sh);sh.onclick=e=>{if(e.target===sh)sh.classList.remove('on')}}
  const I=inst(),fresh=Lg('packsNew',[])||[],KI={dict:'📘',text:'📖',news:'📰',course:'🎓'};
  const row=(p,on)=>'<div class="pki"><span class="ic" aria-hidden="true">'+(KI[p.kind]||'📦')+'</span><div><b class="noi18n">'+esc(p.title||p.id)+'</b><small>'+T({dict:'Lugʻat',text:'Oʻqish matnlari',news:'Yangiliklar',course:'Kurs'}[p.kind]||p.kind)+(p.size?' · '+Math.round(p.size/1024)+' KB':'')+(p.n!=null?' · '+p.n:'')+(p.lang?' · '+String(p.lang).toUpperCase():'')+'</small></div>'+
    (on?'<button class="tb" data-rm="'+esc(p.id)+'">'+T('Oʻchirish')+'</button>':'<button class="tb pri" data-in="'+esc(p.id)+'">'+T('Yuklab olish')+'</button>')+'</div>';
  sh.innerHTML='<div class="pkb pk52"><h4>📦 '+T('Kontent paketlari')+'</h4>'+(fresh.length?'<p class="muted" style="margin:0 0 4px">'+T('Yangi')+':</p>'+fresh.map(p=>row(p,false)).join(''):'')+
   '<p class="muted" style="margin:8px 0 4px">'+T('Oʻrnatilgan')+' · '+Object.keys(I).length+':</p>'+(Object.keys(I).length?Object.entries(I).map(([id,p])=>row(Object.assign({id},p),true)).join(''):'<p class="muted">'+T('Hali paket oʻrnatilmagan')+'</p>')+
   '<div class="rowb" style="margin-top:10px"><button class="tb grow" id="pkChk">'+svg('refresh')+'<span>'+T('Serverdan tekshirish')+'</span></button><button class="tb grow" id="pkX">'+T('Yopish')+'</button></div></div>';
  sh.querySelectorAll('[data-in]').forEach(b=>b.onclick=async()=>{b.disabled=true;const p=fresh.find(x=>x.id===b.dataset.in)||PK.list.find(x=>x.id===b.dataset.in);if(p&&await pkInstall(p))pkSheet();else b.disabled=false});
  sh.querySelectorAll('[data-rm]').forEach(b=>b.onclick=()=>askSheet(T('Paket oʻchirilsinmi?'),I[b.dataset.rm].title,{ok:T('Oʻchirish'),danger:true}).then(y=>{if(y){pkRemove(b.dataset.rm);pkSheet()}}));
  $('pkChk').onclick=async()=>{$('pkChk').disabled=true;const f=await pkCheck(true);$('pkChk').disabled=false;if(f==null)toast(T('Server bilan aloqa yoʻq'));else if(!f.length)toast(T('Yangi paket yoʻq'));pkSheet()};$('pkX').onclick=()=>sh.classList.remove('on');
  i18Tree(sh);requestAnimationFrame(()=>sh.classList.add('on'))}
/* Profil: «Yangi kontent» kartasi */
try{const _pr=pfRender;pfRender=function(){const r=_pr.apply(this,arguments);try{const fresh=Lg('packsNew',[])||[];const B=$('pfBody');if(B&&fresh.length&&!$('pkNew52')){const d=document.createElement('div');d.className='pknew';d.id='pkNew52';
    d.innerHTML='<h3>📦 '+T('Yangi kontent')+'</h3><p>'+fresh.slice(0,3).map(p=>esc(p.title||p.id)).join(' · ')+(fresh.length>3?' · +'+(fresh.length-3):'')+'</p><button class="tb pri" id="pkOpen52">'+T('Koʻrish va yuklab olish')+'</button>';
    const h=B.querySelector('.card2');if(h)h.before(d);else B.appendChild(d);$('pkOpen52').onclick=pkSheet;i18Tree(d)}}catch(e){}return r}}catch(e){}
/* Sozlamalar: «Kontent paketlari» */
try{const _sr=setRender;setRender=function(){const r=_sr.apply(this,arguments);try{if(!$('pkSec52')){const I=inst(),n=Object.keys(I).length;const k=$('nwSec')||$('syncSec')||($('bkNow')&&$('bkNow').closest('.sec'));
    const h='<div class="sec" id="pkSec52"><h4>📦 '+T('Kontent paketlari')+'</h4><p class="muted">'+T('Serverdan yuklab olinadigan lugʻat toʻplamlari, oʻqish matnlari va yangiliklar. Oʻrnatilgan')+': '+n+'</p><button class="tb" id="pkCfg52">'+svg('download')+'<span>'+T('Roʻyxat')+'</span></button></div>';
    if(k)k.insertAdjacentHTML('afterend',h);else $('setBody').insertAdjacentHTML('beforeend',h);$('pkCfg52').onclick=pkSheet}}catch(e){}return r}}catch(e){}
setTimeout(()=>pkCheck(false),9000);
document.addEventListener('visibilitychange',()=>{if(!document.hidden)setTimeout(()=>pkCheck(false),3000)});
if(typeof App2.back==='function'){const _b=App2.back;App2.back=function(){const s=$('pkS52');if(s&&s.classList.contains('on')&&!document.querySelector('#askSheet.on')){s.classList.remove('on');return true}return _b.apply(this,arguments)}}

const TR={'Boʻlimni ochib boʻlmadi':['Не удалось открыть раздел','Could not open the section'],'Diktant':['Диктант','Dictation'],'Grammatika':['Грамматика','Grammar'],'Talaffuz':['Произношение','Pronunciation'],'Oʻqish savollari':['Вопросы по чтению','Reading questions'],'Eng koʻp xato':['Больше всего ошибок','Most errors'],'ta xato':['ошибок','errors'],'kun':['дн.','days'],'Mashq qilish':['Тренировать','Practise'],
 'Diktant aniqligi':['Точность диктанта','Dictation accuracy'],'Maqsad: 90%. Sekin («toshbaqa») tinglab yozing.':['Цель: 90%. Слушайте медленно («черепаха») и пишите.','Goal: 90%. Listen slowly (“turtle”) and type.'],'Talaffuz balli':['Балл произношения','Pronunciation score'],'Soʻzni avval tinglang, soʻng takrorlang.':['Сначала прослушайте слово, затем повторите.','Listen to the word first, then repeat.'],'Qoidani qayta oʻqib, mashqni takrorlang.':['Перечитайте правило и повторите упражнение.','Re-read the rule and redo the exercise.'],
 'Eng zaif daraja':['Самый слабый уровень','Weakest level'],'yod olingan':['выучено','known'],'oʻrganilmoqda':['изучается','learning'],'Oʻrganish':['Учить','Study'],'Kam takrorlangan soʻzlar':['Давно не повторялись','Overdue words'],'Takrorlash kechiksa, soʻzlar unutiladi.':['Без повторения слова забываются.','Without review, words are forgotten.'],'Takrorlash':['Повторить','Review'],'Muntazamlik':['Регулярность','Consistency'],
 'Har kuni 10 daqiqa — haftada 4+ kun.':['10 минут каждый день — 4+ дня в неделю.','10 minutes a day — 4+ days a week.'],'Bugungi reja':['План на сегодня','Today’s plan'],'Bu davrda matn oʻqilmagan':['Тексты за период не читались','No texts read in this period'],'Oʻqish tezligi va soʻz boyligi uchun haftada 2 matn.':['Для скорости чтения и словаря — 2 текста в неделю.','For reading speed and vocabulary — 2 texts a week.'],'Oʻqish':['Чтение','Reading'],
 'Jiddiy kamchilik yoʻq':['Серьёзных пробелов нет','No serious gaps'],'Shu surʼatda davom eting!':['Продолжайте в том же темпе!','Keep up the pace!'],'Haftalik statistika':['Статистика недели','Weekly statistics'],'soʻz':['слов','words'],'daqiqa':['мин','min'],'faol kun':['активных дней','active days'],'Darslar':['Уроки','Lessons'],'Kamchiligim qayerda':['Где мои пробелы','Where are my gaps'],
 'Haftalik xulosa':['Итоги недели','Weekly summary'],'oʻtgan hafta':['прошлая неделя','last week'],'bu hafta':['эта неделя','this week'],'Oʻsish bor — davom eting!':['Есть рост — продолжайте!','Growth — keep going!'],'Biroz sekinlashdi — bugun 10 daqiqa ajrating.':['Темп снизился — уделите сегодня 10 минут.','Slowed down a bit — spend 10 minutes today.'],'Natijalar':['Результаты','Results'],
 'Yangi kontent':['Новый контент','New content'],'ta paket':['пакетов','packs'],'Koʻrish':['Посмотреть','View'],'Internet kerak':['Нужен интернет','Internet required'],'Yuklab olinmoqda':['Загрузка','Downloading'],'Paketni yuklab boʻlmadi':['Не удалось загрузить пакет','Could not download the pack'],'Paket boʻsh':['Пакет пуст','Pack is empty'],'Matnlarni saqlab boʻlmadi — faqat telefonda':['Не удалось сохранить тексты — только на телефоне','Could not save texts — phone only'],
 'Nomaʼlum paket turi':['Неизвестный тип пакета','Unknown pack type'],'Oʻrnatildi':['Установлено','Installed'],'Paket oʻchirildi':['Пакет удалён','Pack removed'],'Lugʻat':['Словарь','Dictionary'],'Oʻqish matnlari':['Тексты для чтения','Reading texts'],'Yangiliklar':['Новости','News'],'Kurs':['Курс','Course'],'Oʻchirish':['Удалить','Remove'],'Yuklab olish':['Скачать','Download'],
 'Kontent paketlari':['Пакеты контента','Content packs'],'Yangi':['Новые','New'],'Oʻrnatilgan':['Установлено','Installed'],'Hali paket oʻrnatilmagan':['Пакеты пока не установлены','No packs installed yet'],'Serverdan tekshirish':['Проверить на сервере','Check the server'],'Yopish':['Закрыть','Close'],'Paket oʻchirilsinmi?':['Удалить пакет?','Remove the pack?'],'Server bilan aloqa yoʻq':['Нет связи с сервером','No connection to the server'],'Yangi paket yoʻq':['Новых пакетов нет','No new packs'],
 'Koʻrish va yuklab olish':['Посмотреть и скачать','View and download'],'Serverdan yuklab olinadigan lugʻat toʻplamlari, oʻqish matnlari va yangiliklar. Oʻrnatilgan':['Наборы словаря, тексты и новости, загружаемые с сервера. Установлено','Dictionary sets, reading texts and news downloaded from the server. Installed'],'Roʻyxat':['Список','List']};
try{for(const k in TR)if(!I18.map.has(k))I18.map.set(k,TR[k])}catch(e){}
window.__o52={agg,weak,cardHtml,inject,sendStats,monday,pkCheck,pkInstall,pkRemove,pkSheet,inst,dictEntries,reindex,wkKey};
})();
