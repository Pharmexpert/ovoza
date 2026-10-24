/* ext72 (10.2.3): Oʻquvchi — testerlar takliflari.
   1) PDF sahifasini tuzilma boʻyicha oʻqish: kolontitul, sahifa raqami, mualliflik huquqi qatori, sahifa osti izohlari va manbalar
      (kichik shrift), izoh raqamlari (yuqori indeks) ovozdan chiqariladi; jadvallar alohida ajratiladi.
   2) Jadval raqamlari ketma-ket oʻqilmaydi: oʻrniga qisqa xulosa (Claude kaliti boʻlsa — AI xulosa, boʻlmasa qator/ustun soni).
   3) Havolalar (http…, www…), «/ / /», nuqta-chiziq qatorlari, kichik bosh harf nuqsonlari («NewfouNdlaNd») tozalanadi;
      sarlavhalarga gap oxiri qoʻyiladi — ovoz pauza qiladi va intonatsiya tushadi.
   4) Soʻzma-soʻz ajratish (karaoke) va katta subtitr: oʻqilayotgan soʻz yoritiladi; pauzada gap tuzilishini koʻrish,
      soʻzga bosib lugʻat kartasini ochish mumkin. Telefon TTS — aniq soʻz vaqti (onRangeStart), boshqa ovozlarda — moslashuvchi taxmin. */
