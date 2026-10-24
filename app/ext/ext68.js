/* ext68 (10.2.1): diktovka natijasini qayta ishlash — oʻzbekcha raqamlarni raqam bilan yozish (ITN), grammatik tinish belgilari,
   ovozli buyruqlar («vergul», «nuqta», «soʻroq belgisi», «yangi qator»), atoqli otlarni bosh harf bilan.
   Sozlama: LS 'itn' (raqamlar, odatiy yoqiq) va mavjud 'punct' (avto tinish). Faqat oʻzbek tili (recLang==='uz') uchun ITN/qoidalar. */
const UZP=(()=>{
  const A="'";
  const nrm=s=>s.replace(/[ʻʼ‘’`´]/g,A);
  const U={nol:0,bir:1,ikki:2,uch:3,["to"+A+"rt"]:4,besh:5,olti:6,yetti:7,sakkiz:8,["to"+A+"qqiz"]:9};
  const T={["o"+A+"n"]:10,yigirma:20,["o"+A+"ttiz"]:30,qirq:40,ellik:50,oltmish:60,yetmish:70,sakson:80,["to"+A+"qson"]:90};
  const M={yuz:100,ming:1e3,million:1e6,milliard:1e9,trillion:1e12};
  const ORD={};  // tartib son shakli → asos
  for(const w of [...Object.keys(U),...Object.keys(T),...Object.keys(M)]){
    const o=/[aeiou]$/.test(w)?w+'nchi':w+'inchi'; ORD[o]=w}
  ORD['birinchi']='bir';ORD['ikkinchi']='ikki';ORD['uchinchi']='uch';ORD['oltinchi']='olti';ORD['yettinchi']='yetti';ORD['yigirmanchi']='yigirma';
  const val=w=>w in U?U[w]:w in T?T[w]:w in M?M[w]:null;
  const isNumW=w=>val(w)!==null;
  /* ketma-ket son soʻzlari → qiymat (ikki ming yigirma olti → 2026) */
  function evalNum(ws){let total=0,cur=0,last=null;
    for(const w of ws){const v=val(w);if(v===null)return null;
      if(v===100){cur=(cur||1)*100}
      else if(v>=1000){total+=(cur||1)*v;cur=0}
      else{if(last!==null&&last<10&&v<10&&last!==0)return null;cur+=v}
      last=v}
    return total+cur}
  const MONTH=['yanvar','fevral','mart','aprel','may','iyun','iyul','avgust','sentabr','sentyabr','oktabr','oktyabr','noyabr','dekabr'];
  const ORDN=new Set(['yil','yili','yilda','yildan','yilgi','yilning','asr','asrda','asrning','sinf','sinfda','sinfga','kurs','kursda','bet','betda','modda','moddasi','moddaning','band','bandi','qism','qismi','son','soni','sonli','xona','xonada','qavat','qavatda','uy','uyda','maktab','maktabda','mavzu','dars','darsda','bob','bobda','paragraf','kun','kuni','oy','oyi','raqam','raqamli','qator','punkt','ilova','jadval','rasm']);
  const UNIT={milligramm:'mg',gramm:'g',kilogramm:'kg',mikrogramm:'mkg',millilitr:'ml',litr:'l',millimetr:'mm',santimetr:'sm',metr:'m',kilometr:'km',
    mikrolitr:'mkl',tonna:'t',gektar:'ga',sekund:'s',soniya:'s',kilovatt:'kVt',vatt:'Vt',volt:'V',amper:'A',mol:'mol',millimol:'mmol',xalqaro:null};
  const QW=new Set(['qanday','nima','nimaga','nega','qachon','qayerda','qayerga','qayerdan','kim','kimga','kimning','qancha','qaysi','necha','nechta','nahotki','qani','nimani','kimni']);
  const CONJ=['lekin','ammo','biroq','chunki','ya'+A+'ni','balki','holbuki','vaholanki','shuning uchun','shu sababli','negaki','zero'];
  const INTRO=['albatta','masalan','birinchidan','ikkinchidan','uchinchidan','xullas','demak','afsuski','aslida','nihoyat','umuman','shunday qilib','aytaylik','darvoqe','ehtimol','balki','xullasi kalom','bundan tashqari','shu bilan birga','avvalo','qisqasi'];
  const PROPER=[['o'+A+'zbekiston respublikasi vazirlar mahkamasi','O'+A+'zbekiston Respublikasi Vazirlar Mahkamasi'],['o'+A+'zbekiston respublikasi','O'+A+'zbekiston Respublikasi'],
    ['vazirlar mahkamasi','Vazirlar Mahkamasi'],['oliy majlis','Oliy Majlis'],['qoraqalpog'+A+'iston respublikasi','Qoraqalpog'+A+'iston Respublikasi'],['jahon sog'+A+'liqni saqlash tashkiloti','Jahon sog'+A+'liqni saqlash tashkiloti'],['birlashgan millatlar tashkiloti','Birlashgan Millatlar Tashkiloti']];
  const CAP=['o'+A+'zbekiston','toshkent','samarqand','buxoro','xorazm','xiva','farg'+A+'ona','andijon','namangan','qashqadaryo','surxondaryo','navoiy','jizzax','sirdaryo','guliston','qarshi','termiz','nukus','urganch',
    'qoraqalpog'+A+'iston','rossiya','moskva','qozog'+A+'iston','qirg'+A+'iziston','tojikiston','turkmaniston','afg'+A+'oniston','xitoy','yaponiya','koreya','hindiston','turkiya','germaniya','fransiya','angliya','amerika','yevropa','osiyo','afrika',
    'ramazon','navro'+A+'z','qur'+A+'on','alisher','amir','temur','bobur','ulug'+A+'bek','ibn','sino','beruniy','farobiy','xorazmiy','tashkent'];
  const esc=s=>s.replace(/[.*+?^${}()|[\]\\]/g,'\\$&');

  /* 1) ovozli buyruqlar */
  function commands(s){
    return s.replace(/\b(so'roq belgisi|savol belgisi)\b/g,'?').replace(/\bundov belgisi\b/g,'!').replace(/\bikki nuqta\b/g,':')
      .replace(/\bnuqtali vergul\b/g,';').replace(/\b(yangi qator|yangi satr|yangi xatboshi)\b/g,'\n').replace(/\bvergul\b/g,',').replace(/\bnuqta\b/g,'.')
      .replace(/\b(qavs ochiladi|qavsni och)\b/g,'(').replace(/\b(qavs yopiladi|qavsni yop)\b/g,')').replace(/\bdefis\b/g,'-')
      .replace(/\s+([,.;:!?)])/g,'$1').replace(/\(\s+/g,'(').replace(/[ \t]*\n[ \t]*/g,'\n')}

  /* 2) raqamlar */
  function numbers(s){
    const tok=s.split(/(\s+)/);const W=[];for(let i=0;i<tok.length;i+=2)W.push(tok[i]);
    const out=[];let i=0;
    const low=w=>(w||'').toLowerCase();
    while(i<W.length){
      const w0=low(W[i]);
      // son soʻzlari ketma-ketligi (oxirgisi tartib son yoki -ta qoʻshimchali boʻlishi mumkin)
      let j=i,ws=[],ord=false,ta=false;
      while(j<W.length){const w=low(W[j]);
        if(isNumW(w)){ws.push(w);j++;continue}
        if(ORD[w]){ws.push(ORD[w]);ord=true;j++;break}
        const mt=w.match(/^(.+?)(ta|tasi|tadan|taga|tani)$/);if(mt&&isNumW(mt[1])&&ws.length+1>0){ws.push(mt[1]);ta=mt[2];j++;break}
        break}
      if(!ws.length){out.push(W[i]);i++;continue}
      let v=evalNum(ws);
      if(v===null){out.push(W[i]);i++;continue}
      // oʻnli kasr: «X butun Y» (yoki «nol butun …»)
      if(!ord&&!ta&&low(W[j])==='butun'){let k=j+1,ws2=[];while(k<W.length&&isNumW(low(W[k]))){ws2.push(low(W[k]));k++}
        const v2=ws2.length?evalNum(ws2):null;
        if(v2!==null){const lead=ws2[0]==='nol'?'0':'';out.push(v+','+lead+v2);i=k;continue}}
      // oddiy kasr: «uchdan bir», «toʻrtdan uch»
      const nx=low(W[j]);
      const single=ws.length===1&&!ord&&!ta;
      const next=low(W[j]),nn=low(W[j+1]);
      if(ord){
        const keep=v<=10&&!(MONTH.includes(next)||ORDN.has(next));
        if(keep){out.push(W.slice(i,j).join(' '));i=j;continue}
        if(next&&(MONTH.includes(next)||ORDN.has(next))){out.push(v+'-'+W[j]);i=j+1;continue}
        out.push(v+'-');i=j;continue}
      if(ta){out.push(v+' '+ta);i=j;continue}
      // «bir» yolgʻiz — odatda «bitta / qandaydir» maʼnosida: oʻzgarmaydi (birlik/foiz/yil bilan kelsa — raqam)
      const unitNext=next==='foiz'||next==='foizga'||next==='foizi'||UNIT[next]!==undefined||next==='gradus'||next==='yil'||next==='yili'||MONTH.includes(next)||next==='soat'||next==='daqiqa'||next==='so'+A+'m'||next==='dollar';
      if(single&&w0==='bir'&&!unitNext){out.push(W[i]);i++;continue}
      // sana: «oʻn toʻqqiz dekabr» → «19-dekabr»; yil: «2026 yil» → «2026-yil»
      if(MONTH.includes(next)){out.push(v+'-'+W[j]);i=j+1;continue}
      if(/^yil(i|da|dan|ga|gi|ning)?$/.test(next)&&v>=1000){out.push(v+'-'+W[j]);i=j+1;continue}
      out.push(v>=10000?String(v).replace(/\B(?=(\d{3})+(?!\d))/g,' '):String(v));i=j}
    let r=out.join(' ');
    // foiz, gradus, birliklar (faqat raqamdan keyin)
    r=r.replace(/(\d)\s+foiz(\b|ga|i|dan)/g,(m,d,suf)=>d+' %'+(suf&&suf!==''?'':'')).replace(/(\d)\s+gradus\s+(selsiy|tselsiy)/g,'$1 °C').replace(/(\d)\s+gradus\b/g,'$1°');
    const UN=Object.keys(UNIT).filter(k=>UNIT[k]);
    const ure=new RegExp('(\\d)\\s+('+UN.join('|')+')(?:\\s+(?:taqsim|bo'+A+'lu?\\s*)\\s*('+UN.join('|')+'))?\\b','g');
    r=r.replace(ure,(m,d,u1,u2)=>d+' '+UNIT[u1]+(u2?'/'+UNIT[u2]:''));
    return r}

  /* 3) grammatik tinish belgilari */
  function punct(s,final){
    let t=s;
    for(const c of CONJ){t=t.replace(new RegExp('([^,.;:!?\\s(])\\s+('+esc(c)+')\\b','g'),'$1, $2')}
    for(const c of INTRO){t=t.replace(new RegExp('^('+esc(c)+')\\s+(?!,)','i'),'$1, ')}
    return t}
  function caps(s){
    let t=s;
    for(const [a,b] of PROPER)t=t.replace(new RegExp('\\b'+esc(a)+'\\b','gi'),b);
    for(const w of CAP)t=t.replace(new RegExp('(^|[^\\p{L}'+A+'])('+esc(w)+')(?=[\\p{L}'+A+']*)','giu'),(m,p,x)=>p+x[0].toUpperCase()+x.slice(1));
    return t}
  function endMark(t){
    const s=t.replace(/[\s]+$/,'');if(!s)return s;if(/[.!?…:;,]$/.test(s))return s;
    const ws=s.toLowerCase().split(/\s+/);const last=ws[ws.length-1].replace(/[^a-z'ʻ]/g,'');
    const q=/(mi|mikan|misiz|misan|mizmi|chi|-chi)$/.test(last)&&last.length>3||QW.has(ws[0])||QW.has(ws[1]||'')||(ws.length<=3&&QW.has(last));
    return s+(q?'?':'.')}
  function cap1(t){return t.replace(/^(\s*)([\p{L}])/u,(m,a,b)=>a+b.toUpperCase()).replace(/([.!?]\s+|\n)([\p{L}])/gu,(m,a,b)=>a+b.toUpperCase())}
  function post(s,o){o=o||{};let t=nrm(String(s||'')).trim();if(!t)return'';
    t=commands(t);
    if(o.itn!==false)t=numbers(t);
    if(o.punct!==false){t=punct(t);t=caps(t);t=cap1(t);t=endMark(t)}
    return t.replace(/ +/g,' ').replace(/ ([,.;:!?%])/g,(m,c)=>c==='%'?' %':c)}
  return {post,numbers,commands,punct,caps,endMark}
})();
window.__uzPost=UZP;
let itnOn=LS.get('itn',true);
try{const _fmt=fmt;fmt=function(s){
  if(typeof recLang!=='undefined'&&recLang==='uz'){const r=UZP.post(s,{itn:itnOn,punct:punct});return r}
  return _fmt(s)}}catch(e){}
/* sozlamalar: «Raqamlarni raqam bilan yozish» */
try{const _sr68=setRender;setRender=function(){_sr68();const p=$('sdPun');if(!p||$('sdItn'))return;
  const d=document.createElement('div');d.innerHTML=tglRow('sdItn','pen','Raqamlarni raqam bilan yozish',itnOn,'«ikki ming yigirma oltinchi yil» → «2026-yil», «besh foiz» → «5 %» (oʻzbekcha)');
  const row=d.firstElementChild;p.after(row);row.onclick=()=>{itnOn=!itnOn;LS.set('itn',itnOn);try{setRender()}catch(e){}};try{i18Tree(row)}catch(e){}}}catch(e){}
try{const T68={'Raqamlarni raqam bilan yozish':['Писать числа цифрами','Write numbers as digits'],'«ikki ming yigirma oltinchi yil» → «2026-yil», «besh foiz» → «5 %» (oʻzbekcha)':['«ikki ming yigirma oltinchi yil» → «2026-yil», «besh foiz» → «5 %» (узбекский)','“ikki ming yigirma oltinchi yil” → “2026-yil”, “besh foiz” → “5 %” (Uzbek)'],
  'Bosh harf va nuqta avtomatik qoʻyiladi':['Заглавные буквы и знаки препинания по правилам','Capitals and punctuation by grammar rules']};for(const k in T68)I18.map.set(k,T68[k])}catch(e){}
