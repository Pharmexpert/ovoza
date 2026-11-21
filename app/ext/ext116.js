/* ===================== 11.13 · ext116: tushunarli xato xabarlari va «Nima qilish kerak» =====================
   Akmal tasdiqlagan taklif (21.11.2026): texnik xatolar oddiy oʻzbekcha gapga aylansin va har birida yechim tugmasi boʻlsin.
   • window.__o116.explain(xato) — xato matni, kodi ('denied','nomodel','net' …) yoki Error obyektini sinfga ajratadi:
     mic (mikrofon ruxsati), model (internetsiz model yoʻq), disk (xotira toʻla), busy (tanish xizmati band), nospeech (nutq eshitilmadi),
     audio (mikrofon band), lang (xizmat tilni bilmaydi), asrnet (onlayn tanish uchun internet yetmadi), net (internet/server — ext91 matni saqlanadi).
   • toast() oʻrami: shu sinflarga tushgan xabarlar oddiy gap bilan va «Nima qilish kerak» tugmasi bilan chiqadi. Tugma → qisqa yoʻriqnoma
     va bitta asosiy amal: «Ruxsat berish» (tizim sozlamasi), «Yuklab olish», «Joy boʻshatish», «Qayta urinish», «Internetsiz yozish».
     Boshqa xabarlar (oddiy «Saqlandi» va h.k.) oʻzgarmaydi; tarmoq xatolari matni ext91 dagidek qoladi (tugma qoʻshiladi).
   • Java: N.sysSettings('app'|'wifi'|'storage'|'voice') — tizim sozlamasini ochadi (yangi koʻprik; eski APK da — yoʻriqnoma matni). */
