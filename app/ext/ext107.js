/* ===================== 11.12 · ext107: barcha qaydlar oynasida diktovka =====================
   Akmal (21.11.2026): «Barcha qaydlar oynasida Ovoza Reader dagi diktovka funksiyasini qoʻshish kerak».
   Diktovka avval faqat «+» → «Ovozli yozuv» ichida yashirin edi. Endi:
   • qayd muharriri tepasida 🎙 tugmasi — bir bosishda soʻnggi tanlangan tilda yozish boshlanadi/toʻxtaydi; bosib turilsa — til tanlash;
   • qaydlar roʻyxatida «Yangi qayd» tugmasi yonida 🎙 «Ovozli qayd» — yangi qayd ochiladi va darhol tinglaydi.
   Til: ilova turiga qarab boshlangʻich (English — inglizcha), keyin oxirgi tanlangan til eslab qolinadi (LS qdLang). */
(function(){
const T=s=>{try{return t18(s)}catch(e){return s}};
const S=f=>{try{return f()}catch(e){return null}};
const PID=(window.OVZ_PRODUCT&&OVZ_PRODUCT.id)||'ovoza';
const Q=()=>window.__o37||null;
const LANGS=[['uz','Oʻzbekcha'],['ru','Русский'],['en','English']];
const lang=()=>S(()=>LS.get('qdLang',null))||(PID==='english'?'en':'uz');
const rec=()=>{const r=document.getElementById('qeRec');return !!(r&&!r.hidden)};
function pick(cb){pickSheet(T('Qaysi tilda gapirasiz?'),LANGS.map(([k,n])=>[k,(k===lang()?'✓ ':'')+n]),null,k=>{S(()=>LS.set('qdLang',k));paint();if(cb)cb(k)})}
function toggle(){const q=Q();if(!q)return;S(()=>vib(15));if(rec()){S(()=>q.stopDict());setTimeout(paint,100);return}S(()=>q.startDict(lang()));setTimeout(paint,250)}
function paint(){const b=document.getElementById('qeMic107');if(!b)return;const on=rec();b.classList.toggle('on',on);b.setAttribute('aria-pressed',String(on));
  b.setAttribute('aria-label',T(on?'Diktovkani toʻxtatish':'Diktovka')+' · '+lang().toUpperCase());const s=b.querySelector('.lg'),L=lang().toUpperCase();if(s&&s.textContent!==L)s.textContent=L}
function edBtn(){const top=document.querySelector('#qe .top');if(!top||document.getElementById('qeMic107'))return;
  const b=document.createElement('button');b.type='button';b.className='ib mic107';b.id='qeMic107';
  b.innerHTML=S(()=>svg('mic'))+'<span class="lg noi18n"></span>';let lp=0,long=false;
  b.addEventListener('pointerdown',()=>{long=false;lp=setTimeout(()=>{long=true;pick(()=>{if(!rec())toggle()})},550)});
  b.addEventListener('pointerup',()=>clearTimeout(lp));b.addEventListener('pointerleave',()=>clearTimeout(lp));
  b.onclick=e=>{e.stopPropagation();if(long){long=false;return}toggle()};
  const more=document.getElementById('qeMore');if(more)top.insertBefore(b,more);else top.appendChild(b);paint()}
function listBtn(){const fab=document.getElementById('qdNew');if(!fab||document.getElementById('qdMic107'))return;
  const b=document.createElement('button');b.type='button';b.className='qdfab mic107f';b.id='qdMic107';b.setAttribute('aria-label',T('Ovozli qayd'));b.innerHTML=S(()=>svg('mic'));
  b.onclick=()=>{const q=Q();if(!q)return;S(()=>vib(15));S(()=>q.edit(null,{title:T('Ovozli qayd')+' '+new Date().toLocaleDateString()}));setTimeout(()=>{S(()=>q.startDict(lang()));setTimeout(paint,250)},300)};
  fab.after(b)}
let mq=0;S(()=>new MutationObserver(()=>{if(mq)return;mq=requestAnimationFrame(()=>{mq=0;S(edBtn);S(listBtn);S(paint)})}).observe(document.body,{childList:true,subtree:true,attributes:true,attributeFilter:['hidden']}));
const TR={'Diktovka':['Диктовка','Dictation'],'Diktovkani toʻxtatish':['Остановить диктовку','Stop dictation'],'Ovozli qayd':['Голосовая заметка','Voice note'],'Qaysi tilda gapirasiz?':['На каком языке говорите?','Which language will you speak?']};
try{for(const k in TR)if(!I18.map.has(k))I18.map.set(k,TR[k])}catch(e){}
window.__o107={toggle,lang,pick};
})();
