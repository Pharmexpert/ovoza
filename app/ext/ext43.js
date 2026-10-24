/* ===================== v8.7 · ext43: Qaydlar qulfi (PIN + barmoq izi), shifrlab saqlash ===================== */
(function(){
const T=s=>{try{return t18(s)}catch(e){return s}};
const Q=()=>window.__o37;
const enc=new TextEncoder(),dec=new TextDecoder();
const b64=u=>{let s='';const a=new Uint8Array(u);for(let i=0;i<a.length;i+=8192)s+=String.fromCharCode.apply(null,a.subarray(i,i+8192));return btoa(s)};
const unb64=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0));
const OK=()=>!!(window.crypto&&crypto.subtle);
let K=null;const PLAIN=new Map(),CHAIN=new Map();let hideT=0;
function meta(){const db=Q().DB();return db.lock||null}
async function derive(pin,salt){const base=await crypto.subtle.importKey('raw',enc.encode(pin),'PBKDF2',false,['deriveKey']);
  return crypto.subtle.deriveKey({name:'PBKDF2',salt,iterations:150000,hash:'SHA-256'},base,{name:'AES-GCM',length:256},false,['encrypt','decrypt'])}
async function seal(k,obj){const iv=crypto.getRandomValues(new Uint8Array(12));const ct=await crypto.subtle.encrypt({name:'AES-GCM',iv},k,enc.encode(JSON.stringify(obj)));return {iv:b64(iv),ct:b64(ct)}}
async function open_(k,e){const pt=await crypto.subtle.decrypt({name:'AES-GCM',iv:unb64(e.iv)},k,unb64(e.ct));return JSON.parse(dec.decode(pt))}
async function tryPin(pin){const m=meta();if(!m)return false;try{const k=await derive(pin,unb64(m.salt));const v=await open_(k,m.chk);if(v==='ovozxat-ok'){K=k;return true}}catch(e){}return false}
/* ---------- PIN oynasi ---------- */
function pinSheet(ttl,sub,twice){return new Promise(res=>{let w=$('qlPin');if(w)w.remove();w=document.createElement('div');w.id='qlPin';w.className='qlpin';w.setAttribute('role','dialog');w.setAttribute('aria-modal','true');
  w.innerHTML='<div class="qlbox"><div class="qlic" aria-hidden="true">🔒</div><h3></h3><p class="muted"></p><input id="qlP1" type="password" inputmode="numeric" autocomplete="off" maxlength="12" aria-label="PIN">'+(twice?'<input id="qlP2" type="password" inputmode="numeric" autocomplete="off" maxlength="12" aria-label="'+T('PINni takrorlang')+'" placeholder="'+T('PINni takrorlang')+'">':'')+'<p class="qlerr" id="qlErr" role="alert"></p><div class="rowb"><button class="tb" id="qlNo">'+T('Bekor qilish')+'</button><button class="tb pri" id="qlYes">'+T('Davom etish')+'</button></div></div>';
  w.querySelector('h3').textContent=ttl;w.querySelector('p').textContent=sub||'';document.body.appendChild(w);$('qlP1').placeholder=T('PIN (kamida 4 raqam)');
  const done=v=>{w.remove();res(v)};$('qlNo').onclick=()=>done(null);w.onclick=e=>{if(e.target===w)done(null)};
  const go=async()=>{const a=$('qlP1').value.trim();if(!/^\d{4,12}$/.test(a)){$('qlErr').textContent=T('Kamida 4 ta raqam kiriting');return}
    if(twice&&a!==$('qlP2').value.trim()){$('qlErr').textContent=T('PIN mos kelmadi');return}
    if(!twice){$('qlYes').disabled=true;const ok=await tryPin(a);$('qlYes').disabled=false;if(!ok){$('qlErr').textContent=T('PIN notoʻgʻri');$('qlP1').value='';$('qlP1').focus();return}}
    done(a)};
  $('qlYes').onclick=go;w.addEventListener('keydown',e=>{if(e.key==='Enter')go()});setTimeout(()=>$('qlP1').focus(),60)})}
/* ---------- barmoq izi ---------- */
const AUTH={};let aSeq=0;
function bio(){return new Promise(res=>{try{if(!N.secAuth||!N.secHas||!N.secHas()){res(null);return}}catch(e){res(null);return}
  const id='a'+(++aSeq);AUTH[id]=res;N.secAuth(id,T('Qaydlarni ochish'),T('Barmoq izi yoki ekran qulfi'))})}
setTimeout(()=>{if(window.App)window.App.onAuth=(id,st,val)=>{const r=AUTH[id];delete AUTH[id];if(r)r(st==='ok'?val:null)}},120);
async function unlock(){if(K)return true;if(!meta())return false;
  const pin=await bio();if(pin&&await tryPin(pin))return true;
  const p=await pinSheet(T('Qaydlar qulflangan'),T('PIN kodni kiriting'));return !!p&&!!K}
/* ---------- birinchi sozlash ---------- */
async function setup(){if(!OK()){toast(T('Bu qurilmada shifrlash mavjud emas'));return false}
  const pin=await pinSheet(T('Qaydlar uchun PIN'),T('Qulflangan qaydlar shu PIN bilan shifrlanadi. PIN unutilsa, qaydlarni tiklab boʻlmaydi — uni yozib qoʻying.'),true);if(!pin)return false;
  const salt=crypto.getRandomValues(new Uint8Array(16));K=await derive(pin,salt);const db=Q().DB();db.lock={v:1,salt:b64(salt),chk:await seal(K,'ovozxat-ok')};Q().saveDB();
  try{if(N.secAvail&&N.secAvail()>0)N.secStore(pin)}catch(e){}
  toast(T('PIN oʻrnatildi')+(N.secAvail&&N.secAvail()===1?' · '+T('barmoq izi bilan ham ochiladi'):''));return true}
