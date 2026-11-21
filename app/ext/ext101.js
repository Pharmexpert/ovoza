/* ===================== 11.11 · ext101: shifrlangan zaxira (barcha ilovalar) · Diary: kayfiyat va teglar =====================
   Akmal tasdiqlagan taklif (21.11.2026).
   1) Zaxira faylini parol bilan shifrlash: Sozlamalar → Maxfiylik → «Zaxirani parol bilan shifrlash».
      Yoqilganda «Google Drive’ga fayl saqlash» fayli AES-GCM 256 (PBKDF2-SHA256, 250 000 marta) bilan shifrlanadi; parol hech qayerda
      saqlanmaydi. Tiklashda shifrlangan fayl tanilsa — parol soʻraladi. Avtomatik sinxron fayl (ikki telefon) — odatdagidek.
   2) Diary: yozuvga kayfiyat (5 daraja) — muharrir tepasida; kalendar kunida kayfiyat belgisi; matndagi #teglar boʻyicha
      roʻyxat va saralash, oylik kayfiyat xulosasi. */
(function(){
const T=s=>{try{return t18(s)}catch(e){return s}};
const S=f=>{try{return f()}catch(e){return null}};
const ME=(window.OVZ_PRODUCT&&OVZ_PRODUCT.id)||'ovoza';
const enc=new TextEncoder(),dec=new TextDecoder();
const b64=u=>{let s='';const a=new Uint8Array(u);for(let i=0;i<a.length;i+=8192)s+=String.fromCharCode.apply(null,a.subarray(i,i+8192));return btoa(s)};
const unb64=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0));
const OK=()=>!!(window.crypto&&crypto.subtle);
const ITER=250000;
async function key(pw,salt){const base=await crypto.subtle.importKey('raw',enc.encode(pw),'PBKDF2',false,['deriveKey']);
  return crypto.subtle.deriveKey({name:'PBKDF2',salt,iterations:ITER,hash:'SHA-256'},base,{name:'AES-GCM',length:256},false,['encrypt','decrypt'])}
async function lockText(pw,txt){const salt=crypto.getRandomValues(new Uint8Array(16)),iv=crypto.getRandomValues(new Uint8Array(12));
  const ct=await crypto.subtle.encrypt({name:'AES-GCM',iv},await key(pw,salt),enc.encode(txt));
  return JSON.stringify({app:'ovozxat',enc:'aes-gcm-pbkdf2',v:1,iter:ITER,date:new Date().toISOString(),salt:b64(salt),iv:b64(iv),ct:b64(ct)})}
async function openText(pw,o){const k=await key(pw,unb64(o.salt));return dec.decode(await crypto.subtle.decrypt({name:'AES-GCM',iv:unb64(o.iv)},k,unb64(o.ct)))}
const encOn=()=>!!S(()=>LS.get('bkEnc',false));
function pwInput(){const i=document.getElementById('askIn');if(i){i.type='password';i.autocomplete='new-password'}}
async function askPw(title){const p=askInput(title,'',{ok:T('Davom etish'),placeholder:T('kamida 6 belgi')});setTimeout(pwInput,30);return p}
async function exportEnc(){if(!OK()){toast(T('Bu telefonda shifrlash ishlamaydi'));return}
  const p1=await askPw(T('Zaxira paroli'));if(p1==null)return;if(p1.length<6){toast(T('Parol kamida 6 belgi boʻlsin'));return}
  const p2=await askPw(T('Parolni takrorlang'));if(p2==null)return;if(p1!==p2){toast(T('Parollar mos kelmadi'));return}
  toast(T('Shifrlanmoqda…'));try{S(()=>snapLatest(true));const out=await lockText(p1,bkData());N.exportFile('Ovoza-zaxira-'+bkStamp()+'-shifrlangan.json',out);
    S(()=>toast(T('Fayl saqlanadi. Parolni unutmang — usiz tiklab boʻlmaydi')))}catch(e){toast(T('Saqlab boʻlmadi'))}}
/* «Fayl saqlash» tugmasi: shifrlash yoqilgan boʻlsa — oldin ushlab olinadi */
document.addEventListener('click',e=>{const b=e.target.closest&&e.target.closest('#bkNow');if(!b||!encOn())return;e.stopImmediatePropagation();e.preventDefault();exportEnc()},true);
/* tiklash: shifrlangan fayl tanilsa parol soʻraladi */
try{const _ba=bkApply;bkApply=function(txt){let o=null;try{o=JSON.parse(txt)}catch(e){}
  if(o&&o.app==='ovozxat'&&o.enc&&o.ct){(async()=>{if(!OK()){toast(T('Bu telefonda shifrlash ishlamaydi'));return}
    for(let i=0;i<3;i++){const pw=await askPw(T('Zaxira paroli'));if(pw==null)return;try{const plain=await openText(pw,o);_ba.call(this,plain);return}catch(e){toast(T('Parol notoʻgʻri'))}}})();return}
  return _ba.apply(this,arguments)}}catch(e){}
