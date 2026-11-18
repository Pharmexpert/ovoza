/* ===================== 11.8 · ext92: Ovoza ilovalari oʻrtasida «Ulashish» =====================
   Akmal (18.11.2026): Android «Ulashish» orqali Diary yozuvini Reader'da tinglash, Reader'dagi soʻzni English lugʻatiga yuborish.
   • Qabul qilish (App.onLibSharedText — boshqa ilovadan kelgan matn):
       – qisqa matn (≤ 4 soʻz, ≤ 48 belgi, bir qator) — Lugʻat ochiladi va soʻz qidiriladi (English, Reader, Ovoza);
       – Diary — matn yangi kundalik yozuviga tushadi;
       – qolgan hollarda — avvalgidek: matn kitob sifatida ochiladi va ovoz bilan oʻqiladi (Reader, Ovoza).
   • Yuborish (N.shareToApp — aniq paketga; oʻrnatilmagan boʻlsa Play sahifasi):
       – Reader/Ovoza lugʻat kartasida «English'ga» tugmasi → uz.ovoza.english;
       – Diary yozuv muharririda «Reader'da tinglash» tugmasi → uz.ovoza.reader. */
(function(){
const T=s=>{try{return t18(s)}catch(e){return s}};
const safe=f=>{try{return f()}catch(e){return null}};
const ME=(window.OVZ_PRODUCT&&OVZ_PRODUCT.id)||'ovoza';
const short=t=>{t=String(t||'').trim();return t.length>0&&t.length<=48&&!/\n/.test(t)&&t.split(/\s+/).length<=4};
function lookup(w){safe(()=>navTo('lib'));setTimeout(()=>{const q=$('q');if(!q)return;q.value=w;q.dispatchEvent(new Event('input',{bubbles:true}));safe(()=>toast(T('Lugʻatda')+': «'+w+'»'))},250)}
function diaryNote(t){const lines=String(t).trim().split(/\n/),title=lines[0].slice(0,80);
  safe(()=>{navTo('qd');window.__o37.edit(null,{title,html:lines.map(l=>'<p>'+esc(l)+'</p>').join('')});toast(T('Kundalikka qoʻshildi'))})}
/* ext34 oʻz qabul qiluvchilarini App ga kechiktirib (setTimeout) yozadi — shuning uchun bu oʻram undan keyin oʻrnatiladi */
function hook(){if(!window.App||App.onLibSharedText&&App.onLibSharedText.__e92)return;
  const _in=App.onLibSharedText;
  const f=function(t){t=String(t||'');
    if(ME==='diary')return diaryNote(t);
    /* 11.9: boshqa ilovadan ulashilgan havola (brauzer → «Ulashish → Ovoza Reader») — sahifa kitob sifatida ochiladi */
    if(/^\s*https?:\/\/\S+\s*$/.test(t)&&(ME==='reader'||ME==='ovoza')&&window.__urlBook){navTo('kt');return window.__urlBook(t.trim())}
    if(short(t))return lookup(t.trim().replace(/^[«"'“]+|[»"'”.,!?;:]+$/g,''));
    if(ME==='english')return lookup(t.trim().split(/\s+/)[0]);
    return _in?_in.apply(this,arguments):null};
  f.__e92=1;App.onLibSharedText=f;
  const _miss=App.onShareMissing;App.onShareMissing=function(pkg){safe(()=>toast(T('Ilova oʻrnatilmagan — Play sahifasi ochildi')));if(_miss)return _miss.apply(this,arguments)}}
setTimeout(hook,400);setTimeout(hook,1500);
function send(pkg,text){if(!N.shareToApp){safe(()=>N.share(text));return}N.shareToApp(pkg,text)}
/* Reader/Ovoza: lugʻat kartasiga «English'ga» */
function cardBtn(){if(ME!=='reader'&&ME!=='ovoza')return;
  document.querySelectorAll('li.lx90 .tools:not([data-e92])').forEach(tl=>{tl.dataset.e92=1;const li=tl.closest('li.lx90');const w=((li&&li.querySelector('.en'))||{}).firstChild;const word=w?String(w.textContent||'').trim():'';if(!word)return;
    const b=document.createElement('button');b.className='ib e92en';b.type='button';b.setAttribute('aria-label',T('English lugʻatiga yuborish'));b.title=T('English lugʻatiga yuborish');b.textContent='EN';
    b.onclick=e=>{e.stopPropagation();send('uz.ovoza.english',word)};tl.appendChild(b)})}
/* Diary: yozuv muharririga «Reader'da tinglash» */
function diaryBtn(){if(ME!=='diary')return;const top=document.querySelector('#qe .top');if(!top||$('qeRd92'))return;
  const b=document.createElement('button');b.className='ib';b.id='qeRd92';b.type='button';b.setAttribute('aria-label',T('Reader’da tinglash'));b.title=T('Reader’da tinglash');b.innerHTML=svg('speaker');
  b.onclick=()=>{const t=(($('qeT')||{}).value||'').trim(),body=((($('qeB')||{}).innerText)||'').trim();if(!t&&!body){toast(T('Yozuv boʻsh'));return}send('uz.ovoza.reader',(t?t+'\n\n':'')+body)};
  const more=$('qeMore');if(more)top.insertBefore(b,more);else top.appendChild(b)}
new MutationObserver(()=>{cardBtn();diaryBtn()}).observe(document.body,{childList:true,subtree:true});
const TR={'Lugʻatda':['В словаре','In the dictionary'],'Kundalikka qoʻshildi':['Добавлено в дневник','Added to the diary'],
 'Ilova oʻrnatilmagan — Play sahifasi ochildi':['Приложение не установлено — открыта страница в Play','The app is not installed — its Play page was opened'],
 'English lugʻatiga yuborish':['Отправить в словарь English','Send to the English dictionary'],'Reader’da tinglash':['Слушать в Reader','Listen in Reader'],'Yozuv boʻsh':['Запись пустая','The entry is empty']};
try{for(const k in TR)I18.map.set(k,TR[k])}catch(e){}
window.__o92={short,lookup,send,diaryNote};
})();
