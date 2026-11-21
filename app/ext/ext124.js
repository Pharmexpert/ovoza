/* ===================== 11.13 · ext124: pastki panel izchilligi va qulaylik (accessibility) =====================
   Akmal tasdiqlagan takliflar (21.11.2026).
   1) Pastki panel: 4 ilovada bir xil tartib va belgi. Kanonik tartib: [boshlangʻich boʻlim] → Kutubxona → Lugʻat → Daftar/Yozish →
      Qaydlar/Kundalik → Audiolar → Profil (oxirida); har boʻlim har ilovada bir xil belgi bilan (hub grid, kt library, lib book,
      main mic, qd notes, au headset, pf user). Hech bir boʻlim olib tashlanmaydi. Tugma nomi (aria-label) — toʻliq yorliq.
      «Orqaga»: «Bosh menyu» (hub) paneli boʻlmagan ilovalarda (Reader, Diary) ildiz boʻlimdan yashirin bosh menyuga emas,
      ilovaning boshlangʻich boʻlimiga qaytadi; boshlangʻich boʻlimda — ilovadan chiqish (Android odatiy).
   2) Qulaylik: koʻrinib turgan interaktiv elementlar ≥ 48×48 dp bosish maydoni (kichik tugmalarga koʻrinmas ::before kengaytma —
      dizayn oʻzgarmaydi), nomi yoʻq belgili tugmalarga aria-label (belgi yoki ✕ ‹ › ⋮ kabi belgidan), asosiy ekranlarda
      ikkinchi darajali matn ≥ 14 px (CSS). Tekshiruv: qa/t124.py (nomsiz tugma va < 48 px maydon — 0 ta). */
