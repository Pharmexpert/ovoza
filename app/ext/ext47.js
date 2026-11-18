/* ===================== v9.0 · ext47: qoʻlyozma qaydlarni PDF faylning oʻziga yozish (yuborish va saqlash) ===================== */
(function(){
const T=s=>{try{return t18(s)}catch(e){return s}};
let libP=null;
function lib(){return libP||(libP=new Promise((ok,no)=>{const add=(src,cb)=>{const s=document.createElement('script');s.src=src;s.onload=cb;s.onerror=()=>{libP=null;no(new Error(src))};document.head.appendChild(s)};
  add('js/pdf-lib.min.js',()=>add('js/fontkit.umd.min.js',()=>ok({P:window.PDFLib,FK:window.fontkit})))}))}
const u8=b64=>{const s=atob(b64||''),a=new Uint8Array(s.length);for(let i=0;i<s.length;i++)a[i]=s.charCodeAt(i);return a};
function b64(a){let s='';for(let i=0;i<a.length;i+=0x8000)s+=String.fromCharCode.apply(null,a.subarray(i,i+0x8000));return btoa(s)}
async function readAll(uri,prog){const size=+N.libSize(uri);if(!(size>0))throw new Error(T('Fayl topilmadi'));const out=new Uint8Array(size),CH=2097152;
  for(let o=0;o<size;o+=CH){const e=Math.min(size,o+CH),c=u8(N.libRange(uri,o,e));if(c.length!==e-o)throw new Error(T('Faylni oʻqib boʻlmadi'));out.set(c,o);if(prog)prog(e/size);await new Promise(r=>setTimeout(r,0))}return out}
function inkOf(id){let I={};try{const o=window.__o39;const R=window.__o34&&window.__o34.R;if(o&&R&&R.b&&R.b.id===id)I=o.INK();else I=JSON.parse(N.load('ink_'+id+'.json')||'{}')}catch(e){}return I||{}}
function hasInk(id){const I=inkOf(id);return Object.keys(I).some(k=>/^p\d+$/.test(k)&&(I[k]||[]).length)}
const hex=(P,c)=>{const m=/^#?([0-9a-f]{6})$/i.exec(c||'');const n=m?parseInt(m[1],16):0;return P.rgb((n>>16&255)/255,(n>>8&255)/255,(n&255)/255)};
/* qurilmadagi koʻrinish (1000 birlik kenglik, y pastga) → PDF foydalanuvchi koordinatasi; sahifa burilishi hisobga olinadi */
function mapper(pg){const cb=pg.getCropBox(),rot=((pg.getRotation().angle%360)+360)%360,dw=rot%180?cb.height:cb.width,sc=dw/1000;
  const f=(x,y)=>{const u=x*sc,v=y*sc;if(rot===90)return [cb.x+v,cb.y+u];if(rot===180)return [cb.x+cb.width-u,cb.y+v];if(rot===270)return [cb.x+cb.width-v,cb.y+cb.height-u];return [cb.x+u,cb.y+cb.height-v]};
  return {f,sc,rot}}
function wrapTx(font,fs,t,maxW){const out=[];String(t).split('\n').forEach(par=>{let line='';par.split(' ').forEach(w=>{const tt=line?line+' '+w:w;if(font.widthOfTextAtSize(tt,fs)>maxW&&line){out.push(line);line=w}else line=tt});out.push(line)});return out}
function clean(font,s){const cs=font.getCharacterSet?new Set(font.getCharacterSet()):null;return String(s).replace(/ʻ/g,'‘').replace(/ʼ/g,'’').split('').map(ch=>!cs||cs.has(ch.codePointAt(0))||ch===' '||ch==='\n'?ch:'?').join('')}
async function build(b,prog){const {P,FK}=await lib();const raw=await readAll(b.uri,x=>prog&&prog(x*.6));
  let doc;try{doc=await P.PDFDocument.load(raw,{ignoreEncryption:true,updateMetadata:false})}catch(e){throw new Error(T('PDF faylni ochib boʻlmadi')+': '+e.message)}
  const I=inkOf(b.id),keys=Object.keys(I).filter(k=>/^p\d+$/.test(k)&&(I[k]||[]).length);let font=null;
  if(keys.some(k=>I[k].some(s=>s.t==='tx'))){doc.registerFontkit(FK);const fb=N.assetB64?N.assetB64('Golos.ttf'):'';font=fb?await doc.embedFont(u8(fb),{subset:true}):await doc.embedFont(P.StandardFonts.Helvetica)}
  const pages=doc.getPages();let n=0;
  for(const k of keys){const pg=pages[+k.slice(1)-1];if(!pg)continue;const M=mapper(pg),o=M.f(0,0),rot=P.degrees(M.rot);
    for(const s of I[k]){if(s.t==='tx'){if(!font)continue;const fs=30,pad=12,txt=clean(font,s.s),L=wrapTx(font,fs,txt,440),w=Math.max(...L.map(l=>font.widthOfTextAtSize(l,fs)))+pad*2,h=L.length*fs*1.3+pad*1.6,x=s.p[0],y=s.p[1];
        pg.drawSvgPath('M'+x+' '+y+'h'+w+'v'+h+'h'+(-w)+'z',{x:o[0],y:o[1],scale:M.sc,rotate:rot,color:hex(P,'#FFF4B8'),opacity:.96,borderColor:hex(P,s.c),borderWidth:2});
        L.forEach((l,i)=>{const q=M.f(x+pad,y+pad*.8+i*fs*1.3+fs*.8);if(l)pg.drawText(l,{x:q[0],y:q[1],size:fs*M.sc,font,color:hex(P,'#1C1C1C'),rotate:rot})});n++;continue}
      const p=s.p;if(!p||p.length<3)continue;let d='M'+p[0]+' '+p[1];for(let i=3;i<p.length;i+=3)d+='L'+p[i]+' '+p[i+1];if(p.length===3)d+='L'+(p[0]+.1)+' '+p[1];
      const hl=s.t==='hl';pg.drawSvgPath(d,{x:o[0],y:o[1],scale:M.sc,rotate:rot,borderColor:hex(P,s.c),borderWidth:s.w||2,borderOpacity:hl?Math.min(.5,s.a||.38):(s.a==null?1:s.a),borderLineCap:hl?P.LineCapStyle.Butt:P.LineCapStyle.Round,blendMode:hl?P.BlendMode.Multiply:undefined});n++}}
  if(prog)prog(.8);try{doc.setProducer('Ovoza')}catch(e){}
  const out=await doc.save({useObjectStreams:false});if(prog)prog(1);return {bytes:out,n}}
const fname=b=>{const t=String(b.name||b.title||'kitob').replace(/\.pdf$/i,'');return t.replace(/[^\p{L}\p{N}_. -]+/gu,'_').slice(0,80)+'_qaydlar.pdf'};
let busy=false;
async function run(b,mode){if(busy){toast(T('Fayl tayyorlanmoqda…'));return}busy=true;let last=0;
  toast(T('Qaydlar faylga yozilmoqda…'));
  try{const r=await build(b,x=>{const p=Math.round(x*100);if(p-last>=25){last=p;try{toast(T('Qaydlar faylga yozilmoqda…')+' '+p+'%')}catch(e){}}});
    const s=b64(r.bytes),nm=fname(b);
    if(mode==='save')N.saveB64(nm,'application/pdf',s);else{const asc=nm.normalize('NFKD').replace(/[^A-Za-z0-9_.-]+/g,'_');N.shareB64(asc,nm.replace(/\.pdf$/,''),s)}
    toast(T('Tayyor')+': '+r.n+' '+T('ta qayd PDF ichida'))}
  catch(e){toast(T('Qaydli PDF tayyorlanmadi')+': '+(e.message||e))}
  finally{busy=false}}
/* «Faylni yuborish»: PDF da qoʻlyozma boʻlsa — tanlov */
function share(b){const isPdf=/pdf/i.test(b.ext||'')||/\.pdf$/i.test(b.name||'');
  const orig=()=>{if(N.shareUri&&b.uri)nat('shareUri',b.uri,b.title||b.name);else nat('share',b.title||b.name)};
  if(!isPdf||!hasInk(b.id)||!N.shareB64)return orig();
  pickSheet(T('Faylni yuborish'),[['ink',T('Qaydlar bilan (PDF)'),T('Marker, qalam va matnli izohlar faylning ichida boʻladi')],['save',T('Qaydlar bilan saqlash'),T('Telefon xotirasiga yoki Google Diskka')],['orig',T('Asl fayl'),T('Qaydlarsiz')]],null,k=>{
    if(k==='ink')run(b,'share');else if(k==='save')run(b,'save');else if(k==='orig')orig()})}
window.__o47={share,run,build,hasInk,mapper};
const TR={'Qaydlar bilan (PDF)':['С пометками (PDF)','With annotations (PDF)'],'Marker, qalam va matnli izohlar faylning ichida boʻladi':['Маркер, перо и текстовые заметки будут внутри файла','Highlights, pen and text notes are written into the file'],
 'Qaydlar bilan saqlash':['Сохранить с пометками','Save with annotations'],'Telefon xotirasiga yoki Google Diskka':['В память телефона или на Google Диск','To phone storage or Google Drive'],'Asl fayl':['Исходный файл','Original file'],'Qaydlarsiz':['Без пометок','Without annotations'],
 'Qaydlar faylga yozilmoqda…':['Пометки записываются в файл…','Writing annotations into the file…'],'Fayl tayyorlanmoqda…':['Файл готовится…','Preparing the file…'],'Tayyor':['Готово','Done'],'ta qayd PDF ichida':['пометок в PDF','annotations in the PDF'],
 'Qaydli PDF tayyorlanmadi':['Не удалось подготовить PDF с пометками','Could not prepare the annotated PDF'],'PDF faylni ochib boʻlmadi':['Не удалось открыть PDF','Could not open the PDF'],'Faylni oʻqib boʻlmadi':['Не удалось прочитать файл','Could not read the file']};
try{for(const k in TR)if(!I18.map.has(k))I18.map.set(k,TR[k])}catch(e){}
})();