/* ---------- ext37 bilan aloqa ---------- */
function rawEnc(id){try{const t=N.load('qd_n_'+id+'.json');const b=t?JSON.parse(t):null;return b&&b.enc?b.enc:null}catch(e){return null}}
async function decryptNote(id){const e=rawEnc(id);if(!e){PLAIN.set(id,{html:'',ink:[]});return true}try{PLAIN.set(id,await open_(K,e));return true}catch(x){toast(T('Qaydni ochib boʻlmadi'));return false}}
window.__qdL={
  has:id=>PLAIN.has(id),get:id=>PLAIN.get(id),drop:id=>PLAIN.delete(id),
  open:async id=>{if(!(await unlock()))return false;return decryptNote(id)},
  put:(id,b)=>{if(!K){toast(T('Qayd qulflangan'));return false}const copy={html:b.html||'',ink:b.ink||[]};PLAIN.set(id,copy);
    const prev=CHAIN.get(id)||Promise.resolve();const p=prev.then(()=>seal(K,copy)).then(e=>{N.save('qd_n_'+id+'.json',JSON.stringify({enc:e}))}).catch(()=>{});CHAIN.set(id,p);return true},
  toggle:async n=>{const o=Q();o.saveNote();
    if(!n.lock){if(!meta()&&!(await setup()))return;if(!K&&!(await unlock()))return;
      const b=o.body(n.id);n.lock=1;o.putBody(n.id,b);o.saveNote();toast('🔒 '+T('Qayd qulflandi'))}
    else{if(!K&&!(await unlock()))return;const b=PLAIN.get(n.id)||o.body(n.id);await (CHAIN.get(n.id)||Promise.resolve());n.lock=0;o.putBody(n.id,b);PLAIN.delete(n.id);o.dirty();o.saveNote();toast('🔓 '+T('Qulf olindi'))}
    o.saveDB()},
  lockNow:()=>{K=null;PLAIN.clear()},state:()=>({key:!!K,meta:!!meta(),open:[...PLAIN.keys()]}),setup,unlock,tryPin};
/* fonga oʻtganda 60 soniyadan keyin qulflanadi */
document.addEventListener('visibilitychange',()=>{clearTimeout(hideT);if(document.hidden&&K)hideT=setTimeout(()=>{const e=Q().E();if(e&&e.n.lock)Q().closeEd();K=null;PLAIN.clear()},60000)});
const TR={'Qulflangan':['Заблокировано','Locked'],'Qulflash':['Заблокировать','Lock'],'Qulfni olish':['Снять блокировку','Unlock'],'Qayd shifrsiz saqlanadi':['Заметка будет храниться без шифрования','The note will be stored unencrypted'],
 'Barmoq izi yoki PIN bilan ochiladi, shifrlab saqlanadi':['Открывается отпечатком или PIN, хранится зашифрованной','Opens with fingerprint or PIN, stored encrypted'],'PINni takrorlang':['Повторите PIN','Repeat PIN'],'Bekor qilish':['Отмена','Cancel'],'Davom etish':['Продолжить','Continue'],
 'PIN (kamida 4 raqam)':['PIN (минимум 4 цифры)','PIN (at least 4 digits)'],'Kamida 4 ta raqam kiriting':['Введите минимум 4 цифры','Enter at least 4 digits'],'PIN mos kelmadi':['PIN не совпадает','PINs do not match'],'PIN notoʻgʻri':['Неверный PIN','Wrong PIN'],
 'Qaydlarni ochish':['Открыть заметки','Open notes'],'Barmoq izi yoki ekran qulfi':['Отпечаток пальца или блокировка экрана','Fingerprint or screen lock'],'Qaydlar qulflangan':['Заметки заблокированы','Notes are locked'],'PIN kodni kiriting':['Введите PIN-код','Enter the PIN'],
 'Bu qurilmada shifrlash mavjud emas':['Шифрование недоступно на этом устройстве','Encryption is not available on this device'],'Qaydlar uchun PIN':['PIN для заметок','PIN for notes'],
 'Qulflangan qaydlar shu PIN bilan shifrlanadi. PIN unutilsa, qaydlarni tiklab boʻlmaydi — uni yozib qoʻying.':['Заблокированные заметки шифруются этим PIN. Если забыть PIN, заметки восстановить нельзя — запишите его.','Locked notes are encrypted with this PIN. If you forget it, the notes cannot be recovered — write it down.'],
 'PIN oʻrnatildi':['PIN установлен','PIN set'],'barmoq izi bilan ham ochiladi':['открывается и отпечатком','also opens with fingerprint'],'Qaydni ochib boʻlmadi':['Не удалось открыть заметку','Could not open the note'],'Qayd qulflangan':['Заметка заблокирована','The note is locked'],
 'Qayd qulflandi':['Заметка заблокирована','Note locked'],'Qulf olindi':['Блокировка снята','Unlocked']};
try{for(const k in TR)I18.map.set(k,TR[k])}catch(e){}
})();
