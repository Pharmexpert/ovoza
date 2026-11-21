/* ===================== 11.13 · ext125: ixtiyoriy anonim foydalanish statistikasi · Yordamda «Xato hisobotini yuborish» =====================
   Akmal tasdiqlagan takliflar (21.11.2026).
   1) Sozlamalar → Maxfiylik → «Funksiyalardan foydalanish statistikasi» — ODATIY HOLATDA OʻCHIQ. Yoqilganda telefonda faqat
      funksiya nomlari va sonlari sanaladi (qaysi ekran ochildi, qaysi tugma bosildi — ilovaning oʻz ID lari, masalan «scr:kr»,
      «btn:orb80», hamda modullar chaqiradigan nomlar: «srs_known», «reader_tap»…). Matn, soʻz, fayl nomi, qurilma yoki hisob
      maʼlumoti yigʻilmaydi. Kuniga bir marta tugagan kunlar jamlanmasi POST /api/usage ga yuboriladi:
      {iid: tasodifiy oʻrnatish ID (32 hex, faqat shu maqsadda), app, ver, days:[{d:'YYYY-MM-DD', ev:{nom:son}}]}.
      Oʻchirilganda yigʻilgan sonlar oʻchiriladi. «Nimalar yuboriladi?» — joriy jamlanmani koʻrsatadi.
   2) Yordam va ilova haqida → «Xato hisobotini yuborish»: interfeys xatolari (ext27: window.onerror + unhandledrejection,
      oxirgi 50 tasi telefon xotirasida) va ilova yopilishlari — foydalanuvchi bosgandagina, mavjud qoʻllab-quvvatlash
      kanaliga (ext58 → /support) yuboriladi; internet boʻlmasa — pochta qoralamasi taklif qilinadi. */
