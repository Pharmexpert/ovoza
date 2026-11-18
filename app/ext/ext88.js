/* 11.0 · ext88: «Aqlli diktovka» (01.11.2026, Akmal tasdiqlagan V-toʻplam).
   V6) Shaxsiy atamalar: diktovkadan keyin siz Daftarda tuzatgan soʻz (masalan «farmokopiya» → «farmakopeya»,
       «toshkent» → «Toshkent») eslab qolinadi va keyingi diktovkalarda oʻzi toʻgʻri yoziladi.
       Xavfsizlik: faqat diktovka natijasidagi 1–3 soʻzlik, talaffuzi oʻxshash tuzatishlar oʻrganiladi (uslubiy almashtirishlar emas);
       har safar «Eslab qolindi · Bekor qilish» xabari chiqadi. Roʻyxat: Sozlamalar → «Shaxsiy atamalar» (koʻrish, oʻchirish).
       Saqlanadi: LS terms88 {til:{kalit:{t,n,at}}} — faqat qurilmada, zaxira nusxaga kiradi.
   V4) Imo-ishora: Daftarda telefonni silkitish — oxirgi diktovka boʻlagini bekor qilish taklifi (tasdiq bilan, qaytarib boʻladi).
       Jonli subtitr ekranida matnga ikki marta urish — toʻxtatish/davom ettirish. Sozlamalarda oʻchirib qoʻyish mumkin (LS shake88). */