function encRow(){const g=document.getElementById('stg_priv');if(!g||document.getElementById('bkEncSw'))return;const on=encOn();
  const b=document.createElement('button');b.type='button';b.className='row1';b.id='bkEncSw';b.setAttribute('role','switch');b.setAttribute('aria-checked',String(on));
  b.innerHTML='<span class="ri" aria-hidden="true">'+S(()=>svg('backup'))+'</span><b>'+T('Zaxirani parol bilan shifrlash')+'<small>'+T('Saqlangan zaxira faylini parolsiz hech kim ocha olmaydi. Parol saqlanmaydi — unutmang.')+'</small></b><span class="tgl'+(on?' on':'')+'" aria-hidden="true"></span>';
  b.onclick=()=>{const v=!encOn();S(()=>LS.set('bkEnc',v));b.setAttribute('aria-checked',String(v));b.querySelector('.tgl').classList.toggle('on',v);S(()=>vib(10));
    if(v)toast(T('Endi zaxira fayli saqlanayotganda parol soʻraladi'))};
  const bk=document.getElementById('bkNow'),sec=bk&&bk.closest('.sec');if(sec)sec.after(b);else g.appendChild(b)}
S(()=>new MutationObserver(()=>{if(document.getElementById('stg_priv')&&!document.getElementById('bkEncSw'))S(encRow)}).observe(document.body,{childList:true,subtree:true}));

/* ---------------- Diary: kayfiyat va teglar ---------------- */
const MOOD=['😞','😕','😐','🙂','😄'],MN=['Yomon','Past','Oddiy','Yaxshi','Aʼlo'];
const Q=()=>window.__o37||null;
function moodBar(){if(ME!=='diary')return;const qe=document.getElementById('qe');if(!qe||!qe.classList.contains('on'))return;const E=S(()=>Q().E());if(!E||!E.n)return;
  let bar=document.getElementById('md101');if(!bar){bar=document.createElement('div');bar.id='md101';bar.className='md101';bar.setAttribute('role','radiogroup');bar.setAttribute('aria-label',T('Kayfiyat'));
    const top=qe.querySelector('.top');if(!top)return;top.after(bar);
    bar.onclick=ev=>{const x=ev.target.closest('button');if(!x)return;const E2=S(()=>Q().E());if(!E2||!E2.n)return;const v=+x.dataset.m;E2.n.mood=E2.n.mood===v?0:v;E2.n.updated=Date.now();S(()=>Q().saveDB());S(()=>vib(10));paintBar()}}
  if(bar.dataset.id!==E.id){bar.dataset.id=E.id;bar.innerHTML='<span class="mdl">'+T('Kayfiyat')+'</span>'+MOOD.map((m,i)=>'<button type="button" role="radio" data-m="'+(i+1)+'" aria-label="'+T(MN[i])+'">'+m+'</button>').join('');S(()=>i18Tree(bar))}
  paintBar()}
