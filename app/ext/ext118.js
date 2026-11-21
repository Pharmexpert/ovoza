/* ===================== 11.13 · ext118: ovozli oʻqishni sozlash — tezlik, gaplar orasidagi pauza, talaffuz lugʻati =====================
   Akmal tasdiqlagan taklif (21.11.2026), barcha ilovalar uchun. Sozlamalar → «Ovoz va oʻqish»:
   • Oʻqish tezligi: 0,5–2× (avval 0,6–1,4×) — bitta qiymat barcha tinglash tugmalari va kitob oʻqish (Reader) uchun.
   • Gaplar orasidagi pauza: qisqa / odatiy / uzun / juda uzun — Java: UzNorm.pauseK (oflayn oʻzbekcha ovoz, telefon TTS,
     onlayn ovoz va MP3 eksport — ReadAloud, DocAudio); N.setPauseScale(k), qiymat LS 'pause118' va SharedPreferences da.
   • Talaffuz lugʻati roʻyxat sifatida (qoʻshish, tahrirlash, oʻchirish, tinglash): «yozilishi → oʻqilishi», masalan
     «Ph. Eur. → Yevropa farmakopeyasi». Saqlanishi oʻzgarmadi (ext35: N.uzLexSet / LS 'uzLex', «yozilishi = oʻqilishi» qatorlari),
     shuning uchun zaxira va «Matn sifatida tahrirlash» ham ishlaydi. Java UzNorm.applyUser — oflayn, onlayn (lex.uz) va telefon
     ovozida oʻzbekcha matnga qoʻllanadi. Internetsiz ishlaydi. */