(function(){
const T=s=>{try{return t18(s)}catch(e){return s}};
const O=()=>window.__o34||{},R=()=>O().R||{};
const D={on:1,hf:1,notes:'skip',tbl:'sum',ai:0,kar:1,big:0};
let C=Object.assign({},D,(()=>{try{return LS.get('rd72',{})||{}}catch(e){return {}}})());
const save=()=>{try{LS.set('rd72',C)}catch(e){}};
const $$=id=>document.getElementById(id);
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'})[c]);

/* ---------------- matn tozalash (koʻrsatish va ovoz uchun umumiy) ---------------- */
const NUMTOK=/^[(\-–−+]?[$€£¥]?\d[\d.,]*%?\)?[,;:]?$|^(?:N\/A|n\/a|—|–)$/;
const isNum=t=>NUMTOK.test(t);
const CAP_RE=/[\p{L}]*\p{Ll}\p{Lu}[\p{L}]*/gu;
/* kichik bosh harf (small caps) shriftidan kelgan nuqson: «NewfouNdlaNd aNd labrador» — kamida 2 ta boʻlsa tuzatiladi */
function fixCaps(t){const m=t.match(CAP_RE);if(!m||m.length<2)return t;
  return t.replace(CAP_RE,w=>/^(?:Mc|Mac|O')/.test(w)?w:w[0]+w.slice(1).toLowerCase())}
const LINKW={uz:'havola',ru:'ссылка',en:'link'};
function cleanSay(s,lang){let t=String(s||'');
  t=t.replace(/\b(?:https?:\/\/|www\.)\s?[^\s,;)"»”]+/gi,' '+(LINKW[lang]||LINKW.en)+' ').replace(/\b[\w.+-]+@[\w-]+\.[\w.]+\b/g,' '+(LINKW[lang]||LINKW.en)+' ');
  t=t.replace(/(?:(?:havola|ссылка|link)[ ,;.:]*){2,}/gi,(LINKW[lang]||LINKW.en)+' ');
  t=t.replace(/\b(and|or)\/(or|and)\b/gi,'$1 $2').replace(/(?<=\p{L})\/(?=\p{L})/gu,' ').replace(/\s*\/{2,}\s*/g,' ').replace(/(^|\s)\/(?=\s|$)/g,' ');
  t=t.replace(/[*_=~#|\\]{2,}/g,' ').replace(/\.{4,}|…{2,}/g,' ').replace(/(^|\s)[•·▪●◦■□►▸‣–-](?=\s)/g,' ');
  t=fixCaps(t);
  const letters=t.replace(/[^\p{L}]/gu,'');if(letters.length>12&&letters===letters.toUpperCase()&&/\p{Lu}/u.test(letters)&&t.split(/\s+/).length>=2)
    t=t.toLowerCase().replace(/^(\s*\p{L})/u,c=>c.toUpperCase());
  t=t.replace(/\s{2,}/g,' ').trim();
  if(t&&/[\p{L}\d]$/u.test(t)&&!/[.!?…:;]["»”’')\]]*$/.test(t))t+='.';
  return t}
function numHeavy(s){const tk=String(s).trim().split(/\s+/);if(tk.length<4)return false;const n=tk.filter(isNum).length;const L=(s.match(/\p{L}/gu)||[]).length;
  return (n>=5&&n/tk.length>=0.5)||(s.length>30&&n>=4&&L/s.length<0.25)}

/* ---------------- PDF sahifa tahlili ---------------- */
const CAPTION=/^(?:table|exhibit|figure|fig\.|chart|jadval|rasm|таблица|табл\.|рисунок|рис\.|диаграмма)\s*[\dIVXLC]+(?:[.\-–]\d+)*/i;
const COPY=/©|copyright|all rights reserved|may not be copied|electronic rights|third.party content|suppressed from the e-?book|scanned,? or duplicated|третьих лиц|все права защищены|barcha huquqlar/i;
const TBL=new Map();   /* tekis matn → jadval yozuvi */
function rowOf(l){const tk=l.s.trim().split(/\s+/);const n=tk.filter(isNum).length;return (n>=3&&n/tk.length>=0.5)||(l.cells.length>=4&&n>=2)}
function page(tc,vp,pno,bid){
  const items=(tc&&tc.items)||[];const L=[];let cur=null;
  const toTop=(x,y)=>{try{return vp.convertToViewportPoint(x,y)[1]}catch(e){return (vp.height||800)-y}};
  for(const it of items){if(it.str==null)continue;const tr=it.transform||[1,0,0,1,0,0];
    const h=Math.abs(it.height||Math.hypot(tr[2],tr[3]))||10,x=tr[4],y=tr[5],w=it.width||0,str=it.str;
    if(cur&&str.trim()&&/^[\d,*†‡]{1,4}$/.test(str.trim())&&h<0.8*cur.h&&y-cur.y>0.15*cur.h&&y-cur.y<cur.h){cur.sup=1;if(it.hasEOL){L.push(cur);cur=null}continue}  /* izoh raqami (yuqori indeks) */
    if(cur&&str.trim()&&Math.abs(y-cur.y)>Math.max(2,0.5*Math.min(h,cur.h))){L.push(cur);cur=null}
    if(str.trim()||cur){if(!cur)cur={y,x0:x,x1:x+w,h:0,n:0,hs:0,parts:[]};
      cur.parts.push({s:str,x,w,h});cur.x0=Math.min(cur.x0,x);cur.x1=Math.max(cur.x1,x+w);const k=str.replace(/\s/g,'').length;cur.n+=k;cur.hs+=h*k}
    if(it.hasEOL&&cur){L.push(cur);cur=null}}
  if(cur)L.push(cur);
  L.forEach(l=>{l.h=l.n?l.hs/l.n:10;l.top=toTop(l.x0,l.y);let s='',cells=[],cell='',pe=null;
    l.parts.forEach(p=>{if(pe!=null){const gap=p.x-pe;if(gap>1.2*l.h){cells.push(cell.trim());cell=''}
        if(gap>0.15*l.h&&!/\s$/.test(s)&&!/^\s/.test(p.s)){s+=' ';cell+=' '}}
      s+=p.s;cell+=p.s;pe=p.x+p.w});cells.push(cell.trim());l.s=s.replace(/\s+/g,' ').trim();l.cells=cells.filter(Boolean)});
  const lines=L.filter(l=>l.s);if(!lines.length)return '';
  /* asosiy shrift oʻlchami: belgilar soni boʻyicha vaznli mediana */
  const hs=lines.filter(l=>l.n>=3).map(l=>[l.h,l.n]).sort((a,b)=>a[0]-b[0]);let tot=hs.reduce((a,b)=>a+b[1],0),acc=0,B=10;for(const [h,n] of hs){acc+=n;if(acc>=tot/2){B=h;break}}
  const H=vp.height||800;
  /* jadval bloklari */
  lines.forEach(l=>l.row=rowOf(l));
  const kind=new Array(lines.length).fill('');
  for(let i=0;i<lines.length;i++){if(!lines[i].row||kind[i])continue;let j=i,rows=0,glue=0,end=i;
    while(j<lines.length){const l=lines[j];if(l.row){rows++;glue=0;end=j}else if(l.s.length<45&&!/[.!?]$/.test(l.s)&&!CAPTION.test(l.s)&&++glue<=2){}else break;j++}
    if(rows<3)continue;let st=i,hdr=0;while(st>0&&hdr<10){const l=lines[st-1];if(kind[st-1]||l.row||CAPTION.test(l.s)||l.s.length>70||/[.!?]$/.test(l.s))break;st--;hdr++}
    for(let k=st;k<=end;k++)kind[k]='t';i=end}
  lines.forEach((l,i)=>{if(kind[i])return;const edge=l.top<H*0.075||l.top>H*0.925;
    if(C.hf&&((edge&&(l.s.length<=90||COPY.test(l.s)))||/^(?:page\s*|стр\.?\s*|bet\s*)?\d{1,4}$/i.test(l.s)||(COPY.test(l.s)&&l.h<0.97*B))){kind[i]='hf';return}
    if(CAPTION.test(l.s)){kind[i]='cap';return}
    if(l.h<0.83*B&&C.notes!=='read')kind[i]='note'});
  for(let i=1;i<lines.length;i++)if(kind[i]===''&&kind[i-1]==='cap'&&lines[i].s.length>25&&lines[i].h<0.97*B&&i+1<lines.length&&kind[i+1]==='t')kind[i]='cap';
  /* paragraflar */
  const gaps=[];for(let i=1;i<lines.length;i++)if(!kind[i]&&!kind[i-1])gaps.push(Math.abs(lines[i].top-lines[i-1].top));
  const med=gaps.length?gaps.slice().sort((a,b)=>a-b)[gaps.length>>1]:B*1.3;
  const anyCaps=(lines.map(l=>l.s).join(' ').match(CAP_RE)||[]).length>=2;
  const fx=s=>anyCaps?s.replace(CAP_RE,w=>/^(?:Mc|Mac|O')/.test(w)?w:w[0]+w.slice(1).toLowerCase()):s;
  let out='',prevK=null,prevL=null,notes=[],tb=null;
  const flushT=()=>{if(!tb)return;const txt=tb.lines.map(l=>fx(l.s)).join('\n');const flat=txt.replace(/\s+/g,' ').trim();
    const rows=tb.lines.filter(l=>l.row),nn=rows.map(l=>l.s.split(/\s+/).filter(isNum).length).sort((a,b)=>a-b),cols=Math.max(Math.max(...rows.map(l=>l.cells.length),0),nn.length?nn[nn.length>>1]+1:0);
    const e={flat,cap:tb.cap||'',hdr:tb.lines.filter(l=>!l.row).map(l=>l.s).join(' '),rows:rows.map(l=>l.cells),nr:rows.length,nc:cols,key:(bid||'')+':'+pno+':'+flat.length+':'+flat.slice(0,40)};
    TBL.set(flat,e);if(TBL.size>400)TBL.delete(TBL.keys().next().value);aiQueue(e);
    out+=(out?'\n\n':'')+txt;tb=null};
  let lastCap='';
  lines.forEach((l,i)=>{const k=kind[i];
    if(k==='hf')return;
    if(k==='note'){notes.push(fx(l.s));return}
    if(k==='t'){if(!tb)tb={lines:[],cap:lastCap};tb.lines.push(l);prevK='t';prevL=l;return}
    flushT();
    const s=fx(l.s);
    const brk=!out||prevK!==k||(prevL&&Math.abs(l.top-prevL.top)>med*1.45)||(prevL&&(l.h>1.15*B)!==(prevL.h>1.15*B));
    if(k==='cap'&&prevK!=='cap')lastCap='';if(k==='cap')lastCap+=(lastCap?' ':'')+s;else lastCap='';
    if(brk)out+=(out?'\n\n':'')+s;else{out=out.replace(/(\p{L})-$/u,'$1');out+=(/-$/.test(out)?'':' ')+s}
    prevK=k;prevL=l});
  flushT();
  if(notes.length&&C.notes==='end'){const lg=R().lang||'en';out+=(out?'\n\n':'')+({uz:'Izohlar',ru:'Примечания',en:'Notes'}[lg]||'Notes')+': '+notes.join(' ').replace(/(\p{L})- (\p{L})/gu,'$1$2')}
  return out}

/* ---------------- jadval xulosasi (AI — foydalanuvchining Claude kaliti bilan, ixtiyoriy) ---------------- */
const AIC=(()=>{try{return LS.get('tblAi',{})||{}}catch(e){return {}}})();
const AIQ=[];let aiBusy=false;
const hkey=s=>{let h=5381;for(let i=0;i<s.length;i++)h=((h<<5)+h+s.charCodeAt(i))|0;return 'k'+(h>>>0).toString(36)+s.length};
function aiQueue(e){if(!C.ai||!(window.__ai&&window.__ai.has&&window.__ai.has()))return;e.h=e.h||hkey(e.flat);if(AIC[e.h]){e.ai=AIC[e.h];return}
  if(AIQ.some(x=>x.h===e.h))return;AIQ.push(e);aiRun()}
async function aiRun(){if(aiBusy||!AIQ.length)return;aiBusy=true;const e=AIQ.shift();
  try{const lg=R().lang||'en',LN={uz:'Uzbek (Latin script)',ru:'Russian',en:'English'}[lg]||'English';
    const tbl=(e.cap?'Caption: '+e.cap+'\n':'')+(e.hdr?'Header: '+e.hdr+'\n':'')+e.rows.map(r=>r.join(' | ')).join('\n');
    const a=await window.__ai.ask('You turn a data table from a book into a short spoken conclusion for someone listening to the book. Answer in '+LN+'. 2-3 short sentences, at most 60 words, plain text without lists or markdown. State what the table shows and its most important pattern, leaders or extremes; round the numbers. No preamble.',tbl.slice(0,6000),{max:300});
    const t=String(a||'').replace(/[*#_`]/g,'').trim();if(t){e.ai=t;AIC[e.h]=t;const ks=Object.keys(AIC);if(ks.length>150)delete AIC[ks[0]];try{LS.set('tblAi',AIC)}catch(x){}}}
  catch(x){}aiBusy=false;setTimeout(aiRun,300)}
function tableSay(e,lang){if(e.ai)return e.ai;const r=e.nr,c=e.nc;
  if(lang==='uz')return 'Jadval: '+r+' qator'+(c>1?', '+c+' ustun':'')+'. Raqamlar ovoz chiqarib oʻqilmaydi.';
  if(lang==='ru')return 'Таблица: строк — '+r+(c>1?', столбцов — '+c:'')+'. Числа не зачитываются.';
  return 'Table with '+r+' rows'+(c>1?' and '+c+' columns':'')+'. The numbers are not read aloud.'}
/* EPUB/HTML jadvallari */
const DOMT=new WeakMap();
function domTable(tb){let e=DOMT.get(tb);if(e)return e;const rows=[...tb.querySelectorAll('tr')].map(tr=>[...tr.children].map(c=>c.textContent.replace(/\s+/g,' ').trim()));
  const cap=(tb.querySelector('caption')||{}).textContent||'';const flat=tb.textContent.replace(/\s+/g,' ').trim();
  e={flat,cap:cap.trim(),hdr:'',rows,nr:rows.length,nc:Math.max(0,...rows.map(r=>r.length))};DOMT.set(tb,e);aiQueue(e);return e}
function tableOf(s,span){if(C.tbl!=='sum')return null;
  if(span&&span.closest){const tb=span.closest('table');if(tb&&tb.querySelectorAll('tr').length>=2)return domTable(tb)}
  if(s.length>3)for(const [flat,e] of TBL)if(flat.includes(s))return e;return null}
const NUMSAY={uz:'Raqamli maʼlumotlar oʻtkazib yuborildi.',ru:'Числовые данные пропущены.',en:'Numeric data skipped.'};
/** Ovozga beriladigan roʻyxat (uzunligi va tartibi R.sents bilan bir xil — ajratish indekslari saqlanadi). */
function speak(sents,lang,spans){if(!C.on)return sents;let prevT=null,prevN=false;
  return (sents||[]).map((s,i)=>{const sp=spans&&spans[i]&&spans[i][0];const e=tableOf(String(s||''),sp);
    if(e){const r=e===prevT?'':tableSay(e,lang);prevT=e;prevN=false;return r}prevT=null;
    if(C.tbl==='sum'&&numHeavy(s)){const r=prevN?'':(NUMSAY[lang]||NUMSAY.en);prevN=true;return r}prevN=false;
    return cleanSay(s,lang)})}

/* ---------------- soʻzma-soʻz ajratish va katta subtitr ---------------- */
let K={i:-1,t0:0,words:[],cps:14,timer:0,last:null,nat:false,on:-1};
function stopK(){clearInterval(K.timer);K.timer=0}
function render(i){const r=R(),st=$$('krSubt');if(!st||!r.sents)return;const txt=r.sents[i]||'';
  const ws=txt.split(/(\s+)/);let h='',n=0;
  ws.forEach(w=>{if(/^\s+$/.test(w)||!w){h+=esc(w);return}h+='<span class="kw" data-w="'+(n++)+'">'+esc(w)+'</span>'});
  st.innerHTML='<span class="noi18n kwl">'+h+'</span>'+(r.kind==='pdf'&&!r.txt?'<small>'+T('sahifa')+' '+r.pg+'</small>':'');
  st.classList.add('on');st.classList.toggle('big',!!C.big)}
/* matn rejimi / EPUB: soʻz matnning oʻzida yoritiladi (CSS Custom Highlight API) */
function inlineWords(i){const r=R(),sp=(r.spans||[])[i]||[],out=[];
  sp.forEach(el=>{const tw=document.createTreeWalker(el,NodeFilter.SHOW_TEXT);while(tw.nextNode()){const n=tw.currentNode,v=n.nodeValue,re=/\S+/g;let m;while((m=re.exec(v)))out.push([n,m.index,m.index+m[0].length])}});return out}
const HL=(()=>{try{return typeof Highlight==='function'&&window.CSS&&CSS.highlights?1:0}catch(e){return 0}})();
function hi(w){if(w===K.on)return;K.on=w;const st=$$('krSubt');
  if(st&&st.classList.contains('on')){const o=st.querySelector('.kw.on');if(o)o.classList.remove('on');const e=st.querySelector('.kw[data-w="'+w+'"]');
    if(e){e.classList.add('on');if(C.big){const a=st.getBoundingClientRect(),b=e.getBoundingClientRect();if(b.bottom>a.bottom-8||b.top<a.top+8)e.scrollIntoView({block:'center'})}}}
  if(HL&&K.iw&&K.iw.length){const j=Math.min(K.iw.length-1,Math.round(w*K.iw.length/Math.max(1,K.words.length)));const [n,a,z]=K.iw[j];
    try{const rg=document.createRange();rg.setStart(n,a);rg.setEnd(n,z);CSS.highlights.set('kw72',new Highlight(rg))}catch(e){}}}
function clearHl(){try{HL&&CSS.highlights.delete('kw72')}catch(e){}}
function onIdx(i){const r=R();if(!r.playing)return;const now=Date.now();
  if(K.last&&K.last.i===i-1&&K.last.n>8){const el=(now-K.last.t)/1000;if(el>0.4){const c=K.last.n/el;if(c>4&&c<45)K.cps=K.cps*0.6+c*0.4}}
  const txt=(r.sents||[])[i]||'';K.last={i,t:now,n:txt.length};K.i=i;K.nat=false;K.on=-1;stopK();clearHl();
  if(!C.kar){K.iw=null;return}
  const pdfImg=r.kind==='pdf'&&!r.txt;
  K.words=[];let pos=0;txt.split(/(\s+)/).forEach(w=>{if(w&&!/^\s+$/.test(w))K.words.push([pos,pos+w.length]);pos+=w.length});
  if(pdfImg||C.big)render(i);
  K.iw=pdfImg?null:inlineWords(i);
  hi(0);
  K.timer=setInterval(()=>{if(K.nat||!R().playing){if(!R().playing)stopK();return}const p=(Date.now()-K.last.t)/1000*K.cps;
    let w=0;while(w<K.words.length-1&&K.words[w+1][0]<=p)w++;hi(w)},90)}
function onWord(a){const [i,k,n]=String(a).split(':').map(Number);if(i!==K.i||!K.words.length)return;K.nat=true;hi(Math.min(K.words.length-1,Math.round(k/Math.max(1,n)*K.words.length)))}
function hook(){const A=window.App;if(!A||!A.onRead||A.onRead.__o72)return;const _r=A.onRead;
  const f=function(ev,a){const r=_r.apply(this,arguments);try{if(ev==='idx')onIdx(+a);else if(ev==='word')onWord(a);else if(ev==='done'||ev==='error'){stopK();clearHl()}}catch(e){}return r};f.__o72=1;A.onRead=f}
hook();setTimeout(hook,200);setTimeout(hook,1500);
/* subtitrga bosish: soʻz — lugʻat kartasi (katta rejimda), boshqa joy — katta/kichik rejim */
document.addEventListener('click',e=>{const st=e.target.closest&&e.target.closest('#krSubt');if(!st)return;const w=e.target.closest('.kw');
  if(w&&C.big&&window.__o51&&window.__o51.cardFor){try{window.__o51.cardFor(w.textContent.replace(/^[^\p{L}\d]+|[^\p{L}\d]+$/gu,''),R().lang,st.textContent)}catch(x){}return}
  C.big=C.big?0:1;save();st.classList.toggle('big',!!C.big)},true);

/* ---------------- sozlamalar (Ovoz boʻlimi) ---------------- */
function controls(el){if(!el)return;const chip=(id,arr,v)=>'<div class="chips" id="'+id+'">'+arr.map(([k,t])=>'<button class="'+(String(v)===k?'on':'')+'" data-v="'+k+'">'+T(t)+'</button>').join('')+'</div>';
  const aiOk=!!(window.__ai&&window.__ai.has&&window.__ai.has());
  el.innerHTML='<div class="sec72"><b>'+T('Aqlli oʻqish')+'</b>'+
   '<label class="ksw"><input type="checkbox" id="k72on"'+(C.on?' checked':'')+'> '+T('Kitob tuzilmasini hisobga olish (havolalar, belgilar, sarlavhalar)')+'</label>'+
   '<label class="ksw"><input type="checkbox" id="k72hf"'+(C.hf?' checked':'')+'> '+T('Kolontitul, sahifa raqami va mualliflik qatorini oʻqimaslik')+'</label>'+
   '<div class="kv"><span>'+T('Izohlar va manbalar')+'</span>'+chip('k72nt',[['skip','Oʻtkazish'],['end','Sahifa oxirida'],['read','Matn ichida']],C.notes)+'</div>'+
   '<div class="kv"><span>'+T('Jadvallar')+'</span>'+chip('k72tb',[['sum','Qisqa xulosa'],['read','Toʻliq oʻqish']],C.tbl)+'</div>'+
   '<label class="ksw"><input type="checkbox" id="k72ai"'+(C.ai?' checked':'')+(aiOk?'':' disabled')+'> '+T('Jadval xulosasini AI (Claude) tuzsin')+(aiOk?'':' <small class="muted">— '+T('Claude kaliti ulanmagan')+'</small>')+'</label>'+
   '<label class="ksw"><input type="checkbox" id="k72kr"'+(C.kar?' checked':'')+'> '+T('Oʻqilayotgan soʻzni ajratib koʻrsatish')+'</label>'+
   '<label class="ksw"><input type="checkbox" id="k72bg"'+(C.big?' checked':'')+'> '+T('Katta subtitr (gap tuzilishini koʻrish)')+'</label></div>';
  const re=()=>{try{O().ptClear&&O().ptClear()}catch(e){}TBL.clear()};
  const cb=(id,k,f)=>{const i=$$(id);if(i)i.onchange=()=>{C[k]=i.checked?1:0;save();f&&f()}};
  cb('k72on','on',re);cb('k72hf','hf',re);cb('k72ai','ai');cb('k72kr','kar',()=>{if(!C.kar)stopK()});cb('k72bg','big',()=>{const s=$$('krSubt');if(s)s.classList.toggle('big',!!C.big)});
  const ch=(id,k,f)=>{const g=$$(id);if(g)g.onclick=e=>{const b=e.target.closest('button');if(!b)return;C[k]=b.dataset.v;save();g.querySelectorAll('button').forEach(x=>x.classList.toggle('on',x===b));f&&f()}};
  ch('k72nt','notes',re);ch('k72tb','tbl');
  const nt=document.createElement('small');nt.className='muted';nt.style.display='block';nt.textContent=T('PDF sozlamalari keyingi sahifadan qoʻllanadi');el.querySelector('.sec72').appendChild(nt)}

const TR={'Aqlli oʻqish':['Умное чтение','Smart reading'],'Kitob tuzilmasini hisobga olish (havolalar, belgilar, sarlavhalar)':['Учитывать структуру книги (ссылки, символы, заголовки)','Respect book structure (links, symbols, headings)'],
 'Kolontitul, sahifa raqami va mualliflik qatorini oʻqimaslik':['Не читать колонтитулы, номера страниц и строку об авторских правах','Skip running heads, page numbers and copyright lines'],
 'Izohlar va manbalar':['Сноски и источники','Footnotes and sources'],'Oʻtkazish':['Пропускать','Skip'],'Sahifa oxirida':['В конце страницы','At page end'],'Matn ichida':['В тексте','Inline'],
 'Jadvallar':['Таблицы','Tables'],'Qisqa xulosa':['Краткий вывод','Short summary'],'Toʻliq oʻqish':['Читать полностью','Read in full'],
 'Jadval xulosasini AI (Claude) tuzsin':['Вывод по таблице делает ИИ (Claude)','Let AI (Claude) summarise tables'],'Claude kaliti ulanmagan':['ключ Claude не подключён','Claude key not connected'],
 'Oʻqilayotgan soʻzni ajratib koʻrsatish':['Подсвечивать читаемое слово','Highlight the word being read'],'Katta subtitr (gap tuzilishini koʻrish)':['Крупные субтитры (видеть строение фразы)','Large subtitles (see sentence structure)'],
 'PDF sozlamalari keyingi sahifadan qoʻllanadi':['Настройки PDF применяются со следующей страницы','PDF settings apply from the next page']};
try{for(const k in TR)I18.map.set(k,TR[k])}catch(e){}
window.__o72={on:()=>!!C.on,page,speak,cleanSay,numHeavy,fixCaps,tableSay,controls,TBL,cfg:()=>C,set:(k,v)=>{C[k]=v;save()},K:()=>K};
})();
