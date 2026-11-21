/* ===================== 11.13 · ext112: diktovkadan keyin avtomatik tinish belgilari va bosh harf (uz/ru/en) =====================
   Akmal tasdiqlagan taklif (21.11.2026): «diktovkadan soʻng tinish belgilari va bosh harf avtomatik, internetsiz».
   • Oʻzbekcha qoidalar avvaldan bor (ext68 → window.__uzPost): -mi/nima/qachon/qayerda/nega/qanday → «?», lekin/ammo/chunki oldidan vergul,
     ovozli buyruqlar («nuqta», «vergul», «soʻroq belgisi», «yangi qator»). Bu modul RUS va INGLIZ tillari uchun xuddi shunday qoidalarni qoʻshadi:
     – gap boshida bosh harf, oxirida nuqta yoki (soʻroq soʻzi / ли / inglizcha so'roq tartibi boʻlsa) soʻroq belgisi;
     – ru: «но», «а», «что», «чтобы», «потому что», «который…» oldidan vergul; en: «but» oldidan vergul, «i» → «I»;
     – ovozli buyruqlar: «точка», «запятая», «вопросительный знак», «новая строка» / "period", "comma", "question mark", "new line".
   • window.__dictPost(text, lang, opts) — barcha diktovka joylari uchun yagona kirish (asosiy ekran fmt(), qayd muharriri ext37).
   • Sozlama: mavjud Sozlamalar → Diktovka → «Avto tinish belgilari» (LS 'punct', odatiy yoqiq) — endi uch tilda ishlaydi;
     yonida «Ovozli buyruqlar» qatori — har til uchun buyruqlar roʻyxati. Hammasi telefonda, internetsiz. */