(function(){
const T=s=>{try{return t18(s)}catch(e){return s}};
const S=f=>{try{return f()}catch(e){return null}};
const A=s=>String(s==null?'':s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const $$=id=>document.getElementById(id);
/* ---------- pauza ---------- */
const PAUSES=[['0.6','Qisqa'],['1','Odatiy'],['1.6','Uzun'],['2.2','Juda uzun']];
const RATES=[['0.5','0,5×'],['0.75','0,75×'],['1','1×'],['1.25','1,25×'],['1.5','1,5×'],['1.75','1,75×'],['2','2×']];
const pauseK=()=>{const v=+(S(()=>LS.get('pause118',1))||1);return v>0?v:1};
function pausePush(){S(()=>N.setPauseScale&&N.setPauseScale(pauseK()))}
setTimeout(pausePush,800);
/* ---------- talaffuz lugʻati (ext35 bilan bir xil saqlash) ---------- */
function lexGet(){try{return N.uzLexGet?N.uzLexGet():(localStorage.getItem('uzLex')||'')}catch(e){return S(()=>localStorage.getItem('uzLex'))||''}}
function lexSet(v){S(()=>N.uzLexSet&&N.uzLexSet(v));S(()=>localStorage.setItem('uzLex',v));S(()=>N.backupChanged&&N.backupChanged())}
/* qatorlar: izoh va «=» siz qatorlar saqlanib qoladi */
function parse(txt){return String(txt||'').split('\n').map((l,i)=>{const k=l.indexOf('=');if(k<=0||/^\s*#/.test(l))return {raw:l};return {w:l.slice(0,k).trim(),r:l.slice(k+1).trim()}})}
function serialize(L){return L.map(x=>x.raw!=null?x.raw:(x.w+' = '+x.r)).join('\n').replace(/\n{3,}/g,'\n\n').trim()}
const entries=()=>parse(lexGet()).map((x,i)=>Object.assign({i},x)).filter(x=>x.raw==null&&x.w);
function lexPut(w,r,idx){const L=parse(lexGet());w=String(w).trim().replace(/=/g,'');r=String(r).trim();
  const dup=L.findIndex((x,i)=>x.raw==null&&i!==idx&&String(x.w).toLowerCase()===w.toLowerCase());
  if(idx!=null&&L[idx])L[idx]={w,r};else if(dup>=0)L[dup]={w,r};else L.push({w,r});lexSet(serialize(L))}
function lexDel(idx){const L=parse(lexGet()),old=lexGet();L.splice(idx,1);lexSet(serialize(L));return old}
function hear(r){if(!r)return;const m=S(()=>N.ttsMode&&N.ttsMode());S(()=>{if(N.setTtsMode)N.setTtsMode('offline')});S(()=>say(r+'.','uz'));if(m&&N.setTtsMode)setTimeout(()=>S(()=>N.setTtsMode(m)),400)}
/* ---------- lugʻat ekrani ---------- */
function ensure(){if($$('lx118'))return;const s=document.createElement('section');s.id='lx118';s.className='screen xs lx118';s.setAttribute('aria-label',T('Talaffuz lugʻati'));
  s.innerHTML='<div class="top"><button type="button" class="ib" id="lxBack" aria-label="'+A(T('Orqaga'))+'">'+S(()=>svg('back'))+'</button><h2>'+A(T('Talaffuz lugʻati'))+'</h2>'+
    '<button type="button" class="ib" id="lxAdd" aria-label="'+A(T('Soʻz qoʻshish'))+'">'+S(()=>svg('plus'))+'</button></div><div class="scroll" id="lxBody"></div>';
  document.body.appendChild(s);$$('lxBack').onclick=close;$$('lxAdd').onclick=()=>editor(null)}
function open(){ensure();render();scr('lx118');S(()=>vib(8))}
function close(){const d=$$('lxEd');if(d){edClose(true);return}scr('lx118',false)}
function render(){const B=$$('lxBody');if(!B)return;const L=entries();
  B.innerHTML='<p class="lx118i">'+A(T('Qisqartma, atama va ismlarni oʻzbekcha ovoz qanday oʻqishini belgilang. Faqat oʻzbekcha ovozga taʼsir qiladi; internetsiz ishlaydi.'))+'</p>'+
   (L.length?'<ul class="lx118l">'+L.map(x=>'<li><button type="button" class="lxR" data-i="'+x.i+'" aria-label="'+A(x.w+' — '+T('tahrirlash'))+'"><b class="noi18n">'+A(x.w)+'</b><small class="noi18n">→ '+A(x.r)+'</small></button>'+
     '<button type="button" class="ib" data-h="'+x.i+'" aria-label="'+A(T('Tinglash')+': '+x.w)+'">'+S(()=>svg('speaker'))+'</button>'+
     '<button type="button" class="ib" data-d="'+x.i+'" aria-label="'+A(T('Oʻchirish')+': '+x.w)+'">'+S(()=>svg('trash'))+'</button></li>').join('')+'</ul>'
     :'<div class="lx118e"><b>'+A(T('Hali soʻz qoʻshilmagan'))+'</b><p>'+A(T('Masalan: «Ph. Eur.» → «Yevropa farmakopeyasi», «WHO» → «Jahon sogʻliqni saqlash tashkiloti».'))+'</p></div>')+
   '<button type="button" class="tb pri lx118a" id="lxAdd2">'+S(()=>svg('plus'))+'<span>'+A(T('Soʻz qoʻshish'))+'</span></button>'+
   (window.uzLexEdit?'<button type="button" class="tb lx118a" id="lxTxt">'+S(()=>svg('txt'))+'<span>'+A(T('Matn sifatida tahrirlash'))+'</span></button>':'');
  $$('lxAdd2').onclick=()=>editor(null);if($$('lxTxt'))$$('lxTxt').onclick=()=>{S(()=>window.uzLexEdit());setTimeout(()=>{const t=setInterval(()=>{if(!document.querySelector('.modal.on,.insh.on,#inSheet.on')){clearInterval(t);render()}},400)},300)};
  B.querySelectorAll('.lxR').forEach(b=>b.onclick=()=>editor(+b.dataset.i));
  B.querySelectorAll('[data-h]').forEach(b=>b.onclick=()=>{const x=entries().find(e=>e.i===+b.dataset.h);if(x)hear(x.r)});
  B.querySelectorAll('[data-d]').forEach(b=>b.onclick=()=>{const x=entries().find(e=>e.i===+b.dataset.d);if(!x)return;const old=lexDel(x.i);render();S(()=>vib(10));
    toast(T('Oʻchirildi')+': '+x.w,T('Bekor qilish'),()=>{lexSet(old);render()})});
  S(()=>i18Tree(B))}
/* qoʻshish/tahrirlash oynasi — qoralama saqlanadi («Orqaga» maʼlumotni yoʻqotmaydi) */
function editor(idx){ensure();const x=idx!=null?entries().find(e=>e.i===idx):null;const dr=x?null:S(()=>LS.get('lx118dr',null));
  let d=$$('lxEd');if(d)d.remove();d=document.createElement('div');d.id='lxEd';d.className='lx118d';d.setAttribute('role','dialog');d.setAttribute('aria-modal','true');d.setAttribute('aria-label',T(x?'Soʻzni tahrirlash':'Soʻz qoʻshish'));
  d.innerHTML='<div class="lx118b"><h4>'+A(T(x?'Soʻzni tahrirlash':'Soʻz qoʻshish'))+'</h4>'+
   '<label>'+A(T('Yozilishi'))+'<input id="lxW" maxlength="80" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="Ph. Eur." value="'+A(x?x.w:(dr&&dr.w)||'')+'"></label>'+
   '<label>'+A(T('Qanday oʻqilsin'))+'<input id="lxRd" maxlength="160" autocomplete="off" placeholder="'+A(T('Yevropa farmakopeyasi'))+'" value="'+A(x?x.r:(dr&&dr.r)||'')+'"></label>'+
   '<div class="lx118f"><button type="button" class="tb" id="lxHear">'+S(()=>svg('speaker'))+'<span>'+A(T('Tinglash'))+'</span></button><span class="sp"></span>'+
   '<button type="button" class="tb" id="lxCan">'+A(T('Bekor qilish'))+'</button><button type="button" class="tb pri" id="lxSave">'+A(T('Saqlash'))+'</button></div></div>';
  document.body.appendChild(d);S(()=>i18Tree(d));requestAnimationFrame(()=>d.classList.add('on'));
  const w=$$('lxW'),r=$$('lxRd');const keep=()=>{if(!x)S(()=>LS.set('lx118dr',{w:w.value,r:r.value}))};w.oninput=keep;r.oninput=keep;
  $$('lxHear').onclick=()=>hear(r.value.trim()||w.value.trim());
  $$('lxCan').onclick=()=>{S(()=>LS.set('lx118dr',null));edClose(false)};d.onclick=e=>{if(e.target===d)edClose(true)};
  $$('lxSave').onclick=()=>{const wv=w.value.trim(),rv=r.value.trim();if(!wv){w.focus();toast(T('Yozilishini kiriting'));return}if(!rv){r.focus();toast(T('Qanday oʻqilishini kiriting'));return}
    lexPut(wv,rv,x?x.i:null);S(()=>LS.set('lx118dr',null));edClose(false);render();S(()=>vib(12));toast('✓ '+T('Saqlandi')+': '+wv,T('Tinglash'),()=>hear(rv))};
  r.onkeydown=e=>{if(e.key==='Enter'){e.preventDefault();$$('lxSave').click()}};
  setTimeout(()=>S(()=>(x?r:w).focus()),200)}
/* soft=true — «Orqaga»/fonga bosish: kiritilgan matn qoralama sifatida qoladi */
function edClose(soft){const d=$$('lxEd');if(!d)return;
  if(soft){const w=d.querySelector('#lxW'),r=d.querySelector('#lxRd');if(w&&(w.value||r.value)){S(()=>LS.set('lx118dr',{w:w.value,r:r.value}));toast(T('Qoralama saqlandi'))}}
  d.classList.remove('on');setTimeout(()=>d.remove(),180)}
/* ---------- Sozlamalar → Ovoz va oʻqish ---------- */
function chipsHtml(L,cur,attr){return L.map(([v,t])=>'<button type="button" data-'+attr+'="'+v+'" class="'+(String(cur)===v?'on':'')+'" aria-pressed="'+(String(cur)===v)+'">'+A(T(t))+'</button>').join('')}
function secHtml(){const n=entries().length;
  return '<div class="sec vt118" id="vt118"><h4>'+S(()=>svg('speaker'))+A(T('Oʻqib berishni sozlash'))+'</h4>'+
   '<p class="vt118h">'+A(T('Gaplar orasidagi pauza'))+'</p><div class="chips vt118c" id="vtPause" role="group" aria-label="'+A(T('Gaplar orasidagi pauza'))+'">'+chipsHtml(PAUSES,String(pauseK()),'p')+'</div>'+
   '<button type="button" class="tb" id="vtTry">'+S(()=>svg('play'))+'<span>'+A(T('Pauzani sinab koʻrish'))+'</span></button>'+
   '<button type="button" class="row1" id="vtLex"><span class="ri" aria-hidden="true">'+S(()=>svg('dict'))+'</span><b>'+A(T('Talaffuz lugʻati'))+'<small>'+A(n?n+' '+T('ta soʻz')+' · '+T('qisqartma va ismlar qanday oʻqilishi'):T('Qisqartma va ismlar qanday oʻqilishini belgilang'))+'</small></b><span class="chev" aria-hidden="true">›</span></button></div>'}
function setHook(){const g=$$('stg_voice')||(()=>{const r=$$('setRate');return r&&(r.closest('.stg')||r.closest('.sec')&&r.closest('.sec').parentNode)})();if(!g)return;
  /* tezlik: 0,5–2× (asosiy «Ovoz tezligi» chiplari kengaytiriladi; Reader kitob tezligi ham shu qiymatga) */
  const rc=$$('setRate');if(rc&&!rc.dataset.v118){rc.dataset.v118='1';S(()=>chips(rc,RATES,String(rate),'r'));
    rc.querySelectorAll('button').forEach(b=>{b.setAttribute('aria-pressed',String(b.classList.contains('on')))});
    rc.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;const v=+b.dataset.r;S(()=>{const K=window.__o34;if(K&&K.SET){K.SET.rate=v;K.saveSet()}})});
    const p=rc.closest('.sec')&&rc.closest('.sec').querySelector('p.muted');if(p&&!p.dataset.v118){p.dataset.v118='1';p.textContent=T('Barcha tinglash tugmalari va kitob oʻqishga taʼsir qiladi (0,5–2×).')}}
  let s=$$('vt118');if(s)s.remove();const tmp=document.createElement('div');tmp.innerHTML=secHtml();s=tmp.firstElementChild;g.appendChild(s);
  s.querySelectorAll('[data-p]').forEach(b=>b.onclick=()=>{S(()=>LS.set('pause118',+b.dataset.p));pausePush();s.querySelectorAll('[data-p]').forEach(x=>{const on=x===b;x.classList.toggle('on',on);x.setAttribute('aria-pressed',String(on))});S(()=>vib(8));
    toast(T('Pauza')+': '+T((PAUSES.find(x=>x[0]===b.dataset.p)||[])[1]||''))});
  $$('vtTry').onclick=tryPause;$$('vtLex').onclick=open;S(()=>i18Tree(s))}
function tryPause(){const R=S(()=>window.__o34.R)||{};if(R.playing){toast(T('Avval kitob oʻqishini toʻxtating'));return}
  const L=uiLang==='ru'?['Первое предложение.','Второе предложение.','Третье предложение.']:uiLang==='en'?['First sentence.','Second sentence.','Third sentence.']:['Birinchi gap.','Ikkinchi gap.','Uchinchi gap.'];
  pausePush();if(N.readStart)S(()=>N.readStart(JSON.stringify(L),uiLang==='ru'?'ru':uiLang==='en'?'en':'uz',0));else S(()=>say(L.join(' '),uiLang))}
try{const _sr=setRender;setRender=function(){const r=_sr.apply(this,arguments);S(setHook);return r}}catch(e){}
/* «Orqaga» */
S(()=>{if(typeof App2!=='undefined'&&typeof App2.back==='function'){const _b=App2.back;App2.back=function(){
  if($$('lxEd')){edClose(true);return true}const s=$$('lx118');if(s&&s.classList.contains('on')&&!document.querySelector('.modal.on,#pkSheet.on')){scr('lx118',false);S(()=>setHook());return true}
  return _b.apply(this,arguments)}}});
const TR={'Talaffuz lugʻati':['Словарь произношения','Pronunciation dictionary'],'Soʻz qoʻshish':['Добавить слово','Add word'],'Orqaga':['Назад','Back'],
 'Qisqartma, atama va ismlarni oʻzbekcha ovoz qanday oʻqishini belgilang. Faqat oʻzbekcha ovozga taʼsir qiladi; internetsiz ishlaydi.':['Укажите, как узбекский голос читает сокращения, термины и имена. Влияет только на узбекский голос; работает без интернета.','Set how the Uzbek voice reads abbreviations, terms and names. Affects only the Uzbek voice; works offline.'],
 'tahrirlash':['изменить','edit'],'Tinglash':['Прослушать','Listen'],'Oʻchirish':['Удалить','Delete'],'Hali soʻz qoʻshilmagan':['Слов пока нет','No words yet'],
 'Masalan: «Ph. Eur.» → «Yevropa farmakopeyasi», «WHO» → «Jahon sogʻliqni saqlash tashkiloti».':['Например: «Ph. Eur.» → «Yevropa farmakopeyasi», «WHO» → «Jahon sogʻliqni saqlash tashkiloti».','For example: “Ph. Eur.” → “Yevropa farmakopeyasi”, “WHO” → “Jahon sogʻliqni saqlash tashkiloti”.'],
 'Matn sifatida tahrirlash':['Редактировать как текст','Edit as text'],'Oʻchirildi':['Удалено','Deleted'],'Bekor qilish':['Отменить','Cancel'],
 'Soʻzni tahrirlash':['Изменить слово','Edit word'],'Yozilishi':['Написание','Spelling'],'Qanday oʻqilsin':['Как читать','How to read it'],'Yevropa farmakopeyasi':['Европейская фармакопея (по-узбекски)','European Pharmacopoeia (in Uzbek)'],
 'Saqlash':['Сохранить','Save'],'Yozilishini kiriting':['Введите написание','Enter the spelling'],'Qanday oʻqilishini kiriting':['Введите, как читать','Enter how to read it'],'Saqlandi':['Сохранено','Saved'],'Qoralama saqlandi':['Черновик сохранён','Draft saved'],
 'Qisqa':['Короткая','Short'],'Odatiy':['Обычная','Normal'],'Uzun':['Длинная','Long'],'Juda uzun':['Очень длинная','Very long'],
 'Oʻqib berishni sozlash':['Настройка чтения вслух','Read-aloud tuning'],'Gaplar orasidagi pauza':['Пауза между предложениями','Pause between sentences'],'Pauzani sinab koʻrish':['Проверить паузу','Try the pause'],
 'ta soʻz':['слов','words'],'qisqartma va ismlar qanday oʻqilishi':['как читать сокращения и имена','how abbreviations and names are read'],'Qisqartma va ismlar qanday oʻqilishini belgilang':['Укажите, как читать сокращения и имена','Set how abbreviations and names are read'],
 'Barcha tinglash tugmalari va kitob oʻqishga taʼsir qiladi (0,5–2×).':['Влияет на все кнопки прослушивания и чтение книг (0,5–2×).','Applies to all listen buttons and book reading (0.5–2×).'],
 'Pauza':['Пауза','Pause'],'Avval kitob oʻqishini toʻxtating':['Сначала остановите чтение книги','Stop the book reading first']};
try{for(const k in TR)if(!I18.map.has(k))I18.map.set(k,TR[k])}catch(e){}
window.__o118={open,close,render,editor,entries,lexPut,lexDel,parse,serialize,pauseK,setHook};
})();
