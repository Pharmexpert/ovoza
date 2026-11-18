/* ===================== 11.9 · ext94: Eksport (TXT, DOCX, PDF) va Kirill ↔ Lotin bir bosishda =====================
   • Daftar (diktovka) panelida va qayd muharririda «Eksport» tugmasi → TXT / Word (DOCX) / PDF / Kirill → Lotin / Lotin → Kirill.
   • DOCX — JS da yasaladi (OOXML: [Content_Types].xml, _rels/.rels, word/document.xml; ZIP «stored», CRC-32), tashqi kutubxona yoʻq.
   • PDF — matn canvas sahifalariga (A4, 11 pt ga mos) chiziladi va mavjud __scan.makePdf orqali saqlanadi (oʻzbek harflari toʻgʻri chiqadi).
   • Lotin → Kirill: oʻ/gʻ (barcha tutuq shakllari), sh, ch, ng, yo/yu/ya/ye, soʻz boshidagi e → э, tutuq belgisi → ъ. Kirill → Lotin: ext51 uzLat. */
(function(){
const T=s=>{try{return t18(s)}catch(e){return s}};
const safe=f=>{try{return f()}catch(e){return null}};
/* ---------- Lotin → Kirill ---------- */
const AP="[ʻ'‘’`ʼ]";
function uzCyr(s){
  const up=(src,dst)=>src===src.toUpperCase()&&src!==src.toLowerCase()?(src.length>1&&src[1]===src[1].toLowerCase()?dst[0].toUpperCase()+dst.slice(1):dst.toUpperCase()):dst;
  let t=String(s);
  t=t.replace(new RegExp('o'+AP,'gi'),m=>up(m[0],'ў')).replace(new RegExp('g'+AP,'gi'),m=>up(m[0],'ғ'));
  t=t.replace(/sh|ch|yo|yu|ya/gi,m=>up(m,{sh:'ш',ch:'ч',yo:'ё',yu:'ю',ya:'я'}[m.toLowerCase()]));
  t=t.replace(/(^|[^\p{L}])(ye|e)/giu,(m,p,e)=>p+up(e,e.toLowerCase()==='ye'?'е':'э'));
  t=t.replace(new RegExp(AP,'g'),'ъ');
  const M={a:'а',b:'б',d:'д',e:'е',f:'ф',g:'г',h:'ҳ',i:'и',j:'ж',k:'к',l:'л',m:'м',n:'н',o:'о',p:'п',q:'қ',r:'р',s:'с',t:'т',u:'у',v:'в',x:'х',y:'й',z:'з',c:'с',w:'в'};
  return t.replace(/[a-z]/gi,c=>{const r=M[c.toLowerCase()];return c===c.toUpperCase()?r.toUpperCase():r})}
function uzLatin(s){const f=safe(()=>window.__o51.uzLat);return f?f(s):s}
/* ---------- DOCX (ZIP stored) ---------- */
const CRC=(()=>{const t=new Uint32Array(256);for(let n=0;n<256;n++){let c=n;for(let k=0;k<8;k++)c=c&1?0xEDB88320^(c>>>1):c>>>1;t[n]=c>>>0}
  return u=>{let c=0xFFFFFFFF;for(let i=0;i<u.length;i++)c=t[(c^u[i])&255]^(c>>>8);return (c^0xFFFFFFFF)>>>0}})();
function zip(files){const enc=new TextEncoder(),parts=[],cen=[];let off=0;
  const u16=n=>[n&255,(n>>8)&255],u32=n=>[n&255,(n>>8)&255,(n>>16)&255,(n>>>24)&255];
  for(const [name,txt] of files){const nm=enc.encode(name),d=enc.encode(txt),c=CRC(d);
    const lh=new Uint8Array([0x50,0x4b,3,4,...u16(20),...u16(0x0800),...u16(0),...u16(0),...u16(0x21),...u32(c),...u32(d.length),...u32(d.length),...u16(nm.length),...u16(0)]);
    parts.push(lh,nm,d);
    cen.push(new Uint8Array([0x50,0x4b,1,2,...u16(20),...u16(20),...u16(0x0800),...u16(0),...u16(0),...u16(0x21),...u32(c),...u32(d.length),...u32(d.length),...u16(nm.length),...u16(0),...u16(0),...u16(0),...u16(0),...u32(0),...u32(off)]),nm);
    off+=lh.length+nm.length+d.length}
  const cs=cen.reduce((a,b)=>a+b.length,0);
  const end=new Uint8Array([0x50,0x4b,5,6,...u16(0),...u16(0),...u16(files.length),...u16(files.length),...u32(cs),...u32(off),...u16(0)]);
  const all=[...parts,...cen,end],out=new Uint8Array(all.reduce((a,b)=>a+b.length,0));let p=0;for(const a of all){out.set(a,p);p+=a.length}return out}
const xe=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
function docx(title,text){
  const ps=String(text).split(/\n/).map(l=>'<w:p><w:r><w:t xml:space="preserve">'+xe(l)+'</w:t></w:r></w:p>').join('');
  const doc='<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>'+
    (title?'<w:p><w:pPr><w:jc w:val="center"/></w:pPr><w:r><w:rPr><w:b/><w:sz w:val="28"/></w:rPr><w:t xml:space="preserve">'+xe(title)+'</w:t></w:r></w:p>':'')+ps+
    '<w:sectPr><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1134" w:right="850" w:bottom="1134" w:left="1701" w:header="709" w:footer="709" w:gutter="0"/></w:sectPr></w:body></w:document>';
  return zip([['[Content_Types].xml','<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>'],
    ['_rels/.rels','<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>'],
    ['word/document.xml',doc]])}
const b64=u=>{let s='';for(let i=0;i<u.length;i+=0x8000)s+=String.fromCharCode.apply(null,u.subarray(i,i+0x8000));return btoa(s)};
/* ---------- PDF: matn → A4 canvas sahifalari ---------- */
function pdfPages(title,text){const W=1240,H=1754,M=120,LH=44,F='32px sans-serif',pages=[];
  let c,g,y;const page=()=>{if(c)pages.push({jpg:c.toDataURL('image/jpeg',.9),w:W,h:H});c=document.createElement('canvas');c.width=W;c.height=H;g=c.getContext('2d');g.fillStyle='#fff';g.fillRect(0,0,W,H);g.fillStyle='#111';g.font=F;y=M};
  page();
  if(title){g.font='bold 40px sans-serif';g.fillText(title.slice(0,60),M,y+20);y+=90;g.font=F}
  for(const para of String(text).split('\n')){const ws=para.split(/(\s+)/);let line='';
    const flush=()=>{if(y+LH>H-M)page();g.fillText(line,M,y+LH);y+=LH;line=''};
    for(const w of ws){const t=line+w;if(g.measureText(t).width>W-2*M&&line.trim()){flush();line=w.trimStart()}else line=t}
    flush();y+=LH*0.35}
  pages.push({jpg:c.toDataURL('image/jpeg',.9),w:W,h:H});return pages}
/* ---------- umumiy ---------- */
const safeName=s=>(String(s||'Ovoza').split(/(?<=[.!?])\s/)[0].replace(/[\\/:*?"<>|\n]+/g,' ').trim().slice(0,60).replace(/[.\s,;:!?…]+$/,'')||'Ovoza');
function saveAs(name,mime,u8){if(!N.saveB64){toast(T('Ilovaning yangi versiyasi kerak'));return false}N.saveB64(name,mime,b64(u8));return true}
function exportText(src){/* src: {title, get(), set(t)} */
  const t=String(src.get()||'').trim();if(!t){toast(T('Matn boʻsh'));return}
  const hasCyr=/[Ѐ-ӿ]/.test(t),hasLat=/[a-z]/i.test(t);
  pickSheet(T('Eksport'),[['txt','TXT',T('Oddiy matn')],['docx','Word (DOCX)',T('Microsoft Word, Google Docs')],['pdf','PDF',T('Chop etish va yuborish uchun')],
    ...(hasCyr?[['lat',T('Kirill → Lotin'),T('Matn lotin yozuviga oʻgiriladi')]]:[]),...(hasLat?[['cyr',T('Lotin → Kirill'),T('Matn kirill yozuviga oʻgiriladi')]]:[])],'',k=>{
    const nm=safeName(src.title||t.split('\n')[0]);
    if(k==='txt')saveAs(nm+'.txt','text/plain',new TextEncoder().encode(t));
    else if(k==='docx')saveAs(nm+'.docx','application/vnd.openxmlformats-officedocument.wordprocessingml.document',docx(src.title||'',t));
    else if(k==='pdf'){const P=window.__scan;if(!P||!P.savePdf){toast(T('Ilovaning yangi versiyasi kerak'));return}toast(T('PDF tayyorlanmoqda…'));setTimeout(()=>safe(()=>P.savePdf(nm,pdfPages(src.title||'',t))),50)}
    else if(k==='lat'||k==='cyr'){const old=src.get();src.set(k==='lat'?uzLatin(old):uzCyr(old));toast(T(k==='lat'?'Lotin yozuviga oʻgirildi':'Kirill yozuviga oʻgirildi'),T('Qaytarish'),()=>src.set(old))}})}
/* Daftar panelida tugma */
function addMain(){const tl=document.querySelector('#srcPane .tools');if(!tl||$('exp94'))return;const b=document.createElement('button');b.className='ib';b.id='exp94';b.type='button';
  b.setAttribute('aria-label',T('Eksport'));b.innerHTML=svg('download');
  b.onclick=()=>exportText({title:'',get:()=>text.value,set:v=>{text.value=v;texts[cur]=v;store();try{label()}catch(e){}}});
  const cl=$('clear');tl.insertBefore(b,cl||null)}
/* Qayd muharririda tugma */
function addNote(){const top=document.querySelector('#qe .top');if(!top||$('qeExp94'))return;const b=document.createElement('button');b.className='ib';b.id='qeExp94';b.type='button';
  b.setAttribute('aria-label',T('Eksport'));b.innerHTML=svg('download');
  b.onclick=()=>exportText({title:(($('qeT')||{}).value||'').trim(),get:()=>(($('qeB')||{}).innerText||''),set:v=>{const B=$('qeB');B.innerHTML=v.split('\n').map(l=>'<p>'+esc(l)+'</p>').join('');try{window.__o37.dirty()}catch(e){}}});
  const more=$('qeMore');top.insertBefore(b,more||null)}
addMain();new MutationObserver(()=>{addMain();addNote()}).observe(document.body,{childList:true,subtree:true});
const TR={'Eksport':['Экспорт','Export'],'Oddiy matn':['Простой текст','Plain text'],'Microsoft Word, Google Docs':['Microsoft Word, Google Docs','Microsoft Word, Google Docs'],
 'Chop etish va yuborish uchun':['Для печати и отправки','For printing and sending'],'Kirill → Lotin':['Кириллица → латиница','Cyrillic → Latin'],'Lotin → Kirill':['Латиница → кириллица','Latin → Cyrillic'],
 'Matn lotin yozuviga oʻgiriladi':['Текст будет переведён на латиницу','The text will be converted to Latin script'],'Matn kirill yozuviga oʻgiriladi':['Текст будет переведён на кириллицу','The text will be converted to Cyrillic script'],
 'Lotin yozuviga oʻgirildi':['Переведено на латиницу','Converted to Latin'],'Kirill yozuviga oʻgirildi':['Переведено на кириллицу','Converted to Cyrillic'],'Qaytarish':['Отменить','Undo'],'PDF tayyorlanmoqda…':['Готовим PDF…','Preparing PDF…']};
try{for(const k in TR)I18.map.set(k,TR[k])}catch(e){}
window.__o94={uzCyr,uzLatin,docx,zip,pdfPages,exportText};
})();
