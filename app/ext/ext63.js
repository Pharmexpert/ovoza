/* ===================== 10.1.5 · ext63: RU/EN interfeysda oʻzbekcha qolib ketgan matnlar (i18n leaks) tuzatildi =====================
   Topilgan va tuzatilgan joylar qa/ti18n_leaks.py bilan tekshiriladi (RU va EN, 0 ta qolishi kerak).
   1) Yetishmagan tarjimalar (TR) — butun matn boʻyicha.
   2) Raqamli/oʻzgaruvchan matnlar (PRE) — I18PRE shablonlari, rus tilida toʻgʻri koʻplik shakllari bilan.
   3) Raqam va HTML bilan boʻlaklangan gaplar manbada t18f() shabloniga oʻtkazildi (index.base.html: daraja testi natijasi,
      «Bilim oʻsishi» → keyingi marra); bu yerda ularning tarjimalari.
   4) «Oʻqish» ekrani (#rdBody) I18SKIP da (inglizcha matn buzilmasligi uchun) — interfeys qismlari bu yerda alohida tarjima qilinadi. */
(function(){
const ruPl=(n,a,b,c)=>{n=Math.abs(+n||0);const x=n%100,y=n%10;return x>10&&x<20?c:y===1?a:y>1&&y<5?b:c};
const enPl=(n,a,b)=>(+n===1?a:b);
const TR={
 /* daraja testi (plFinish) */
 'Test yakunlandi':['Тест завершён','Test complete'],
 'Oʻrganishni {L} darajasidan boshlang. Maqsad sifatida {G} belgilanadi.':['Начните обучение с уровня {L}. Целевым уровнем будет {G}.','Start learning at level {L}. Your goal will be set to {G}.'],
 '{lv} darajalaridagi {n} ta yangi soʻzni «Yod olindi» deb belgilash mumkin — ular takrorlashga tushmaydi. (Oldin avtomatik zaxira nusxa olinadi.)':
  ['{n} {n:новое слово|новых слова|новых слов} {lv:уровня|уровней|уровней} {lv} можно отметить как «Выучено» — {n:оно не попадёт|они не попадут|они не попадут} в повторение. (Перед этим автоматически создаётся резервная копия.)',
   '{n} new {n:word|words} at {lv:level|levels} {lv} can be marked as “Learned” — {n:it won’t|they won’t} come up for review. (A backup is made automatically first.)'],
 'Bu taxminiy baho; rasmiy sertifikat oʻrnini bosmaydi. Testni istalgan vaqtda qayta topshirish mumkin.':
  ['Это примерная оценка, она не заменяет официальный сертификат. Тест можно пройти заново в любое время.','This is an estimate and does not replace an official certificate. You can retake the test at any time.'],
 /* «Bilim oʻsishi» */
 'Bilim oʻsishi':['Рост знаний','Knowledge growth'],'Indeks, grafik, darajalar boʻyicha progress':['Индекс, график, прогресс по уровням','Index, chart and progress by level'],
 'Keyingi marra':['Следующий рубеж','Next milestone'],
 '{L} darajasining 80% soʻzlarini yod olish uchun yana {n} ta soʻz qoldi.':['Чтобы выучить 80% слов уровня {L}, осталось ещё {n} {n:слово|слова|слов}.','{n} more {n:word|words} to learn to reach 80% of level {L}.'],
 'Barcha darajalar boʻyicha 80% marraga erishildi!':['Рубеж 80% достигнут на всех уровнях!','You have reached the 80% milestone on every level!'],
 /* bosh menyu plitkalari, profil */
 'fayl':['файл','file'],'yozish':['запись','record'],'Siz':['Вы','You'],
 /* mashqlar, diktant, talaffuz, xato haqida xabar */
 'Yozma tarjima':['Письменный перевод','Written translation'],'Teskari':['Обратный','Reverse'],'Gap':['Предложение','Sentence'],
 'Inglizcha gap xato':['Ошибка в английском предложении','Error in the English sentence'],
 'Misollar tarjimasi yashirildi':['Перевод примеров скрыт','Example translations hidden'],
 'Avval javobni yozing':['Сначала введите ответ','Type your answer first'],
 /* testlar (quizBind/quizHtml) */
 'Toʻgʻri.':['Верно.','Correct.'],'Toʻgʻri javob:':['Правильный ответ:','Correct answer:'],
 'Javobni yozing va Enter':['Введите ответ и нажмите Enter','Type your answer and press Enter'],
 /* oʻqish roʻyxati */
 'oʻqilgan':['прочитан','read'],
 /* natijalar (trk) */
 'Xotira modeli (FSRS)':['Модель памяти (FSRS)','Memory model (FSRS)'],'takrorlash/mashq':['повторение/упражнения','reviews/practice'],'biladi':['знает','known'],
 /* soʻzlar tarixi, sessiyalar, reyting, sertifikat */
 'Soʻzlar tarixi':['История слов','Word history'],'Tarixni tozalash':['Очистить историю','Clear history'],'Soʻzlar tarixi tozalandi':['История слов очищена','Word history cleared'],
 'ochilgan':['открыто','opened'],'havola orqali':['по ссылкам','via links'],
 'Hali soʻz ochilmagan. Lugʻatdagi yoki misollardagi soʻzni bossangiz, u shu yerda vaqt bilan saqlanadi.':
  ['Вы ещё не открывали слова. Нажмите на слово в словаре или в примерах — оно сохранится здесь с датой и временем.','No words opened yet. Tap a word in the dictionary or in an example and it will be saved here with the time.'],
 'Hali oʻquv sessiyalari yoʻq.':['Учебных сессий пока нет.','No study sessions yet.'],'Hali maʼlumot yoʻq.':['Данных пока нет.','No data yet.'],
 'Hozircha sertifikat yoʻq.':['Сертификатов пока нет.','No certificates yet.'],
 /* erkin tezlik */
 'Erkin tezlik yoqildi: eslatma oʻchirildi':['Режим «В свободном темпе» включён: напоминание выключено','“At your own pace” is on: the reminder is off'],
 'Erkin tezlik oʻchirildi':['Режим «В свободном темпе» выключен','“At your own pace” is off'],
 /* diagnostika va xato hisoboti (ext58) */
 'Dasturchiga yuborish':['Отправить разработчику','Send to the developer'],
 'Ilova oldingi safar kutilmaganda yopildi. Xato hisobotini dasturchiga yuborasizmi?':['В прошлый раз приложение неожиданно закрылось. Отправить отчёт об ошибке разработчику?','The app closed unexpectedly last time. Send an error report to the developer?'],
 /* IELTS */
 'Audio telefonning ovoz xizmati orqali oʻqiladi. Imtihondagidek bir marta tinglab, keyin savollarga javob bering; matnni faqat oxirida oching.':
  ['Аудио озвучивается голосовым сервисом телефона. Как на экзамене, прослушайте запись один раз, затем ответьте на вопросы; текст открывайте только в конце.',
   'The audio is read aloud by the phone’s speech service. As in the exam, listen once, then answer the questions; open the transcript only at the end.'],
 'Har boʻlimning oxirgi natijasi oʻrtachasi, 0,5 ga yaxlitlangan (IELTS qoidasi). Reading/Listening natijasi rasmiy 40 savollik shkalaga mutanosib qayta hisoblanadi; Writing/Speaking — rasmiy mezonlar boʻyicha oʻz-oʻzini baholash.':
  ['Среднее последних результатов по каждому разделу, округлённое до 0,5 (правило IELTS). Результаты Reading/Listening пропорционально пересчитываются на официальную шкалу из 40 вопросов; Writing/Speaking — самооценка по официальным критериям.',
   'The average of your latest result in each section, rounded to the nearest 0.5 (IELTS rule). Reading/Listening results are scaled proportionally to the official 40-question scale; Writing/Speaking are self-assessed against the official criteria.'],
 /* ilova haqida → litsenziyalar (ikkinchi paragraf) */
 'Sinonim va antonimlar — Princeton WordNet 3.0 (WordNet License); chastota — wordfreq (Apache 2.0); MP3 kodlash — jump3r (LGPL 2.1); PDF matnini oʻqish — pdf.js (© Mozilla, Apache 2.0).':
  ['Синонимы и антонимы — Princeton WordNet 3.0 (WordNet License); частотность — wordfreq (Apache 2.0); кодирование MP3 — jump3r (LGPL 2.1); извлечение текста из PDF — pdf.js (© Mozilla, Apache 2.0).',
   'Synonyms and antonyms — Princeton WordNet 3.0 (WordNet License); word frequency — wordfreq (Apache 2.0); MP3 encoding — jump3r (LGPL 2.1); PDF text extraction — pdf.js (© Mozilla, Apache 2.0).'],
 /* lugʻat: daraja sarlavhasi boʻlaklari («Yod olingan <b>k</b> · oʻrganilmoqda <b>l</b> · qoldi <b>n</b> · keyingi: …») */
 '· qoldi':['· осталось','· left'],'· keyingi:':['· следующее:','· next:'],
};
try{for(const k in TR)I18.map.set(k,TR[k])}catch(e){}

/* Raqamli shablonlar — I18PRE (t18 ichida lugʻat almashtirishdan OLDIN qoʻllanadi). unshift: eski (koʻpliksiz) shablonlardan oldin. */
const PRE={
 ru:[
  [/^(\d+) ta soʻz$/,(m,n)=>n+' '+ruPl(n,'слово','слова','слов')],[/^(\d+) soʻz$/,(m,n)=>n+' '+ruPl(n,'слово','слова','слов')],
  [/^(\d+) ta yozuv$/,(m,n)=>n+' '+ruPl(n,'запись','записи','записей')],
  [/^natija: ([ABC][12])$/,'результат: $1'],
  [/^(\d+)\/(\d+) soʻz · grammatika (\d+)\/(\d+) · kurs (\d+)\/(\d+)$/,'$1/$2 слов · грамматика $3/$4 · курс $5/$6'],
  [/^lugʻat (\d+)% · grammatika (\d+)\/(\d+) · kurs (\d+)\/(\d+)$/,'лексика $1% · грамматика $2/$3 · курс $4/$5'],
  [/^maqsad (\d+) daq · jami /,'цель $1 мин · всего '],
  [/^Maqsad: ([ABC][12]) darajasi/,'Цель: уровень $1'],[/ · ([\d.]+) gacha$/,' · до $1'],
  [/^Bu roʻyxatda mashq uchun soʻz kam: ([ABC][12]) darajasi olindi$/,'В этом списке мало слов для упражнения — взяты слова уровня $1'],
  [/^Bu roʻyxatda soʻz kam: ([ABC][12]) darajasi olindi$/,'В этом списке мало слов — взяты слова уровня $1'],
  [/^Aralash test · ([ABC][12])/,'Смешанный тест · $1'],[/^([ABC][12]) darajasidagi barcha mavzulardan$/,'Все темы уровня $1'],
  [/^Bugun: (\d+) yangi · (\d+) takror · (\d+) «bilaman»(?: · ketma-ket (\d+) kun)? · umumiy ([\d.]+)%$/,(m,n,r,k,s,p)=>'Сегодня: новые — '+n+' · повторы — '+r+' · «знаю» — '+k+(s?' · подряд '+s+' дн.':'')+' · всего '+p+'%'],
  [/^Audio oʻchirildi · «(.*)»$/,'Аудио удалено · «$1»'],
  [/^Oʻrganish darajasi: ([ABC][12]) · maqsad: ([ABC][12])$/,'Уровень изучения: $1 · цель: $2'],
  [/^(\d+) ta soʻz yod olingan deb belgilansinmi\?$/,(m,n)=>'Отметить '+n+' '+ruPl(n,'слово','слова','слов')+' как '+ruPl(n,'выученное','выученные','выученные')+'?'],
  [/^(\d+) ta soʻz belgilandi \(zaxira: (.+)\)$/,(m,n,f)=>'Отмечено '+n+' '+ruPl(n,'слово','слова','слов')+' (резервная копия: '+f+')'],
  [/ \(onlayn\)$/,' (онлайн)'],
 ],
 en:[
  [/^(\d+) ta soʻz$/,(m,n)=>n+' '+enPl(n,'word','words')],[/^(\d+) soʻz$/,(m,n)=>n+' '+enPl(n,'word','words')],
  [/^(\d+) ta yozuv$/,(m,n)=>n+' '+enPl(n,'recording','recordings')],
  [/^natija: ([ABC][12])$/,'result: $1'],
  [/^(\d+)\/(\d+) soʻz · grammatika (\d+)\/(\d+) · kurs (\d+)\/(\d+)$/,'$1/$2 words · grammar $3/$4 · course $5/$6'],
  [/^lugʻat (\d+)% · grammatika (\d+)\/(\d+) · kurs (\d+)\/(\d+)$/,'vocabulary $1% · grammar $2/$3 · course $4/$5'],
  [/^maqsad (\d+) daq · jami /,'goal $1 min · total '],
  [/^Maqsad: ([ABC][12]) darajasi/,'Goal: level $1'],[/ · ([\d.]+) gacha$/,' · by $1'],
  [/^Bu roʻyxatda mashq uchun soʻz kam: ([ABC][12]) darajasi olindi$/,'Too few words in this list to practise — using level $1 words'],
  [/^Bu roʻyxatda soʻz kam: ([ABC][12]) darajasi olindi$/,'Too few words in this list — using level $1 words'],
  [/^Aralash test · ([ABC][12])/,'Mixed test · $1'],[/^([ABC][12]) darajasidagi barcha mavzulardan$/,'All $1 topics'],
  [/^Bugun: (\d+) yangi · (\d+) takror · (\d+) «bilaman»(?: · ketma-ket (\d+) kun)? · umumiy ([\d.]+)%$/,(m,n,r,k,s,p)=>'Today: '+n+' new · '+r+' '+enPl(r,'review','reviews')+' · '+k+' “know it”'+(s?' · '+s+'-day streak':'')+' · '+p+'% overall'],
  [/^Audio oʻchirildi · «(.*)»$/,'Audio deleted · «$1»'],
  [/^Oʻrganish darajasi: ([ABC][12]) · maqsad: ([ABC][12])$/,'Learning level: $1 · goal: $2'],
  [/^(\d+) ta soʻz yod olingan deb belgilansinmi\?$/,(m,n)=>'Mark '+n+' '+enPl(n,'word','words')+' as learned?'],
  [/^(\d+) ta soʻz belgilandi \(zaxira: (.+)\)$/,(m,n,f)=>n+' '+enPl(n,'word','words')+' marked (backup: '+f+')'],
  [/ \(onlayn\)$/,' (online)'],
 ]};
try{window.I18PRE=window.I18PRE||{ru:[],en:[]};I18PRE.ru.unshift(...PRE.ru);I18PRE.en.unshift(...PRE.en)}catch(e){}

/* «Oʻqish» ekrani: #rdBody butunlay I18SKIP da. Bu yerda faqat interfeys qismlari tarjima qilinadi;
   inglizcha matn (.rtext), test savol/variantlari (.qt/.ops), matn sarlavhasi va lugʻatcha (soʻz — tarjima) kontent sifatida qoladi. */
const RD_EM={yangi:['новый','new']};
function rdChrome(root){if(uiLang==='uz'||!root||root.nodeType!==1)return;
  const B=$('rdBody');if(!B)return;
  B.querySelectorAll('.sec').forEach(sec=>{if(sec.__rdc)return;sec.__rdc=1;const h=sec.querySelector('h4');if(!h)return;
    if(sec.querySelector('.rtext'))h.classList.add('noi18n');
    else if(/Lugʻatcha/.test(h.textContent))sec.querySelectorAll('p').forEach(p=>p.classList.add('noi18n'))});
  const L=uiLang==='ru'?0:1;
  const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT,{acceptNode:n=>{const p=n.parentElement;
    return !p||p.closest('.rtext,.qt,.ops,.noi18n,svg')||p.matches('.ritem b')?NodeFilter.FILTER_REJECT:NodeFilter.FILTER_ACCEPT}});
  const ns=[];let n;while((n=w.nextNode()))ns.push(n);
  ns.forEach(n=>{const o=n.nodeValue,t=o.trim();if(!t)return;
    if(n.parentElement.matches('.ritem em')&&RD_EM[t]){n.nodeValue=o.replace(t,RD_EM[t][L]);return}
    const r=t18(o);if(r!==o)n.nodeValue=r})}
try{const B=$('rdBody');new MutationObserver(ms=>{if(uiLang==='uz')return;for(const m of ms)m.addedNodes.forEach(x=>{if(x.nodeType===1)rdChrome(x);else if(x.nodeType===3&&x.parentElement)rdChrome(x.parentElement)})})
  .observe(B,{childList:true,subtree:true})}catch(e){}

/* QA: qa/ti18n_leaks.py uchun ichki ochuvchilar (faqat test; foydalanuvchiga taʼsir qilmaydi) */
window.__o63={
  has:k=>I18.map.has(k),tr:s=>t18(s),tf:(s,v)=>t18f(s,v),entries:()=>[...I18.map].map(([k,v])=>[k,v[0],v[1]]),
  open(k){const F={pl:()=>plStart(),gr:()=>grOpen(),rd:()=>rdOpen(),ie:()=>ieOpen(),trk:()=>trkOpen(),ab:()=>abOpen(),set:()=>setOpen()};return F[k]&&F[k]()},
  /* daraja testini toʻgʻri javoblar bilan oxirigacha yechadi → natija ekrani (quyi darajalar paragrafi bilan) */
  plFinishAll(){plStart();for(let i=0;i<60&&$('pl').classList.contains('on')&&$('plOpts').children.length;i++){const p=pl,bs=[...$('plOpts').children];
    let b=null;if(p.phase==='vocab')b=bs.find(x=>x.textContent===p.cur.ans);else b=bs[p.gq[p.gi].a];(b||bs[0]).click()}}
};
})();