(function(){
const T=s=>{try{return t18(s)}catch(e){return s}};
const S=f=>{try{return f()}catch(e){return null}};
const P=window.OVZ_PRODUCT||{};const PID=P.id||'ovoza';
/* ================= 1. pastki panel ================= */
const ORDER=['hub','kt','lib','main','qd','au','pf'];
const ICON={hub:'grid',kt:'library',lib:'book',main:'mic',qd:'notes',au:'headset',pf:'user'};
function tabs(){const bar=document.getElementById('tabbar');if(!bar)return false;const B=[...bar.querySelectorAll(':scope>button[data-t]')];if(!B.length)return false;
  const start=P.start||'hub';const rank=k=>k===start?-1:(ORDER.indexOf(k)<0?50:ORDER.indexOf(k));
  const want=B.slice().sort((a,b)=>rank(a.dataset.t)-rank(b.dataset.t));
  if(want.some((b,i)=>b!==B[i]))want.forEach(b=>bar.appendChild(b));
  /* 14 px yorliq 6 ta tabga sigʻmasa (Ovoza, tor ekran) — «Kutubxona» uchun qisqa nom (ext29 uslubida: .tl/.ts) */
  const kt=bar.querySelector('button[data-t="kt"] .tbl');if(kt&&B.length>5&&!kt.querySelector('.ts')){const full=kt.innerHTML;kt.innerHTML='<span class="tl">'+full+'</span><span class="ts">'+T('Kitob')+'</span>'}
  want.forEach(b=>{const ic=ICON[b.dataset.t],i=b.querySelector('.tbi');if(ic&&i){const h=S(()=>svg(ic));if(h&&i.innerHTML!==h)i.innerHTML=h}
    const l=b.querySelector('.tbl .tl')||b.querySelector('.tbl');const name=l?l.textContent.trim():'';if(name&&b.getAttribute('aria-label')!==name)b.setAttribute('aria-label',name)});
  return true}
let tn=0;const ti=setInterval(()=>{if(S(tabs)&&++tn>3)clearInterval(ti)},400);
S(()=>{const _u=setUiLang;setUiLang=function(){const r=_u.apply(this,arguments);setTimeout(()=>S(tabs),60);return r}});
/* «Orqaga»: ildiz boʻlimdan yashirin «hub» ga emas — boshlangʻich boʻlimga */
const noHub=Array.isArray(P.tabs)&&!P.tabs.some(x=>x[0]==='hub');
S(()=>{if(!noHub||typeof App2==='undefined'||typeof App2.back!=='function')return;const _b=App2.back;
  App2.back=function(){const real=navTo,start=P.start||P.tabs[0][0];let exit=false;
    navTo=function(t){if(t==='hub'){const cur=S(()=>tabNow());if(cur===start){exit=true;return}t=start}return real.call(this,t)};
    let r;try{r=_b.apply(this,arguments)}finally{navTo=real}
    return exit?false:r}});
/* ================= 2. qulaylik ================= */
const NAMES={back:'Orqaga',x:'Yopish',more:'Amallar',menu:'Menyu',search:'Qidiruv',plus:'Qoʻshish',trash:'Oʻchirish',share:'Ulashish',share2:'Ulashish',speaker:'Tinglash',
  mic:'Diktovka',mic2:'Talaffuz',gear:'Sozlamalar',bell:'Bildirishnomalar',play:'Ijro',pause:'Pauza',stop:'Toʻxtatish',next:'Keyingi',nextT:'Keyingi',prevT:'Oldingi',
  copy:'Nusxalash',pen:'Tahrirlash',undo:'Bekor qilish',redo:'Qaytarish',download:'Yuklab olish',upload:'Yuklash',star:'Sevimli',bookmark:'Xatchoʻp',bookmarkPlus:'Xatchoʻp qoʻshish',
  timer:'Uyqu taymeri',zoomIn:'Kattalashtirish',zoomOut:'Kichiklashtirish',font:'Shrift',palette:'Rang',list:'Roʻyxat',toc:'Mundarija',eye:'Koʻrish',refresh:'Yangilash',
  check:'Tayyor',chk:'Tayyor',info:'Maʼlumot',folder:'Papka',folderPlus:'Papka qoʻshish',img:'Rasm',cam:'Kamera',scan:'Skaner',tag:'Teg',sort:'Saralash',filter:'Saralash',
  book:'Lugʻat',user:'Profil',grid:'Bosh menyu',notes:'Qaydlar',library:'Kutubxona',headset:'Audiolar',expand:'Kengaytirish',repeat:'Takrorlash',skip:'Oʻtkazib yuborish',lang:'Til',globe:'Til'};
const CH={'✕':'Yopish','×':'Yopish','✖':'Yopish','‹':'Orqaga','←':'Orqaga','›':'Keyingi','→':'Keyingi','⋮':'Amallar','⋯':'Amallar','…':'Amallar','＋':'Qoʻshish','+':'Qoʻshish','🔊':'Tinglash','🔍':'Qidiruv','⚙':'Sozlamalar','⚙️':'Sozlamalar','✓':'Tayyor','✎':'Tahrirlash','🗑':'Oʻchirish','▶':'Ijro','⏸':'Pauza','⏲':'Uyqu taymeri','↻':'Yangilash'};
let SV=null;
function svgMap(){if(SV)return SV;SV=new Map();for(const k in NAMES){const h=S(()=>svg(k));if(h){const m=h.match(/<path[^>]*d="([^"]+)"/)||h.match(/<(circle|rect)[^>]*>/);if(m&&!SV.has(m[1]||m[0]))SV.set(m[1]||m[0],NAMES[k])}}return SV}
function iconName(el){const s=el.querySelector('svg');if(!s)return '';const h=s.innerHTML;const m=h.match(/<path[^>]*d="([^"]+)"/)||h.match(/<(circle|rect)[^>]*>/);return m?(svgMap().get(m[1]||m[0])||''):''}
const SEL='button,[role=button],a[href],[role=switch],[role=tab],select,input:not([type=hidden])';
function visible(r){return r.width>1&&r.height>1&&r.bottom>0&&r.top<innerHeight&&r.right>0&&r.left<innerWidth}
const DONE=new WeakSet();
function fixEl(el){if(DONE.has(el)||el.closest('.noa11y'))return;
  /* nom */
  if(!/^(INPUT|SELECT)$/.test(el.tagName)&&!el.getAttribute('aria-label')&&!el.getAttribute('aria-labelledby')){const txt=(el.textContent||'').replace(/[\s​]+/g,' ').trim();
    let n='';if(!txt)n=el.getAttribute('title')||iconName(el)||(el.dataset.k&&'')||'';else if(CH[txt])n=CH[txt];
    if(!txt&&!n){const img=el.querySelector('img[alt]');if(img)n=img.alt}
    if(n)el.setAttribute('aria-label',T(n))}
  /* bosish maydoni */
  if(el.classList.contains('t48')){DONE.add(el);return}const r=el.getBoundingClientRect();if(!visible(r))return;DONE.add(el);if(r.width>=48&&r.height>=48)return;
  if(el.type==='checkbox'||el.type==='radio'){if(el.closest('label'))return}
  /* matn maydoni va roʻyxat (select) — psevdo-element ishlamaydi: balandligi 48 px gacha */
  if(/^(INPUT|SELECT)$/.test(el.tagName)&&el.type!=='checkbox'&&el.type!=='radio'){if(r.height<48){el.style.minHeight='48px';el.style.boxSizing='border-box'}return}
  const cs=getComputedStyle(el);if(cs.display==='inline'&&el.tagName==='A')return;
  const before=getComputedStyle(el,'::before').content;if(before&&before!=='none'&&before!=='normal'){if(cs.position==='static'||cs.position==='relative'){el.style.minHeight=el.style.minHeight||'48px';el.style.minWidth=el.style.minWidth||'48px'}return}
  el.classList.add('t48');if(cs.position==='static')el.classList.add('t48r')}
function scan(){const roots=[...document.querySelectorAll('section.on,#tabbar,#pkSheet.on,[role=dialog],.ev110.on,#toast')];
  roots.forEach(R=>R.querySelectorAll(SEL).forEach(el=>S(()=>fixEl(el))))}
let sq=0;const queue=()=>{if(sq)return;sq=setTimeout(()=>{sq=0;(window.requestIdleCallback||setTimeout)(()=>S(scan),{timeout:400})},250)};
S(()=>new MutationObserver(queue).observe(document.body,{childList:true,subtree:true,attributes:true,attributeFilter:['class','hidden']}));
setTimeout(()=>S(scan),1500);addEventListener('resize',queue);
const TR={'Orqaga':['Назад','Back'],'Yopish':['Закрыть','Close'],'Amallar':['Действия','Actions'],'Menyu':['Меню','Menu'],'Qidiruv':['Поиск','Search'],'Qoʻshish':['Добавить','Add'],
 'Oʻchirish':['Удалить','Delete'],'Ulashish':['Поделиться','Share'],'Tinglash':['Прослушать','Listen'],'Diktovka':['Диктовка','Dictation'],'Talaffuz':['Произношение','Pronunciation'],
 'Sozlamalar':['Настройки','Settings'],'Bildirishnomalar':['Уведомления','Notifications'],'Ijro':['Воспроизвести','Play'],'Pauza':['Пауза','Pause'],'Toʻxtatish':['Остановить','Stop'],
 'Keyingi':['Далее','Next'],'Oldingi':['Назад','Previous'],'Nusxalash':['Копировать','Copy'],'Tahrirlash':['Изменить','Edit'],'Bekor qilish':['Отменить','Undo'],'Qaytarish':['Повторить','Redo'],
 'Yuklab olish':['Скачать','Download'],'Yuklash':['Загрузить','Upload'],'Sevimli':['Избранное','Favourite'],'Xatchoʻp':['Закладка','Bookmark'],'Xatchoʻp qoʻshish':['Добавить закладку','Add bookmark'],
 'Uyqu taymeri':['Таймер сна','Sleep timer'],'Kattalashtirish':['Увеличить','Zoom in'],'Kichiklashtirish':['Уменьшить','Zoom out'],'Shrift':['Шрифт','Font'],'Rang':['Цвет','Colour'],
 'Roʻyxat':['Список','List'],'Mundarija':['Оглавление','Contents'],'Koʻrish':['Просмотр','View'],'Yangilash':['Обновить','Refresh'],'Tayyor':['Готово','Done'],'Maʼlumot':['Информация','Info'],
 'Papka':['Папка','Folder'],'Papka qoʻshish':['Добавить папку','Add folder'],'Rasm':['Изображение','Image'],'Kamera':['Камера','Camera'],'Skaner':['Сканер','Scanner'],'Teg':['Тег','Tag'],
 'Saralash':['Сортировка','Sort'],'Lugʻat':['Словарь','Dictionary'],'Profil':['Профиль','Profile'],'Bosh menyu':['Главное меню','Home'],'Qaydlar':['Заметки','Notes'],'Kutubxona':['Библиотека','Library'],
 'Audiolar':['Аудио','Audio'],'Kitob':['Книги','Books'],'Kengaytirish':['Развернуть','Expand'],'Takrorlash':['Повтор','Repeat'],'Oʻtkazib yuborish':['Пропустить','Skip'],'Til':['Язык','Language']};
try{for(const k in TR)if(!I18.map.has(k))I18.map.set(k,TR[k])}catch(e){}
window.__o124={tabs,scan,fixEl,ORDER,ICON};
})();