(function(){
const safe=f=>{try{return f()}catch(e){}};
const T=s=>{try{return t18(s)}catch(e){return s}};
const TR={'Eslab qolindi':['Запомнено','Remembered'],'Bekor qilish':['Отменить','Undo'],'Shaxsiy atamalar':['Личные термины','Personal terms'],
 'Siz tuzatgan soʻzlar keyingi diktovkada oʻzi toʻgʻri yoziladi':['Исправленные вами слова в следующий раз запишутся правильно','Words you correct are written correctly next time'],
 'Hali atama yoʻq — diktovkadan keyin xato soʻzni tuzating, Ovoza eslab qoladi':['Пока пусто — исправьте ошибочное слово после диктовки, и Ovoza запомнит','None yet — correct a misrecognised word after dictation and Ovoza will remember it'],
 'Atama oʻchirildi':['Термин удалён','Term removed'],'Hammasini oʻchirish':['Удалить все','Delete all'],'marta':['раз','times'],
 'Oxirgi yozilgan boʻlak oʻchirilsinmi?':['Удалить последний надиктованный фрагмент?','Delete the last dictated piece?'],'Oʻchirish':['Удалить','Delete'],
 'Oxirgi boʻlak oʻchirildi':['Последний фрагмент удалён','Last piece deleted'],'Qaytarish':['Вернуть','Restore'],
 'Silkitib bekor qilish':['Встряхнуть для отмены','Shake to undo'],'Daftarda telefonni silkiting — oxirgi diktovka boʻlagini oʻchirish taklif qilinadi':['Встряхните телефон в Тетради — будет предложено удалить последний фрагмент','Shake the phone in the Notebook to offer deleting the last dictated piece']};
try{for(const k in TR)if(!I18.map.has(k))I18.map.set(k,TR[k])}catch(e){}
const KEY='terms88';
try{if(typeof BK_KEYS!=='undefined'){if(!BK_KEYS.includes(KEY))BK_KEYS.push(KEY)}}catch(e){}
const AP="'ʻʼ’`‘";
const low=s=>String(s||'').toLowerCase().replace(/[ʻʼ’`‘]/g,"'");
const bare=s=>String(s||'').replace(/^[^\p{L}\p{N}]+|[^\p{L}\p{N}ʻʼ’'`‘]+$/gu,'').replace(/[^\p{L}\p{N}ʻʼ’'`‘]+$/u,'');
const load=()=>{const o=safe(()=>LS.get(KEY,{}));return o&&typeof o==='object'?o:{}};
const save=o=>safe(()=>LS.set(KEY,o));
function lev(a,b){if(a===b)return 0;const m=a.length,n=b.length;if(!m)return n;if(!n)return m;let p=Array.from({length:n+1},(_,i)=>i);
  for(let i=1;i<=m;i++){const c=[i];for(let j=1;j<=n;j++)c[j]=Math.min(p[j]+1,c[j-1]+1,p[j-1]+(a[i-1]===b[j-1]?0:1));p=c}return p[n]}
const reEsc=s=>s.replace(/[.*+?^${}()|[\]\\]/g,'\\$&');
const NB='[^\\p{L}\\p{N}'+AP+']';
let RX={};  // til → {re, map}
function compile(lang){const M=load()[lang]||{};const ks=Object.keys(M).filter(k=>k&&M[k]&&M[k].t).sort((a,b)=>b.length-a.length).slice(0,400);
  if(!ks.length){RX[lang]=null;return null}
  const alt=ks.map(k=>reEsc(k).replace(/'/g,'['+AP+']').replace(/ /g,'\\s+')).join('|');
  RX[lang]={re:new RegExp('(^|'+NB+')('+alt+')(?=$|'+NB+')','giu'),M};return RX[lang]}
function apply(s,lang){if(!s)return s;const R=RX[lang]===undefined?compile(lang):RX[lang];if(!R)return s;let hit=0;
  const out=s.replace(R.re,(m,pre,w)=>{const e=R.M[low(w).replace(/\s+/g,' ')];if(!e)return m;let t=e.t;
    if(/^\p{Lu}/u.test(w)&&/^\p{Ll}/u.test(t))t=t[0].toUpperCase()+t.slice(1);hit++;e.n=(e.n||0)+1;return pre+t});
  if(hit)safe(()=>{const o=load();o[lang]=Object.assign(o[lang]||{},R.M);save(o)});return out}
function learn(lang,wrong,right){const k=low(wrong).replace(/\s+/g,' ');const o=load();o[lang]=o[lang]||{};const prev=o[lang][k];
  o[lang][k]={t:right,n:prev?prev.n||0:0,at:Date.now()};save(o);RX[lang]=undefined;
  safe(()=>vib(10));
  toast('✓ '+T('Eslab qolindi')+': «'+wrong+'» → «'+right+'»',T('Bekor qilish'),()=>{const q=load();if(q[lang]){if(prev)q[lang][k]=prev;else delete q[lang][k];save(q);RX[lang]=undefined}})}
/* --- Daftar diktovkasi: atamalarni qoʻllash va «oldingi holat»ni eslab qolish --- */
const D={snap:null,lang:'',at:0,segs:[],last:null};
try{const _f=fmt;fmt=function(s){let r=_f.apply(this,arguments);const L=(typeof recLang!=='undefined'?recLang:'uz');
  r=apply(r,L);
  if(r){const before=(typeof texts!=='undefined'&&texts[L])||'';D.last={lang:L,before,seg:r,at:Date.now()};D.segs.push(low(r));if(D.segs.length>40)D.segs.shift();
    setTimeout(()=>{if(typeof cur!=='undefined'&&cur===L){D.snap=text.value;D.lang=L;D.at=Date.now()}},0)}
  return r}}catch(e){}
/* --- tuzatishni aniqlash: oxirgi holat bilan soʻzma-soʻz solishtirish (umumiy bosh va oxir olib tashlanadi) --- */
function diff(A,B){const a=A.split(/\s+/).filter(Boolean),b=B.split(/\s+/).filter(Boolean);let p=0;while(p<a.length&&p<b.length&&a[p]===b[p])p++;
  let s=0;while(s<a.length-p&&s<b.length-p&&a[a.length-1-s]===b[b.length-1-s])s++;return [a.slice(p,a.length-s),b.slice(p,b.length-s)]}
function check(){if(D.snap==null||typeof cur==='undefined'||cur!==D.lang)return;if(Date.now()-D.at>20*60e3){D.snap=null;return}
  const B=text.value,A=D.snap;if(A===B)return;const [ma,mb]=diff(A,B);
  if(!ma.length||!mb.length||ma.length>3||mb.length>3){D.snap=B;return}
  const w=bare(ma.join(' ')),r=bare(mb.join(' '));
  /* foydalanuvchi hali shu soʻzni yozayotgan boʻlsa (kursor soʻz ichida) — kutamiz: yarim yozilgan soʻz oʻrganilmasin */
  if(document.activeElement===text&&r){const c=text.selectionStart||0,v=text.value;let i=c,j=c;while(i>0&&/[\p{L}\p{N}ʻʼ’'`‘-]/u.test(v[i-1]))i--;while(j<v.length&&/[\p{L}\p{N}ʻʼ’'`‘-]/u.test(v[j]))j++;
    const at=low(v.slice(i,j));if(at&&low(r).split(/\s+/).includes(at)){clearTimeout(ct);ct=setTimeout(()=>safe(check),2500);return}}
  D.snap=B;if(!w||!r||w===r)return;
  const lw=low(w),lr=low(r);if(lw.length<3||/\d/.test(lw+lr))return;
  if(!D.segs.some(x=>x.includes(lw)))return;           // faqat diktovka natijasidagi soʻz
  if(lw===lr){if(/\p{Lu}/u.test(r)&&r!==w)learn(D.lang,w,r);return}   // bosh harf (atoqli ot)
  const d=lev(lw.replace(/\s+/g,''),lr.replace(/\s+/g,''));if(d/Math.max(lw.length,lr.length)>0.5)return;   // talaffuzi oʻxshash boʻlsin
  /* gap boshidagi bosh harf — atamaning oʻzi emas: «Farmokopiya» → «Farmakopeya» kichik harf bilan saqlanadi (gap boshida yana katta boʻladi) */
  let rr=r;if(/^\p{Lu}\P{Lu}*$/u.test(w)&&/^\p{Lu}\P{Lu}*$/u.test(r))rr=r[0].toLowerCase()+r.slice(1);
  learn(D.lang,w,rr)}
let ct=0;safe(()=>{text.addEventListener('input',e=>{if(e&&e.__u88)return;clearTimeout(ct);ct=setTimeout(()=>safe(check),2200)});text.addEventListener('blur',()=>{clearTimeout(ct);safe(check)})});
/* --- Sozlamalar: «Shaxsiy atamalar» --- */
function count(){const o=load();return Object.values(o).reduce((a,m)=>a+Object.keys(m||{}).length,0)}
function sheet(){const o=load(),it=[];Object.keys(o).forEach(l=>Object.keys(o[l]||{}).forEach(k=>it.push([l+'\u0001'+k,'«'+k+'» → «'+o[l][k].t+'»',l.toUpperCase()+(o[l][k].n?' · '+o[l][k].n+' '+T('marta'):'')])));
  if(!it.length){toast(T('Hali atama yoʻq — diktovkadan keyin xato soʻzni tuzating, Ovoza eslab qoladi'));return}
  it.sort((a,b)=>a[1].localeCompare(b[1]));if(it.length>1)it.push(['\u0002','🗑 '+T('Hammasini oʻchirish'),'']);
  pickSheet(T('Shaxsiy atamalar')+' · '+(it.length>1?it.length-1:1),it,null,k=>{const q=load();
    if(k==='\u0002'){askSheet(T('Hammasini oʻchirish')+'?','',{ok:'Oʻchirish',cancel:'Bekor qilish',danger:true}).then(y=>{if(y){save({});RX={};toast(T('Atama oʻchirildi'));safe(setRender)}});return}
    const [l,w]=k.split('\u0001');if(q[l]){delete q[l][w];save(q);RX[l]=undefined;toast(T('Atama oʻchirildi'));safe(setRender);setTimeout(sheet,250)}})}
let shakeOn=safe(()=>LS.get('shake88',true))!==false;
try{const _sr=setRender;setRender=function(){_sr.apply(this,arguments);safe(()=>{const anchor=$('sdItn')||$('sdPun');if(!anchor)return;
  let r=$('sdTerm88');if(!r){const d=document.createElement('div');d.innerHTML='<button class="row1" id="sdTerm88"><span class="ri">'+svg('spark')+'</span><b>'+T('Shaxsiy atamalar')+'<small></small></b><span class="chev">›</span></button>'+tglRow('sdShk88','vibe',T('Silkitib bekor qilish'),shakeOn,T('Daftarda telefonni silkiting — oxirgi diktovka boʻlagini oʻchirish taklif qilinadi'));
    anchor.after(d.firstElementChild);$('sdTerm88').after(d.firstElementChild);r=$('sdTerm88');r.onclick=sheet;$('sdShk88').onclick=()=>{shakeOn=!shakeOn;LS.set('shake88',shakeOn);$('sdShk88').querySelector('.tgl').classList.toggle('on',shakeOn)}}
  const n=count();r.querySelector('small').textContent=n?n+' · '+T('Siz tuzatgan soʻzlar keyingi diktovkada oʻzi toʻgʻri yoziladi'):T('Siz tuzatgan soʻzlar keyingi diktovkada oʻzi toʻgʻri yoziladi')})}}catch(e){}
/* --- V4: silkitish → oxirgi boʻlakni bekor qilish --- */
function onDaftar(){return !document.querySelector('section.on,.screen.on,#pkSheet.on,#askSheet.on,#qe.on,#kr.on')}
function undoLast(){const L=D.last;if(!L||Date.now()-L.at>15*60e3)return false;if(typeof state!=='undefined'&&state!=='idle')return false;
  const t=texts[L.lang]||'';if(!t.endsWith(L.seg))return false;
  askSheet(T('Oxirgi yozilgan boʻlak oʻchirilsinmi?'),'«'+L.seg.slice(0,160)+'»',{ok:'Oʻchirish',cancel:'Bekor qilish',danger:true}).then(y=>{if(!y)return;const full=texts[L.lang];if(!full.endsWith(L.seg))return;
    texts[L.lang]=L.before;D.last=null;sync(L.lang);toast(T('Oxirgi boʻlak oʻchirildi'),T('Qaytarish'),()=>{texts[L.lang]=full;sync(L.lang)})});return true}
function sync(l){safe(()=>{store();if(cur===l){text.value=texts[l];const e=new Event('input',{bubbles:true});e.__u88=1;text.dispatchEvent(e);D.snap=text.value}label()})}
let pk=[],cool=0;
window.addEventListener('devicemotion',e=>{if(!shakeOn)return;const g=e.accelerationIncludingGravity;if(!g||g.x==null)return;const m=Math.sqrt(g.x*g.x+g.y*g.y+g.z*g.z)-9.81;const now=Date.now();
  if(Math.abs(m)<14||now<cool)return;pk=pk.filter(t=>now-t<900);if(!pk.length||now-pk[pk.length-1]>120)pk.push(now);
  if(pk.length>=3){pk=[];cool=now+3000;if(onDaftar()&&undoLast())safe(()=>vib(25))}},{passive:true});
/* --- V4: jonli subtitrda ikki marta urish --- */
let lastTap=0;document.addEventListener('click',e=>{const t=e.target&&e.target.closest&&e.target.closest('#c86t');if(!t)return;const now=Date.now();
  if(now-lastTap<350){lastTap=0;const O=window.__o86;if(O){const s=O.state();s.want?O.stop():O.start();safe(()=>vib(12))}}else lastTap=now},true);
window.__o88={texts:()=>Object.assign({},texts),saved:()=>LS.get('texts',{}),apply,learn,check,diff,lev,load,sheet,undoLast,D,compile,reset:()=>{RX={}}};
})();
