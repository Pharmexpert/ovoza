/* ===================== 11.11 · ext99: soha atamalari paketlari → diktovka =====================
   Akmal tasdiqlagan burilishli taklif (21.11.2026): tibbiyot/farmatsevtika, huquq, iqtisod atamalari diktovkada birinchi martadayoq
   toʻgʻri yozilsin. Ishlash tartibi (faqat oʻzbekcha diktovka, faqat yoqilgan paketlar):
   • soʻz umumiy oʻzbek soʻz roʻyxatida (assets/uzw.txt, 34 ming soʻz) boʻlsa — tegilmaydi;
   • aks holda soʻz boshi paketdagi atamaga juda yaqin boʻlsa (9–10 harfli atamada 1 ta, 11+ da 2 ta harf farqi) va qolgan qismi
     oʻzbekcha qoʻshimcha boʻlsa («-lar», «-ning», «-ga», «-si»…) — atama toʻgʻri yozuvi bilan almashtiriladi, qoʻshimcha saqlanadi.
     Masalan: «farmakopiyaning» → «farmakopeyaning», «monografiyasi» toʻgʻri boʻlsa — oʻzgarmaydi.
   • Shaxsiy atamalar (ext88) bilan birga ishlaydi; almashtirilgan soʻzlar soni Sozlamalarda koʻrinadi. */
