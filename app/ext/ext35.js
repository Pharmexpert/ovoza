/* ===================== v8.6 · ext35: talaffuz lugʻati · sinxron fayl (Google Disk va boshqalar) ===================== */
(function(){
const T=s=>{try{return t18(s)}catch(e){return s}};
/* ---------- Talaffuz lugʻati ---------- */
const LEX_PH='Ph. Eur. = Yevropa farmakopeyasi\nCOVID-19 = kovid oʻn toʻqqiz\nHPLC = yuqori samarali suyuqlik xromatografiyasi\n# izoh qatori';
function lexGet(){try{return N.uzLexGet?N.uzLexGet():(localStorage.getItem('uzLex')||'')}catch(e){return ''}}
function lexSet(v){try{N.uzLexSet&&N.uzLexSet(v)}catch(e){}try{localStorage.setItem('uzLex',v)}catch(e){}}
function lexCount(v){return (v||'').split('\n').filter(l=>l.indexOf('=')>0&&!/^\s*#/.test(l)).length}
window.uzLexEdit=function(){
  window.__o34.inSheet('Talaffuz lugʻati — har qatorda «yozilishi = oʻqilishi»',lexGet(),LEX_PH,true,'Saqlash').then(v=>{if(v==null)return;
    const bad=v.split('\n').filter(l=>l.trim()&&!/^\s*#/.test(l)&&l.indexOf('=')<=0);
    lexSet(v.trim());try{N.backupChanged&&N.backupChanged()}catch(e){}
    toast(T('Lugʻat saqlandi')+': '+lexCount(v)+' '+T('ta soʻz')+(bad.length?' · '+bad.length+' '+T('qator «=» siz, eʼtiborsiz qoldirildi'):''),T('Tinglash'),()=>{
      const first=v.split('\n').find(l=>l.indexOf('=')>0&&!/^\s*#/.test(l));if(!first)return;
      const m=N.ttsMode&&N.ttsMode();if(N.setTtsMode)N.setTtsMode('offline');say(first.split('=')[0].trim()+'.','uz');if(m&&N.setTtsMode)setTimeout(()=>N.setTtsMode(m),400)})})};
/* zaxira bilan birga saqlanadi; tiklangandan keyin ilovaga qaytariladi */
try{if(!BK_KEYS.includes('uzLex'))BK_KEYS.push('uzLex')}catch(e){}
setTimeout(()=>{try{const nat=N.uzLexGet?N.uzLexGet():'',ls=localStorage.getItem('uzLex');
  if(ls!=null&&ls!==nat){if(!nat&&ls)N.uzLexSet&&N.uzLexSet(ls);else localStorage.setItem('uzLex',nat)}else if(ls==null&&nat)localStorage.setItem('uzLex',nat)}catch(e){}},1500);
/* oflayn ovoz oynasiga «Talaffuz lugʻati» bandi */
try{const _ps=pickSheet;pickSheet=function(ttl,items,cur,cb){
  if(ttl==='Oʻzbekcha ovoz (oflayn)'&&Array.isArray(items)&&!items.some(x=>x[0]==='lexd')&&N.uzLexGet){
    const n=lexCount(lexGet());items=items.slice();items.splice(Math.max(0,items.length-1),0,['lexd',T('Talaffuz lugʻati')+(n?' ('+n+')':''),T('Qisqartma, termin va xorijiy soʻzlarni qanday oʻqishni oʻzingiz belgilang')]);
    const cb0=cb;cb=k=>{if(k==='lexd'){window.uzLexEdit();return}return cb0&&cb0(k)}}
  return _ps.call(this,ttl,items,cur,cb)}}catch(e){}

/* ---------- Sinxron fayl ---------- */
let syncTimer=0,syncLast=0;
const syncName=()=>{try{return N.syncName?N.syncName():''}catch(e){return ''}};
function syncPush(force){if(!N.syncWrite||!syncName())return;const now=Date.now();if(!force&&now-syncLast<5*60e3){clearTimeout(syncTimer);syncTimer=setTimeout(()=>syncPush(true),5*60e3-(now-syncLast));return}
  syncLast=now;try{window.__bkFull=1;N.syncWrite(bkData())}catch(e){}finally{window.__bkFull=0}}
try{const _sl=snapLatest;snapLatest=function(force){const r=_sl.apply(this,arguments);syncPush(!!force);return r}}catch(e){}
function syncSec(){const nm=syncName(),last=+(localStorage.getItem('syncOk')||0);
  return '<div class="sec" id="syncSec"><h4>'+svg('download')+T('Sinxronlash (Google Disk va boshqalar)')+'</h4>'+
   (nm?'<p>'+T('Sinxron fayl')+': <b class="noi18n">'+esc(nm)+'</b>'+(last?'<br><span class="muted">'+T('Oxirgi yozilgan')+': '+new Date(last).toLocaleString()+'</span>':'')+'</p>'
     :'<p class="muted">'+T('Lugʻat, kutubxona qaydlari, xatchoʻplar, sozlamalar va natijalar bitta faylga avtomatik yoziladi. Faylni Google Diskda yarating — boshqa telefonda shu faylni tanlab, maʼlumotlarni tiklaysiz.')+'</p>')+
   '<div class="rowb wrap">'+(nm?'<button class="tb" id="syNow">'+T('Hozir yozish')+'</button><button class="tb" id="syGet">'+T('Fayldan tiklash')+'</button><button class="tb" id="syOff">'+T('Oʻchirish')+'</button>'
     :'<button class="tb pri" id="syNew">'+T('Yangi sinxron fayl yaratish')+'</button><button class="tb" id="syOpen">'+T('Mavjud faylni tanlash')+'</button>')+'</div></div>'}
function syncBind(){const b=id=>$(id);
  if(b('syNew'))b('syNew').onclick=()=>N.syncPick(true);
  if(b('syOpen'))b('syOpen').onclick=()=>{window.__syncAsk=1;N.syncPick(false)};
  if(b('syNow'))b('syNow').onclick=()=>{snapLatest(true);syncPush(true);toast(T('Yozilmoqda…'))};
  if(b('syGet'))b('syGet').onclick=()=>{window.__syncAsk=1;N.syncRead()};
  if(b('syOff'))b('syOff').onclick=()=>{N.syncOff();syncRefresh();toast(T('Sinxronlash oʻchirildi'))}}
function syncRefresh(){const s=$('syncSec');if(s){s.outerHTML=syncSec();syncBind()}}
try{const _sr=setRender;setRender=function(){const r=_sr.apply(this,arguments);try{if(N.syncPick&&!$('syncSec')){const k=$('bkNow');const sec=k&&k.closest('.sec');if(sec){sec.insertAdjacentHTML('afterend',syncSec());syncBind()}}}catch(e){}return r}}catch(e){}
setTimeout(()=>{if(!window.App)return;window.App.onSync=(st,v)=>{
  if(st==='set'){toast(T('Sinxron fayl')+': '+v);if(window.__syncAsk){window.__syncAsk=0;N.syncRead()}else{snapLatest(true);syncPush(true)}syncRefresh()}
  else if(st==='w'){localStorage.setItem('syncOk',v);const s=$('syncSec');if(s)syncRefresh()}
  else if(st==='r'){window.__syncAsk=0;if(!v||!v.trim()){toast(T('Fayl boʻsh — hozirgi maʼlumotlar unga yoziladi'));syncPush(true);return}bkApply(v)}
  else if(st==='werr'||st==='rerr'||st==='err')toast(T('Sinxron faylga ulanib boʻlmadi')+(v?': '+v:''))}},120);

/* ---------- tarjimalar ---------- */
const TR={'Talaffuz lugʻati':['Словарь произношения','Pronunciation dictionary'],'Talaffuz lugʻati — har qatorda «yozilishi = oʻqilishi»':['Словарь произношения — в каждой строке «написание = чтение»','Pronunciation dictionary — one “spelling = reading” per line'],
 'Qisqartma, termin va xorijiy soʻzlarni qanday oʻqishni oʻzingiz belgilang':['Задайте, как читать сокращения, термины и иностранные слова','Set how abbreviations, terms and foreign words are read'],'Lugʻat saqlandi':['Словарь сохранён','Dictionary saved'],'ta soʻz':['слов','words'],
 'qator «=» siz, eʼtiborsiz qoldirildi':['строк без «=» пропущено','lines without “=” skipped'],'Tinglash':['Прослушать','Listen'],
 'Sinxronlash (Google Disk va boshqalar)':['Синхронизация (Google Диск и др.)','Sync (Google Drive and others)'],'Sinxron fayl':['Файл синхронизации','Sync file'],'Oxirgi yozilgan':['Последняя запись','Last written'],
 'Lugʻat, kutubxona qaydlari, xatchoʻplar, sozlamalar va natijalar bitta faylga avtomatik yoziladi. Faylni Google Diskda yarating — boshqa telefonda shu faylni tanlab, maʼlumotlarni tiklaysiz.':['Словарь, заметки и закладки библиотеки, настройки и результаты автоматически записываются в один файл. Создайте его на Google Диске — на другом телефоне выберите этот файл и восстановите данные.','Dictionary, library notes, bookmarks, settings and progress are written to one file automatically. Create it on Google Drive, then pick the same file on another phone to restore.'],
 'Hozir yozish':['Записать сейчас','Write now'],'Fayldan tiklash':['Восстановить из файла','Restore from file'],'Oʻchirish':['Отключить','Turn off'],'Yangi sinxron fayl yaratish':['Создать файл синхронизации','Create sync file'],'Mavjud faylni tanlash':['Выбрать существующий файл','Choose existing file'],
 'Yozilmoqda…':['Запись…','Writing…'],'Sinxronlash oʻchirildi':['Синхронизация отключена','Sync turned off'],'Fayl boʻsh — hozirgi maʼlumotlar unga yoziladi':['Файл пуст — в него будут записаны текущие данные','The file is empty — current data will be written to it'],'Sinxron faylga ulanib boʻlmadi':['Не удалось открыть файл синхронизации','Could not access the sync file'],
 'Audiokitob (boblar boʻyicha MP3)':['Аудиокнига (MP3 по главам)','Audiobook (MP3 per chapter)'],'Har bob alohida fayl · toʻxtatib davom ettirish mumkin':['Каждая глава — отдельный файл · можно прервать и продолжить','One file per chapter · can pause and resume'],'Bitta fayl · Audiolar boʻlimiga saqlanadi':['Один файл · сохраняется в «Аудио»','One file · saved to Audio'],
 'Audiokitob':['Аудиокнига','Audiobook'],'Toʻxtatish':['Остановить','Stop'],'Audiokitob toʻxtatildi':['Аудиокнига остановлена','Audiobook stopped'],'bob tayyor':['глав готово','chapters done'],'Audiokitob tayyor':['Аудиокнига готова','Audiobook ready'],'ta MP3 — Audiolar boʻlimida':['MP3 — в разделе «Аудио»','MP3 files — in Audio'],
 'Audiokitob allaqachon tayyorlanmoqda':['Аудиокнига уже готовится','An audiobook is already being made'],'Kitob oʻqilmoqda…':['Чтение книги…','Reading the book…'],'Kitobni oʻqib boʻlmadi':['Не удалось прочитать книгу','Could not read the book'],'Butun kitob':['Вся книга','Whole book'],'ta MP3':['MP3','MP3 files'],'daqiqa audio':['мин аудио','min of audio'],
 'Davom ettirish':['Продолжить','Continue'],'oʻqildi':['прочитано','read'],'bobdan':['главы','from chapter'],'ta bob qoldi':['глав осталось','chapters left'],'Faqat joriy bob':['Только текущая глава','Current chapter only'],'Tezroq: 1,2×':['Быстрее: 1,2×','Faster: 1.2×'],'Butun kitob, ovoz tabiiy tezlashadi':['Вся книга, голос естественно ускоряется','Whole book, voice naturally faster'],
 'Audiokitob (MP3, boblar boʻyicha)':['Аудиокнига (MP3 по главам)','Audiobook (MP3 per chapter)'],'Bob':['Глава','Chapter']};
try{for(const k in TR)I18.map.set(k,TR[k])}catch(e){}
window.__qa=window.__qa||{};Object.assign(window.__qa,{lexCount,syncSec,bk:()=>BK_KEYS,setRender:()=>setRender(),pickSheet:(...a)=>pickSheet(...a)});
})();