(function(){
const T=s=>{try{return t18(s)}catch(e){return s}};
const S=f=>{try{return f()}catch(e){return null}};
const rx=s=>s.replace(/[.*+?^${}()|[\]\\]/g,'\\$&');
const L='[\\p{L}\\p{N}\'’ʻʼ-]';                       /* soʻz harfi (chegarani \b oʻrniga Unicode bilan tekshiramiz — kirill uchun) */
const W=(w)=>new RegExp('(^|[^\\p{L}\\p{N}])('+w+')(?![\\p{L}\\p{N}])','giu');
/* ---------- ovozli buyruqlar ---------- */
const CMD={
  ru:[['вопросительный знак','?'],['восклицательный знак','!'],['многоточие','…'],['двоеточие',':'],['точка с запятой',';'],
      ['новая строка','\n'],['новый абзац','\n'],['с новой строки','\n'],['открыть скобку','('],['закрыть скобку',')'],['запятая',','],['точка(?!\\s+(?:зрения|отсчёта|отсчета|опоры|доступа|роста))','.']],
  en:[['question mark','?'],['exclamation (?:mark|point)','!'],['full stop','.'],['semicolon',';'],['colon',':'],['new line','\n'],['new paragraph','\n'],
      ['open (?:bracket|parenthesis)','('],['close (?:bracket|parenthesis)',')'],['comma',','],['period(?!\\s+of\\b)','.']]};
function commands(s,lang){const C=CMD[lang];if(!C)return s;let t=s;
  for(const [w,c] of C)t=t.replace(W(w),(m,p)=>p+(c==='\n'?'\n':' '+c+' '));
  return t.replace(/[ \t]+([,.;:!?…)])/g,'$1').replace(/\(\s+/g,'(').replace(/[ \t]*\n[ \t]*/g,'\n').replace(/([,.;:!?…])(?=[\p{L}\p{N}])/gu,'$1 ').replace(/[ \t]{2,}/g,' ').trim()}
/* ---------- vergul ---------- */
const CONJ={ru:['потому что','так как','для того чтобы','чтобы','но','а','однако','зато','что','который','которая','которое','которые','которого','которой','которых','где','когда','если'],
            en:['but']};
/* «что»/«когда»/«где»/«если» — faqat gap oʻrtasida va oldingi soʻz «то/не/и/а/но/ли» boʻlmasa (ikki marta vergul qoʻyilmaydi) */
const NOCOMMA_BEFORE={ru:/^(?:и|а|но|или|то|не|ни|ли|да|вот|потому|так|для|того|чем|при|по|за|до)$/i,en:/^(?:and|or|nothing|anything|everything|all)$/i};
function commas(s,lang){const C=CONJ[lang];if(!C)return s;let t=s;
  for(const c of C){const re=new RegExp('([\\p{L}\\p{N}\'’)]+)(\\s+)('+rx(c)+')(?![\\p{L}\\p{N}])','giu');
    t=t.replace(re,(m,prev,sp,cj,off,str)=>{if(NOCOMMA_BEFORE[lang]&&NOCOMMA_BEFORE[lang].test(prev))return m;
      /* «а» va «что» — juda qisqa: gap boshida yoki «не только …, но» kabi holatlarda tegilmaydi */
      if(off===0)return m;return prev+','+sp+cj})}
  return t.replace(/,\s*,/g,',')}
/* ---------- soʻroq ---------- */
const RUQ=new Set(['что','кто','когда','где','куда','откуда','почему','зачем','как','сколько','какой','какая','какое','какие','каким','какую','чей','чья','чьё','чьи','разве','неужели','ли','отчего','который','которая']);
const ENWH=new Set(['what','when','where','why','who','whom','whose','which','how']);
const ENAUX=new Set(['is','are','am','was','were','do','does','did','can','could','will','would','shall','should','may','might','must','have','has','had',
  "isn't","aren't","wasn't","weren't","don't","doesn't","didn't","can't","couldn't","won't","wouldn't","shouldn't","haven't","hasn't","hadn't"]);
const ENSUBJ=new Set(['i','you','he','she','it','we','they','there','this','that','these','those','anyone','anybody','someone','somebody','everyone','everybody','your','my','his','her','our','their']);
const ENBE=new Set(['is','are','am','was','were','can','could','will','would','shall','should','may','might','must',"isn't","aren't","wasn't","weren't","can't","won't"]);
function isQ(line,lang){const ws=line.toLowerCase().replace(/[^\p{L}\p{N}'’\s-]/gu,' ').split(/\s+/).filter(Boolean);if(!ws.length)return false;
  if(lang==='ru'){if(RUQ.has(ws[0])&&!(ws[0]==='как'&&/^(будто|только|раз|всегда|обычно)$/.test(ws[1]||'')))return ws[0]!=='который'||ws.length<6;
    if(ws[1]==='ли'||ws.includes('ли')&&ws.indexOf('ли')<=2)return true;
    if(/^(правда|да|верно)$/.test(ws[ws.length-1])&&ws.length>3&&/,\s*(правда|да|верно)\s*$/i.test(line))return true;return false}
  if(lang==='en'){const a=ws[0],b=ws[1]||'';
    if(ENWH.has(a)){if(!b)return true;if(ENAUX.has(b)||/^(?:'s|'re|'ll|'d)$/.test(b))return true;if(/^(what|who)$/.test(a)&&!ENSUBJ.has(b))return true;
      if(/^(?:how)$/.test(a)&&/^(much|many|long|often|far|old|about)$/.test(b))return true;if(/^(why)$/.test(a)&&b!=='i'&&!/^(?:we|they)$/.test(b))return /^(not|so)$/.test(b)||ws.length<=3;
      if(/^(what|which|whose)$/.test(a)&&ws.length>=3&&ENAUX.has(ws[2]))return true;return false}
    if(ENAUX.has(a)&&(ENSUBJ.has(b)||ENBE.has(a)&&/^(the|a|an)$/.test(b)))return true;
    if(/,\s*(right|isn't it|aren't you|don't you|didn't you|won't you|ok|okay)\s*$/i.test(line))return true;return false}
  return false}
/* ---------- bosh harf va oxirgi belgi ---------- */
function cap(t){return t.replace(/^(\s*["«“(]?)(\p{L})/u,(m,a,b)=>a+b.toUpperCase()).replace(/([.!?…]\s+["«“(]?)(\p{Ll})/gu,(m,a,b)=>a+b.toUpperCase())}
function enI(t){return t.replace(/(^|[^\p{L}'’])i(?=$|[^\p{L}]|['’](?:m|ll|d|ve)\b)/gu,'$1I')}
function endMark(line,lang){const s=line.replace(/\s+$/,'');if(!s)return s;if(/[.!?…:;,]["»”)]?$/.test(s))return s;
  /* gap oʻrtasida qoʻyilgan nuqtadan soʻnggi qism alohida baholanadi */
  const last=s.split(/(?<=[.!?…])\s+/).pop();return s+(isQ(last,lang)?'?':'.')}
function post(s,lang,o){o=o||{};let t=String(s||'').replace(/[ʻʼ‘’`´]/g,"'").trim();if(!t)return'';
  if(lang==='uz'&&window.__uzPost)return window.__uzPost.post(t,o);
  if(lang!=='ru'&&lang!=='en'){return t}
  t=commands(t,lang);
  if(o.punct!==false){t=t.split('\n').map(l=>{l=l.trim();if(!l)return l;l=commas(l,lang);if(lang==='en')l=enI(l);l=cap(l);return endMark(l,lang)}).join('\n')}
  else if(lang==='en')t=enI(t);
  return t.replace(/ +/g,' ').replace(/ ([,.;:!?…])/g,'$1').replace(/ ?\n ?/g,'\n').replace(/[’]/g,"'")}
window.__dictPost=function(t,lang,o){try{return post(t,lang,o)}catch(e){return String(t||'')}};
/* ---------- asosiy diktovka ekrani: fmt() (ext68 oʻzbekcha uchun allaqachon oʻralgan) ---------- */
try{const _fmt=fmt;fmt=function(s){const lg=(typeof recLang!=='undefined')?recLang:'';
  if((lg==='ru'||lg==='en')&&String(s||'').trim())return post(s,lg,{punct:typeof punct!=='undefined'?punct:true});return _fmt(s)}}catch(e){}
/* ---------- Sozlamalar → Diktovka: «Ovozli buyruqlar» ---------- */
const HELP={uz:['«nuqta» → .','«vergul» → ,','«soʻroq belgisi» → ?','«undov belgisi» → !','«ikki nuqta» → :','«yangi qator»','«oxirgi soʻzni oʻchir»'],
  ru:['«точка» → .','«запятая» → ,','«вопросительный знак» → ?','«восклицательный знак» → !','«двоеточие» → :','«новая строка»'],
  en:['“period” / “full stop” → .','“comma” → ,','“question mark” → ?','“exclamation mark” → !','“colon” → :','“new line”']};
function helpSheet(){pickSheet(T('Ovozli buyruqlar'),[['uz','Oʻzbekcha',HELP.uz.join(' · ')],['ru','Русский',HELP.ru.join(' · ')],['en','English',HELP.en.join(' · ')]],null,()=>{})}
function row(){const p=document.getElementById('sdPun');if(!p||document.getElementById('sdCmd112'))return;
  const b=document.createElement('button');b.type='button';b.className='row1';b.id='sdCmd112';
  b.innerHTML='<span class="ri" aria-hidden="true">'+(S(()=>svg('mic'))||'')+'</span><b>'+T('Ovozli buyruqlar')+'<small>'+T('«nuqta», «vergul», «soʻroq belgisi», «yangi qator» — uch tilda; tinish belgilari internetsiz qoʻyiladi')+'</small></b><span class="chev" aria-hidden="true">›</span>';
  b.setAttribute('aria-label',T('Ovozli buyruqlar'));b.onclick=helpSheet;
  const after=document.getElementById('sdItn')||p;after.after(b);const sm=p.querySelector('small');if(sm&&!sm.dataset.t112){sm.dataset.t112=1;sm.textContent=T('Bosh harf, vergul, nuqta va soʻroq belgisi — oʻzbek, rus va ingliz tillarida')}}
S(()=>new MutationObserver(()=>{if(document.getElementById('sdPun')&&!document.getElementById('sdCmd112'))S(row)}).observe(document.body,{childList:true,subtree:true}));
const TR={'Ovozli buyruqlar':['Голосовые команды','Voice commands'],
 '«nuqta», «vergul», «soʻroq belgisi», «yangi qator» — uch tilda; tinish belgilari internetsiz qoʻyiladi':['«точка», «запятая», «вопросительный знак», «новая строка» — на трёх языках; знаки препинания ставятся без интернета','“period”, “comma”, “question mark”, “new line” — in three languages; punctuation works offline'],
 'Bosh harf, vergul, nuqta va soʻroq belgisi — oʻzbek, rus va ingliz tillarida':['Заглавные буквы, запятые, точки и вопросительные знаки — на узбекском, русском и английском','Capitals, commas, periods and question marks — in Uzbek, Russian and English']};
try{for(const k in TR)if(!I18.map.has(k))I18.map.set(k,TR[k])}catch(e){}
window.__o112={post,commands,commas,isQ,endMark,helpSheet};
})();