function paintBar(){const bar=document.getElementById('md101'),E=S(()=>Q().E());if(!bar||!E||!E.n)return;bar.querySelectorAll('button').forEach(b=>{const on=+b.dataset.m===(E.n.mood||0);b.classList.toggle('on',on);b.setAttribute('aria-checked',String(on))})}
const dk=d=>d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0');
/* q.load() chaqirilmaydi: diskdan qayta oʻqish hali yozilmagan (250 ms kechikishli) oʻzgarishlarni, masalan qulf maʼlumotini, oʻchirib yuborardi */
const notes=()=>{const q=Q();if(!q)return[];return (S(()=>q.DB().notes)||[]).filter(n=>!n.trash)};
/* teglar: matndagi #soʻz; yozuv oʻzgarmaguncha kesh */
let TC=null;
function tagsOf(n){TC=TC||S(()=>LS.get('tg101',{}))||{};const c=TC[n.id];if(c&&c.u===n.updated)return c.t;
  let txt=n.lock?'':(n.title||'')+' '+(S(()=>Q().plain((Q().body(n.id)||{}).html||''))||n.prev||'');
  const t=[...new Set((txt.match(/#[\p{L}\p{N}_ʻʼ'’-]{2,30}/gu)||[]).map(x=>x.toLowerCase().replace(/[’']/g,'ʼ')))].slice(0,12);
  TC[n.id]={u:n.updated,t};return t}
function tagIndex(){const m=new Map();notes().forEach(n=>tagsOf(n).forEach(t=>(m.get(t)||m.set(t,[]).get(t)).push(n)));S(()=>LS.set('tg101',TC||{}));return m}
function decorate(){if(ME!=='diary')return;const wrap=document.getElementById('dCalWrap');if(!wrap)return;const c110=document.getElementById('cal110');
  const byD=new Map();notes().forEach(n=>{if(!n.mood)return;const k=dk(new Date(n.created||n.updated||Date.now()));const p=byD.get(k);if(!p||(n.updated||0)>(p.updated||0))byD.set(k,n)});
  wrap.querySelectorAll('.dcd').forEach(b=>{const n=byD.get(b.dataset.d);let s=b.querySelector('.md');if(n){if(!s){s=document.createElement('span');s.className='md';s.setAttribute('aria-hidden','true');b.appendChild(s)}s.textContent=MOOD[n.mood-1]}else if(s)s.remove()});
  /* oylik kayfiyat va teglar */
  let row=document.getElementById('tg101');if(!row){row=document.createElement('div');row.id='tg101';row.className='tg101'}
  const home=c110||wrap;if(row.parentNode!==home){const a=c110&&c110.querySelector('.c110a');if(a)home.insertBefore(row,a);else home.appendChild(row)}
  const now=new Date(),mo=notes().filter(n=>n.mood&&new Date(n.created||0).getMonth()===now.getMonth()&&new Date(n.created||0).getFullYear()===now.getFullYear());
  const avg=mo.length?mo.reduce((a,n)=>a+n.mood,0)/mo.length:0;const TI=tagIndex();const tags=[...TI.entries()].sort((a,b)=>b[1].length-a[1].length).slice(0,12);
  const key=mo.length+'|'+avg.toFixed(2)+'|'+tags.map(t=>t[0]+t[1].length).join(',');if(row.dataset.k===key)return;row.dataset.k=key;
  row.innerHTML=(mo.length?'<p class="tgm">'+T('Bu oy kayfiyat')+': <b>'+MOOD[Math.round(avg)-1]+' '+T(MN[Math.round(avg)-1])+'</b> <span class="muted noi18n">('+mo.length+')</span></p>':'')+
    (tags.length?'<div class="chips tgc">'+tags.map(([t,l])=>'<button type="button" class="noi18n" data-t="'+esc(t)+'">'+esc(t)+' <small>'+l.length+'</small></button>').join('')+'</div>':
     '<p class="muted tgh">'+T('Yozuvga #teg qoʻshing (masalan #ish, #oila) — shu yerda saralanadi')+'</p>');
  row.querySelectorAll('[data-t]').forEach(b=>b.onclick=()=>{const L=(tagIndex().get(b.dataset.t)||[]).slice().sort((a,b)=>(b.created||0)-(a.created||0));
    S(()=>pickSheet(b.dataset.t,L.map(n=>[n.id,(n.mood?MOOD[n.mood-1]+' ':'')+(n.title||T('Nomsiz qayd')),new Date(n.created||n.updated||0).toLocaleDateString()]),null,id=>Q().edit(id)))});
  S(()=>i18Tree(row))}
let q101=0;S(()=>new MutationObserver(()=>{if(ME!=='diary')return;clearTimeout(q101);q101=setTimeout(()=>{if(document.documentElement.classList.contains('dlock')||document.getElementById('dlVeil')||document.getElementById('qlPin'))return;S(moodBar);S(decorate)},120)}).observe(document.body,{childList:true,subtree:true,attributes:true,attributeFilter:['class']}));
const TR={'Zaxirani parol bilan shifrlash':['Шифровать резервную копию паролем','Encrypt backups with a password'],
 'Saqlangan zaxira faylini parolsiz hech kim ocha olmaydi. Parol saqlanmaydi — unutmang.':['Без пароля сохранённую копию никто не откроет. Пароль не сохраняется — не забудьте его.','No one can open the saved backup without the password. It is not stored — do not forget it.'],
 'Endi zaxira fayli saqlanayotganda parol soʻraladi':['Теперь при сохранении копии будет запрошен пароль','A password will now be asked when saving a backup'],
 'Zaxira paroli':['Пароль резервной копии','Backup password'],'Parolni takrorlang':['Повторите пароль','Repeat the password'],'kamida 6 belgi':['не менее 6 символов','at least 6 characters'],
 'Parol kamida 6 belgi boʻlsin':['Пароль — не менее 6 символов','The password must be at least 6 characters'],'Parollar mos kelmadi':['Пароли не совпадают','Passwords do not match'],
 'Shifrlanmoqda…':['Шифрование…','Encrypting…'],'Fayl saqlanadi. Parolni unutmang — usiz tiklab boʻlmaydi':['Файл сохраняется. Не забудьте пароль — без него восстановить нельзя','Saving the file. Do not forget the password — it cannot be restored without it'],
 'Parol notoʻgʻri':['Неверный пароль','Wrong password'],'Bu telefonda shifrlash ishlamaydi':['Шифрование на этом телефоне недоступно','Encryption is not available on this phone'],'Davom etish':['Продолжить','Continue'],
 'Kayfiyat':['Настроение','Mood'],'Yomon':['Плохо','Bad'],'Past':['Так себе','Low'],'Oddiy':['Обычно','Okay'],'Yaxshi':['Хорошо','Good'],'Aʼlo':['Отлично','Great'],
 'Bu oy kayfiyat':['Настроение за месяц','Mood this month'],'Yozuvga #teg qoʻshing (masalan #ish, #oila) — shu yerda saralanadi':['Добавьте #тег в запись (например #работа, #семья) — здесь появится сортировка','Add a #tag to an entry (e.g. #work, #family) — it will be sorted here']};
try{for(const k in TR)if(!I18.map.has(k))I18.map.set(k,TR[k])}catch(e){}
window.__o101={lockText,openText,exportEnc,encOn,moodBar,decorate,tagsOf,tagIndex,MOOD};
})();