(function(){
const PID=(window.OVZ_PRODUCT&&OVZ_PRODUCT.id)||'ovoza';
const T=s=>{try{return t18(s)}catch(e){return s}};
const S=f=>{try{return f()}catch(e){return null}};
const A=s=>String(s==null?'':s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const $$=id=>document.getElementById(id);
const dk=d=>{d=d||new Date();return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0')};
/* ================= 1. foydalanish statistikasi ================= */
const on=()=>S(()=>LS.get('use125on',false))===true;
const NAME=/^[a-z][a-z0-9_:.-]{1,40}$/i;
function store(){return S(()=>LS.get('use125',null))||{days:{}}}
function iid(){let v=S(()=>LS.get('use125iid',''));if(!/^[0-9a-f]{32}$/.test(v||'')){const a=new Uint8Array(16);S(()=>crypto.getRandomValues(a));v=[...a].map(x=>x.toString(16).padStart(2,'0')).join('');if(!/^[0-9a-f]{32}$/.test(v)||/^0+$/.test(v))v=Array.from({length:32},()=>Math.floor(Math.random()*16).toString(16)).join('');S(()=>LS.set('use125iid',v))}return v}
let buf=null,bt=0;
function count(name){if(!on()||!NAME.test(String(name||'')))return;const s=buf||(buf=store());const d=dk();const day=s.days[d]=s.days[d]||{};
  if(!(name in day)&&Object.keys(day).length>=200)return;day[name]=Math.min(100000,(day[name]||0)+1);
  clearTimeout(bt);bt=setTimeout(flush,1500)}
function flush(){if(!buf)return;const k=Object.keys(buf.days).sort();while(k.length>14)delete buf.days[k.shift()];S(()=>LS.set('use125',buf))}
document.addEventListener('visibilitychange',()=>{if(document.hidden){flush();S(send)}});
/* ekranlar (section id) va tugmalar (ilovaning oʻz statik ID lari) */
const SID=/^[a-z][a-zA-Z0-9]{1,15}$/,BID=/^[a-zA-Z]{2,16}[0-9]{0,3}[a-zA-Z]{0,8}$/;
let prevOn=new Set();
S(()=>new MutationObserver(()=>{if(!on())return;const now=new Set([...document.querySelectorAll('section.on')].map(s=>s.id).filter(Boolean));
  now.forEach(id=>{if(!prevOn.has(id)&&SID.test(id))count('scr:'+id)});prevOn=now}).observe(document.body,{subtree:true,attributes:true,attributeFilter:['class']}));
document.addEventListener('click',e=>{if(!on())return;const b=e.target.closest&&e.target.closest('button[id],[role=button][id]');if(b&&BID.test(b.id))count('btn:'+b.id)},true);
let sending=false;
async function send(force){if(!on()||sending)return false;flush();const s=store();const today=dk();const days=Object.keys(s.days).filter(d=>d<today||force).sort();
  if(!days.length)return false;if(!force&&S(()=>LS.get('use125last',''))===today)return false;
  const o=window.__o49;if(!o||!o.api)return false;if(S(()=>N.isOnline&&N.isOnline()===false))return false;
  sending=true;try{const body={iid:iid(),app:PID,ver:String(S(()=>o.ver())||'').slice(0,20),days:days.map(d=>({d,ev:s.days[d]}))};
    const r=await o.api('/usage',body);let okk=false;try{okk=!!(r&&(typeof r==='string'?JSON.parse(r):r).ok)}catch(e){}
    if(okk){const cur=store();days.forEach(d=>delete cur.days[d]);buf=cur;S(()=>LS.set('use125',cur));S(()=>LS.set('use125last',today))}return okk}
  finally{sending=false}}
setTimeout(()=>S(send),8000);
/* ================= 2. xato hisoboti (Yordam) ================= */
function errCount(){const L=S(()=>window.__errLog())||[];const cr=S(()=>window.__o27.crashTxt())||'';return [L.length,(cr.match(/^\d{4}-\d\d-\d\d /gm)||[]).length]}
async function errReport(){const [nj,nc]=errCount();const rep=S(()=>window.__o27.reportText())||'';
  const preview=rep.split('\n').slice(0,8).join('\n');
  const y=await askSheet(T('Xato hisobotini yuborish'),T('Hisobotga ilova versiyasi, telefon modeli va xatolar roʻyxati kiradi; matnlaringiz, qaydlaringiz va fayllaringiz kirmaydi.')+'\n\n'+
    T('Interfeys xatolari')+': '+nj+' · '+T('kutilmagan yopilishlar')+': '+nc+'\n\n'+preview,{ok:T('Yuborish'),cancel:T('Bekor qilish')});
  if(!y)return;const online=S(()=>N.isOnline?N.isOnline()!==false:navigator.onLine!==false);
  let okk=false;if(online&&window.__o58)okk=await window.__o58.sendReport();
  if(okk){count('help_err_report');return}
  const m=await askSheet(T('Internet orqali yuborib boʻlmadi'),T('Hisobotni pochta ilovasida qoralama sifatida ochaymi? Yuborishni oʻzingiz bosasiz.'),{ok:T('Pochta orqali'),cancel:T('Keyinroq')});
  if(m){const url='mailto:texnopharm@gmail.com?subject='+encodeURIComponent('Ovoza xato hisoboti')+'&body='+encodeURIComponent(rep.slice(0,1800));S(()=>N.openUrl(url))}}
/* ================= Sozlamalar ================= */
function row(id,ic,title,sub,right){return '<button type="button" class="row1" id="'+id+'"'+(right?' role="switch" aria-checked="'+on()+'"':'')+'><span class="ri" aria-hidden="true">'+S(()=>svg(ic))+'</span><b>'+A(T(title))+(sub?'<small>'+A(sub)+'</small>':'')+'</b>'+(right||'<span class="chev" aria-hidden="true">›</span>')+'</button>'}
function setHook(){const pv=$$('stg_priv');if(pv&&!$$('use125sw')){
    pv.insertAdjacentHTML('beforeend',row('use125sw','chart','Funksiyalardan foydalanish statistikasi',T('Ixtiyoriy, odatda oʻchiq. Faqat qaysi funksiya necha marta ishlatilgani — matn va shaxsiy maʼlumotsiz, kuniga bir marta.'),'<span class="tgl'+(on()?' on':'')+'" aria-hidden="true"></span>')+
      row('use125w','eye','Nimalar yuboriladi?',''));
    const b=$$('use125sw');b.onclick=()=>{const v=!on();S(()=>LS.set('use125on',v));if(!v){buf=null;S(()=>{localStorage.removeItem('use125');localStorage.removeItem('use125last')})}else iid();
      b.setAttribute('aria-checked',String(v));b.querySelector('.tgl').classList.toggle('on',v);S(()=>vib(10));toast(T(v?'Statistika yoqildi — rahmat!':'Statistika oʻchirildi, yigʻilganlar oʻchirildi'))};
    $$('use125w').onclick=()=>{flush();const s=store();const d=Object.keys(s.days).sort();const L=d.slice(-3).map(x=>x+': '+Object.entries(s.days[x]).sort((a,b)=>b[1]-a[1]).slice(0,12).map(([k,n])=>k+' ×'+n).join(', ')).join('\n');
      askSheet(T('Nimalar yuboriladi?'),T('Tasodifiy oʻrnatish ID, ilova nomi va versiyasi, kunlar boʻyicha funksiya nomlari va sonlari.')+'\n\n'+(on()?(L||T('Hali hech narsa sanalmagan')):T('Statistika oʻchiq — hech narsa sanalmaydi va yuborilmaydi.')),{ok:T('Tushunarli'),cancel:T('Yopish')})};
    S(()=>i18Tree(pv))}
  const h=$$('stg_help');if(h&&!$$('err125')){const [nj,nc]=errCount();const tmp=document.createElement('div');
    tmp.innerHTML=row('err125','flag','Xato hisobotini yuborish',nj+nc?T('Qayd etilgan xatolar')+': '+(nj+nc):T('Xato qayd etilmagan — muammo boʻlsa, bu yerdan xabar bering'));const el=tmp.firstElementChild;
    const adv=$$('adv97');if(adv&&adv.parentNode===h)h.insertBefore(el,adv);else h.appendChild(el);el.onclick=errReport;S(()=>i18Tree(el))}}
try{const _sr=setRender;setRender=function(){const r=_sr.apply(this,arguments);S(setHook);return r}}catch(e){}
const TR={'Funksiyalardan foydalanish statistikasi':['Статистика использования функций','Feature usage statistics'],
 'Ixtiyoriy, odatda oʻchiq. Faqat qaysi funksiya necha marta ishlatilgani — matn va shaxsiy maʼlumotsiz, kuniga bir marta.':['Необязательно, по умолчанию выключено. Только какие функции и сколько раз использовались — без текстов и личных данных, раз в день.','Optional, off by default. Only which features were used and how often — no text or personal data, once a day.'],
 'Nimalar yuboriladi?':['Что отправляется?','What is sent?'],'Statistika yoqildi — rahmat!':['Статистика включена — спасибо!','Statistics on — thank you!'],
 'Statistika oʻchirildi, yigʻilganlar oʻchirildi':['Статистика выключена, собранное удалено','Statistics off, collected data deleted'],
 'Tasodifiy oʻrnatish ID, ilova nomi va versiyasi, kunlar boʻyicha funksiya nomlari va sonlari.':['Случайный ID установки, название и версия приложения, названия функций и их количество по дням.','A random install ID, app name and version, and feature names with counts per day.'],
 'Hali hech narsa sanalmagan':['Пока ничего не подсчитано','Nothing counted yet'],'Statistika oʻchiq — hech narsa sanalmaydi va yuborilmaydi.':['Статистика выключена — ничего не считается и не отправляется.','Statistics are off — nothing is counted or sent.'],
 'Tushunarli':['Понятно','Got it'],'Yopish':['Закрыть','Close'],'Xato hisobotini yuborish':['Отправить отчёт об ошибках','Send error report'],
 'Hisobotga ilova versiyasi, telefon modeli va xatolar roʻyxati kiradi; matnlaringiz, qaydlaringiz va fayllaringiz kirmaydi.':['В отчёт входят версия приложения, модель телефона и список ошибок; ваши тексты, заметки и файлы не входят.','The report includes the app version, phone model and the error list; your texts, notes and files are not included.'],
 'Interfeys xatolari':['Ошибки интерфейса','Interface errors'],'kutilmagan yopilishlar':['аварийные закрытия','unexpected closures'],'Yuborish':['Отправить','Send'],'Bekor qilish':['Отмена','Cancel'],
 'Internet orqali yuborib boʻlmadi':['Не удалось отправить через интернет','Could not send over the internet'],
 'Hisobotni pochta ilovasida qoralama sifatida ochaymi? Yuborishni oʻzingiz bosasiz.':['Открыть отчёт черновиком в почтовом приложении? Отправите вы сами.','Open the report as a draft in your mail app? You tap send yourself.'],
 'Pochta orqali':['По почте','By email'],'Keyinroq':['Позже','Later'],'Qayd etilgan xatolar':['Записано ошибок','Errors recorded'],
 'Xato qayd etilmagan — muammo boʻlsa, bu yerdan xabar bering':['Ошибок не записано — если есть проблема, сообщите отсюда','No errors recorded — report a problem from here']};
try{for(const k in TR)if(!I18.map.has(k))I18.map.set(k,TR[k])}catch(e){}
window.__o125={count,send,flush,store,iid,on,errReport,errCount,reload:()=>{buf=null}};
})();
