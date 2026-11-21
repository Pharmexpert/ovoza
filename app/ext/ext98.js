/* ===================== 11.11 · ext98: lugʻatda «Tarjimani tuzatish» =====================
   Akmal (21.11.2026) tasdiqlagan taklif: ~30 000 atama soʻzma-soʻz mashina tarjimasida qolgan.
   • Katta lugʻat kartasida ✎ — foydalanuvchi oʻzbekcha tarjimani tuzatadi; tuzatish shu telefonda darhol qoʻllanadi
     (karta, «Lugʻatimga qoʻshish», mavzudan toʻplam, Katta lugʻat roʻyxati).
   • Rozilik bilan (bir marta soʻraladi, Sozlamalar → Maxfiylik da oʻzgartiriladi) tuzatish Ovoza serveriga yuboriladi:
     POST /api/lex_fix {dev, w, old, fixed, lang:'uz', ver}. Internet boʻlmasa navbatda turadi va keyin yuboriladi.
     Faqat soʻz va tarjima yuboriladi — matn, ovoz yoki shaxsiy maʼlumot yuborilmaydi. */
(function(){
const T=s=>{try{return t18(s)}catch(e){return s}};
const S=f=>{try{return f()}catch(e){return null}};
const K=w=>String(w||'').toLowerCase().trim();
const all=()=>S(()=>LS.get('lexfix',{}))||{};
function get(w){const v=all()[K(w)];return v&&v.uz?v.uz:''}
function cur(r){const fx=get(r.w);if(fx)return fx;return (r.uz&&r.uz.length?r.uz.join(', '):'')||r.gm||r.um||r.ut||''}
const consent=()=>S(()=>LS.get('lexfixSend',null));
function queue(){return S(()=>LS.get('lexfixQ',[]))||[]}
async function flush(){const q=queue();if(!q.length||consent()!==true)return;const o=window.__o49;if(!o||!o.api)return;
  const left=[];for(const x of q.slice(0,30)){const r=await o.api('/lex_fix',Object.assign({dev:o.dev(),lang:'uz',ver:S(()=>o.ver())||''},x));
    if(!(r&&(r.ok||r.err==='text')))left.push(x)}
  S(()=>LS.set('lexfixQ',left.concat(q.slice(30))))}
async function askConsent(){if(consent()!==null)return consent();
  const y=await askSheet(T('Tuzatishni Ovozaga yuborib turaylikmi?'),T('Faqat soʻz va siz yozgan tarjima yuboriladi. Ular tekshirilib, keyingi yangilanishda barcha foydalanuvchilar lugʻatiga qoʻshiladi. Sozlamalar → Maxfiylik da oʻzgartirish mumkin.'),{ok:T('Ha, yuborilsin'),cancel:T('Faqat telefonda')});
  S(()=>LS.set('lexfixSend',!!y));return !!y}
async function edit(r,done){const old=cur(r);
  const v=await askInput(T('Tarjimani tuzatish')+': '+r.w,old,{ok:T('Saqlash'),placeholder:T('oʻzbekcha tarjima')});
  if(v==null)return;const a=all(),k=K(r.w);
  if(!v.trim()||v.trim()===((r.uz&&r.uz.length?r.uz.join(', '):'')||r.gm||r.um||r.ut||'')){delete a[k];S(()=>LS.set('lexfix',a));S(()=>toast(T('Asl tarjima tiklandi')));if(done)done();return}
  a[k]={uz:v.trim().slice(0,200),ts:Date.now()};S(()=>LS.set('lexfix',a));S(()=>vib(12));if(done)done();
  if(await askConsent()){const q=queue();q.push({w:String(r.w).slice(0,80),old:String(old).slice(0,300),fixed:v.trim().slice(0,200)});S(()=>LS.set('lexfixQ',q.slice(-300)));flush();S(()=>toast(T('Saqlandi va yuborildi — rahmat!')))}
  else S(()=>toast(T('Tuzatish shu telefonda saqlandi')))}
/* Sozlamalar → Maxfiylik: rozilikni oʻzgartirish */
function row(){const g=document.getElementById('stg_priv');if(!g||document.getElementById('lfxSw'))return;
  const on=consent()===true;const b=document.createElement('button');b.type='button';b.className='row1';b.id='lfxSw';b.setAttribute('role','switch');b.setAttribute('aria-checked',String(on));
  b.innerHTML='<span class="ri" aria-hidden="true">'+S(()=>svg('book'))+'</span><b>'+T('Lugʻat tuzatishlarini yuborish')+'<small>'+T('Siz tuzatgan tarjimalar (faqat soʻz va tarjima) lugʻatni yaxshilash uchun')+'</small></b><span class="tgl'+(on?' on':'')+'" aria-hidden="true"></span>';
  b.onclick=()=>{const v=!(consent()===true);S(()=>LS.set('lexfixSend',v));b.setAttribute('aria-checked',String(v));b.querySelector('.tgl').classList.toggle('on',v);S(()=>vib(10));if(v)flush()};
  const ping=document.getElementById('pingSw');if(ping)ping.after(b);else g.appendChild(b)}
S(()=>new MutationObserver(()=>{if(document.getElementById('stg_priv')&&!document.getElementById('lfxSw'))S(row)}).observe(document.body,{childList:true,subtree:true}));
setTimeout(flush,8000);document.addEventListener('visibilitychange',()=>{if(!document.hidden)setTimeout(flush,1500)});
const TR={'Tarjimani tuzatish':['Исправить перевод','Fix the translation'],'oʻzbekcha tarjima':['перевод на узбекский','Uzbek translation'],
 'Tuzatishni Ovozaga yuborib turaylikmi?':['Отправлять исправления в Ovoza?','Send your corrections to Ovoza?'],
 'Faqat soʻz va siz yozgan tarjima yuboriladi. Ular tekshirilib, keyingi yangilanishda barcha foydalanuvchilar lugʻatiga qoʻshiladi. Sozlamalar → Maxfiylik da oʻzgartirish mumkin.':['Отправляются только слово и ваш перевод. После проверки они попадут в словарь всех пользователей в следующем обновлении. Изменить можно в Настройках → Конфиденциальность.','Only the word and your translation are sent. After review they are added to everyone’s dictionary in the next update. You can change this in Settings → Privacy.'],
 'Ha, yuborilsin':['Да, отправлять','Yes, send'],'Faqat telefonda':['Только на телефоне','Only on this phone'],'Asl tarjima tiklandi':['Исходный перевод восстановлен','Original translation restored'],
 'Saqlandi va yuborildi — rahmat!':['Сохранено и отправлено — спасибо!','Saved and sent — thank you!'],'Tuzatish shu telefonda saqlandi':['Исправление сохранено на телефоне','Correction saved on this phone'],
 'Lugʻat tuzatishlarini yuborish':['Отправлять исправления словаря','Send dictionary corrections'],'Siz tuzatgan tarjimalar (faqat soʻz va tarjima) lugʻatni yaxshilash uchun':['Ваши исправления (только слово и перевод) — для улучшения словаря','Your corrections (word and translation only) to improve the dictionary'],
 'sizning tarjimangiz':['ваш перевод','your translation']};
try{for(const k in TR)if(!I18.map.has(k))I18.map.set(k,TR[k])}catch(e){}
window.__o98={get,cur,edit,flush,all};
})();