(function(){
const T=s=>{try{return t18(s)}catch(e){return s}};
const S=f=>{try{return f()}catch(e){return null}};
const PACKS={
 med:['Tibbiyot va farmatsevtika','farmakopeya monografiya farmatsevtika farmatsevtik farmakologiya farmakologik farmakokinetika farmakodinamika farmakovigilans farmakoterapiya kimyoterapiya antibiotik antibakterial antiseptik antigistamin antikoagulyant antidepressant analgetik anesteziya anestetik gipertoniya gipotoniya gemoglobin leykotsit eritrotsit trombotsit xolesterin glyukoza gipoglikemiya giperglikemiya ateroskleroz aritmiya taxikardiya bradikardiya pnevmoniya tuberkulyoz pankreatit appenditsit xoletsistit pielonefrit osteoporoz osteoxondroz revmatizm anafilaksiya immunitet immunoglobulin vaksinatsiya epidemiya pandemiya infeksiya diagnostika patologiya fiziologiya anatomiya gistologiya sitologiya mikrobiologiya immunologiya kardiologiya nevrologiya onkologiya pediatriya ginekologiya endokrinologiya dermatologiya oftalmologiya otorinolaringologiya stomatologiya travmatologiya reanimatsiya operatsiya jarrohlik ambulator statsionar poliklinika retsept dozirovka tabletka kapsula ampula inyeksiya infuziya suspenziya emulsiya ekstrakt tinktura suppozitoriy aerozol granula liofilizat kateter sterilizatsiya dezinfeksiya validatsiya spetsifikatsiya standartlashtirish sertifikatlash akkreditatsiya ekspertiza bioekvivalentlik biomavjudlik generik substansiya xromatografiya spektrofotometriya titrlash potensiometriya refraktometriya polarimetriya elektroforez mikroskopiya gravimetriya kolorimetriya fluorimetriya spektroskopiya identifikatsiya kontaminatsiya endotoksin pirogenlik mikrobiologik farmakopeyaviy klinik preklinik toksikologiya toksiklik mutagenlik kantserogenlik teratogenlik nojoʻya'],
 law:['Huquq va davlat boshqaruvi','konstitutsiya qonunchilik kodeks normativ huquqiy maʼmuriy fuqarolik protsessual prokuratura prokuror advokat advokatura notarius notarial apellyatsiya kassatsiya vakolatli yurisdiksiya arbitraj litsenziya litsenziyalash sertifikat shartnoma kontrakt ratifikatsiya konvensiya deklaratsiya protokol memorandum reglament yoʻriqnoma vazirlik qoʻmita agentlik inspeksiya kompensatsiya sanksiya delegatsiya korrupsiya mansabdor intellektual mualliflik patent implementatsiya harmonizatsiya unifikatsiya muvofiqlashtirish kodifikatsiya legitimlik ekstraditsiya immunitet suverenitet parlament senat palata deputat senator referendum saylov konstitutsiyaviy oliy majlis prezident farmoyish'],
 eco:['Iqtisod va moliya','iqtisodiyot investitsiya investor inflyatsiya deflyatsiya devalvatsiya byudjet defitsit subsidiya aksiz bojxona eksport import logistika marketing menejment buxgalteriya auditor dividend obligatsiya birja valyuta ipoteka lizing faktoring depozit rentabellik likvidlik aylanma tannarx kalkulyatsiya amortizatsiya monopoliya raqobatbardosh privatizatsiya xususiylashtirish tadbirkorlik korporativ konsalting franchayzing sugʻurta pensiya makroiqtisodiy mikroiqtisodiy kapitalizatsiya diversifikatsiya modernizatsiya digitalizatsiya raqamlashtirish infratuzilma kooperatsiya klaster konsorsium holding emitent kontragent benefitsiar debitor kreditor moliyalashtirish refinanslash']};
const AP="'ʻʼ’`‘",NA=new RegExp('['+AP+']','g');
const norm=w=>String(w).toLowerCase().replace(NA,'');
const SUF=/^(lar)?(i|si|im|ing|imiz|ingiz|lari|ga|ka|qa)?(ning|ni|ga|ka|qa|da|dan|dagi|day|dek|cha|siz|li|lik|chi|lash|lashtirish)?$/;
let WORDS=null,IDX=null,STAT=S(()=>LS.get('pk99n',0))||0;
const on=()=>S(()=>LS.get('pk99',[]))||[];
function words(){if(WORDS)return WORDS;WORDS=new Set();const t=S(()=>N.asset('uzw.txt'))||'';t.split('\n').forEach(w=>{if(w)WORDS.add(w)});return WORDS}
function index(){const ks=on().join(',');if(IDX&&IDX.k===ks)return IDX;const terms=[];
  on().forEach(p=>{const P=PACKS[p];if(P)P[1].split(/\s+/).forEach(t=>{if(norm(t).length>=9)terms.push({t,n:norm(t)})})});
  IDX={k:ks,terms,set:new Set(terms.map(x=>x.n))};return IDX}
function lev(a,b,max){if(Math.abs(a.length-b.length)>max)return max+1;let p=Array.from({length:b.length+1},(_,i)=>i);
  for(let i=1;i<=a.length;i++){const c=[i];let mn=i;for(let j=1;j<=b.length;j++){c[j]=Math.min(p[j]+1,c[j-1]+1,p[j-1]+(a[i-1]===b[j-1]?0:1));if(c[j]<mn)mn=c[j]}if(mn>max)return max+1;p=c}return p[b.length]}
function fix(tok){const n=norm(tok);if(n.length<8)return null;const I=index();if(!I.terms.length)return null;
  if(I.set.has(n)||words().has(n))return null;let best=null,bd=9,tie=false;
  for(const x of I.terms){const L=x.n.length,max=L>=11?2:1;if(x.n[0]!==n[0]||(max>1&&x.n[1]!==n[1]))continue; /* nutqni tanish birinchi tovushni deyarli adashtirmaydi */
    for(let k=Math.max(6,L-max);k<=Math.min(n.length,L+max);k++){const rest=n.slice(k);if(!SUF.test(rest))continue;
      const d=lev(n.slice(0,k),x.n,max);if(d===0)return null;if(d<=max){if(d<bd){bd=d;best={x,rest};tie=false}else if(d===bd&&best&&best.x!==x)tie=true}}}
  if(!best||tie)return null;let out=best.x.t+best.rest;if(/^\p{Lu}/u.test(tok))out=out[0].toUpperCase()+out.slice(1);return out}
function apply(s){if(!s||!on().length)return s;let hit=0;
  const r=String(s).replace(/[\p{L}ʻʼ'’`‘\-]{8,}/gu,w=>{const f=fix(w);if(f&&f!==w){hit++;return f}return w});
  if(hit){STAT+=hit;S(()=>LS.set('pk99n',STAT))}return r}
try{const _f=fmt;fmt=function(s){const r=_f.apply(this,arguments);const L=(typeof recLang!=='undefined'?recLang:'uz');return L==='uz'?apply(r):r}}catch(e){}
/* Sozlamalar → Diktovka: «Soha atamalari» */
function label(){const o=on();return o.length?o.map(k=>T(PACKS[k][0])).join(', ')+(STAT?' · '+STAT+' '+T('ta tuzatish'):''):T('Oʻchiq — tibbiyot, huquq, iqtisod')}
function sheet(){const o=on();pickSheet(T('Soha atamalari'),Object.keys(PACKS).map(k=>[k,(o.includes(k)?'✓ ':'')+T(PACKS[k][0]),PACKS[k][1].split(/\s+/).length+' '+T('ta atama')]).concat([['x',T('Yopish'),'']]),null,k=>{
  if(k==='x'||!PACKS[k])return;const a=on(),i=a.indexOf(k);if(i<0)a.push(k);else a.splice(i,1);S(()=>LS.set('pk99',a));IDX=null;S(()=>vib(10));paint();setTimeout(sheet,180)})}
function paint(){const r=document.getElementById('sdPk99');if(r){const s=r.querySelector('small');if(s)s.textContent=label()}}
function row(){const a=document.getElementById('sdTerm88');if(!a||document.getElementById('sdPk99'))return;
  const b=document.createElement('button');b.type='button';b.className='row1';b.id='sdPk99';
  b.innerHTML='<span class="ri" aria-hidden="true">'+S(()=>svg('bookOpen'))+'</span><b>'+T('Soha atamalari')+'<small></small></b><span class="chev" aria-hidden="true">›</span>';
  b.onclick=sheet;a.after(b);paint()}
S(()=>new MutationObserver(()=>{if(document.getElementById('sdTerm88')&&!document.getElementById('sdPk99'))S(row)}).observe(document.body,{childList:true,subtree:true}));
const TR={'Soha atamalari':['Отраслевые термины','Field terminology'],'Tibbiyot va farmatsevtika':['Медицина и фармацевтика','Medicine and pharmacy'],
 'Huquq va davlat boshqaruvi':['Право и госуправление','Law and public administration'],'Iqtisod va moliya':['Экономика и финансы','Economics and finance'],
 'ta atama':['терминов','terms'],'ta tuzatish':['исправлений','corrections'],'Oʻchiq — tibbiyot, huquq, iqtisod':['Выключено — медицина, право, экономика','Off — medicine, law, economics'],'Yopish':['Закрыть','Close']};
try{for(const k in TR)if(!I18.map.has(k))I18.map.set(k,TR[k])}catch(e){}
window.__o99={apply,fix,PACKS,on,index,words};
})();
