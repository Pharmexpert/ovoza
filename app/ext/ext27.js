/* ===================== v8.5 · ext27: xatolar jurnali va hisobot qoralamasi ===================== */
(function(){
/* 1) Interfeys xatolari (JS) — oxirgi 50 tasi telefon xotirasida saqlanadi */
const ELK='errLog',MAX=50;
const scrNow=()=>{try{return [...document.querySelectorAll('section.on')].map(s=>s.id).join('>')||'main'}catch(e){return '?'}};
function logErr(kind,msg,src){try{const L=JSON.parse(localStorage.getItem(ELK)||'[]');const m=String(msg||'').slice(0,300);
  const last=L[L.length-1];if(last&&last.m===m&&Date.now()-last.t<5000){last.n=(last.n||1)+1}else L.push({t:Date.now(),k:kind,m,s:String(src||'').slice(0,160),sc:scrNow()});
  while(L.length>MAX)L.shift();localStorage.setItem(ELK,JSON.stringify(L))}catch(e){}}
window.addEventListener('error',e=>logErr('js',e.message,(e.filename||'').split('/').pop()+':'+(e.lineno||'')+':'+(e.colno||'')));
window.addEventListener('unhandledrejection',e=>logErr('promise',e.reason&&(e.reason.stack||e.reason.message)||String(e.reason),''));
window.__errLog=()=>{try{return JSON.parse(localStorage.getItem(ELK)||'[]')}catch(e){return []}};
/* 2) Diagnostika ekraniga «Xatolar jurnali» boʻlimi va hisobot qoralamasi (pochta ilovasida ochiladi — yuborishni foydalanuvchi oʻzi bosadi) */
const MAIL='texnopharm@gmail.com';
function crashTxt(){try{return N.crashLog?N.crashLog():''}catch(e){return ''}}
function reportText(){let d={};try{d=JSON.parse(N.diag?N.diag():'{}')}catch(e){}
  const L=window.__errLog(),cr=crashTxt();
  const head='Ovoza '+(d.app||'')+' · Android '+(d.android||'?')+' (SDK '+(d.sdk||'?')+') · '+(d.device||'')+' · '+(navigator.userAgent.match(/Chrome\/[\d.]+/)||[''])[0]+' · til '+uiLang;
  const ts=t=>new Date(t-new Date().getTimezoneOffset()*6e4).toISOString().slice(0,19).replace('T',' ');
  const js=L.slice(-15).map(x=>ts(x.t)+' ['+x.k+'] '+String(x.m).split('\n').slice(0,2).map(s=>s.trim()).join(' ← ')+(x.n>1?' ×'+x.n:'')+' @'+x.sc+(x.s?' ('+x.s+')':'')).join('\n');
  return head+'\n\nInterfeys xatolari ('+L.length+'):\n'+(js||'—')+'\n\nIlova yopilishlari:\n'+(cr?cr.slice(-1500):'—')}
function errSec(){const L=window.__errLog(),cr=crashTxt(),nc=(cr.match(/^\d{4}-\d\d-\d\d /gm)||[]).length;
  const d=document.createElement('div');d.className='sec';d.id='dgErr';
  d.innerHTML='<h4>'+svg('flag')+'Xatolar jurnali</h4><p>'+(L.length||nc?'<b class="gdn">'+L.length+' ta interfeys xatosi · '+nc+' ta kutilmagan yopilish</b>':'<b class="gup">Xato qayd etilmagan</b>')+'</p>'+
    (L.length?'<div class="muted noi18n" style="font-size:.78rem;max-height:140px;overflow:auto">'+L.slice(-5).reverse().map(x=>esc(new Date(x.t).toLocaleString()+' · '+String(x.m).split('\n')[0])).join('<br>')+'</div>':'')+
    '<p class="muted">Hisobot pochta ilovangizda qoralama sifatida ochiladi ('+MAIL+'). Yuborishdan oldin uni koʻrib chiqishingiz mumkin; shaxsiy matnlaringiz unga kiritilmaydi.</p>'+
    '<div class="rowb"><button class="tb pri grow" id="dgMail">'+svg('share')+'<span>Hisobot qoralamasini tayyorlash</span></button><button class="tb grow" id="dgCopy">'+svg('copy')+'<span>Claude uchun nusxalash</span></button>'+(L.length||nc?'<button class="tb grow" id="dgClr"><span>Jurnalni tozalash</span></button>':'')+'</div>';
  return d}
const _dgOpen27=dgOpen;dgOpen=function(){_dgOpen27.apply(this,arguments);const B=$('dgBody');if(!B)return;
  const put=()=>{const o=$('dgErr');if(o)o.remove();const s=errSec();B.appendChild(s);
    $('dgMail').onclick=()=>{const body=reportText();const url='mailto:'+MAIL+'?subject='+encodeURIComponent('Ovoza xato hisoboti')+'&body='+encodeURIComponent(body.slice(0,1800));
      try{N.openUrl(url)}catch(e){location.href=url}};
    $('dgCopy').onclick=()=>{const t='Ovoza xato hisoboti — Claude uchun\n(qaysi ekranda, nima qilganingizni 1–2 gap bilan yozing)\n\n```\n'+reportText()+'\n```';
      let ok=false;try{if(N.copy){N.copy(t);ok=true}}catch(e){}if(!ok)try{navigator.clipboard.writeText(t);ok=true}catch(e){}
      toast(ok?'Nusxalandi — Claude chatiga joylang':'Nusxalab boʻlmadi')};
    if($('dgClr'))$('dgClr').onclick=()=>{const keep=localStorage.getItem(ELK);localStorage.removeItem(ELK);try{N.clearCrashLog&&N.clearCrashLog()}catch(e){}put();
      toast('Jurnal tozalandi','Bekor qilish',()=>{if(keep)localStorage.setItem(ELK,keep);put()})};
    i18Tree(s)};
  put();new MutationObserver((m,o)=>{if(!$('dgErr')){put()}}).observe(B,{childList:true})};
if(window.__o21)window.__o21.dgOpen=dgOpen;
window.__o27={reportText,crashTxt};
/* tarjimalar */
const T={'Xatolar jurnali':['Журнал ошибок','Error log'],'Xato qayd etilmagan':['Ошибок не зафиксировано','No errors recorded'],
 'Hisobot qoralamasini tayyorlash':['Подготовить черновик отчёта','Prepare report draft'],'Claude uchun nusxalash':['Копировать для Claude','Copy for Claude'],'Nusxalandi — Claude chatiga joylang':['Скопировано — вставьте в чат Claude','Copied — paste it into the Claude chat'],'Nusxalab boʻlmadi':['Не удалось скопировать','Could not copy'],'Jurnalni tozalash':['Очистить журнал','Clear log'],
 'Jurnal tozalandi':['Журнал очищен','Log cleared'],
 ['Hisobot pochta ilovangizda qoralama sifatida ochiladi ('+MAIL+'). Yuborishdan oldin uni koʻrib chiqishingiz mumkin; shaxsiy matnlaringiz unga kiritilmaydi.']:
  ['Отчёт откроется черновиком в вашем почтовом приложении ('+MAIL+'). Перед отправкой его можно просмотреть; ваши личные тексты в него не входят.','The report opens as a draft in your mail app ('+MAIL+'). You can review it before sending; your personal texts are not included.']};
for(const k in T)I18.map.set(k,T[k]);
window.I18PRE=window.I18PRE||{ru:[],en:[]};
I18PRE.ru.push([/(\d+) ta interfeys xatosi · (\d+) ta kutilmagan yopilish/g,'Ошибок интерфейса: $1 · аварийных закрытий: $2']);
I18PRE.en.push([/(\d+) ta interfeys xatosi · (\d+) ta kutilmagan yopilish/g,'$1 interface errors · $2 unexpected closures']);
})();
/* ZIP zaxira tugmalari tarjimasi */
(function(){const T={'Audio bilan birga saqlash (ZIP)':['Сохранить вместе с аудио (ZIP)','Save with audio (ZIP)'],'Fayldan tiklash (JSON yoki ZIP)':['Восстановить из файла (JSON или ZIP)','Restore from file (JSON or ZIP)'],
 'Audio fayllar bilan zaxira tayyorlanmoqda…':['Готовится копия вместе с аудио…','Preparing backup with audio…'],'Bu funksiya ilovaning yangi versiyasida ishlaydi':['Функция доступна в новой версии приложения','Available in the new app version']};
 for(const k in T)I18.map.set(k,T[k]);
 I18PRE.ru.push([/(\d+) ta audio zaxiraga qoʻshildi/g,'Аудио добавлено в копию: $1'],[/(\d+) ta audio tiklandi/g,'Восстановлено аудио: $1']);
 I18PRE.en.push([/(\d+) ta audio zaxiraga qoʻshildi/g,'$1 audio files added to the backup'],[/(\d+) ta audio tiklandi/g,'$1 audio files restored']);})();