(function(){
const T=s=>{try{return t18(s)}catch(e){return s}};
const S=f=>{try{return f()}catch(e){return null}};
const has=n=>{try{return typeof N!=='undefined'&&typeof N[n]==='function'}catch(e){return false}};
/* yoʻriqnoma matni — qayta sinflanmasin (toʻgʻridan-toʻgʻri ichki toast) */
const plain=m=>{try{_toast(m)}catch(e){try{toast(m)}catch(_){}}};
const sys=w=>{if(has('sysSettings')){S(()=>N.sysSettings(w));return true}return false};
const qeOn=()=>{const q=document.getElementById('qe');return !!(q&&q.classList.contains('on'))};
const curLang=()=>S(()=>qeOn()?window.__o107.lang():(typeof cur!=='undefined'?cur:'uz'))||'uz';
function retry(){setTimeout(()=>S(()=>{if(qeOn()&&window.__o107){window.__o107.toggle();return}if(typeof state!=='undefined'&&state==='idle'&&typeof start==='function')start()}),250)}
function dlModel(){const l=curLang();if(!S(()=>N.isOnline())){showHelp(C.net);return}S(()=>{if(typeof dlStart==='function'&&!qeOn())dlStart(l);else{N.download(l);toast(T('Yuklab olinmoqda…'))}})}
function goOffline(){S(()=>{if(window.__o117&&window.__o117.setMode)window.__o117.setMode('off');else{offOnly=true;LS.set('offOnly',true);paint()}});retry()}
function openStorage(){if(sys('storage'))return;S(()=>{setOpen();if(window.__o97)__o97.go('data')})}
/* sinflar: [matn, [yoʻriqnoma qadamlari], asosiy amal [yorliq, funksiya]] */
const C={
 mic:{msg:'Mikrofonga ruxsat berilmagan — ilova sizni eshita olmaydi',steps:['«Ruxsat berish» ni bosing','Ochilgan oynada: Ruxsatlar → Mikrofon → «Ilovadan foydalanganda ruxsat»','Ilovaga qayting va mikrofonni yana bosing'],
   act:['Ruxsat berish',()=>{if(!sys('app'))plain(T('Telefon Sozlamalari → Ilovalar → Ovoza → Ruxsatlar → Mikrofon'))}]},
 model:{msg:'Internetsiz yozish uchun til modeli yuklanmagan',steps:['Wi-Fi yoki mobil internetga ulaning','«Yuklab olish» ni bosing (bir marta, ≈ 40–130 MB)','Shundan soʻng diktovka internetsiz ham ishlaydi'],
   act:['Yuklab olish',dlModel]},
 disk:{msg:'Telefonda boʻsh joy qolmadi — fayl saqlanmadi',steps:['Keraksiz video, rasm yoki ilovalarni oʻchiring','Ovoza → Sozlamalar → Maʼlumotlar: eski audiolar va modellarni oʻchirish mumkin','Soʻng qayta urinib koʻring'],
   act:['Joy boʻshatish',openStorage]},
 busy:{msg:'Nutqni tanish xizmati band — boshqa ilova mikrofonni ishlatayotgan boʻlishi mumkin',steps:['Qoʻngʻiroq, diktofon yoki ovozli yordamchini yoping','2–3 soniya kuting','«Qayta urinish» ni bosing'],act:['Qayta urinish',retry]},
 audio:{msg:'Mikrofon ishlamayapti — uni boshqa ilova band qilgan boʻlishi mumkin',steps:['Qoʻngʻiroq yoki ovoz yozayotgan ilovani yoping','Bluetooth quloqchin ulangan boʻlsa — uzib koʻring','«Qayta urinish» ni bosing'],act:['Qayta urinish',retry]},
 nospeech:{msg:'Nutq eshitilmadi — mikrofonga yaqinroq va aniqroq gapiring',steps:['Telefonni ogʻzingizdan 15–20 sm uzoqlikda tuting','Shovqinli joyda: Sozlamalar → Diktovka → «Shovqinni bostirish»','«Qayta urinish» ni bosing va darhol gapiring'],act:['Qayta urinish',retry]},
 lang:{msg:'Telefondagi tanish xizmati bu tilni bilmaydi',steps:['«Internetsiz yozish» — ilovaning oʻz modeli bilan yozadi','Yoki Sozlamalar → Diktovka → «Nutqni tanish» dan Google xizmatini tanlang'],act:['Internetsiz yozish',goOffline]},
 asrnet:{msg:'Onlayn tanish uchun internet yetarli emas',steps:['Internetni tekshiring yoki','«Internetsiz yozish» ni bosing — telefon ichidagi model bilan yozadi'],act:['Internetsiz yozish',goOffline]},
 net:{msg:null,steps:['Wi-Fi yoki mobil internetni yoqing','Ishingiz telefonda saqlangan — hech narsa yoʻqolmaydi','Internet qaytgach qayta urinib koʻring'],act:['Internet sozlamalari',()=>{if(!sys('wifi'))plain(T('Telefon Sozlamalari → Tarmoq va internet'))}]}};
/* xabar → sinf. Matn allaqachon ruschaga/inglizchaga oʻgirilgan boʻlishi mumkin — shuning uchun uch tildagi kalit soʻzlar */
const RX=[
 [/\(kod 8\)|recognizer.?busy|ERROR_RECOGNIZER_BUSY|tanish xizmati band|служба распознавания занята|recognition service is busy/i,'busy'],
 [/\(kod (?:6|7)\)|ERROR_NO_MATCH|ERROR_SPEECH_TIMEOUT|nutq eshitilmadi|no speech|речь не распознана/i,'nospeech'],
 [/\(kod (?:12|13)\)|language (?:not supported|unavailable)|язык не поддерж/i,'lang'],
 [/\(kod (?:1|2|4|11)\)/i,'asrnet'],
 [/\(kod 9\)|mikrofon\S*\s.*ruxsat|ruxsat\S*\s.*mikrofon|микрофон\S*.*разреш|разреш\S*.*микрофон|microphone.*(?:permission|access)|permission.*microphone|RECORD_AUDIO|NotAllowedError|^denied$/i,'mic'],
 [/\(kod 3\)|mikrofonni ishga tushirib boʻlmadi|ovozni yozishda xato|не удалось (?:запустить|включить) микрофон|could not start the microphone|audio record/i,'audio'],
 [/ENOSPC|no space left|not enough (?:storage|space)|insufficient storage|QuotaExceeded|disk (?:is )?full|storage (?:is )?full|joy (?:yetmadi|qolmadi)|недостаточно места|нет места/i,'disk'],
 [/modelni yuklab oling|til modeli kerak|nutq modeli (?:kerak|yoʻq)|model kerak|model yuklanmagan|modelni ochib boʻlmadi|^nomodel$|скачайте модель|нужна модель|download the (?:offline )?model|model is needed|model is required/i,'model']];
function classify(m){if(m==null)return'';if(typeof m==='object')m=m.err||m.message||m.name||String(m);m=String(m);
  for(const [re,k] of RX)if(re.test(m))return k;
  const k91=S(()=>window.__o91.kind(m));if(k91==='net'||k91==='slow'||k91==='srv')return 'net';
  if(/^(?:net|offline)$|internet (?:aloqasi )?yoʻq|server bilan aloqa yoʻq|нет (?:интернета|связи)|no (?:internet|connection)/i.test(m))return 'net';
  return ''}
function explain(m){const k=classify(m);if(!k)return null;const c=C[k];return {k,msg:c.msg?T(c.msg):null,steps:c.steps.map(T),act:[T(c.act[0]),c.act[1]]}}
function showHelp(r){if(!r)return;if(!r.steps){r=explain(r.k||r)||r}if(!r||!r.steps)return;
  const title=r.msg||T('Internet bilan muammo');
  pickSheet(title,[['do',r.act[0],r.steps.map((s,i)=>(i+1)+'. '+s).join('\n')],['help',T('Yordam'),T('Muammo takrorlansa — bizga yozing')],['x',T('Yopish'),'']],null,k=>{
    if(k==='do')S(r.act[1]);else if(k==='help')S(()=>window.__o49.supOpen())})}
/* toast() oʻrami — ext91 oʻramidan tashqarida (avval biz, keyin ext91 matnni sodda qiladi) */
const _toast=toast;
toast=function(m,act,fn){if(act||typeof m!=='string')return _toast.apply(this,arguments);
  const r=S(()=>explain(m));if(!r)return _toast.apply(this,arguments);
  return _toast.call(this,r.msg||m,T('Nima qilish kerak'),()=>showHelp(r))};
/* eski APK (koʻprik yoʻq) uchun ham asosiy holatlar: N.start xato bersa */
function say(err,o){const r=explain(err);if(!r){toast(typeof err==='string'?err:T('Nimadir notoʻgʻri ketdi — qayta urinib koʻring'));return null}
  toast(r.msg||String(err),T('Nima qilish kerak'),()=>showHelp(r));return r}
const TR={'Mikrofonga ruxsat berilmagan — ilova sizni eshita olmaydi':['Нет доступа к микрофону — приложение вас не слышит','No microphone permission — the app cannot hear you'],
 '«Ruxsat berish» ni bosing':['Нажмите «Разрешить»','Tap “Allow”'],'Ochilgan oynada: Ruxsatlar → Mikrofon → «Ilovadan foydalanganda ruxsat»':['В открывшемся окне: Разрешения → Микрофон → «Разрешить во время использования»','In the window that opens: Permissions → Microphone → “Allow while using the app”'],
 'Ilovaga qayting va mikrofonni yana bosing':['Вернитесь в приложение и снова нажмите на микрофон','Come back to the app and tap the microphone again'],'Ruxsat berish':['Разрешить','Allow'],
 'Telefon Sozlamalari → Ilovalar → Ovoza → Ruxsatlar → Mikrofon':['Настройки телефона → Приложения → Ovoza → Разрешения → Микрофон','Phone Settings → Apps → Ovoza → Permissions → Microphone'],
 'Internetsiz yozish uchun til modeli yuklanmagan':['Для записи без интернета не загружена языковая модель','The language model for offline dictation is not downloaded'],
 'Wi-Fi yoki mobil internetga ulaning':['Подключитесь к Wi-Fi или мобильному интернету','Connect to Wi-Fi or mobile data'],'«Yuklab olish» ni bosing (bir marta, ≈ 40–130 MB)':['Нажмите «Загрузить» (один раз, ≈ 40–130 МБ)','Tap “Download” (once, ≈ 40–130 MB)'],
 'Shundan soʻng diktovka internetsiz ham ishlaydi':['После этого диктовка работает и без интернета','After that, dictation works offline too'],'Yuklab olish':['Загрузить','Download'],'Yuklab olinmoqda…':['Загрузка…','Downloading…'],
 'Telefonda boʻsh joy qolmadi — fayl saqlanmadi':['На телефоне закончилось место — файл не сохранён','The phone is out of space — the file was not saved'],
 'Keraksiz video, rasm yoki ilovalarni oʻchiring':['Удалите ненужные видео, фото или приложения','Delete unneeded videos, photos or apps'],
 'Ovoza → Sozlamalar → Maʼlumotlar: eski audiolar va modellarni oʻchirish mumkin':['Ovoza → Настройки → Данные: можно удалить старые аудио и модели','Ovoza → Settings → Data: you can delete old audio and models'],'Soʻng qayta urinib koʻring':['Затем попробуйте снова','Then try again'],
 'Joy boʻshatish':['Освободить место','Free up space'],'Nutqni tanish xizmati band — boshqa ilova mikrofonni ishlatayotgan boʻlishi mumkin':['Служба распознавания занята — возможно, микрофон использует другое приложение','The recognition service is busy — another app may be using the microphone'],
 'Qoʻngʻiroq, diktofon yoki ovozli yordamchini yoping':['Закройте звонок, диктофон или голосового ассистента','Close any call, voice recorder or voice assistant'],'2–3 soniya kuting':['Подождите 2–3 секунды','Wait 2–3 seconds'],
 '«Qayta urinish» ni bosing':['Нажмите «Повторить»','Tap “Try again”'],'Qayta urinish':['Повторить','Try again'],
 'Mikrofon ishlamayapti — uni boshqa ilova band qilgan boʻlishi mumkin':['Микрофон не работает — возможно, его занимает другое приложение','The microphone is not working — another app may be using it'],
 'Qoʻngʻiroq yoki ovoz yozayotgan ilovani yoping':['Закройте звонок или приложение, которое записывает звук','Close the call or the app that is recording sound'],'Bluetooth quloqchin ulangan boʻlsa — uzib koʻring':['Если подключены Bluetooth-наушники — попробуйте отключить их','If Bluetooth headphones are connected, try disconnecting them'],
 'Nutq eshitilmadi — mikrofonga yaqinroq va aniqroq gapiring':['Речь не услышана — говорите ближе к микрофону и чётче','No speech heard — speak closer to the microphone and more clearly'],
 'Telefonni ogʻzingizdan 15–20 sm uzoqlikda tuting':['Держите телефон в 15–20 см ото рта','Hold the phone 15–20 cm from your mouth'],'Shovqinli joyda: Sozlamalar → Diktovka → «Shovqinni bostirish»':['В шумном месте: Настройки → Диктовка → «Шумоподавление»','In a noisy place: Settings → Dictation → “Noise suppression”'],
 '«Qayta urinish» ni bosing va darhol gapiring':['Нажмите «Повторить» и сразу говорите','Tap “Try again” and start speaking right away'],'Telefondagi tanish xizmati bu tilni bilmaydi':['Служба распознавания на телефоне не знает этот язык','The phone’s recognition service does not support this language'],
 '«Internetsiz yozish» — ilovaning oʻz modeli bilan yozadi':['«Без интернета» — запись собственной моделью приложения','“Offline” uses the app’s own model'],'Yoki Sozlamalar → Diktovka → «Nutqni tanish» dan Google xizmatini tanlang':['Или выберите службу Google: Настройки → Диктовка → «Распознавание речи»','Or choose the Google service in Settings → Dictation → “Speech recognition”'],
 'Internetsiz yozish':['Писать без интернета','Dictate offline'],'Onlayn tanish uchun internet yetarli emas':['Для онлайн-распознавания не хватает интернета','The internet is too weak for online recognition'],
 'Internetni tekshiring yoki':['Проверьте интернет или','Check your internet, or'],'«Internetsiz yozish» ni bosing — telefon ichidagi model bilan yozadi':['нажмите «Писать без интернета» — запись моделью на телефоне','tap “Dictate offline” to use the on-phone model'],
 'Wi-Fi yoki mobil internetni yoqing':['Включите Wi-Fi или мобильный интернет','Turn on Wi-Fi or mobile data'],'Ishingiz telefonda saqlangan — hech narsa yoʻqolmaydi':['Ваша работа сохранена на телефоне — ничего не потеряется','Your work is saved on the phone — nothing is lost'],
 'Internet qaytgach qayta urinib koʻring':['Когда интернет появится, попробуйте снова','Try again when the internet is back'],'Internet sozlamalari':['Настройки интернета','Internet settings'],'Telefon Sozlamalari → Tarmoq va internet':['Настройки телефона → Сеть и интернет','Phone Settings → Network & internet'],
 'Internet bilan muammo':['Проблема с интернетом','Internet problem'],'Nima qilish kerak':['Что делать','What to do'],'Yordam':['Помощь','Help'],'Muammo takrorlansa — bizga yozing':['Если проблема повторяется — напишите нам','If it keeps happening, write to us'],
 'Yopish':['Закрыть','Close'],'Nimadir notoʻgʻri ketdi — qayta urinib koʻring':['Что-то пошло не так — попробуйте снова','Something went wrong — please try again']};
try{for(const k in TR)if(!I18.map.has(k))I18.map.set(k,TR[k])}catch(e){}
window.__o116={explain,classify,showHelp,say,C};
})();
