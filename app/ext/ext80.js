/* 10.4 · ext80: bosh ekran. 11.10 (21.11.2026) — modern minimal uslub: bezaksiz, bitta asosiy amal kartasi.
   Sana va salomlashuv, ostida asosiy amal (#orb80: Ovoza/Diary — gapirib yozish, Reader — oʻqib berish, English — bugungi dars)
   va uchta tezkor tugma. Pastki menyuda Daftar — tekis rangli mikrofon doirasi. Harakat: faqat bosilganda yengil siqilish. */
(function(){
const safe=f=>{try{return f()}catch(e){}};
const T=s=>{try{return t18(s)}catch(e){return s}};
const TR={'Xayrli tong':['Доброе утро','Good morning'],'Xayrli kun':['Добрый день','Good afternoon'],'Xayrli kech':['Добрый вечер','Good evening'],'Xayrli tun':['Доброй ночи','Good night'],
 'Gapiring — yozib beraman':['Говорите — я запишу','Speak — I’ll write it down'],'Ovozli yozishni boshlash':['Начать голосовую запись','Start voice typing'],
 'Kameradan oʻqish':['Читать с камеры','Read from camera'],'Kitob, hujjat yoki yozuvni suratga oling — ovozda oʻqiladi':['Сфотографируйте книгу, документ или надпись — прочитаю вслух','Photograph a book, document or sign — I’ll read it aloud'],'Matn aniqlanmoqda…':['Распознаю текст…','Recognising text…'],'Rasmda matn topilmadi — yorugʻroq joyda, yaqinroqdan suratga oling':['Текст не найден — снимите ближе и при лучшем свете','No text found — take the photo closer and in better light'],'Matnni tanish uchun avval oʻzbek tili fayli yuklanadi (~10 MB)':['Для распознавания сначала загрузится узбекский языковой файл (~10 МБ)','The Uzbek language file (~10 MB) will be downloaded first'],
 'Matnni oʻqib ber':['Прочитать текст вслух','Read text aloud'],'Soʻz oʻrganish':['Учить слова','Learn words'],'Bugun':['Сегодня','Today'],'Gapirib yozish':['Диктовка','Voice typing'],'Oʻqib berish':['Читать вслух','Read aloud'],'Kuniga 10 daqiqa — yangi soʻz, takrorlash, mashq':['10 минут в день — новые слова, повторение, упражнение','10 minutes a day — new words, review, practice'],'Kitob, hujjat, havola yoki surat — ovoz bilan oʻqiladi':['Книга, документ, ссылка или фото — прочитаю вслух','A book, document, link or photo — read aloud'],'Bugungi darsni boshlash':['Начать сегодняшний урок','Start today’s lesson']};
try{for(const k in TR)if(!I18.map.has(k))I18.map.set(k,TR[k])}catch(e){}
const MON=['yanvar','fevral','mart','aprel','may','iyun','iyul','avgust','sentabr','oktabr','noyabr','dekabr'];
const DAYS=['Yakshanba','Dushanba','Seshanba','Chorshanba','Payshanba','Juma','Shanba'];
function greet(){const h=new Date().getHours();return h>=5&&h<11?'Xayrli tong':h>=11&&h<17?'Xayrli kun':h>=17&&h<23?'Xayrli kech':'Xayrli tun'}
function dateStr(){const d=new Date();try{if(typeof uiLang!=='undefined'&&uiLang!=='uz')return d.toLocaleDateString(uiLang==='ru'?'ru-RU':'en-GB',{weekday:'long',day:'numeric',month:'long'})}catch(e){}return DAYS[d.getDay()]+', '+d.getDate()+'-'+MON[d.getMonth()]}
function nameOf(){try{const p=LS.get('profile',{})||{};const n=String(p.name||'').trim().split(/\s+/)[0];return n}catch(e){return ''}}
function micSvg(){return '<svg class="m80" viewBox="0 0 24 24" aria-hidden="true"><rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5.5 11a6.5 6.5 0 0 0 13 0M12 17.5V21M8.5 21h7"/></svg>'}
function startDict(){safe(()=>vib(18));try{navTo('main')}catch(e){try{scr('hub',false)}catch(_){}}
  setTimeout(()=>{safe(()=>{if(typeof state!=='undefined'&&state==='idle'){const m=document.getElementById('mic');m&&m.click()}})},420)}
function render(){const H=document.getElementById('hub');if(!H)return;const sc=H.querySelector('.scroll');if(!sc)return;
  let h=document.getElementById('hero80');
  if(!h){h=document.createElement('div');h.id='hero80';sc.insertBefore(h,sc.firstChild)}
  const n=nameOf(),g=T(greet())+(n?', '+n:'');const lrn=!(window.__o84&&__o84.learner)||safe(()=>__o84.learner())!==false;
  const key=g+'|'+dateStr()+'|'+(typeof uiLang!=='undefined'?uiLang:'')+'|'+(window.__o78&&__o78.isCyr&&__o78.isCyr()?'c':'l')+'|'+lrn;if(h.dataset.k===key)return;h.dataset.k=key;
  const PH=(window.OVZ_PRODUCT||{}).hero,PID=(window.OVZ_PRODUCT||{}).id||'ovoza';
  /* 11.10 (Akmal, 21.11.2026: «minimalistik, sharqona emas — modern»): girih yulduzi va aylanuvchi bezak olib tashlandi.
     Bosh ekran: sana + salomlashuv (chapda), bitta asosiy amal kartasi (#orb80) va uchta tezkor tugma. */
  const head='<p class="h80d">'+esc(T(dateStr()))+'</p><p class="h80g">'+esc(g)+'</p>';
  const act=(ic,title,sub,aria)=>'<button type="button" id="orb80" class="act97" aria-label="'+esc(T(aria||title))+'"><span class="o80">'+ic+'</span><span class="a97t"><b class="h80c">'+esc(T(title))+'</b><small>'+esc(T(sub))+'</small></span><i class="a97go" aria-hidden="true">›</i></button>';
  const playSvg='<svg class="m80" viewBox="0 0 24 24" aria-hidden="true"><path d="M8.5 5.5v13l10.5-6.5z"/></svg>';
  if(PH&&PH.mode==='learn'){ /* oʻquv ilovasi: asosiy amal — bugungi darsni davom ettirish, tugmalar — oʻquv boʻlimlari */
    const HB=safe(()=>HUB)||[],qs=(PH.quick||[]).map(n=>HB.find(x=>x[1]===n)).filter(Boolean).slice(0,3);
    h.innerHTML=head+act(playSvg,'Bugungi darsni boshlash','Kuniga 10 daqiqa — yangi soʻz, takrorlash, mashq')+
     '<div class="h80q">'+qs.map((x,i)=>'<button type="button" class="q80" data-q80="'+i+'">'+svg(x[0])+'<span>'+esc(T(x[1]))+'</span></button>').join('')+'</div>';
    document.getElementById('orb80').onclick=()=>{safe(()=>vib(18));const pl=safe(()=>window.__o84.plan())||[],nx=pl.find(x=>!x.ok&&x.go);
      if(nx)safe(nx.go);else{try{studyRender();scr('study')}catch(e){}}};
    h.querySelectorAll('[data-q80]').forEach(b=>b.onclick=()=>{safe(()=>vib(10));safe(qs[+b.dataset.q80][2])});
    safe(()=>i18Tree(h));return}
  const hasDict=!!document.querySelector('#tabbar button[data-t=main]')||PID==='ovoza';
  h.innerHTML=head+(hasDict?act(micSvg(),'Gapirib yozish','Gapiring — yozib beraman','Ovozli yozishni boshlash'):act('<svg class="m80" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9.5v5h3.5L12 18.5v-13L7.5 9.5z"/><path d="M15.5 9a4 4 0 0 1 0 6M18 6.5a7.5 7.5 0 0 1 0 11"/></svg>','Oʻqib berish','Kitob, hujjat, havola yoki surat — ovoz bilan oʻqiladi'))+
   '<div class="h80q">'+(hasDict?'<button type="button" class="q80" id="q80read">'+svg('speaker')+'<span>'+esc(T('Matnni oʻqib ber'))+'</span></button>':'<button type="button" class="q80" id="q80lib">'+svg('book')+'<span>'+esc(T('Lugʻat'))+'</span></button>')+
   '<button type="button" class="q80" id="q80conv">'+svg('lang')+'<span>'+esc(T('Suhbat tarjimoni'))+'</span></button>'+
   (lrn?'<button type="button" class="q80" id="q80learn">'+svg('target')+'<span>'+esc(T('Soʻz oʻrganish'))+'</span></button>':'<button type="button" class="q80" id="q80cap">'+svg('eye')+'<span>'+esc(T('Jonli subtitr'))+'</span></button>')+'</div>';
  const readGo=()=>{safe(()=>vib(10));try{navTo('kt')}catch(e){}setTimeout(()=>safe(()=>window.__o76.readSheet()),300)};
  document.getElementById('orb80').onclick=hasDict?startDict:readGo;
  const qr=document.getElementById('q80read');if(qr)qr.onclick=readGo;
  const qb=document.getElementById('q80lib');if(qb)qb.onclick=()=>{safe(()=>vib(10));safe(()=>navTo('lib'))};
  document.getElementById('q80conv').onclick=()=>{safe(()=>window.__o81.open())};
  const qc=document.getElementById('q80cap');if(qc)qc.onclick=()=>safe(()=>window.__o86.open());
  const ql=document.getElementById('q80learn');if(ql)ql.onclick=()=>{safe(()=>vib(10));try{studyRender();scr('study')}catch(e){}};
  safe(()=>i18Tree(h))}
/* pastki menyu: Daftar — koʻtarilgan mikrofon */
function fab(){const b=document.querySelector('#tabbar button[data-t=main]');if(b&&!b.classList.contains('fab80'))b.classList.add('fab80')}
function tick(){safe(render);safe(fab)}
try{new MutationObserver(()=>{if(!document.getElementById('hero80')||!document.querySelector('#tabbar .fab80'))tick()}).observe(document.body,{childList:true,subtree:true})}catch(e){}
setTimeout(tick,300);setInterval(()=>{if(!document.hidden)safe(render)},60e3);
document.addEventListener('visibilitychange',()=>{if(!document.hidden)safe(render)});

/* Daftar: mikrofon atrofida jonli ovoz toʻlqini (native micLevel bor boʻlsa) + orb uslubidagi mikrofon */
let lv=0,raf=0;
function lvLoop(){const m=document.getElementById('mic');if(!m)return;
  const on=typeof state!=='undefined'&&state==='listening'&&typeof N!=='undefined'&&N.micLevel;
  if(!on){lv=0;m.style.removeProperty('--lv');raf=0;return}
  let v=0;try{v=+N.micLevel()||0}catch(e){}lv=lv*.6+Math.min(1,v)*.4;m.style.setProperty('--lv',lv.toFixed(3));raf=requestAnimationFrame(lvLoop)}
safe(()=>{const m=document.getElementById('mic');if(!m)return;new MutationObserver(()=>{if(m.classList.contains('listening')&&!raf)raf=requestAnimationFrame(lvLoop)}).observe(m,{attributes:true,attributeFilter:['class']})});

/* S2 «Koʻzoynak rejimi»: kamera → OCR (qurilmada) → matn tahrir oynasi → ovozda oʻqish.
   «Ovozli oʻqish» menyusiga birinchi qator boʻlib qoʻshiladi. Tasvir hech qayerga yuborilmaydi. */
const CP={};let cn=0;
setTimeout(()=>{const A=window.App;if(!A)return;
  const q=A.onQPick;A.onQPick=function(r,st,v){const f=CP[r];if(f){delete CP[r];if(st==='err')toast(v||T('Xatolik'));f(st==='ok'?v:null);return}return q&&q.apply(this,arguments)};
  const o=A.onOcr;A.onOcr=function(ev,a,b){const f=CP[a];if(f&&(ev==='done'||ev==='error')){delete CP[a];let j=null;try{j=ev==='done'?JSON.parse(b||'{}'):null}catch(e){}f(j);return}return o&&o.apply(this,arguments)}},400);
function ocrInst(){try{const j=JSON.parse(N.ocrLangs()||'{}');return j.installed||[]}catch(e){return []}}
async function camRead(){if(!N.qPick||!N.ocrRun){toast(T('Bu funksiya ilovaning yangi versiyasida ishlaydi'));return}
  let inst=ocrInst();if(!inst.length){toast(T('Matnni tanish uchun avval oʻzbek tili fayli yuklanadi (~10 MB)'));try{N.ocrDownload('uzb')}catch(e){}
    /* Artemis 10.5.0: yuklab boʻlingach kamera oʻzi ochiladi (ilgari qayta bosish kerak edi) */
    for(let i=0;i<180&&!inst.length;i++){await new Promise(r=>setTimeout(r,1000));inst=ocrInst()}if(!inst.length)return}
  const pref=['uzb','uzb_cyrl','rus','eng'].filter(l=>inst.includes(l)).slice(0,2);const langs=(pref.length?pref:inst.slice(0,2)).join('+');
  const r='k80c'+(++cn);const img=await new Promise(res=>{CP[r]=res;try{N.qPick('camera',r)}catch(e){delete CP[r];res(null)}});if(!img)return;
  const b64=String(img).split('\n')[0].replace(/^data:[^,]+,/,'');toast(T('Matn aniqlanmoqda…'));
  const id='k80o'+(++cn);const j=await new Promise(res=>{CP[id]=res;try{N.ocrRun(id,b64,langs)}catch(e){delete CP[id];res(null)}setTimeout(()=>{if(CP[id]){delete CP[id];res(null)}},120000)});
  const t=String(j&&j.text||'').replace(/[ \t]+\n/g,'\n').replace(/\n{3,}/g,'\n\n').trim();
  if(!t){toast(T('Rasmda matn topilmadi — yorugʻroq joyda, yaqinroqdan suratga oling'));return}
  safe(()=>vib(15));try{window.__o34.textBook(t)}catch(e){}}
try{const _ps=pickSheet;pickSheet=function(ttl,items,c,cb){if(ttl===T('Ovozli oʻqish')&&Array.isArray(items)&&items.some(x=>x[0]==='clip')&&!items.some(x=>x[0]==='cam')){
    items=[['cam','📷 '+T('Kameradan oʻqish'),T('Kitob, hujjat yoki yozuvni suratga oling — ovozda oʻqiladi')]].concat(items);const f=cb;cb=k=>{if(k==='cam'){camRead();return}return f&&f(k)}}
  return _ps.call(this,ttl,items,c,cb)}}catch(e){}
/* Artemis 10.5.0 topilmasi (D2): til almashtirilganda orb ostidagi yozuvlar eski yozuvda qolardi */
try{const _sul=setUiLang;setUiLang=function(){const r=_sul.apply(this,arguments);setTimeout(()=>safe(render),0);return r};if(window.__o8)window.__o8.setUiLang=setUiLang}catch(e){}
window.__o80={camRead,lvLoop,render,startDict,greet};
})();
