/* ===================== v8.6 · ext34: Kutubxona (Librera uslubida) · Oʻqish rejimi: uz/ru/en sinxron ovoz, belgilash, qaydlar ===================== */
(function(){
Object.assign(IC,{
 folder:'<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>',
 star:'<path d="m12 3 2.8 5.7 6.2.9-4.5 4.4 1 6.2L12 17.3 6.5 20.2l1-6.2L3 9.6l6.2-.9z"/>',
 search:'<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>',
 sort:'<path d="M7 4v16M3 16l4 4 4-4M14 6h7M14 11h5M14 16h3"/>',
 more:'<circle cx="12" cy="5" r="1.3"/><circle cx="12" cy="12" r="1.3"/><circle cx="12" cy="19" r="1.3"/>',
 x:'<path d="M6 6l12 12M18 6 6 18"/>',
 toc:'<path d="M4 6h16M4 12h10M4 18h13"/>',
 font:'<path d="M3 19 8 5h1l5 14M5 14h7M15 19l2.6-7h.8L21 19M16 17h4"/>',
 prevT:'<path d="M18 19 9 12l9-7zM6 18V6"/>', nextT:'<path d="m6 5 9 7-9 7zM18 6v12"/>',
 note:'<path d="M5 3h10l4 4v14H5z"/><path d="M14 3v5h5M8 12h8M8 16h6"/>',
 hl:'<path d="m9 11-6 6v3h9l3-3"/><path d="m22 12-4.6 4.6a2 2 0 0 1-2.8 0l-5.2-5.2a2 2 0 0 1 0-2.8L14 4"/>',
 cloud:'<path d="M7 18a5 5 0 0 1-.7-10A6 6 0 0 1 18 9a4.5 4.5 0 0 1-.5 9z"/>',
 tag:'<path d="M3 12V4h8l10 10-8 8z"/><circle cx="7.5" cy="8.5" r="1.3"/>',
 info:'<circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7.5v.5"/>',
 rows:'<path d="M4 6h16M4 12h16M4 18h16"/>',
 tiles:'<rect x="3" y="3" width="7" height="9" rx="1.5"/><rect x="14" y="3" width="7" height="9" rx="1.5"/><rect x="3" y="15" width="7" height="6" rx="1.5"/><rect x="14" y="15" width="7" height="6" rx="1.5"/>',
 zoomIn:'<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5M8 11h6M11 8v6"/>', zoomOut:'<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5M8 11h6"/>',
 library:'<path d="M4 4h4v16H4zM10 4h4v16h-4zM16.3 4.6l3.6 1-3.9 14.8-3.6-1z"/>',

});
const has=()=>typeof N.libPick==='function';
const nat=(f,...a)=>{try{return typeof N[f]==='function'?N[f](...a):undefined}catch(e){return undefined}};
let BOOKS={};try{BOOKS=JSON.parse(nat('load','lib_books.json')||'{}')||{}}catch(e){BOOKS={}}
let ST=Object.assign({recent:[],fav:{},tags:{},prog:{},open:{}},LS.get('lbState',{}));
let NOTES=LS.get('lbNotes',[]);
const FMT=['pdf','epub','fb2','docx','doc','odt','rtf','txt','md','html','mobi','azw3','cbz','xps','djvu'];
const FMTMAP={'fb2.zip':'fb2',markdown:'md',htm:'html',xhtml:'html',prc:'mobi',azw:'mobi',azw3:'azw3',zip:'cbz',oxps:'xps'};
let SET=Object.assign({view:'grid',sort:'added',dir:-1,fmt:{},covers:1,fs:19,lh:1.6,font:'serif',theme:'auto',margin:18,justify:0,hl:'y',auto:1,autoNext:1,rlang:'auto',rate:1,tab:'all'},LS.get('lbSet',{}));
FMT.forEach(f=>{if(SET.fmt[f]===undefined)SET.fmt[f]=1});
let OPDS=LS.get('lbOpds',null)||[
 /* 27.12.2026: manzillar tekshirildi. Feedbooks'ning eski yoʻli 404 qaytarardi,
    Internet Archive ning OPDS xizmati esa umuman javob bermaydi — almashtirildi. */
 {t:'Project Gutenberg',u:'https://m.gutenberg.org/ebooks.opds/',d:'Free ebooks since 1971 · 70 000+'},
 {t:'Project Gutenberg — eng koʻp yuklanganlar',u:'https://m.gutenberg.org/ebooks/search.opds/?sort_order=downloads',d:'Top 100'},
 {t:'Feedbooks',u:'https://catalog.feedbooks.com/catalog/index.atom',d:'Public domain books'}];
function saveBooks(){clearTimeout(saveBooks.t);saveBooks.t=setTimeout(()=>{nat('save','lib_books.json',JSON.stringify(BOOKS))},250)}
const saveST=()=>LS.set('lbState',ST),saveNotes=()=>LS.set('lbNotes',NOTES),saveSet=()=>LS.set('lbSet',SET);
try{['lbState','lbNotes','lbSet','lbOpds'].forEach(k=>{if(!BK_KEYS.includes(k))BK_KEYS.push(k)})}catch(e){}
const fx=b=>FMTMAP[b.ext]||b.ext;
/* 10.4 (Artemis testi): «Un-named», «Unknown», «Microsoft Office User» kabi standart muallif nomlari ko'rsatilmaydi */
const BADAU=/^(un-?named|unnamed|unknown|anonymous|author|user|admin|administrator|microsoft office user|пользователь|автор|неизвестн\S*|noma['ʼ]?lum|-+|\?+|n\/a)$/i;
const au=v=>{v=String(v||'').trim();return v&&!BADAU.test(v)?v:''};
const title=b=>b.title||String(b.name||'').replace(/\.fb2\.zip$/i,'').replace(/\.[^.]+$/,'').replace(/[_]+/g,' ');
const fmtSize=n=>n<0||n==null?'':n<1024?n+' B':n<1048576?(n/1024).toFixed(0)+' KB':(n/1048576).toFixed(n<1e7?1:0)+' MB';
const fmtDate=t=>{if(!t)return '';const d=new Date(t),z=n=>String(n).padStart(2,'0');return z(d.getDate())+'.'+z(d.getMonth()+1)+'.'+d.getFullYear()};
const pctOf=id=>{const p=ST.prog[id];return p&&p.pct?Math.round(p.pct*100):0};
const hue=s=>{let h=0;for(let i=0;i<s.length;i++)h=(h*31+s.charCodeAt(i))>>>0;return h%360};
const T=s=>{try{return t18(s)}catch(e){return s}};

/* N12: papka skanerida (koʻp fayl birdan) yangi yozuvning «qoʻshilgan sanasi» = fayl sanasi — aks holda har skaner eski fayllarni
   roʻyxat boshiga chiqarib, foydalanuvchi hozir qoʻshgan kitob pastga tushib ketardi. Bitta-ikkita qoʻshilsa — hozirgi vaqt. */
function addBooks(arr){let n=0;const now=Date.now(),bulk=(arr||[]).length>3;(arr||[]).forEach(m=>{if(!m||!m.id)return;const o=BOOKS[m.id];if(!o)n++;
  const add=bulk&&!o&&m.mod>0&&m.mod<now?m.mod:now;BOOKS[m.id]=Object.assign({added:add},o||{},m)});saveBooks();return n}

/* ---------- kichik oynalar ---------- */
function inSheet(ttl,val,ph,multi,okLabel){return new Promise(res=>{let sh=$('lbIn');if(!sh){sh=document.createElement('div');sh.id='lbIn';sh.className='pksh';document.body.appendChild(sh)}
  sh.innerHTML='<div class="pkb"><h4>'+esc(T(ttl))+'</h4>'+(multi?'<textarea id="lbInV" rows="8" class="noi18n" style="width:100%;resize:vertical"></textarea>':'<input id="lbInV" class="noi18n" style="width:100%">')+
   '<div class="rowb" style="margin-top:10px"><button class="tb grow" id="lbInNo">'+T('Bekor qilish')+'</button><button class="tb pri grow" id="lbInOk">'+esc(T(okLabel||'Saqlash'))+'</button></div></div>';
  const v=$('lbInV');v.value=val||'';v.placeholder=ph?T(ph):'';const done=r=>{sh.classList.remove('on');res(r)};
  $('lbInNo').onclick=()=>done(null);$('lbInOk').onclick=()=>done(v.value);sh.onclick=e=>{if(e.target===sh)done(null)};
  requestAnimationFrame(()=>{sh.classList.add('on');setTimeout(()=>v.focus(),250)})})}
function menu(ttl,items,cb){pickSheet(ttl,items.map(x=>[x[0],T(x[1]),x[2]?T(x[2]):'']),null,cb)}

/* ===================== Kutubxona ekrani ===================== */
const TABS2=[['all','library','Kutubxona'],['dirs','folder','Papkalar'],['recent','refresh','Yaqinda'],['fav','star','Saralangan'],['marks','bookmark','Xatchoʻplar'],['net','globe','Tarmoq'],['set','gear','Sozlamalar']];
let q='',dirPath=null,dirTree=null,shown=0,listCur=[],io=null,cvIo=null;
function ensureKt(){if($('kt'))return;const s=document.createElement('section');s.id='kt';s.className='screen';
  s.innerHTML='<div class="top"><button class="ib" id="ktBack" aria-label="Orqaga">'+svg('back')+'</button><h2>Kutubxona</h2><button class="ib" id="ktAdd" aria-label="Qoʻshish">'+svg('plus')+'</button><button class="ib" id="ktView" aria-label="Koʻrinish">'+svg('tiles')+'</button></div>'+
   '<nav class="kttabs" id="ktTabs" role="tablist">'+TABS2.map(([k,ic,l])=>'<button role="tab" data-k="'+k+'">'+svg(ic)+'<span>'+l+'</span></button>').join('')+'</nav>'+
   '<div class="ktbar" id="ktBar"><label class="ktq">'+svg('search')+'<input id="ktQ" type="search" placeholder="Qidiruv"></label><button class="tb" id="ktSort">'+svg('sort')+'<span id="ktSortL"></span></button></div>'+
   '<div class="scroll" id="ktBody"></div>';
  document.body.appendChild(s);
  $('ktBack').onclick=()=>{try{navTo('hub')}catch(e){scr('kt',false)}};
  $('ktAdd').onclick=addMenu;$('ktView').onclick=()=>{SET.view=SET.view==='grid'?'list':SET.view==='list'?'covers':'grid';saveSet();ktRender()};
  $('ktTabs').onclick=e=>{const b=e.target.closest('button');if(!b)return;SET.tab=b.dataset.k;saveSet();dirPath=null;ktRender();vib&&vib(8)};
  let qt;$('ktQ').oninput=()=>{clearTimeout(qt);qt=setTimeout(()=>{q=$('ktQ').value.trim().toLowerCase();ktRender()},180)};
  $('ktSort').onclick=sortMenu;i18Tree(s)}
function ktOpen(){ensureKt();scr('kt');ktRender();try{tabSync()}catch(e){}}
window.ktOpen=ktOpen;

function addMenu(){menu('Kutubxonaga qoʻshish',[
  ['file','Fayl(lar)ni tanlash','Telefon, SD-karta, Google Drive, Yuklanmalar… (PDF, EPUB, FB2, DOCX, DOC, MD, TXT, RTF, ODT, MOBI, CBZ)'],
  ['dir','Papka qoʻshish','Papka va ichki papkalardagi barcha kitoblar avtomatik qoʻshiladi va yangilanadi'],
  ['clip','Buferdan matn','Nusxalangan matnni kitob sifatida saqlab, ovozli oʻqish'],
  ['type','Matn kiritish','Matnni yozing yoki joylang'],
  ['link','Veb-sahifa (havola)','Maqola yoki sahifa matnini havola orqali qoʻshish va tinglash'],
  ['img','Rasm yoki skaner (OCR)','Rasmdagi matn tanib olinadi (internetsiz) va ovoz bilan oʻqiladi'],
  ['scan','Papkalarni qayta skanerlash','Yangi qoʻshilgan fayllarni topish'],
  ['drive','Google Drive / OneDrive havolasi','Diskdagi faylni ulashish havolasi orqali qoʻshish'],
  ['net','Onlayn kataloglar (OPDS)','Project Gutenberg va boshqalar']],k=>{
  if(!has()&&k!=='type'){toast('Bu funksiya faqat telefonda ishlaydi');return}
  if(k==='file')N.libPick();else if(k==='dir')N.libPickFolder();else if(k==='scan'){N.libRescan();toast('Skanerlanmoqda…')}
  else if(k==='net'){SET.tab='net';saveSet();ktRender()}
  else if(k==='clip'){const t=nat('paste')||'';if(!t.trim()){toast('Buferda matn yoʻq');return}textBook(t)}
  else if(k==='type')textBook('');
  else if(k==='link')urlBook();
  else if(k==='drive')driveBook();
  else if(k==='img')imgBook()})}
/* 11.9: rasm/skaner → matn (Tesseract, internetsiz) → kitob */
async function imgBook(){const O=window.__o51,Q=window.__o37;
  if(!O||!O.ocrRunB64||!Q||!Q.want){toast(T('Bu funksiya ilovaning yangi versiyasida ishlaydi'));return}
  if(N.ocrAvail&&!N.ocrAvail()){toast(T('Matn tanish moduli mavjud emas'));return}
  const src=await new Promise(r=>pickSheet(T('Rasm yoki skaner (OCR)'),[['image','🖼️ '+T('Galereyadan'),''],['camera','📷 '+T('Kamera bilan'),'']],null,r));
  if(!src)return;
  /* til: saqlangani yoki oʻrnatilganlaridan (uzb+eng ustun) — ortiqcha savol berilmaydi */
  let lang='';try{lang=LS.get('ocrLang','')}catch(e){}
  if(!lang){let ins=[];try{ins=(JSON.parse(N.ocrLangs()||'{}').installed)||[]}catch(e){}
    lang=ins.includes('uzb')&&ins.includes('eng')?'uzb+eng':(ins[0]||'eng');
    if(!ins.length&&O.ocrLangPick){lang=await O.ocrLangPick();if(!lang)return}}
  const parts=[];let more=true;
  while(more){const d=await Q.want(src);if(!d)break;
    toast(T('Matn aniqlanmoqda…'));
    let j={};try{j=await O.ocrRunB64(String(d).replace(/^data:[^,]+,/,''),lang)}catch(e){toast(T('Matnni tanib boʻlmadi'));return}
    const t=String(j.text||'').replace(/[ \t]+/g,' ').replace(/\n{3,}/g,'\n\n').trim();
    if(t)parts.push(t);else toast(T('Bu rasmda matn topilmadi'));
    more=await new Promise(r=>pickSheet(T('Yana rasm qoʻshasizmi?'),[['y',T('Ha, yana rasm'),''],['n',T('Yoʻq, tayyor'),'']],null,k=>r(k==='y')))}
  if(!parts.length){toast(T('Matn topilmadi'));return}
  const all=parts.join('\n\n');textBook(all)}
window.__imgBook=imgBook;
/* 11.9: veb-sahifa → kitob: sahifa yuklanadi, reklama/menyu olib tashlanadi, sarlavha va matn tekshirish uchun koʻrsatiladi */
function webText(html,url){const d=new DOMParser().parseFromString(html,'text/html');
  d.querySelectorAll('script,style,noscript,nav,header,footer,aside,form,iframe,svg,button,figure figcaption,.ad,.ads,.advert,.share,.social,.comments,#comments,.menu,.sidebar,.cookie').forEach(e=>e.remove());
  const og=d.querySelector('meta[property="og:title"]');const title=((og&&og.getAttribute('content'))||(d.querySelector('h1')||{}).textContent||d.title||url).trim().replace(/\s+/g,' ').slice(0,120);
  const root=d.querySelector('article')||d.querySelector('main')||d.querySelector('[role=main]')||d.body;if(!root)return {title,text:''};
  const out=[];root.querySelectorAll('h1,h2,h3,h4,p,li,blockquote,pre,td').forEach(e=>{if(e.closest('li')&&e.tagName!=='LI'&&e.closest('li')!==e)return;const t=e.textContent.replace(/\s+/g,' ').trim();if(t.length>1&&!(e.tagName==='LI'&&t.length<3))out.push(t)});
  if(out.length&&out[0].toLowerCase()===title.toLowerCase())out.shift();   /* sarlavha takrorlanmasin */
  let text=out.join('\n');if(text.length<200)text=(root.textContent||'').replace(/[ \t]+/g,' ').replace(/\n\s*\n+/g,'\n').trim();
  return {title,text}}
/* Google Drive / OneDrive ulashish havolasi: sahifa matni emas, FAYLNING oʻzi
   olinadi (server havolani toʻgʻridan-toʻgʻri yuklash manziliga oʻgiradi). */
const DRIVE=/^https:\/\/(drive\.google\.com|docs\.google\.com|drive\.usercontent\.google\.com|1drv\.ms|onedrive\.live\.com|[^/]+\.sharepoint\.(com|cn))\//i;
async function driveBook(u){if(!u){const clip=(nat('paste')||'').trim();
    u=await askInput(T('Google Drive yoki OneDrive havolasi'),DRIVE.test(clip)?clip:'',{placeholder:'https://drive.google.com/file/d/…'})}
  if(!u)return;u=String(u).trim();
  if(!DRIVE.test(u)){toast(T('Bu Google Drive yoki OneDrive havolasi emas'));return}
  if(typeof N.libDownload!=='function'){toast(T('Bu funksiya ilovaning yangi versiyasida ishlaydi'));return}
  const nm='',id='d'+(++netReq);toast(T('Diskdan olinmoqda…'));
  dlCb[id]=m=>{const b=JSON.parse(m);addBooks([b]);ktRender();toast(T('Kitob qoʻshildi'),T('Ochish'),()=>openBook(b.id))};
  N.libDownload(u,nm,id)}
async function urlBook(u){if(!u){const clip=(nat('paste')||'').trim();u=await askInput(T('Veb-sahifa havolasi'),/^https?:\/\/\S+$/.test(clip)?clip:'',{placeholder:'https://…'})}
  if(!u)return;u=String(u).trim();if(!/^https?:\/\//i.test(u))u='https://'+u;
  if(DRIVE.test(u)){driveBook(u);return}            /* disk havolasi — fayl sifatida */
  toast(T('Sahifa yuklanmoqda…'));const r=await httpGet(u);
  if(!r||!(r.code>=200&&r.code<300)){toast(T('Sahifani ochib boʻlmadi')+(r&&r.code?' ('+r.code+')':''));return}
  const p=webText(r.body||'',r.url||u);if(!p.text||p.text.length<80){toast(T('Sahifada oʻqiladigan matn topilmadi'));return}
  textBook(p.title+'\n\n'+p.text+'\n\n'+T('Manba')+': '+(r.url||u))}
window.__urlBook=urlBook;window.__webText=webText;
async function textBook(t){const v=await inSheet('Matn',t,'Matnni shu yerga yozing yoki joylang',true,'Saqlash va oʻqish');if(v==null||!v.trim())return;
  const ttl=v.trim().split(/\n/)[0].slice(0,50);const m=nat('libSaveText',ttl,v);
  if(!m){toast('Saqlab boʻlmadi');return}const b=JSON.parse(m);b.title=ttl;addBooks([b]);ktRender();openBook(b.id);
  /* Artemis 10.5.0 (D5): «Saqlash va oʻqish» — oʻquvchi tayyor boʻlgach oʻqish avtomatik boshlanadi */
  let n=0;const go=()=>{if(R.b&&R.b.id===b.id&&R.sents&&R.sents.length){if(!R.playing)play(0);return}if(++n<40)setTimeout(go,150)};setTimeout(go,300)}
function sortMenu(){const S=[['added','Qoʻshilgan sana'],['read','Oxirgi oʻqilgan'],['name','Nomi'],['author','Muallif'],['size','Hajmi'],['mod','Fayl sanasi'],['ext','Format']];
  pickSheet('Saralash',S.map(x=>[x[0],T(x[1])+(SET.sort===x[0]?(SET.dir<0?' ↓':' ↑'):'')]),SET.sort,k=>{if(SET.sort===k)SET.dir=-SET.dir;else{SET.sort=k;SET.dir=(k==='name'||k==='author'||k==='ext')?1:-1}saveSet();ktRender()})}
function sorted(arr){const k=SET.sort,d=SET.dir;const key=b=>k==='name'?title(b).toLowerCase():k==='author'?(b.author||'~').toLowerCase():k==='size'?b.size||0:k==='mod'?b.mod||0:k==='ext'?fx(b):k==='read'?((ST.prog[b.id]||{}).ts||0):b.added||0;
  return arr.sort((a,b)=>{const x=key(a),y=key(b);return (x<y?-1:x>y?1:0)*d})}
function visible(){return Object.values(BOOKS).filter(b=>SET.fmt[fx(b)]!==0&&(!q||(title(b)+' '+(b.author||'')+' '+(b.folder||'')+' '+(b.name||'')).toLowerCase().includes(q)))}

function ktRender(){ensureKt();const tab=SET.tab||'all';
  $('ktTabs').querySelectorAll('button').forEach(b=>b.setAttribute('aria-selected',b.dataset.k===tab?'true':'false'));
  const sel=$('ktTabs').querySelector('[aria-selected="true"]');if(sel)sel.scrollIntoView({inline:'center',block:'nearest'});
  $('ktBar').style.display=(tab==='all'||tab==='dirs'||tab==='fav'||tab==='recent'||tab==='marks')?'':'none';
  $('ktSort').style.display=(tab==='all'||tab==='dirs'||tab==='fav')?'':'none';
  $('ktView').style.display=(tab==='all'||tab==='dirs'||tab==='fav')?'':'none';
  $('ktView').innerHTML=svg(SET.view==='list'?'rows':'tiles');
  const S=[['added','Sana'],['read','Oʻqilgan'],['name','Nomi'],['author','Muallif'],['size','Hajmi'],['mod','Fayl sanasi'],['ext','Format']];$('ktSortL').textContent=T((S.find(x=>x[0]===SET.sort)||S[0])[1]);
  const B=$('ktBody');B.scrollTop=0;
  if(tab==='all'){renderBooks(B,sorted(visible()),emptyAll());contCard(B)}
  else if(tab==='dirs')renderDirs(B);
  else if(tab==='recent'){const L=ST.recent.map(id=>BOOKS[id]).filter(b=>b&&(!q||(title(b)+' '+(b.author||'')).toLowerCase().includes(q)));
    B.innerHTML=L.length?'<div class="ktrow"><span class="muted">'+L.length+' '+T('ta kitob')+'</span><button class="tb sm" id="ktRc">'+T('Roʻyxatni tozalash')+'</button></div><div id="ktL"></div>':'<div class="ktempty">'+svg('refresh')+'<p>'+T('Hali hech narsa oʻqilmagan')+'</p></div>';
    if(L.length){renderBooks($('ktL'),L,'',true);$('ktRc').onclick=()=>askSheet('Yaqinda oʻqilganlar roʻyxati tozalansinmi?','Kitoblar va oʻqish joylari oʻchmaydi.',{ok:'Tozalash'}).then(y=>{if(y){ST.recent=[];saveST();ktRender()}})}}
  else if(tab==='fav')renderFav(B);
  else if(tab==='marks')renderMarks(B);
  else if(tab==='net')renderNet(B);
  else if(tab==='set')renderSet(B);
  i18Tree(B)}
/* 10.0: «Davom ettirish» — oxirgi ochilgan kitob kutubxona boshida, bir bosishda oʻsha joyidan */
function contCard(B){if(q||SET.cont===0)return;const id=ST.recent[0],b=BOOKS[id];if(!b)return;const p=pctOf(id);if(p>=99)return;
  const t=title(b),d=document.createElement('div');d.className='ktcont';d.dataset.id=id;
  d.innerHTML='<div class="cv" data-cv="'+id+'" style="--h:'+hue(t)+'"><span class="cvt noi18n">'+esc(t.slice(0,40))+'</span></div>'+
   '<div class="kci"><small>'+T('Davom ettirish')+'</small><b class="noi18n">'+esc(t)+'</b>'+(p?'<div class="pb"><i style="width:'+p+'%"></i></div><small>'+p+'% '+T('oʻqildi')+'</small>':'<small>'+esc(b.author||fx(b).toUpperCase())+'</small>')+'</div>'+
   '<span class="kcgo">'+svg('play')+'</span>';
  d.onclick=()=>openBook(id);B.prepend(d);const c=d.querySelector('.cv');c.dataset.w=1;cvObs().observe(c)}
function emptyAll(){return '<div class="ktempty">'+svg('library')+'<p><b>'+T('Kutubxona boʻsh')+'</b></p><p class="muted">'+T('Kitob yoki hujjat qoʻshing: telefon xotirasi, Google Drive, papka yoki buferdan.')+'</p>'+
  '<div class="rowb"><button class="tb pri" data-a="file">'+svg('plus')+'<span>'+T('Fayl tanlash')+'</span></button><button class="tb" data-a="dir">'+svg('folder')+'<span>'+T('Papka qoʻshish')+'</span></button></div>'+
  '<div class="rowb"><button class="tb" data-a="clip">'+svg('paste')+'<span>'+T('Buferdan')+'</span></button><button class="tb" data-a="net">'+svg('globe')+'<span>'+T('Kataloglar')+'</span></button></div></div>'}
document.addEventListener('click',e=>{const b=e.target.closest('#ktBody .ktempty [data-a]');if(!b)return;const a=b.dataset.a;
  if(a==='net'){SET.tab='net';saveSet();ktRender();return}if(a==='clip'){const t=nat('paste')||'';if(!t.trim()){toast('Buferda matn yoʻq');return}textBook(t);return}
  if(!has()){toast('Bu funksiya faqat telefonda ishlaydi');return}a==='file'?N.libPick():N.libPickFolder()});

function bookHtml(b,listMode){const p=pctOf(b.id),fav=ST.fav[b.id],t=title(b),f=fx(b).toUpperCase(),h=hue(t);
  const sub=au(b.author)||b.folder||fmtSize(b.size);
  const cv='<div class="cv" data-cv="'+b.id+'" style="--h:'+h+'"><span class="cvt noi18n">'+esc(t.slice(0,60))+'</span><span class="fx">'+f+'</span></div>';
  return '<div class="lbk'+(listMode?' ls':'')+'" data-id="'+b.id+'">'+cv+'<div class="lbi"><b class="noi18n">'+esc(t)+'</b><small class="noi18n">'+esc(sub)+'</small>'+
   '<span class="lbm"><em>'+f+'</em>'+(b.size>0?'<em>'+fmtSize(b.size)+'</em>':'')+(p?'<em>'+p+'%</em>':'')+'</span>'+(p?'<div class="pb"><i style="width:'+p+'%"></i></div>':'')+'</div>'+
   '<button class="ib st'+(fav?' on':'')+'" data-st aria-label="Saralanganlarga">'+svg('star')+'</button><button class="ib mo" data-mo aria-label="Amallar">'+svg('more')+'</button></div>'}
function renderBooks(B,L,empty,forceList){listCur=L;shown=0;
  if(!L.length){B.innerHTML=empty||'<div class="ktempty">'+svg('search')+'<p>'+T('Hech narsa topilmadi')+'</p></div>';return}
  const mode=forceList?'list':SET.view;
  const wrap=document.createElement('div');wrap.className='lbs v-'+mode;wrap.id='lbs';
  if(B.id==='ktBody'){B.innerHTML='<div class="ktrow"><span class="muted">'+L.length+' '+T('ta kitob')+'</span></div>'}else B.innerHTML='';B.appendChild(wrap);
  const more=()=>{const n=Math.min(L.length,shown+60);wrap.insertAdjacentHTML('beforeend',L.slice(shown,n).map(b=>bookHtml(b,mode==='list')).join(''));shown=n;
    wrap.querySelectorAll('.cv:not([data-w])').forEach(c=>{c.dataset.w=1;cvObs().observe(c)});
    if(shown<L.length){let s=$('lbMore');if(!s){s=document.createElement('div');s.id='lbMore';s.className='lbmore'}wrap.after(s);moreObs(more).observe(s)}else{const s=$('lbMore');if(s)s.remove()}};
  more()}
function moreObs(fn){if(io)io.disconnect();io=new IntersectionObserver(es=>{if(es.some(e=>e.isIntersecting)){io.disconnect();fn()}},{root:$('ktBody'),rootMargin:'600px'});return io}
document.addEventListener('click',e=>{const k=e.target.closest('.lbk');if(!k||!k.closest('#kt'))return;const id=k.dataset.id,b=BOOKS[id];if(!b)return;
  if(e.target.closest('[data-st]')){ST.fav[id]?delete ST.fav[id]:ST.fav[id]=Date.now();saveST();e.target.closest('[data-st]').classList.toggle('on',!!ST.fav[id]);vib&&vib(10);toast(ST.fav[id]?'Saralanganlarga qoʻshildi':'Saralanganlardan olindi');return}
  if(e.target.closest('[data-mo]')){bookMenu(id);return}
  openBook(id)});

/* --- muqovalar: saqlangan → PDF birinchi sahifasi (pdf.js) → rangli belgi --- */
let cvQ=[],cvBusy=false;
function cvObs(){if(cvIo)return cvIo;cvIo=new IntersectionObserver(es=>es.forEach(e=>{if(!e.isIntersecting)return;cvIo.unobserve(e.target);loadCover(e.target)}),{root:$('ktBody'),rootMargin:'300px'});return cvIo}
function loadCover(el){if(!SET.covers)return;const id=el.dataset.cv,b=BOOKS[id];if(!b)return;const d=(fx(b)==='pdf'||b.cv2)?nat('libCoverGet',id):'';
  if(d){setCover(el,d);return}/* 10.0: «muqova yoʻq» belgisi vaqtinchalik (ruxsat yoʻqolganda qoʻyilgan eski 1 qiymati ham) — 3 kundan keyin yoki qayta skanerda yana uriniladi */if(has()&&!(b.nocv&&b.nocv>1&&Date.now()-b.nocv<3*864e5)&&fx(b)!=='djvu'){cvQ.push(el);cvNext()}}
/* PDF boʻlmagan kitoblar: muqova rasmi boʻlsa — u, aks holda birinchi sahifa (sarlavha + matn boshi) qogʻoz koʻrinishida chiziladi */
function parsed(b){return new Promise((ok,no)=>{const req='c'+(++R.req);window.__libWait=window.__libWait||{};window.__libWait[req]=(st,msg)=>{if(st!=='ok'){no(new Error(msg));return}try{ok(JSON.parse(N.libParsed(b.uri)))}catch(e){no(e)}};N.libParse(b.uri,b.name,req)})}
function imgData(src,w,maxH){return new Promise(ok=>{const im=new Image();im.onload=()=>{try{const c=document.createElement('canvas'),h=Math.round(im.height*w/im.width);c.width=w;c.height=Math.min(h,maxH);c.getContext('2d').drawImage(im,0,0,w,h);ok(c.toDataURL('image/jpeg',.75))}catch(e){ok(null)}};im.onerror=()=>ok(null);im.src=src})}
async function textCover(b){let d;try{d=await parsed(b)}catch(e){return null}
  const res=src=>{try{const x=nat('libRes',b.uri,b.name,src);return x&&/^data:image/.test(x)?x:null}catch(e){return null}};
  if(d.cover){const x=res(d.cover);if(x){const u=await imgData(x,240,480);if(u)return u}}
  const first=(d.chapters||[]).find(c=>c&&c.h&&c.h.replace(/<[^>]*>/g,'').trim().length>20)||(d.chapters||[])[0];
  const im=(d.chapters||[]).slice(0,2).map(c=>(c.h||'').match(/<img[^>]+src="([^"]+)"/i)).find(Boolean);
  if(im&&(fx(b)==='cbz'||!first||first.h.replace(/<[^>]*>/g,'').trim().length<40)){const x=/^data:/.test(im[1])?im[1]:res(im[1]);if(x){const u=await imgData(x,240,480);if(u)return u}}
  const W=240,H=330,c=document.createElement('canvas');c.width=W*2;c.height=H*2;const g=c.getContext('2d');g.scale(2,2);
  g.fillStyle='#FBFAF6';g.fillRect(0,0,W,H);g.fillStyle='#E9E4D8';g.fillRect(0,0,6,H);
  const ttl=(b.title||d.title||title(b)).trim(),auc=au(d.author)||au(b.author);let y=30;
  const wrap=(t,font,lh,col,max,maxLines)=>{g.font=font;g.fillStyle=col;const ws=t.split(/\s+/);let line='',n=0;
    for(const w of ws){const tt=line?line+' '+w:w;if(g.measureText(tt).width>max&&line){g.fillText(line,18,y);y+=lh;line=w;if(++n>=maxLines-1)break}else line=tt}
    if(line&&n<maxLines){g.fillText(line,18,y);y+=lh}};
  wrap(ttl,'bold 17px Georgia, serif',21,'#1d1d1b',W-62,4);
  if(auc){y+=2;wrap(auc,'italic 12px Georgia, serif',15,'#6b665c',W-62,2)}
  y+=8;g.fillStyle='#C9C2B2';g.fillRect(18,y,40,2);y+=18;
  const txt=(first?first.h:'').replace(/<\/(p|h\d|li|div|tr)>/gi,'\n').replace(/<br\s*\/?>/gi,'\n').replace(/<[^>]*>/g,' ').replace(/&nbsp;/g,' ').replace(/&amp;/g,'&').replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/[ \t]+/g,' ').replace(/\n\s*/g,'\n').trim();
  const body=txt.startsWith(ttl)?txt.slice(ttl.length):txt;
  for(const para of body.split('\n').filter(Boolean)){if(y>H-40)break;wrap(para,'10.5px Georgia, serif',14,'#3a3833',W-34,Math.max(1,Math.floor((H-40-y)/14)));y+=4}
  try{return c.toDataURL('image/jpeg',.8)}catch(e){return null}}
function setCover(el,d){el.style.backgroundImage='url("'+d+'")';el.classList.add('img')}
async function cvNext(){if(cvBusy||!cvQ.length)return;cvBusy=true;const el=cvQ.shift();const id=el.dataset.cv,b=BOOKS[id];
  try{if(el.isConnected&&b&&fx(b)!=='pdf'){const d=await textCover(b);if(d){b.cv2=1;saveBooks();nat('libCoverPut',id,d);document.querySelectorAll('[data-cv="'+id+'"]').forEach(x=>setCover(x,d))}else{b.nocv=Date.now();saveBooks()}}
   else if(el.isConnected&&b){const doc=await pdfOpen(b.uri);const pg=await doc.getPage(1);const v0=pg.getViewport({scale:1}),sc=240/v0.width,v=pg.getViewport({scale:sc});
    const c=document.createElement('canvas');c.width=Math.round(v.width);c.height=Math.round(v.height);await pg.render({canvasContext:c.getContext('2d'),viewport:v}).promise;
    const d=c.toDataURL('image/jpeg',.72);nat('libCoverPut',id,d);document.querySelectorAll('[data-cv="'+id+'"]').forEach(x=>setCover(x,d));try{doc.destroy()}catch(e){}}}
  catch(e){if(b){b.nocv=Date.now();saveBooks()}}
  cvBusy=false;setTimeout(cvNext,30)}

function bookMenu(id){const b=BOOKS[id];if(!b)return;const fav=!!ST.fav[id];
  menu(title(b),[['open','Ochish'],['read','Ovozli oʻqish','Matn ajratilgan holda ovoz bilan oʻqiladi'],['fav',fav?'Saralanganlardan olish':'Saralanganlarga qoʻshish'],['tags','Teglar','Masalan: IELTS, farmakopeya'],
   ['lang','Oʻqish tili: '+langName(b.rl||'auto')],['info','Maʼlumot'],['abook','Audiokitob (boblar boʻyicha MP3)','Har bob alohida fayl · toʻxtatib davom ettirish mumkin'],['mp3','MP3 ga aylantirish','Bitta fayl · Audiolar boʻlimiga saqlanadi'],['share','Faylni yuborish','Telegram, pochta, Bluetooth…'],['del','Kutubxonadan olib tashlash','Fayl qurilmada qoladi']],k=>{
   if(k==='open')openBook(id);else if(k==='read')openBook(id,{play:1});
   else if(k==='fav'){fav?delete ST.fav[id]:ST.fav[id]=Date.now();saveST();ktRender()}
   else if(k==='tags')inSheet('Teglar (vergul bilan)',(ST.tags[id]||[]).join(', '),'IELTS, farmakopeya').then(v=>{if(v==null)return;const t=v.split(',').map(s=>s.trim()).filter(Boolean);if(t.length)ST.tags[id]=t;else delete ST.tags[id];saveST();ktRender()});
   else if(k==='lang')langPick(b.rl||'auto',v=>{b.rl=v;saveBooks()});
   else if(k==='info')askSheet(title(b),[T('Fayl')+': '+b.name,T('Format')+': '+fx(b).toUpperCase(),T('Hajmi')+': '+fmtSize(b.size),b.author?T('Muallif')+': '+b.author:'',b.folder?T('Papka')+': '+b.folder:'',T('Qoʻshilgan')+': '+fmtDate(b.added),T('Oʻqilgan')+': '+pctOf(id)+'%'].filter(Boolean).join('\n'),{ok:'Ochish'}).then(y=>{if(y)openBook(id)});
   else if(k==='mp3')toMp3(id);else if(k==='abook')audioBook(id);
   else if(k==='share'){if(window.__o47)window.__o47.share(Object.assign({},b,{title:title(b)}));else if(N.shareUri&&b.uri)nat('shareUri',b.uri,title(b));else nat('share',title(b)+(b.author?' — '+b.author:''))}
   else if(k==='del')askSheet('Kitob kutubxonadan olib tashlansinmi?',title(b)+'\n'+T('Fayl qurilmada qoladi (ilova yuklab olganlari bundan mustasno).'),{ok:'Olib tashlash',danger:true}).then(y=>{if(!y)return;
     if(/^file:/.test(b.uri))nat('libDeleteLocal',b.uri);delete BOOKS[id];ST.recent=ST.recent.filter(x=>x!==id);delete ST.fav[id];saveST();saveBooks();ktRender();toast('Olib tashlandi')})})}
function langName(v){return T({auto:'Avtomatik',uz:'Oʻzbekcha',ru:'Ruscha',en:'Inglizcha'}[v]||v)}
function langPick(cur,cb){pickSheet('Ovozli oʻqish tili',[['auto',T('Avtomatik'),T('Matn tiliga qarab')],['uz','Oʻzbekcha'],['ru','Русский'],['en','English']],cur,cb)}

/* --- papkalar --- */
function renderDirs(B){const F=(()=>{try{return JSON.parse(nat('libFolders')||'[]')}catch(e){return []}})();
  const roots=F.map(u=>({k:u,t:decodeURIComponent(u.split('/tree/')[1]||u).replace(/^primary:/,T('Telefon')+': ').replace(/^[0-9A-F]{4}-[0-9A-F]{4}:/,'SD: ')}));
  const all=visible();
  if(dirTree==null){
    const loose=all.filter(b=>!b.tree);
    B.innerHTML='<div class="ktsec">'+roots.map(r=>{const n=all.filter(b=>b.tree===r.k).length;return '<button class="row1" data-tree="'+esc(r.k)+'"><span class="ri">'+svg('folder')+'</span><b class="noi18n">'+esc(r.t)+'<small>'+n+' '+T('ta kitob')+'</small></b><span class="chev">›</span></button>'}).join('')+
      (loose.length?'<button class="row1" data-tree=""><span class="ri">'+svg('doc')+'</span><b>'+T('Alohida qoʻshilgan fayllar')+'<small>'+loose.length+' '+T('ta kitob')+'</small></b><span class="chev">›</span></button>':'')+
      '<button class="row1" id="ktAddDir"><span class="ri">'+svg('plus')+'</span><b>'+T('Papka qoʻshish')+'<small>'+T('Telefon xotirasi, SD-karta yoki Google Drive papkasi')+'</small></b></button></div>';
    B.querySelectorAll('[data-tree]').forEach(x=>x.onclick=()=>{dirTree=x.dataset.tree;dirPath='';ktRender()});
    $('ktAddDir').onclick=()=>has()?N.libPickFolder():toast('Bu funksiya faqat telefonda ishlaydi');return}
  const inTree=all.filter(b=>(b.tree||'')===dirTree),p=dirPath||'';
  const subs=new Map();inTree.forEach(b=>{const f=b.folder||'';if(p&&!(f===p||f.startsWith(p+'/')))return;const rest=p?f.slice(p.length+1):f;if(f!==p&&rest){const s=rest.split('/')[0];subs.set(s,(subs.get(s)||0)+1)}});
  const here=sorted(inTree.filter(b=>(b.folder||'')===p));
  const rootName=dirTree?(roots.find(r=>r.k===dirTree)||{t:'…'}).t:T('Alohida qoʻshilgan fayllar');
  B.innerHTML='<div class="crumbs"><button data-p="..">'+svg('back')+'</button><button data-p="" class="noi18n">'+esc(rootName)+'</button>'+(p?p.split('/').map((s,i,a)=>'<span>/</span><button class="noi18n" data-p="'+esc(a.slice(0,i+1).join('/'))+'">'+esc(s)+'</button>').join(''):'')+'</div>'+
    [...subs.entries()].sort((a,b)=>a[0].localeCompare(b[0])).map(([s,n])=>'<button class="row1 dir" data-sub="'+esc(s)+'"><span class="ri">'+svg('folder')+'</span><b class="noi18n">'+esc(s)+'<small>'+n+'</small></b><span class="chev">›</span></button>').join('')+'<div id="ktL"></div>';
  B.querySelectorAll('[data-p]').forEach(x=>x.onclick=()=>{const v=x.dataset.p;if(v==='..'){if(!p){dirTree=null}else dirPath=p.split('/').slice(0,-1).join('/')}else dirPath=v;ktRender()});
  B.querySelectorAll('[data-sub]').forEach(x=>x.onclick=()=>{dirPath=(p?p+'/':'')+x.dataset.sub;ktRender()});
  if(here.length)renderBooks($('ktL'),here,'');else if(!subs.size)$('ktL').innerHTML='<div class="ktempty"><p>'+T('Papka boʻsh')+'</p></div>'}

/* --- saralangan va teglar --- */
let tagSel='';
function renderFav(B){const tags=new Map();Object.values(ST.tags).forEach(a=>a.forEach(t=>tags.set(t,(tags.get(t)||0)+1)));
  const L=sorted(visible().filter(b=>tagSel?(ST.tags[b.id]||[]).includes(tagSel):ST.fav[b.id]));
  B.innerHTML='<div class="chips pad" id="ktTags"><button data-t="" aria-pressed="'+(!tagSel)+'">★ '+T('Saralangan')+'</button>'+[...tags.keys()].sort().map(t=>'<button class="noi18n" data-t="'+esc(t)+'" aria-pressed="'+(tagSel===t)+'">#'+esc(t)+' · '+tags.get(t)+'</button>').join('')+'</div><div id="ktL"></div>';
  $('ktTags').onclick=e=>{const b=e.target.closest('button');if(b){tagSel=b.dataset.t;ktRender()}};
  renderBooks($('ktL'),L,'<div class="ktempty">'+svg('star')+'<p>'+T('Kitob kartasidagi ★ belgisini bosing — kitob shu yerda chiqadi. ⋮ → Teglar orqali guruhlang.')+'</p></div>')}

/* --- xatchoʻplar va qaydlar --- */
let markF='all';
function renderMarks(B){const F=[['all','Hammasi'],['note','Qaydlar'],['hl','Belgilar'],['bm','Xatchoʻplar']];
  let L=NOTES.slice().sort((a,b)=>b.ts-a.ts).filter(n=>markF==='all'||(markF==='bm'?n.c==='bm':markF==='note'?n.note:n.c!=='bm'&&!n.note));
  if(q)L=L.filter(n=>((n.q||'')+' '+(n.note||'')+' '+(n.title||'')).toLowerCase().includes(q));
  B.innerHTML='<div class="chips pad" id="ktMf">'+F.map(f=>'<button data-f="'+f[0]+'" aria-pressed="'+(markF===f[0])+'">'+T(f[1])+'</button>').join('')+'</div>'+
   (L.length?'<div class="ktrow"><span class="muted">'+L.length+'</span><button class="tb sm" id="ktExp">'+svg('share')+'<span>'+T('Eksport')+'</span></button></div>':'')+
   (L.length?L.map(n=>'<div class="nt c-'+n.c+'" data-n="'+n.id+'"><div class="ntq noi18n">'+(n.c==='bm'?'🔖 ':'')+esc((n.q||'').slice(0,400))+'</div>'+(n.note?'<div class="ntn noi18n">✎ '+esc(n.note)+'</div>':'')+
     '<div class="ntm"><span class="noi18n">'+esc(n.title||'')+(n.pg?' · '+T('sahifa')+' '+n.pg:'')+' · '+fmtDate(n.ts)+'</span><span><button class="ib" data-na="nb" aria-label="Daftarga">'+svg('pen')+'</button><button class="ib" data-na="cp" aria-label="Nusxalash">'+svg('copy')+'</button><button class="ib" data-na="del" aria-label="Oʻchirish">'+svg('trash')+'</button></span></div></div>').join('')
    :'<div class="ktempty">'+svg('bookmark')+'<p>'+T('Kitob oʻqiyotganda matnni belgilang: «Belgilash», «Qayd» yoki yuqoridagi xatchoʻp tugmasi.')+'</p></div>');
  $('ktMf').onclick=e=>{const b=e.target.closest('button');if(b){markF=b.dataset.f;ktRender()}};
  const ex=$('ktExp');if(ex)ex.onclick=()=>nat('share',L.map(n=>(n.title?'«'+n.title+'»'+(n.pg?', '+T('sahifa')+' '+n.pg:'')+'\n':'')+(n.q||'')+(n.note?'\n✎ '+n.note:'')).join('\n\n———\n\n'));
  B.querySelectorAll('[data-n]').forEach(el=>el.onclick=e=>{const n=NOTES.find(x=>x.id===el.dataset.n);if(!n)return;const a=e.target.closest('[data-na]');
    if(!a){openBook(n.bid,{ch:n.ch,si:n.si,pg:n.pg});return}
    const k=a.dataset.na;if(k==='cp'){N.copy((n.q||'')+(n.note?'\n'+n.note:''));toast('Nusxalandi')}else if(k==='nb')toDaftar(n);
    else if(k==='del'){const old=NOTES.slice();NOTES=NOTES.filter(x=>x.id!==n.id);saveNotes();ktRender();toast('Oʻchirildi','Qaytarish',()=>{NOTES=old;saveNotes();ktRender()})}})}
function toDaftar(n){try{const txt=(n.q||'')+(n.note?'\n\n✎ '+n.note:'')+(n.title?'\n\n— «'+n.title+'»'+(n.pg?', '+T('sahifa')+' '+n.pg:''):'');
  ideas.push({text:txt,lang:n.lang||cur,ts:Date.now()});LS.set('ideas',ideas);try{render()}catch(e){}toast('Ovozli daftarga saqlandi')}catch(e){toast('Saqlab boʻlmadi')}}

/* --- onlayn kataloglar (OPDS) --- */
let netStack=[],netReq=0;const netCb={};
function httpGet(u){return new Promise(res=>{const id='h'+(++netReq);netCb[id]=res;N.libHttp(u,id)})}
function renderNet(B){if(!has()){B.innerHTML='<div class="ktempty">'+svg('globe')+'<p>'+T('Bu funksiya faqat telefonda ishlaydi')+'</p></div>';return}
  if(!netStack.length){B.innerHTML='<p class="sub" style="text-align:left">'+T('Ochiq kutubxonalardan bepul kitoblarni toʻgʻridan-toʻgʻri yuklab oling (OPDS kataloglari).')+'</p>'+
    OPDS.map((c,i)=>'<button class="row1" data-c="'+i+'"><span class="ri">'+svg('globe')+'</span><b class="noi18n">'+esc(c.t)+'<small>'+esc(c.d||c.u)+'</small></b><span class="chev" data-x="'+i+'">'+svg('x')+'</span></button>').join('')+
    '<button class="row1" id="ktOpAdd"><span class="ri">'+svg('plus')+'</span><b>'+T('Katalog qoʻshish')+'<small>'+T('OPDS manzili (URL)')+'</small></b></button>';
    B.querySelectorAll('[data-c]').forEach(x=>x.onclick=e=>{const i=+x.dataset.c;if(e.target.closest('[data-x]')){askSheet('Katalog oʻchirilsinmi?',OPDS[i].t,{ok:'Oʻchirish',danger:true}).then(y=>{if(y){OPDS.splice(i,1);LS.set('lbOpds',OPDS);ktRender()}});return}
      netStack=[{u:OPDS[i].u,t:OPDS[i].t}];ktRender()});
    $('ktOpAdd').onclick=()=>inSheet('OPDS katalog manzili','https://','https://…/opds').then(u=>{if(!u||!/^https?:\/\/.+/.test(u.trim()))return;OPDS.push({t:u.trim().replace(/^https?:\/\//,'').split('/')[0],u:u.trim(),d:u.trim()});LS.set('lbOpds',OPDS);ktRender()});return}
  const top=netStack[netStack.length-1];
  B.innerHTML='<div class="crumbs"><button data-b>'+svg('back')+'</button><span class="noi18n">'+esc(top.t||'')+'</span></div><div id="ktNet"><div class="ktempty"><p>'+T('Yuklanmoqda…')+'</p></div></div>';
  B.querySelector('[data-b]').onclick=()=>{netStack.pop();ktRender()};
  httpGet(top.u).then(r=>{if(netStack[netStack.length-1]!==top)return;const box=$('ktNet');if(!box)return;
    if(r.code<200||r.code>=400){box.innerHTML='<div class="ktempty"><p>'+T('Katalogni ochib boʻlmadi')+' ('+esc(r.code||'—')+')</p><p class="muted noi18n">'+esc(String(r.body).slice(0,200))+'</p></div>';return}
    let x;try{x=new DOMParser().parseFromString(r.body,'application/xml')}catch(e){}
    if(!x||x.getElementsByTagName('parsererror').length){box.innerHTML='<div class="ktempty"><p>'+T('Bu OPDS katalog emas')+'</p></div>';return}
    const base=r.url||top.u,abs=h=>{try{return new URL(h,base).href}catch(e){return h}};
    const links=el=>[...el.children].filter(c=>c.localName==='link').map(l=>({rel:l.getAttribute('rel')||'',type:l.getAttribute('type')||'',href:abs(l.getAttribute('href')||''),title:l.getAttribute('title')||''}));
    const feedLinks=links(x.documentElement),next=feedLinks.find(l=>l.rel==='next'),srch=feedLinks.find(l=>l.rel==='search');
    const E=[...x.documentElement.children].filter(c=>c.localName==='entry');
    const txt=(el,n)=>{const c=[...el.children].find(c=>c.localName===n);return c?c.textContent.trim():''};
    box.innerHTML=(srch?'<label class="ktq net">'+svg('search')+'<input id="ktNq" type="search" placeholder="'+T('Katalogdan qidirish')+'"></label>':'')+
     E.map((en,i)=>{const L=links(en),acq=L.filter(l=>/acquisition/.test(l.rel)&&!/buy|borrow|subscribe/.test(l.rel)),nav=L.find(l=>!/acquisition|image|thumbnail|alternate/.test(l.rel)&&/atom|opds/.test(l.type));
       const th=L.find(l=>/thumbnail/.test(l.rel))||L.find(l=>/opds-spec.org\/image/.test(l.rel));
       const au=[...en.children].filter(c=>c.localName==='author').map(a=>txt(a,'name')).filter(Boolean).join(', ');
       const sm=(txt(en,'summary')||txt(en,'content')).replace(/<[^>]*>/g,' ').slice(0,160);
       en._acq=acq;en._nav=nav;
       return '<div class="opd" data-e="'+i+'">'+(th?'<img loading="lazy" src="'+esc(th.href)+'" alt="">':'<span class="ri">'+svg(acq.length?'book':'folder')+'</span>')+'<div><b class="noi18n">'+esc(txt(en,'title'))+'</b>'+(au?'<small class="noi18n">'+esc(au)+'</small>':'')+(sm?'<p class="muted noi18n">'+esc(sm)+'</p>':'')+
         (acq.length?'<div class="opa">'+acq.map((a,k)=>'<button class="tb sm" data-a="'+k+'">'+svg('download')+'<span class="noi18n">'+esc(fmtOf(a.type,a.href))+'</span></button>').join('')+'</div>':'')+'</div>'+(nav&&!acq.length?'<span class="chev">›</span>':'')+'</div>'}).join('')+
     (next?'<button class="tb" id="ktNx" style="width:100%;justify-content:center">'+T('Keyingi sahifa')+' ›</button>':'')+(E.length?'':'<div class="ktempty"><p>'+T('Boʻsh')+'</p></div>');
    box.querySelectorAll('[data-e]').forEach(el=>el.onclick=e=>{const en=E[+el.dataset.e];const a=e.target.closest('[data-a]');
      if(a){const l=en._acq[+a.dataset.a];download(l.href,txt(en,'title'),fmtOf(l.type,l.href));return}
      if(en._nav)netStack.push({u:en._nav.href,t:txt(en,'title')}),ktRender()});
    if(next)$('ktNx').onclick=()=>{netStack.push({u:next.href,t:top.t});ktRender()};
    if(srch){const qi=$('ktNq');qi.onkeydown=async e=>{if(e.key!=='Enter'||!qi.value.trim())return;let tpl=srch.href;
      if(/opensearchdescription/.test(srch.type)){const d=await httpGet(srch.href);try{const dx=new DOMParser().parseFromString(d.body,'application/xml');const u=[...dx.getElementsByTagName('Url')].find(u=>/atom|opds/.test(u.getAttribute('type')||''))||dx.getElementsByTagName('Url')[0];if(u)tpl=new URL(u.getAttribute('template'),srch.href).href}catch(er){}}
      netStack.push({u:tpl.replace('{searchTerms}',encodeURIComponent(qi.value.trim())).replace(/\{[^}]*\?\}/g,''),t:'🔍 '+qi.value.trim()});ktRender()}}
    i18Tree(box)})}
function fmtOf(type,href){const t=(type||'')+' '+(href||'');return /epub/.test(t)?(/noimages|images=0/.test(href)?'EPUB (rasmsiz)':'EPUB'):/pdf/.test(t)?'PDF':/fb2/.test(t)?'FB2':/mobipocket|\.mobi|kindle/.test(t)?'MOBI':/plain|\.txt/.test(t)?'TXT':/html/.test(t)?'HTML':/zip/.test(t)?'ZIP':'Fayl'}
const dlCb={};
function download(url,ttl,f){const ext=({EPUB:'epub','EPUB (rasmsiz)':'epub',PDF:'pdf',FB2:'fb2',MOBI:'mobi',TXT:'txt',HTML:'html',ZIP:'zip'})[f]||'epub';
  const nm=(ttl||'kitob').replace(/[\\/:*?"<>|]/g,' ').slice(0,80)+'.'+ext,id='d'+(++netReq);toast(T('Yuklab olinmoqda')+': '+ttl);
  dlCb[id]=m=>{const b=JSON.parse(m);b.title=ttl;addBooks([b]);toast('Kitob yuklab olindi','Ochish',()=>openBook(b.id))};N.libDownload(url,nm,id)}

/* --- sozlamalar --- */
function renderSet(B){const F=(()=>{try{return JSON.parse(nat('libFolders')||'[]')}catch(e){return []}})();const cm=((+nat('libCacheSize')||0)/1048576).toFixed(1);
  B.innerHTML='<div class="sec"><h4>'+svg('folder')+T('Kitob papkalari')+'</h4>'+(F.length?F.map(u=>'<div class="ktf"><span class="noi18n">'+esc(decodeURIComponent(u.split('/tree/')[1]||u))+'</span><button class="ib" data-rf="'+esc(u)+'" aria-label="Olib tashlash">'+svg('x')+'</button></div>').join(''):'<p class="muted">'+T('Papka qoʻshilmagan')+'</p>')+
   '<div class="rowb"><button class="tb" id="ksAdd">'+svg('plus')+'<span>'+T('Papka qoʻshish')+'</span></button><button class="tb" id="ksScan">'+svg('refresh')+'<span>'+T('Qayta skanerlash')+'</span></button></div></div>'+
   '<div class="sec"><h4>'+svg('doc')+T('Koʻrsatiladigan formatlar')+'</h4><div class="fmts">'+FMT.map(f=>'<label><input type="checkbox" data-f="'+f+'"'+(SET.fmt[f]!==0?' checked':'')+'> '+f.toUpperCase()+'</label>').join('')+'</div></div>'+
   '<div class="sec"><h4>'+svg('tiles')+T('Koʻrinish')+'</h4><div class="chips" id="ksV"></div><label class="ksw"><input type="checkbox" id="ksCv"'+(SET.covers?' checked':'')+'> '+T('Kitob muqovalarini koʻrsatish')+'</label></div>'+
   '<div class="sec"><h4>'+svg('font')+T('Oʻqish')+'</h4><div id="ksRd"></div></div>'+
   '<div class="sec"><h4>'+svg('speaker')+T('Ovozli oʻqish')+'</h4><div id="ksTts"></div><button class="row1" id="ksEng"><span class="ri">'+svg('gear')+'</span><b>'+T('Ovoz dvijogi')+'<small>'+T('Onlayn/oflayn, lex.uz, ayol/erkak ovozi')+'</small></b><span class="chev">›</span></button></div>'+
   '<div class="sec"><h4>'+svg('trash')+T('Xotira')+'</h4><p class="muted">'+T('Kitoblar keshi')+': '+cm+' MB</p><div class="rowb"><button class="tb" id="ksCc">'+T('Keshni tozalash')+'</button><button class="tb" id="ksClr">'+T('Kutubxonani tozalash')+'</button></div></div>';
  B.querySelectorAll('[data-rf]').forEach(x=>x.onclick=()=>askSheet('Papka kutubxonadan olib tashlansinmi?','Fayllar qurilmada qoladi.',{ok:'Olib tashlash',danger:true}).then(y=>{if(!y)return;const u=x.dataset.rf;nat('libRemoveFolder',u);
    Object.keys(BOOKS).forEach(k=>{if(BOOKS[k].tree===u)delete BOOKS[k]});saveBooks();ktRender()}));
  $('ksAdd').onclick=()=>has()?N.libPickFolder():toast('Bu funksiya faqat telefonda ishlaydi');$('ksScan').onclick=()=>{if(has()){N.libRescan();toast('Skanerlanmoqda…')}};
  B.querySelectorAll('[data-f]').forEach(x=>x.onchange=()=>{SET.fmt[x.dataset.f]=x.checked?1:0;saveSet()});
  const V=[['grid','Toʻr'],['list','Roʻyxat'],['covers','Muqovalar']];chips($('ksV'),V.map(v=>[v[0],T(v[1])]),SET.view,'v');$('ksV').onclick=e=>{const b=e.target.closest('button');if(b){SET.view=b.dataset.v;saveSet();chips($('ksV'),V.map(v=>[v[0],T(v[1])]),SET.view,'v')}};
  $('ksCv').onchange=e=>{SET.covers=e.target.checked?1:0;saveSet()};
  rdControls($('ksRd'));ttsControls($('ksTts'));$('ksEng').onclick=()=>{try{window.__qa.ttsSheet()}catch(e){toast('Sozlamalar → Ovozli oʻqish')}};
  $('ksCc').onclick=()=>askSheet('Kitoblar keshi tozalansinmi?','Kitoblar keyingi ochilishda qayta tayyorlanadi.',{ok:'Tozalash'}).then(y=>{if(y){nat('libClearCache');ktRender()}});
  $('ksClr').onclick=()=>askSheet('Kutubxona roʻyxati tozalansinmi?','Fayllar, qaydlar va oʻqish joylari oʻchmaydi; kitoblarni qayta qoʻshish mumkin.',{ok:'Tozalash',danger:true}).then(y=>{if(y){BOOKS={};saveBooks();ktRender()}})}
function rdControls(el){el.innerHTML='<div class="kv"><span>'+T('Shrift oʻlchami')+'</span><span class="stp"><button class="tb sm" data-fs="-1">A−</button><b id="kvFs">'+SET.fs+'</b><button class="tb sm" data-fs="1">A+</button></span></div>'+
  '<div class="kv"><span>'+T('Qator oraligʻi')+'</span><div class="chips" id="kvLh"></div></div><div class="kv"><span>'+T('Shrift')+'</span><div class="chips" id="kvFn"></div></div>'+
  '<div class="kv"><span>'+T('Mavzu')+'</span><div class="chips" id="kvTh"></div></div><div class="kv"><span>'+T('Chekka')+'</span><div class="chips" id="kvMg"></div></div>'+
  '<label class="ksw"><input type="checkbox" id="kvJu"'+(SET.justify?' checked':'')+'> '+T('Matnni ikki tomonga tekislash')+'</label>';
  const LH=[['1.35','1.35'],['1.6','1.6'],['1.9','1.9']],FN=[['serif',T('Serif')],['sans',T('Sans')],['golos','Golos']],TH=[['auto',T('Ilova')],['day',T('Kun')],['sepia',T('Sepiya')],['night',T('Tun')],['black',T('Qora')]],MG=[['8','S'],['18','M'],['32','L']];
  const draw=()=>{chips($('kvLh'),LH,String(SET.lh),'v');chips($('kvFn'),FN,SET.font,'v');chips($('kvTh'),TH,SET.theme,'v');chips($('kvMg'),MG,String(SET.margin),'v');$('kvFs').textContent=SET.fs;applyRd()};draw();
  el.querySelectorAll('[data-fs]').forEach(b=>b.onclick=()=>{SET.fs=Math.max(12,Math.min(34,SET.fs+(+b.dataset.fs)));saveSet();draw()});
  $('kvLh').onclick=e=>{const b=e.target.closest('button');if(b){SET.lh=+b.dataset.v;saveSet();draw()}};$('kvFn').onclick=e=>{const b=e.target.closest('button');if(b){SET.font=b.dataset.v;saveSet();draw()}};
  $('kvTh').onclick=e=>{const b=e.target.closest('button');if(b){SET.theme=b.dataset.v;saveSet();draw()}};$('kvMg').onclick=e=>{const b=e.target.closest('button');if(b){SET.margin=+b.dataset.v;saveSet();draw()}};
  $('kvJu').onchange=e=>{SET.justify=e.target.checked?1:0;saveSet();applyRd()}}
function ttsControls(el){el.innerHTML='<div class="kv"><span>'+T('Til')+'</span><div class="chips" id="kvRl"></div></div><div class="kv"><span>'+T('Tezlik')+'</span><div class="chips" id="kvRt"></div></div>'+
  '<div class="kv"><span>'+T('Ajratish rangi')+'</span><div class="chips" id="kvHl"></div></div>'+
  '<label class="ksw"><input type="checkbox" id="kvAu"'+(SET.auto?' checked':'')+'> '+T('Oʻqilayotgan gapga avtomatik aylantirish')+'</label><label class="ksw"><input type="checkbox" id="kvAn"'+(SET.autoNext?' checked':'')+'> '+T('Keyingi bob/sahifaga oʻtib davom etish')+'</label><div id="kv72"></div>';
  const RL=[['auto',T('Avto')],['uz','UZ'],['ru','RU'],['en','EN']],RT=[['0.5','0.5×'],['0.75','0.75×'],['1','1×'],['1.25','1.25×'],['1.5','1.5×'],['1.75','1.75×'],['2','2×']],HL=[['y','🟨'],['g','🟩'],['b','🟦'],['p','🟪']];
  const draw=()=>{chips($('kvRl'),RL,SET.rlang,'v');chips($('kvRt'),RT,String(SET.rate),'v');chips($('kvHl'),HL,SET.hl,'v');applyRd()};draw();
  $('kvRl').onclick=e=>{const b=e.target.closest('button');if(b){SET.rlang=b.dataset.v;saveSet();draw();if(R.b){R.lang=bookLang();rdBar()}}};
  $('kvRt').onclick=e=>{const b=e.target.closest('button');if(b){SET.rate=+b.dataset.v;saveSet();draw();nat('setRate',SET.rate);if(R.playing)play(R.cur)}};
  $('kvHl').onclick=e=>{const b=e.target.closest('button');if(b){SET.hl=b.dataset.v;saveSet();draw()}};
  $('kvAu').onchange=e=>{SET.auto=e.target.checked?1:0;saveSet()};$('kvAn').onchange=e=>{SET.autoNext=e.target.checked?1:0;saveSet()};
  try{window.__o72&&window.__o72.controls($('kv72'))}catch(e){}}

/* ===================== Oʻquvchi (reader) ===================== */
const R={b:null,data:null,ch:0,kind:'',pdf:null,pages:0,pg:1,zoom:1,txt:false,sents:[],spans:[],playing:false,cur:-1,lang:'uz',req:0,saveT:0};
function ensureRd(){if($('kr'))return;const s=document.createElement('section');s.id='kr';s.className='screen';
  s.innerHTML='<div class="top rdtop"><button class="ib" id="krBack" aria-label="Orqaga">'+svg('back')+'</button><div class="rdt"><b id="krTitle" class="noi18n"></b><small id="krSub" class="noi18n"></small></div>'+
   '<button class="ib" id="krToc" aria-label="Mundarija">'+svg('toc')+'</button><button class="ib" id="krFind" aria-label="Qidirish">'+svg('search')+'</button><button class="ib" id="krBm" aria-label="Xatchoʻp">'+svg('bookmark')+'</button><button class="ib" id="krAa" aria-label="Koʻrinish">'+svg('font')+'</button></div>'+
   '<div class="rdwrap" id="krWrap"><div id="krText" class="rdtext noi18n"></div><div id="krPdf" class="rdpdf"></div></div>'+
   '<div class="rdsub noi18n" id="krSubt"></div>'+
   '<div class="rdbar" id="krBar"><div class="rdprog"><button class="ib" id="krPrev" aria-label="Oldingi">'+svg('prevT')+'</button><input type="range" id="krSl" min="0" max="1000" value="0" aria-label="Joy"><button class="ib" id="krNext" aria-label="Keyingi">'+svg('nextT')+'</button><span id="krPos" class="noi18n"></span></div>'+
   '<div class="rdctl"><button class="tb sm" id="krLang"></button><button class="tb sm" id="krRate"></button><button class="ib big" id="krSPrev" aria-label="Oldingi gap">'+svg('prevT')+'</button><button class="ib play" id="krPlay" aria-label="Ovozli oʻqish">'+svg('play')+'</button><button class="ib big" id="krSNext" aria-label="Keyingi gap">'+svg('nextT')+'</button>'+
   '<button class="tb sm" id="krMode"></button><button class="ib" id="krZo" aria-label="Kichraytirish">'+svg('zoomOut')+'</button><button class="ib" id="krZi" aria-label="Kattalashtirish">'+svg('zoomIn')+'</button></div></div>'+
   '<div class="selbar" id="selBar"><button data-s="hl">'+svg('hl')+'<span>Belgilash</span></button><button data-s="note">'+svg('note')+'<span>Qayd</span></button><button data-s="play">'+svg('play')+'<span>Shu yerdan</span></button><button data-s="copy">'+svg('copy')+'<span>Nusxa</span></button><button data-s="nb">'+svg('pen')+'<span>Daftarga</span></button><button data-s="share">'+svg('share')+'<span>Ulashish</span></button></div>';
  document.body.appendChild(s);
  $('krBack').onclick=closeRd;$('krToc').onclick=tocSheet;$('krFind').onclick=findSheet;$('krBm').onclick=toggleBm;$('krAa').onclick=aaSheet;
  $('krPlay').onclick=()=>R.playing?pause():play();$('krSPrev').onclick=()=>{if(R.cur>0)play(R.cur-1);else if(R.cur<=0)prevUnit(true)};$('krSNext').onclick=()=>{if(R.cur<R.sents.length-1)play(Math.max(0,R.cur+1));else nextUnit(true)};
  $('krPrev').onclick=()=>prevUnit();$('krNext').onclick=()=>nextUnit();
  $('krLang').onclick=()=>langPick(R.b.rl||'auto',v=>{R.b.rl=v;saveBooks();R.lang=bookLang();rdBar();if(R.playing)play(R.cur)});
  $('krRate').onclick=()=>{const L=[0.5,0.75,1,1.25,1.5,1.75,2],i=(L.indexOf(SET.rate)+1)%L.length;  /* 11.9: 0,5–2× */SET.rate=L[i];saveSet();nat('setRate',SET.rate);rdBar();if(R.playing)play(R.cur)};
  $('krMode').onclick=()=>{if(R.kind!=='pdf')return;stopTts();R.txt=!R.txt;showPdfMode()};
  $('krZi').onclick=()=>zoom(1.2);$('krZo').onclick=()=>zoom(1/1.2);
  let slT;$('krSl').oninput=()=>{clearTimeout(slT);slT=setTimeout(()=>{const v=+$('krSl').value/1000;if(R.kind==='pdf'){gotoPage(Math.max(1,Math.min(R.pages,Math.round(v*(R.pages-1))+1)))}else{const n=R.data.chapters.length,x=v*n,c=Math.min(n-1,Math.floor(x));if(c!==R.ch)showCh(c,{frac:x-c});else{const w=$('krWrap');w.scrollTop=(x-c)*(w.scrollHeight-w.clientHeight)}}},120)};
  $('krWrap').addEventListener('scroll',onScroll,{passive:true});
  $('krText').addEventListener('click',onTextTap);
  document.addEventListener('selectionchange',onSel);
  $('selBar').onclick=e=>{const b=e.target.closest('button');if(b)selAct(b.dataset.s)};
  i18Tree(s)}
function bookLang(){const v=R.b&&R.b.rl&&R.b.rl!=='auto'?R.b.rl:SET.rlang!=='auto'?SET.rlang:(R.autoLang||'uz');return v}
function rdBar(){$('krLang').textContent=(R.b&&R.b.rl&&R.b.rl!=='auto'||SET.rlang!=='auto'?'':'A·')+R.lang.toUpperCase();$('krRate').textContent=SET.rate+'×';
  $('krPlay').innerHTML=svg(R.playing?'pause':'play');$('krPlay').classList.toggle('on',R.playing);
  const pdf=R.kind==='pdf';$('krMode').style.display=pdf?'':'none';$('krMode').textContent=T(R.txt?'Sahifa':'Matn');$('krZi').style.display=$('krZo').style.display=pdf&&!R.txt?'':'none';
  $('krBm').classList.toggle('on',!!curBm())}
function applyRd(){const r=$('kr');if(!r)return;const th=SET.theme==='auto'?(document.documentElement.dataset.theme==='dark'?'night':'day'):SET.theme;r.dataset.th=th;r.dataset.hl=SET.hl;
  const t=$('krText');t.style.fontSize=SET.fs+'px';t.style.lineHeight=SET.lh;t.style.padding='8px '+SET.margin+'px 140px';t.style.textAlign=SET.justify?'justify':'left';
  t.style.fontFamily=SET.font==='serif'?'Georgia,"Noto Serif","Times New Roman",serif':SET.font==='golos'?'Golos,system-ui,sans-serif':'system-ui,Roboto,sans-serif'}

async function openBook(id,at){const b=BOOKS[id];if(!b){toast('Kitob topilmadi');return}
  try{if(window.__o55&&window.__o55.precheck&&!window.__o55.precheck(b,()=>openBook(id,at)))return}catch(e){}ensureRd();stopTts();
  R.b=b;R.data=null;R.kind=fx(b)==='pdf'?'pdf':'text';R.sents=[];R.spans=[];R.cur=-1;R.pdf=null;R.txt=false;R.autoLang=b.lang||'';
  ST.recent=[id,...ST.recent.filter(x=>x!==id)].slice(0,300);(ST.prog[id]=ST.prog[id]||{}).ts=Date.now();saveST();
  $('krTitle').textContent=title(b);$('krSub').textContent=au(b.author)||fx(b).toUpperCase();$('krText').innerHTML='<div class="rdload">'+T('Ochilmoqda…')+'</div>';$('krPdf').innerHTML='';
  $('krText').style.display='';$('krPdf').style.display='none';applyRd();scr('kr');hideSel();
  R.lang=bookLang();rdBar();nat('setRate',SET.rate);if(R.lang==='uz')nat('uzWarm');
  const p=ST.prog[id]||{};
  if(fx(b)==='djvu'){$('krText').innerHTML='<div class="rdload">'+T('DjVu sahifalarini ilova hozircha chiza olmaydi (ochiq dekoderlar GPL litsenziyasida). Faylni telefondagi boshqa oʻquvchi ilovada ochishingiz mumkin.')+'<br><br><button class="tb pri" id="krExt">'+T('Boshqa ilovada ochish')+'</button></div>';$('krExt').onclick=()=>nat('libOpenExternal',b.uri,'image/vnd.djvu');return}
  if(R.kind==='pdf'){R.pok=0;R.pfail=0;try{await Promise.race([openPdf(b,at&&at.pg?at.pg:p.pg||1,at),new Promise((_,rej)=>setTimeout(()=>rej(new Error(T('fayl juda sekin oʻqilmoqda yoki shikastlangan'))),45000))])}
    catch(e){if(R.b!==b)return;$('krText').style.display='';$('krText').innerHTML='<div class="rdload">'+T('PDF ni ochib boʻlmadi')+': '+esc(e&&e.message||e)+'<br><br><button class="tb pri" id="krRetry">'+T('Qayta urinish')+'</button> <button class="tb" id="krExt">'+T('Boshqa ilovada ochish')+'</button></div>';
      $('krRetry').onclick=()=>openBook(b.id,at);$('krExt').onclick=()=>nat('libOpenExternal',b.uri,'application/pdf')}return}
  if(!has()){$('krText').innerHTML='<div class="rdload">'+T('Bu funksiya faqat telefonda ishlaydi')+'</div>';return}
  const req='p'+(++R.req);R.wait=req;
  window.__libWait=window.__libWait||{};window.__libWait[req]=(st,msg)=>{if(R.wait!==req||R.b!==b)return;
    if(st!=='ok'){$('krText').innerHTML='<div class="rdload">'+T('Kitobni ochib boʻlmadi')+': '+esc(msg)+'<br><br><button class="tb" id="krExt">'+T('Boshqa ilovada ochish')+'</button></div>';$('krExt').onclick=()=>nat('libOpenExternal',b.uri,'');return}
    try{R.data=JSON.parse(N.libParsed(b.uri))}catch(e){$('krText').innerHTML='<div class="rdload">'+T('Kitobni ochib boʻlmadi')+'</div>';return}
    let ch=0;if(R.data.title&&!b.title){b.title=R.data.title;$('krTitle').textContent=b.title}if(au(R.data.author)&&!au(b.author)){b.author=au(R.data.author);$('krSub').textContent=b.author}
    if(R.data.lang){const l=R.data.lang.slice(0,2).toLowerCase();if(['uz','ru','en'].includes(l))b.lang=l}
    if(!b.lang){const s=R.data.chapters.slice(0,3).map(c=>c.h.replace(/<[^>]*>/g,' ')).join(' ').slice(0,6000);try{b.lang=docLang(s)}catch(e){}}
    R.autoLang=b.lang||'uz';R.lang=bookLang();rdBar();saveBooks();bookCover(b);
    if(at&&at.ch!=null)ch=at.ch;else if(p.ch!=null)ch=p.ch;
    showCh(Math.min(ch,R.data.chapters.length-1),at&&at.si!=null?{si:at.si,play:at.play}:{frac:p.y||0,play:at&&at.play})};
  N.libParse(b.uri,b.name||'kitob',req)}
function bookCover(b){if(!R.data||!R.data.cover||nat('libCoverGet',b.id))return;const d=nat('libRes',b.uri,b.name,R.data.cover);if(!d||!/^data:image/.test(d))return;
  const im=new Image();im.onload=()=>{const c=document.createElement('canvas'),w=240,h=Math.round(im.height*w/im.width);c.width=w;c.height=Math.min(h,480);c.getContext('2d').drawImage(im,0,0,w,h);try{const u=c.toDataURL('image/jpeg',.75);nat('libCoverPut',b.id,u)}catch(e){}};im.src=d}

/* --- bob (reflow) --- */
function showCh(i,o){o=o||{};const C=R.data.chapters,n=C.length;R.ch=Math.max(0,Math.min(n-1,i));const el=$('krText');
  el.innerHTML=C[R.ch].h||'<p></p>';
  el.querySelectorAll('img[data-res]').forEach(im=>imgObs().observe(im));
  wrapSents(el);applyNotes();
  $('krSub').textContent=(au(R.b.author)?au(R.b.author)+' · ':'')+(n>1?(C[R.ch].t||(T('Bob')+' '+(R.ch+1)))+' ('+(R.ch+1)+'/'+n+')':'');
  /* 10.0: fonda/bloklangan ekranda requestAnimationFrame chaqirilmaydi — keyingi bob ovozi toʻxtab qolardi */
  const w=$('krWrap');(document.hidden?(f=>setTimeout(f,0)):requestAnimationFrame)(()=>{if(o.si!=null&&R.spans[o.si]&&R.spans[o.si][0])R.spans[o.si][0].scrollIntoView({block:'center'});else w.scrollTop=(o.frac||0)*(w.scrollHeight-w.clientHeight);savePos();
    if(o.play)play(o.si!=null?o.si:firstVisible());});rdBar()}
let imIo=null;function imgObs(){if(imIo)return imIo;imIo=new IntersectionObserver(es=>es.forEach(e=>{if(!e.isIntersecting)return;imIo.unobserve(e.target);const p=e.target.dataset.res;
  const d=/^data:/.test(p)?p:nat('libRes',R.b.uri,R.b.name,p);if(d)e.target.src=d;else e.target.remove()}),{root:$('krWrap'),rootMargin:'400px'});return imIo}

/* gaplarga boʻlish va <span class="sn"> bilan oʻrash (matnni ovoz bilan sinxron ajratish uchun) */
const BLK='P,H1,H2,H3,H4,H5,H6,LI,TD,TH,BLOCKQUOTE,DD,DT,PRE,FIGCAPTION';
const ABBR=/(?:^|[\s(])(?:[A-ZА-ЯЎҚҒҲ]|т\.е|т\.д|т\.п|и\.т\.д|е\.g|i\.e|etc|Dr|Mr|Mrs|Ms|St|vs|No|ст|г|гг|им|см|рис|табл|стр|т|й|y|h\.k|ва\.ҳ\.к|b|s|m|ш|t|e\.g|Prof|проф|акад)\.$/i;
function splitSent(t){const out=[];let s=0;const re=/[.!?…]+["»”’')\]]*(?=\s|$)|[;:](?=\s)/g;let m;
  while((m=re.exec(t))){const e=m.index+m[0].length;const chunk=t.slice(s,e);if(m[0][0]==='.'&&ABBR.test(t.slice(Math.max(s,e-12),e)))continue;
    if(/[;:]/.test(m[0])&&e-s<160)continue;
    if(chunk.trim().length<2)continue;out.push([s,e]);s=e}
  if(s<t.length&&t.slice(s).trim())out.push([s,t.length]);
  const res=[];out.forEach(([a,b])=>{while(b-a>420){const seg=t.slice(a,a+420);let k=Math.max(seg.lastIndexOf(', '),seg.lastIndexOf(' — '));if(k<150)k=seg.lastIndexOf(' ');if(k<60)k=420;res.push([a,a+k+1]);a=a+k+1}res.push([a,b])});return res}
function wrapSents(root){R.sents=[];R.spans=[];let si=0;
  const blocks=[...root.querySelectorAll(BLK)].filter(b=>!b.querySelector(BLK));
  if(!blocks.length&&root.textContent.trim()){const p=document.createElement('p');while(root.firstChild)p.appendChild(root.firstChild);root.appendChild(p);blocks.push(p)}
  blocks.forEach(b=>{const tw=document.createTreeWalker(b,NodeFilter.SHOW_TEXT),nodes=[];let t='';while(tw.nextNode()){const n=tw.currentNode;nodes.push([n,t.length]);t+=n.nodeValue}
    if(!t.trim())return;const B=splitSent(t).map(([s,e])=>{const txt=t.slice(s,e).replace(/\s+/g,' ').trim();if(!txt)return null;const i=si++;R.sents.push(txt);R.spans.push([]);return [s,e,i]}).filter(Boolean);
    nodes.forEach(([n,off])=>{const v=n.nodeValue,ne=off+v.length,pc=[];B.forEach(([s,e,i])=>{if(e<=off||s>=ne)return;pc.push([Math.max(s,off)-off,Math.min(e,ne)-off,i])});if(!pc.length)return;
      const f=document.createDocumentFragment();let last=0;pc.forEach(([a,z,i])=>{if(a>last)f.appendChild(document.createTextNode(v.slice(last,a)));const sp=document.createElement('span');sp.className='snt';sp.dataset.s=i;sp.textContent=v.slice(a,z);f.appendChild(sp);R.spans[i].push(sp);last=z});
      if(last<v.length)f.appendChild(document.createTextNode(v.slice(last)));n.parentNode.replaceChild(f,n)})})}
function firstVisible(){const top=$('krWrap').getBoundingClientRect().top+8;for(let i=0;i<R.spans.length;i++){const s=R.spans[i][0];if(s&&s.getBoundingClientRect().bottom>top)return i}return 0}

/* --- ovozli oʻqish (sinxron) --- */
function play(from){if(!R.sents.length){if(R.kind==='pdf'&&!R.txt){pdfPageText(R.pg).then(()=>R.sents.length?play(0):nextUnit(true))}else toast('Oʻqiladigan matn yoʻq');return}
  if(from==null)from=R.cur>=0&&R.cur<R.sents.length?R.cur:firstVisible();
  if(typeof N.readStart!=='function'){toast('Bu funksiya ilovaning yangi versiyasida ishlaydi');return}
  R.playing=true;R.cur=from;mark(from);rdBar();nat('setRate',SET.rate);
  try{nat('playMeta',title(R.b),R.kind==='pdf'?T('sahifa')+' '+R.pg+' / '+R.pages:((R.data&&R.data.chapters&&R.data.chapters[R.ch]||{}).t||''))}catch(e){}
  N.readStart(JSON.stringify(window.__o72?window.__o72.speak(R.sents,R.lang,R.spans):R.sents),R.lang,from);pfNext(from)}
/* 10.0: onlayn ovozda joriy bobning qolgani + keyingi bob/bet fonda keshga — internet uzilsa ham lex.uz ovozi davom etadi */
async function pfNext(from){try{if(!N.ttsPrefetchBg||!(N.ttsOnlineNow&&N.ttsOnlineNow()))return;const b=R.b,lang=R.lang;let nx=[];
  const ss=t=>splitSent(t).map(([a,b])=>t.slice(a,b).replace(/\s+/g,' ').trim());
  if(R.kind==='pdf'){if(R.pg<R.pages){const t=await pageText(R.pg+1);nx=ss(t)}}
  else if(R.data&&R.ch<R.data.chapters.length-1)nx=ss(String(R.data.chapters[R.ch+1].h||'').replace(/<[^>]*>/g,' '));
  if(R.b!==b)return;const SP=window.__o72?l=>window.__o72.speak(l,lang):l=>l;N.ttsPrefetchBg(JSON.stringify(SP(R.sents).slice(from+3).concat(SP(nx)).filter(x=>x&&x.trim()).slice(0,600)),lang)}catch(e){}}
function pause(){R.playing=false;nat('readStop');rdBar()}
function stopTts(){if(R.playing){R.playing=false;nat('readStop')}if($('krPlay'))rdBar();const s=$('krSubt');if(s)s.classList.remove('on')}
function mark(i){document.querySelectorAll('#krText .snt.cur').forEach(s=>s.classList.remove('cur'));R.cur=i;const sp=R.spans[i]||[];sp.forEach(s=>s.classList.add('cur'));
  if(R.kind==='pdf'&&!R.txt){const st=$('krSubt');st.innerHTML='<span class="noi18n">'+esc(R.sents[i]||'')+'</span><small>'+T('sahifa')+' '+R.pg+'</small>';st.classList.add('on')}
  else if(SET.auto&&sp[0]){const w=$('krWrap').getBoundingClientRect(),r=sp[0].getBoundingClientRect();if(r.top<w.top+40||r.bottom>w.bottom-170)sp[0].scrollIntoView({block:'center',behavior:'smooth'})}}
const APP34={
  onRead(ev,a){if(!R.b)return;if(ev==='idx'){if(R.playing)mark(+a)}else if(ev==='done'){if(!R.playing)return;R.playing=false;rdBar();if(SET.autoNext)nextUnit(true)}
    else if(ev==='error'){R.playing=false;rdBar();toast(a||'Ovozli oʻqishda xatolik')}else if(ev==='note'){toast(a)}else if(ev==='engine'){R.engine=a}},
  onLibAdd(j){let a=[];try{a=JSON.parse(j)}catch(e){}if(!a.length)return;const n=addBooks(a);toast(n?T('Kutubxonaga qoʻshildi')+': '+n:'Bu kitoblar allaqachon bor');if($('kt')&&$('kt').classList.contains('on'))ktRender();if(a.length===1)openBook(a[0].id)},
  onLibScan(tree,j){let a=[];try{a=JSON.parse(j)}catch(e){}const ids=new Set(a.map(x=>x.id));Object.keys(BOOKS).forEach(k=>{if(BOOKS[k].tree===tree&&!ids.has(k))delete BOOKS[k]});const n=addBooks(a);
    toast(T('Papka skanerlandi')+': '+a.length+' '+T('ta fayl')+(n?' · '+T('yangi')+': '+n:''));if($('kt')&&$('kt').classList.contains('on'))ktRender()},
  onLibScanDone(){},onLibNote(m){toast(m)},onLibErr(m){toast(m||'Xatolik')},
  onLibParsed(req,st,msg){const f=window.__libWait&&window.__libWait[req];if(f){delete window.__libWait[req];f(st,msg)}},
  onLibHttp(req,code,body,url){const f=netCb[req];if(f){delete netCb[req];f({code:+code,body,url})}},
  onLibDl(req,st,a){if(st==='prog')return;const f=dlCb[req];if(st==='ok'&&f){delete dlCb[req];f(a)}else if(st==='err'){delete dlCb[req];toast(T('Yuklab boʻlmadi')+': '+a)}},
  onLibExternal(j){try{const b=JSON.parse(j);if(window.__lastExt===b.id&&Date.now()-(window.__lastExtT||0)<5000)return;window.__lastExt=b.id;window.__lastExtT=Date.now();addBooks([b]);openBook(b.id)}catch(e){}},
  onLibSharedText(t){textBook(t)}};
setTimeout(()=>{if(window.App)Object.assign(window.App,APP34);
  const pv=nat('libPendingView');if(pv){try{const o=JSON.parse(pv);if(o.text)textBook(o.text);else setTimeout(()=>APP34.onLibExternal(pv),300)}catch(e){}}},60);

function nextUnit(cont){if(R.kind==='pdf'){if(R.pg<R.pages){gotoPage(R.pg+1,cont)}else if(cont)toast('Kitob oxiri')}else if(R.data&&R.ch<R.data.chapters.length-1)showCh(R.ch+1,{frac:0,play:cont});else if(cont){toast('Kitob oxiri');ST.prog[R.b.id].pct=1;saveST()}}
function prevUnit(cont){if(R.kind==='pdf'){if(R.pg>1)gotoPage(R.pg-1,cont)}else if(R.data&&R.ch>0)showCh(R.ch-1,{frac:cont?0:0,play:cont})}
function onTextTap(e){if(window.getSelection&&String(getSelection()).trim())return;const sp=e.target.closest('.snt');
  if(sp&&R.playing){play(+sp.dataset.s);return}
  if(sp&&sp.classList.contains('hln')){const n=noteAt(+sp.dataset.s);if(n){noteSheet(n);return}}
  if(e.target.closest('img'))return;$('kr').classList.toggle('imm')}
function onScroll(){clearTimeout(R.saveT);R.saveT=setTimeout(savePos,400);if(R.kind==='pdf'&&!R.txt)pdfScroll()}
function savePos(){if(!R.b)return;const w=$('krWrap'),p=ST.prog[R.b.id]=ST.prog[R.b.id]||{};p.ts=Date.now();
  if(R.kind==='pdf'){p.pg=R.pg;p.pct=R.pages>1?(R.pg-1)/(R.pages-1):1;$('krSl').value=Math.round(p.pct*1000);$('krPos').textContent=R.pg+' / '+R.pages}
  else if(R.data){const y=w.scrollHeight>w.clientHeight?w.scrollTop/(w.scrollHeight-w.clientHeight):1,n=R.data.chapters.length;p.ch=R.ch;p.y=y;p.pct=Math.min(1,(R.ch+y)/n);$('krSl').value=Math.round(p.pct*1000);$('krPos').textContent=Math.round(p.pct*100)+'%'}
  saveST();$('krBm').classList.toggle('on',!!curBm())}
function closeRd(){stopTts();nat('playEnd');savePos();hideSel();scr('kr',false);try{if(R.pdf)R.pdf.destroy()}catch(e){}R.pdf=null;R.b=null;if($('kt')&&$('kt').classList.contains('on'))ktRender();try{tabSync()}catch(e){}}

/* --- belgilash, zametka, xatchoʻp --- */
function selRange(){const s=getSelection();if(!s||s.isCollapsed||!s.rangeCount)return null;const r=s.getRangeAt(0);if(!$('krText').contains(r.commonAncestorContainer))return null;
  const a=(r.startContainer.nodeType===1?r.startContainer:r.startContainer.parentElement).closest('.snt'),b=(r.endContainer.nodeType===1?r.endContainer:r.endContainer.parentElement).closest('.snt');
  if(!a||!b)return null;return {si:+a.dataset.s,ei:+b.dataset.s,q:String(s).trim(),rect:r.getBoundingClientRect()}}
let selT;function onSel(){clearTimeout(selT);selT=setTimeout(()=>{if(!$('kr')||!$('kr').classList.contains('on'))return;const r=selRange();const bar=$('selBar');
  if(!r||!r.q){hideSel();return}bar.classList.add('on');const top=Math.max(64,r.rect.top-58);bar.style.top=(r.rect.top>130?top:Math.min(innerHeight-200,r.rect.bottom+12))+'px'},120)}
function hideSel(){const b=$('selBar');if(b)b.classList.remove('on')}
function selAct(k){const r=selRange();if(!r){hideSel();return}const base={id:'n'+Date.now(),bid:R.b.id,title:title(R.b),ch:R.kind==='pdf'?null:R.ch,pg:R.kind==='pdf'?R.pg:null,si:Math.min(r.si,r.ei),ei:Math.max(r.si,r.ei),q:r.q,lang:R.lang,ts:Date.now(),c:SET.hl};
  if(k==='copy'){N.copy(r.q);toast('Nusxalandi')}
  else if(k==='share')nat('share',r.q+'\n\n— «'+title(R.b)+'»');
  else if(k==='play'){getSelection().removeAllRanges();play(base.si)}
  else if(k==='nb')toDaftar(base);
  else if(k==='hl'){NOTES.push(base);saveNotes();applyNotes();toast('Belgilandi')}
  else if(k==='note'){inSheet('Qayd','','Fikringizni yozing',true).then(v=>{if(v==null)return;base.note=v.trim();NOTES.push(base);saveNotes();applyNotes();toast('Qayd saqlandi','Daftarga',()=>toDaftar(base))});}
  if(k!=='play')try{getSelection().removeAllRanges()}catch(e){}hideSel()}
function unitNotes(){return NOTES.filter(n=>n.bid===R.b.id&&n.c!=='bm'&&(R.kind==='pdf'?n.pg===R.pg:n.ch===R.ch))}
function applyNotes(){document.querySelectorAll('#krText .snt.hln').forEach(s=>{s.classList.remove('hln');s.removeAttribute('data-c')});
  unitNotes().forEach(n=>{for(let i=n.si;i<=n.ei;i++)(R.spans[i]||[]).forEach(s=>{s.classList.add('hln');s.dataset.c=n.c;if(n.note)s.classList.add('hasn')})})}
function noteAt(i){return unitNotes().find(n=>i>=n.si&&i<=n.ei)}
function noteSheet(n){menu(n.note?'Qayd':'Belgi',[['edit',n.note?'Tahrirlash: '+n.note.slice(0,60):'Qayd qoʻshish'],['play','Shu yerdan oʻqish'],['nb','Ovozli daftarga'],['copy','Nusxalash'],['del','Oʻchirish']],k=>{
  if(k==='edit')inSheet('Qayd',n.note||'','',true).then(v=>{if(v==null)return;n.note=v.trim();saveNotes();applyNotes()});
  else if(k==='play')play(n.si);else if(k==='nb')toDaftar(n);else if(k==='copy'){N.copy(n.q+(n.note?'\n'+n.note:''));toast('Nusxalandi')}
  else if(k==='del'){NOTES=NOTES.filter(x=>x.id!==n.id);saveNotes();applyNotes();toast('Oʻchirildi')}})}
function curBm(){if(!R.b)return null;return NOTES.find(n=>n.bid===R.b.id&&n.c==='bm'&&(R.kind==='pdf'?n.pg===R.pg:n.ch===R.ch&&Math.abs((n.si||0)-firstVisibleSafe())<3))}
function firstVisibleSafe(){try{return R.kind==='pdf'?0:firstVisible()}catch(e){return 0}}
function toggleBm(){if(!R.b)return;const e=curBm();if(e){NOTES=NOTES.filter(x=>x!==e);saveNotes();toast('Xatchoʻp olib tashlandi')}
  else{const si=R.kind==='pdf'?0:firstVisible();NOTES.push({id:'n'+Date.now(),bid:R.b.id,title:title(R.b),c:'bm',ch:R.kind==='pdf'?null:R.ch,pg:R.kind==='pdf'?R.pg:null,si,ei:si,q:R.kind==='pdf'?T('Sahifa')+' '+R.pg:(R.sents[si]||'').slice(0,200),ts:Date.now()});saveNotes();toast('Xatchoʻp qoʻyildi')}rdBar()}

/* --- mundarija, qidiruv, koʻrinish --- */
async function tocSheet(){if(!R.b)return;let items=[];
  if(R.kind==='pdf'){try{const o=await R.pdf.getOutline();const flat=(a,d)=>(a||[]).forEach(x=>{items.push({t:' '.repeat(d*3)+x.title,dest:x.dest});flat(x.items,d+1)});flat(o,0)}catch(e){}
    const bms=NOTES.filter(n=>n.bid===R.b.id&&n.pg).sort((a,b)=>a.pg-b.pg);
    const opts=[['go',T('Sahifaga oʻtish…'),R.pg+' / '+R.pages]].concat(bms.map((n,i)=>['b'+i,(n.c==='bm'?'🔖 ':'✎ ')+T('sahifa')+' '+n.pg,(n.note||n.q||'').slice(0,80)])).concat(items.slice(0,300).map((x,i)=>['o'+i,x.t,'']));
    pickSheet('Mundarija',opts,null,async k=>{if(k==='go'){const v=await inSheet('Sahifa raqami',String(R.pg),'1–'+R.pages,false,'Oʻtish');const n=parseInt(v);if(n>=1&&n<=R.pages)gotoPage(n)}
      else if(k[0]==='b')gotoPage(bms[+k.slice(1)].pg);
      else{const it=items[+k.slice(1)];try{let d=it.dest;if(typeof d==='string')d=await R.pdf.getDestination(d);const ix=await R.pdf.getPageIndex(d[0]);gotoPage(ix+1)}catch(e){}}});return}
  const C=R.data.chapters;pickSheet('Mundarija',C.map((c,i)=>[String(i),(c.t||T('Bob')+' '+(i+1)),i===R.ch?T('hozir oʻqilmoqda'):'']),String(R.ch),k=>showCh(+k,{frac:0}))}
async function findSheet(q){const v=(typeof q==='string'&&q)?q:await inSheet('Kitobdan qidirish','','Soʻz yoki ibora',false,'Qidirish');if(!v||!v.trim())return;const w=v.trim().toLowerCase(),res=[];
  if(R.kind==='pdf'){toast('Qidirilmoqda…');for(let p=1;p<=R.pages&&res.length<60;p++){const t=await pageText(p);const i=t.toLowerCase().indexOf(w);if(i>=0)res.push({pg:p,s:t.slice(Math.max(0,i-50),i+70)})}}
  else R.data.chapters.forEach((c,ci)=>{const t=c.h.replace(/<[^>]*>/g,' ').replace(/\s+/g,' ');let i=t.toLowerCase().indexOf(w),k=0;while(i>=0&&k<5&&res.length<80){res.push({ch:ci,s:t.slice(Math.max(0,i-50),i+70)});i=t.toLowerCase().indexOf(w,i+w.length);k++}});
  if(!res.length){toast('Topilmadi');return}
  pickSheet(T('Topildi')+': '+res.length,res.map((r,i)=>[String(i),'…'+r.s+'…',r.pg?T('sahifa')+' '+r.pg:(R.data.chapters[r.ch].t||T('Bob')+' '+(r.ch+1))]),null,k=>{const r=res[+k];
    if(r.pg){gotoPage(r.pg);return}showCh(r.ch,{frac:0});setTimeout(()=>{const i=R.sents.findIndex(s=>s.toLowerCase().includes(w));if(i>=0&&R.spans[i][0]){R.spans[i][0].scrollIntoView({block:'center'});R.spans[i].forEach(s=>{s.classList.add('found');setTimeout(()=>s.classList.remove('found'),2500)})}},80)})}
function aaSheet(){let sh=$('krAaS');if(!sh){sh=document.createElement('div');sh.id='krAaS';sh.className='pksh';document.body.appendChild(sh);sh.onclick=e=>{if(e.target===sh)sh.classList.remove('on')}}
  sh.innerHTML='<div class="pkb"><h4>'+T('Koʻrinish va ovoz')+'</h4><div id="aaR"></div><div id="aaT"></div><button class="row1" id="aaE"><span class="ri">'+svg('gear')+'</span><b>'+T('Ovoz dvijogi')+'<small>'+T('Onlayn/oflayn, lex.uz, ayol/erkak ovozi')+'</small></b><span class="chev">›</span></button></div>';
  rdControls($('aaR'));ttsControls($('aaT'));$('aaE').onclick=()=>{sh.classList.remove('on');try{window.__qa.ttsSheet()}catch(e){}};i18Tree(sh);requestAnimationFrame(()=>sh.classList.add('on'))}

/* ===================== PDF (pdf.js, boʻlaklab oʻqish — katta fayllar ham) ===================== */
function b64u8(s){const bin=atob(s),u=new Uint8Array(bin.length);for(let i=0;i<bin.length;i++)u[i]=bin.charCodeAt(i);return u}
async function pdfOpen(uri){const lib=await pdfLib();const size=+N.libSize(uri);if(!(size>0))throw new Error(T('Fayl topilmadi'));
  const first=b64u8(N.libRange(uri,0,Math.min(size,262144)));
  const tr=new lib.PDFDataRangeTransport(size,first);
  tr.requestDataRange=(b,e)=>{setTimeout(()=>{try{tr.onDataRange(b,b64u8(N.libRange(uri,b,e)))}catch(er){}},0)};
  return lib.getDocument({range:tr,rangeChunkSize:262144,disableAutoFetch:true,disableStream:true,isEvalSupported:false,length:size}).promise}
async function openPdf(b,pg,at){$('krText').innerHTML='<div class="rdload">'+T('PDF ochilmoqda…')+'</div>';const doc=await pdfOpen(b.uri);if(R.b!==b){doc.destroy();return}
  R.pdf=doc;R.pages=doc.numPages;R.pg=Math.max(1,Math.min(R.pages,pg||1));R.zoom=ST.prog[b.id]&&ST.prog[b.id].z||1;
  const p1=await doc.getPage(1),v=p1.getViewport({scale:1});R.ratio=v.height/v.width;
  /* 10.0: kitob darhol koʻrsatiladi; metadata, til va muqova — fonda (oldin katta PDF 7–8 s oq ekran edi) */
  R.autoLang=b.lang||'uz';R.lang=bookLang();$('krSub').textContent=(b.author?b.author+' · ':'')+R.pages+' '+T('sahifa');
  R.txt=!!(at&&at.si!=null&&at.pg);showPdfMode(at);
  setTimeout(async()=>{if(R.b!==b||R.pdf!==doc)return;
    try{const m=await doc.getMetadata();const t=m&&m.info&&m.info.Title;if(t&&!b.title&&t.length>3){b.title=t;$('krTitle').textContent=t;saveBooks()}if(m&&m.info&&au(m.info.Author)&&!au(b.author)){b.author=au(m.info.Author);saveBooks();$('krSub').textContent=b.author+' · '+R.pages+' '+T('sahifa')}}catch(e){}
    /* til: muqova/titul betlari kam matnli — 1200 belgi yigʻilguncha 8 betgacha oʻqiladi; eski (kam matnli) aniqlash bir marta qayta tekshiriladi */
    if(!b.lang||!b.langN){try{let t='';for(let p=1;p<=Math.min(R.pages,8)&&t.length<1200;p++){if(R.pdf!==doc)return;t+=' '+(await pageText(p))}
      if(t.trim().length>40){const L=docLang(t);b.langN=t.length;if(L!==b.lang){b.lang=L;if(R.b===b){R.autoLang=L;R.lang=bookLang();rdBar()}}saveBooks()}}catch(e){}}
    if(!nat('libCoverGet',b.id)){try{const c=document.createElement('canvas'),vv=p1.getViewport({scale:240/v.width});c.width=vv.width;c.height=vv.height;await p1.render({canvasContext:c.getContext('2d'),viewport:vv}).promise;nat('libCoverPut',b.id,c.toDataURL('image/jpeg',.72))}catch(e){}}},400)}
function showPdfMode(at){const pdf=!R.txt;$('krPdf').style.display=pdf?'':'none';$('krText').style.display=pdf?'none':'';rdBar();hideSel();
  if(pdf){layoutPdf();(document.hidden?(f=>setTimeout(f,0)):requestAnimationFrame)(()=>{gotoPage(R.pg,false,true);if(at&&at.play)play(0)})}
  else pdfPageText(R.pg,true).then(()=>{if(at&&at.si!=null&&R.spans[at.si]&&R.spans[at.si][0])R.spans[at.si][0].scrollIntoView({block:'center'});if(at&&at.play)play(at.si||0)})}
let pgIo=null;const rendered=new Map();
function layoutPdf(){const box=$('krPdf');box.innerHTML='';rendered.clear();const W=Math.min(box.clientWidth||innerWidth,1400)*R.zoom;
  for(let p=1;p<=R.pages;p++){const d=document.createElement('div');d.className='pg';d.dataset.p=p;d.style.width=W+'px';d.style.height=Math.round(W*R.ratio)+'px';d.innerHTML='<span>'+p+'</span>';box.appendChild(d)}
  if(pgIo)pgIo.disconnect();pgIo=new IntersectionObserver(es=>es.forEach(e=>{const p=+e.target.dataset.p;if(e.isIntersecting)renderPage(p,e.target);else unloadPage(p,e.target)}),{root:$('krWrap'),rootMargin:'900px 0px'});
  box.querySelectorAll('.pg').forEach(d=>pgIo.observe(d))}
async function renderPage(p,el){if(rendered.has(p)||!R.pdf)return;rendered.set(p,1);try{const pg=await R.pdf.getPage(p);const v0=pg.getViewport({scale:1}),W=el.clientWidth,dpr=Math.min(2,devicePixelRatio||1),v=pg.getViewport({scale:W/v0.width*dpr});
  el.style.height=Math.round(W*v0.height/v0.width)+'px';const c=document.createElement('canvas');c.width=Math.round(v.width);c.height=Math.round(v.height);c.style.width='100%';
  await pg.render({canvasContext:c.getContext('2d'),viewport:v}).promise;if(rendered.get(p)!==1)return;el.textContent='';el.appendChild(c);rendered.set(p,2);R.pok=(R.pok||0)+1}
  catch(e){rendered.delete(p);R.pfail=(R.pfail||0)+1;try{console.error('PDF sahifa',p,e&&e.message||e)}catch(x){}
    /* sahifa tasviri chizilmasa (shrift, xotira yoki himoyalangan PDF) — matn rejimiga oʻtiladi, oq ekran qolmaydi */
    if(!R.pok&&R.pfail>=2&&!R.txt&&R.kind==='pdf'){R.txt=true;toast(T('Sahifa tasvirini chizib boʻlmadi — matn rejimida ochildi'));try{showPdfMode()}catch(x){}}}}
function unloadPage(p,el){if(!rendered.has(p))return;rendered.delete(p);const c=el.querySelector('canvas');if(c){c.width=c.height=0;c.remove()}el.innerHTML='<span>'+p+'</span>'}
function pdfScroll(){const w=$('krWrap'),mid=w.scrollTop+w.clientHeight/3;const ps=$('krPdf').children;let lo=0,hi=ps.length-1;
  while(lo<hi){const m=(lo+hi+1)>>1;if(ps[m].offsetTop<=mid)lo=m;else hi=m-1}const p=lo+1;if(p!==R.pg){R.pg=p;if(!R.playing){R.sents=[];R.spans=[];R.cur=-1}savePos()}}
function gotoPage(p,cont,instant){R.pg=Math.max(1,Math.min(R.pages,p));R.sents=[];R.spans=[];R.cur=-1;
  if(R.txt){pdfPageText(R.pg,true).then(()=>{$('krWrap').scrollTop=0;if(cont)play(0)})}
  else{const el=$('krPdf').children[R.pg-1];if(el)$('krWrap').scrollTop=el.offsetTop-4;if(cont)pdfPageText(R.pg).then(()=>R.sents.length?play(0):nextUnit(true))}
  savePos()}
function zoom(f){if(R.kind!=='pdf'||R.txt)return;const w=$('krWrap'),rel=w.scrollTop/Math.max(1,w.scrollHeight);R.zoom=Math.max(.6,Math.min(4,R.zoom*f));(ST.prog[R.b.id]=ST.prog[R.b.id]||{}).z=R.zoom;saveST();layoutPdf();w.scrollTop=rel*w.scrollHeight}
const ptCache=new Map();
async function pageText(p,doc,bid){doc=doc||R.pdf;bid=bid||R.b.id;const k=bid+':'+p;if(ptCache.has(k))return ptCache.get(k);const pg=await doc.getPage(p),tc=await pg.getTextContent();let out='',lastY=null,line='';const L=[];
  const X72=window.__o72;if(X72&&X72.on()){try{out=X72.page(tc,pg.getViewport({scale:1}),p,bid)}catch(e){out=null}if(out!=null){
    if(!out.trim()){try{const o=window.__o51&&window.__o51.ocrText&&window.__o51.ocrText(bid,p);if(o&&String(o).trim())out=String(o)}catch(e){}}
    if(ptCache.size>200)ptCache.clear();ptCache.set(k,out);return out}out=''}
  tc.items.forEach(it=>{const y=it.transform?it.transform[5]:0;if(lastY!=null&&Math.abs(y-lastY)>2&&line){L.push([line,lastY]);line=''}line+=it.str+(it.hasEOL?'':/\s$/.test(it.str)?'':'');if(it.hasEOL){L.push([line,y]);line=''}lastY=y});if(line)L.push([line,lastY]);
  let gaps=[];for(let i=1;i<L.length;i++)gaps.push(Math.abs(L[i-1][1]-L[i][1]));const med=gaps.length?gaps.slice().sort((a,b)=>a-b)[gaps.length>>1]:12;
  L.forEach((l,i)=>{const s=l[0].trim();if(!s)return;if(i&&Math.abs(L[i-1][1]-l[1])>med*1.45)out+='\n\n';else if(out&&!out.endsWith('\n'))out+=/-$/.test(out)?'':' ';out=out.replace(/(\p{L})-$/u,'$1');out+=s});
  if(!out.trim()){try{const o=window.__o51&&window.__o51.ocrText&&window.__o51.ocrText(bid,p);if(o&&String(o).trim())out=String(o)}catch(e){}}
  if(ptCache.size>200)ptCache.clear();ptCache.set(k,out);return out}
async function pdfPageText(p,show){const t=await pageText(p);const box=show?$('krText'):document.createElement('div');
  box.innerHTML=t.trim()?t.split(/\n\n+/).map(x=>'<p>'+esc(x)+'</p>').join(''):'<p class="muted">'+T('Bu sahifada matn qatlami yoʻq (skanerlangan rasm boʻlishi mumkin)')+'</p>';
  if(!t.trim()){R.sents=[];R.spans=[];return}
  wrapSents(box);if(show){applyNotes();$('krSub').textContent=(R.b.author?R.b.author+' · ':'')+T('sahifa')+' '+p+' / '+R.pages}savePos()}

/* --- MP3 ga aylantirish (mavjud «Hujjatdan audio» funksiyasi orqali) --- */
async function toMp3(id){const b=BOOKS[id];if(!b)return;if(typeof docLoaded!=='function'){toast('Bu funksiya ilovaning yangi versiyasida ishlaydi');return}
  if(fx(b)==='pdf'){try{toast('PDF oʻqilmoqda…');const doc=await pdfOpen(b.uri);let t='';for(let p=1;p<=doc.numPages&&t.length<400000;p++)t+=(await pageText(p,doc,b.id))+'\n\n';try{doc.destroy()}catch(e){}docLoaded(b.name,t)}catch(e){toast('PDF ni oʻqib boʻlmadi')}return}
  const req='m'+(++R.req);window.__libWait=window.__libWait||{};window.__libWait[req]=(st,msg)=>{if(st!=='ok'){toast(msg);return}try{const d=JSON.parse(N.libParsed(b.uri));docLoaded(b.name,d.chapters.map(c=>c.h.replace(/<\/(p|h\d|li|tr)>/g,'\n').replace(/<[^>]*>/g,'')).join('\n\n'))}catch(e){toast('Xatolik')}};
  N.libParse(b.uri,b.name,req)}

/* --- Audiokitob: har bob alohida MP3 (navbat bilan, toʻxtatib qayta davom ettirish mumkin) --- */
let AB=null;
function abUi(){let e=$('abBar');if(!e){e=document.createElement('div');e.id='abBar';e.className='noi18n';
  e.style.cssText='position:fixed;left:12px;right:12px;bottom:calc(env(safe-area-inset-bottom) + 70px);z-index:60;background:var(--card,#fff);color:var(--tx,#111);border-radius:14px;box-shadow:0 6px 24px rgba(0,0,0,.25);padding:10px 12px;display:flex;gap:10px;align-items:center;font-size:14px';
  e.innerHTML='<div style="flex:1;min-width:0"><div id="abT" style="white-space:nowrap;overflow:hidden;text-overflow:ellipsis"></div><div class="bar" style="margin-top:6px"><i id="abP" style="width:0%"></i></div></div><button class="tb" id="abX">'+T('Toʻxtatish')+'</button>';
  document.body.appendChild(e);$('abX').onclick=()=>{if(!AB)return;AB.stop=true;N.auSynthCancel&&N.auSynthCancel()}}
  e.style.display=AB?'flex':'none';if(AB){const c=AB.list[AB.i];$('abT').textContent=T('Audiokitob')+' · '+(AB.i+1)+'/'+AB.list.length+' · '+(c?c.t:'');}}
function abHook(){if(window.__abHooked||!window.App)return;window.__abHooked=1;const A=window.App,p0=A.onAuProg,s0=A.onAuSaved,e0=A.onAuErr;
  A.onAuProg=function(i,n){if(AB){const w=$('abP');if(w)w.style.width=Math.round(100*(AB.i+i/n)/AB.list.length)+'%';return}return p0&&p0.apply(this,arguments)};
  A.onAuSaved=function(id,src){if(AB&&src==='doc'){AB.ids.push(id);ST.ab=ST.ab||{};ST.ab[AB.b.id]=AB.i+1;saveST();AB.i++;abNext();return}return s0&&s0.apply(this,arguments)};
  A.onAuErr=function(m){if(AB){const b=AB.b,i=AB.i,st=AB.stop;AB=null;abUi();toast(st?T('Audiokitob toʻxtatildi')+' ('+i+' '+T('bob tayyor')+')':(m||T('Xatolik')));return}return e0&&e0.apply(this,arguments)}}
function abNext(){if(!AB)return;if(AB.stop){AB.i=AB.list.length}
  if(AB.i>=AB.list.length){const n=AB.ids.length,b=AB.b;AB=null;abUi();if(ST.ab)delete ST.ab[b.id];saveST();vib&&vib(40);toast(T('Audiokitob tayyor')+': '+n+' '+T('ta MP3 — Audiolar boʻlimida'));return}
  const c=AB.list[AB.i];abUi();N.auSynth(AB.title+' — '+String(AB.i+1).padStart(2,'0')+'. '+c.t,AB.lang,JSON.stringify(c.p),AB.rate)}
async function abChapters(b){
  if(fx(b)==='pdf'){const doc=await pdfOpen(b.uri),out=[];const step=doc.numPages>60?20:10;
    for(let a=1;a<=doc.numPages;a+=step){let t='';const z=Math.min(doc.numPages,a+step-1);for(let p=a;p<=z;p++)t+=(await pageText(p,doc,b.id))+'\n\n';out.push({t:T('sahifa')+' '+a+'–'+z,x:t})}
    try{doc.destroy()}catch(e){}return out}
  return await new Promise((ok,no)=>{const req='a'+(++R.req);window.__libWait=window.__libWait||{};window.__libWait[req]=(st,msg)=>{if(st!=='ok'){no(new Error(msg));return}
    try{const d=JSON.parse(N.libParsed(b.uri));ok(d.chapters.map((c,i)=>({t:(c.t||'').trim()||(T('Bob')+' '+(i+1)),x:c.h.replace(/<\/(p|h\d|li|tr|div)>/g,'\n').replace(/<br\s*\/?>/g,'\n').replace(/<[^>]*>/g,'').replace(/&nbsp;/g,' ').replace(/&amp;/g,'&').replace(/&lt;/g,'<').replace(/&gt;/g,'>')})))}catch(e){no(e)}};
    N.libParse(b.uri,b.name,req)})}
async function audioBook(id){if(window.__pro&&!window.__pro.gate('audiobook'))return;if(window.__v73&&!window.__v73.ensure())return;const b=BOOKS[id];if(!b)return;if(!N.auSynth||!window.__o11){toast('Bu funksiya faqat telefonda ishlaydi');return}
  if(AB){toast(T('Audiokitob allaqachon tayyorlanmoqda'));return}
  let ch;try{toast(T('Kitob oʻqilmoqda…'));ch=await abChapters(b)}catch(e){toast(T('Kitobni oʻqib boʻlmadi'));return}
  const O=window.__o11,list=[];let carry='';
  ch.forEach((c,i)=>{const x=(carry+'\n'+c.x).trim();if(x.replace(/\s/g,'').length<300&&i<ch.length-1){carry=x;return}carry='';const p=O.docSplit(x);if(p.length)list.push({t:c.t.slice(0,60),p})});
  if(!list.length){toast('Hujjatda oʻqiladigan matn topilmadi');return}
  const all=list.map(c=>c.p.join(' ')).join(' '),lang=(b.rl&&b.rl!=='auto')?b.rl:O.docLang(all.slice(0,20000)),min=Math.max(1,Math.round(all.length/900));
  const done=(ST.ab&&ST.ab[id])||0,items=[['all',T('Butun kitob')+' — '+list.length+' '+T('ta MP3'),'≈ '+min+' '+T('daqiqa audio')+' · '+langName(lang)]];
  if(done>0&&done<list.length)items.unshift(['cont',T('Davom ettirish')+': '+(done+1)+'-'+T('bobdan'),list.length-done+' '+T('ta bob qoldi')]);
  if(R.b&&R.b.id===id&&R.data&&R.data.chapters&&list.length>1)items.push(['cur',T('Faqat joriy bob'),(R.data.chapters[R.ch]||{}).t||'']);
  items.push(['r12',T('Tezroq: 1,2×'),T('Butun kitob, ovoz tabiiy tezlashadi')]);
  pickSheet(T('Audiokitob (MP3, boblar boʻyicha)'),items,null,k=>{let from=0,rate=1,L=list;
    if(k==='cont')from=done;else if(k==='r12')rate=1.2;
    else if(k==='cur'){const t=(R.data.chapters[R.ch]||{}).t;const j=list.findIndex(c=>c.t===(t||'').slice(0,60));L=[list[j>=0?j:0]]}
    abHook();AB={b,list:L,i:from,ids:[],lang,rate,title:title(b),stop:false};abNext()})}
/* --- orqaga tugmasi --- */
if(typeof App2.back==='function'){const _bk34=App2.back;App2.back=function(){
  for(const id of ['lbIn','krAaS']){const s=$(id);if(s&&s.classList.contains('on')){s.classList.remove('on');return true}}
  if($('selBar')&&$('selBar').classList.contains('on')){hideSel();try{getSelection().removeAllRanges()}catch(e){}return true}
  if($('pkSheet')&&$('pkSheet').classList.contains('on'))return _bk34.apply(this,arguments);
  if($('kr')&&$('kr').classList.contains('on')){/* 10.0: toʻliq ekran rejimida ham «Orqaga» bir bosishda kitobdan chiqadi (Play Kitoblar/Kindle kabi) */$('kr').classList.remove('imm');closeRd();return true}
  if($('kt')&&$('kt').classList.contains('on')&&SET.tab==='net'&&netStack.length){netStack.pop();ktRender();return true}
  if($('kt')&&$('kt').classList.contains('on')&&SET.tab==='dirs'&&dirTree!=null){if(dirPath)dirPath=dirPath.split('/').slice(0,-1).join('/');else dirTree=null;ktRender();return true}
  return _bk34.apply(this,arguments)}}
document.addEventListener('keydown',e=>{if(e.key==='Escape'){['lbIn','krAaS'].forEach(id=>{const s=$(id);if(s)s.classList.remove('on')});hideSel()}});
/* ilova mavzusi oʻzgarsa oʻquvchi ham */
new MutationObserver(()=>applyRd()).observe(document.documentElement,{attributes:true,attributeFilter:['data-theme']});

/* --- Bosh menyu plitkasi --- */
try{HUB.unshift(['speaker','Matnni ovoz bilan oʻqish',()=>{navTo('kt');setTimeout(addMenu,250)},()=>'Bufer · fayl · Drive'],['library','Kutubxona',()=>navTo('kt'),()=>{const n=Object.keys(BOOKS).length;return n?n+' ta kitob':'PDF, EPUB, FB2, DOCX…'}])}catch(e){}

/* --- i18n --- */
const TR0={'Rasm yoki skaner (OCR)':['Фото или скан (OCR)','Photo or scan (OCR)'],'Rasmdagi matn tanib olinadi (internetsiz) va ovoz bilan oʻqiladi':['Текст с изображения распознаётся офлайн и читается вслух','Text is recognised from the image offline and read aloud'],
 'Galereyadan':['Из галереи','From the gallery'],'Kamera bilan':['Камерой','With the camera'],'Yana rasm qoʻshasizmi?':['Добавить ещё изображение?','Add another image?'],'Ha, yana rasm':['Да, ещё изображение','Yes, another image'],'Yoʻq, tayyor':['Нет, готово','No, done'],
 'Matn tanish moduli mavjud emas':['Модуль распознавания текста недоступен','The text recognition module is not available'],'Matnni tanib boʻlmadi':['Не удалось распознать текст','Could not recognise the text'],'Bu rasmda matn topilmadi':['На этом изображении текст не найден','No text found in this image'],'Matn topilmadi':['Текст не найден','No text found'],
 'Veb-sahifa (havola)':['Веб-страница (ссылка)','Web page (link)'],'Maqola yoki sahifa matnini havola orqali qoʻshish va tinglash':['Добавить статью или страницу по ссылке и слушать','Add an article or page by link and listen'],
 'Veb-sahifa havolasi':['Ссылка на веб-страницу','Web page link'],'Sahifa yuklanmoqda…':['Загрузка страницы…','Loading the page…'],'Sahifani ochib boʻlmadi':['Не удалось открыть страницу','Could not open the page'],
 'Sahifada oʻqiladigan matn topilmadi':['На странице не найден текст для чтения','No readable text found on the page'],'Manba':['Источник','Source']};
try{for(const k in TR0)I18.map.set(k,TR0[k])}catch(e){}
const TR={'Sahifa tasvirini chizib boʻlmadi — matn rejimida ochildi':['Не удалось отрисовать страницу — открыто в текстовом режиме','Could not render the page — opened in text mode'],'fayl juda sekin oʻqilmoqda yoki shikastlangan':['файл читается слишком медленно или повреждён','the file is reading too slowly or is damaged'],'Qayta urinish':['Повторить','Retry'],'Faylni yuborish':['Отправить файл','Send file'],'Telegram, pochta, Bluetooth…':['Telegram, почта, Bluetooth…','Telegram, email, Bluetooth…'],'Kutubxona':['Библиотека','Library'],'Bosh menyu':['Главное меню','Main menu'],'Papkalar':['Папки','Folders'],'Yaqinda':['Недавнее','Recent'],'Saralangan':['Избранное','Favorites'],'Xatchoʻplar':['Закладки','Bookmarks'],'Tarmoq':['Сеть','Network'],
 'Qidiruv':['Поиск','Search'],'Kutubxonaga qoʻshish':['Добавить в библиотеку','Add to library'],'Fayl(lar)ni tanlash':['Выбрать файл(ы)','Choose file(s)'],'Telefon, SD-karta, Google Drive, Yuklanmalar… (PDF, EPUB, FB2, DOCX, DOC, MD, TXT, RTF, ODT, MOBI, CBZ)':['Телефон, SD-карта, Google Диск, Загрузки… (PDF, EPUB, FB2, DOCX, DOC, MD, TXT, RTF, ODT, MOBI, CBZ)','Phone, SD card, Google Drive, Downloads… (PDF, EPUB, FB2, DOCX, DOC, MD, TXT, RTF, ODT, MOBI, CBZ)'],
 'Papka qoʻshish':['Добавить папку','Add folder'],'Papka va ichki papkalardagi barcha kitoblar avtomatik qoʻshiladi va yangilanadi':['Все книги из папки и вложенных папок добавляются и обновляются автоматически','All books in the folder and subfolders are added and kept up to date'],
 'Buferdan matn':['Текст из буфера','Text from clipboard'],'Nusxalangan matnni kitob sifatida saqlab, ovozli oʻqish':['Сохранить скопированный текст как книгу и прочитать вслух','Save copied text as a book and read it aloud'],'Matn kiritish':['Ввести текст','Enter text'],'Matnni yozing yoki joylang':['Напишите или вставьте текст','Type or paste text'],
 'Papkalarni qayta skanerlash':['Пересканировать папки','Rescan folders'],'Yangi qoʻshilgan fayllarni topish':['Найти новые файлы','Find newly added files'],'Onlayn kataloglar (OPDS)':['Онлайн-каталоги (OPDS)','Online catalogs (OPDS)'],'Project Gutenberg va boshqalar':['Project Gutenberg и другие','Project Gutenberg and more'],
 'Saralash':['Сортировка','Sort'],'Qoʻshilgan sana':['Дата добавления','Date added'],'Oxirgi oʻqilgan':['Последнее чтение','Last read'],'Nomi':['Название','Title'],'Muallif':['Автор','Author'],'Hajmi':['Размер','Size'],'Fayl sanasi':['Дата файла','File date'],'Format':['Формат','Format'],'Sana':['Дата','Date'],'Oʻqilgan':['Прочитано','Read'],
 'ta kitob':['книг','books'],'Roʻyxatni tozalash':['Очистить список','Clear list'],'Hali hech narsa oʻqilmagan':['Пока ничего не прочитано','Nothing read yet'],'Kutubxona boʻsh':['Библиотека пуста','Library is empty'],
 'Kitob yoki hujjat qoʻshing: telefon xotirasi, Google Drive, papka yoki buferdan.':['Добавьте книгу или документ: память телефона, Google Диск, папка или буфер обмена.','Add a book or document: phone storage, Google Drive, a folder or the clipboard.'],
 'Fayl tanlash':['Выбрать файл','Choose file'],'Buferdan':['Из буфера','From clipboard'],'Kataloglar':['Каталоги','Catalogs'],'Hech narsa topilmadi':['Ничего не найдено','Nothing found'],'Saralanganlarga':['В избранное','Favorite'],'Amallar':['Действия','Actions'],
 'Ochish':['Открыть','Open'],'Ovozli oʻqish':['Чтение вслух','Read aloud'],'Matn ajratilgan holda ovoz bilan oʻqiladi':['Чтение вслух с подсветкой текста','Read aloud with text highlighting'],'Saralanganlardan olish':['Убрать из избранного','Remove from favorites'],'Saralanganlarga qoʻshish':['Добавить в избранное','Add to favorites'],
 'Teglar':['Теги','Tags'],'Masalan: IELTS, farmakopeya':['Например: IELTS, фармакопея','E.g. IELTS, pharmacopoeia'],'Maʼlumot':['Сведения','Info'],'MP3 ga aylantirish':['Конвертировать в MP3','Convert to MP3'],'Audiolar boʻlimiga saqlanadi':['Сохраняется в «Аудио»','Saved to Audio'],'Ulashish':['Поделиться','Share'],
 'Kutubxonadan olib tashlash':['Убрать из библиотеки','Remove from library'],'Fayl qurilmada qoladi':['Файл останется на устройстве','The file stays on the device'],'Avtomatik':['Автоматически','Automatic'],'Oʻzbekcha':['Узбекский','Uzbek'],'Ruscha':['Русский','Russian'],'Inglizcha':['Английский','English'],
 'Ovozli oʻqish tili':['Язык чтения вслух','Read-aloud language'],'Matn tiliga qarab':['По языку текста','By text language'],'Telefon':['Телефон','Phone'],'Alohida qoʻshilgan fayllar':['Отдельно добавленные файлы','Individually added files'],'Telefon xotirasi, SD-karta yoki Google Drive papkasi':['Папка в памяти телефона, на SD-карте или в Google Диске','Folder on phone storage, SD card or Google Drive'],
 'Papka boʻsh':['Папка пуста','Folder is empty'],'Kitob kartasidagi ★ belgisini bosing — kitob shu yerda chiqadi. ⋮ → Teglar orqali guruhlang.':['Нажмите ★ на карточке книги — она появится здесь. Группируйте через ⋮ → Теги.','Tap ★ on a book card to see it here. Group books via ⋮ → Tags.'],
 'Hammasi':['Все','All'],'Qaydlar':['Заметки','Notes'],'Belgilar':['Выделения','Highlights'],'Eksport':['Экспорт','Export'],'Daftarga':['В блокнот','To notebook'],'Nusxalash':['Копировать','Copy'],'Oʻchirish':['Удалить','Delete'],'sahifa':['стр.','page'],
 'Kitob oʻqiyotganda matnni belgilang: «Belgilash», «Qayd» yoki yuqoridagi xatchoʻp tugmasi.':['Во время чтения выделите текст: «Выделить», «Заметка» или кнопка закладки вверху.','While reading, select text: “Highlight”, “Note” or the bookmark button above.'],
 'Ovozli daftarga saqlandi':['Сохранено в голосовой блокнот','Saved to the voice notebook'],'Bu funksiya faqat telefonda ishlaydi':['Эта функция работает только на телефоне','This feature works only on the phone'],
 'Ochiq kutubxonalardan bepul kitoblarni toʻgʻridan-toʻgʻri yuklab oling (OPDS kataloglari).':['Скачивайте бесплатные книги из открытых библиотек (каталоги OPDS).','Download free books from open libraries (OPDS catalogs).'],'Katalog qoʻshish':['Добавить каталог','Add catalog'],'OPDS manzili (URL)':['Адрес OPDS (URL)','OPDS address (URL)'],
 'Yuklanmoqda…':['Загрузка…','Loading…'],'Katalogni ochib boʻlmadi':['Не удалось открыть каталог','Could not open the catalog'],'Bu OPDS katalog emas':['Это не каталог OPDS','This is not an OPDS catalog'],'Katalogdan qidirish':['Поиск в каталоге','Search catalog'],'Keyingi sahifa':['Следующая страница','Next page'],'Boʻsh':['Пусто','Empty'],
 'Yuklab olinmoqda':['Загрузка','Downloading'],'Kitob yuklab olindi':['Книга загружена','Book downloaded'],'Yuklab boʻlmadi':['Не удалось загрузить','Download failed'],'Kitob papkalari':['Папки с книгами','Book folders'],'Papka qoʻshilmagan':['Папки не добавлены','No folders added'],'Qayta skanerlash':['Пересканировать','Rescan'],
 'Koʻrsatiladigan formatlar':['Показываемые форматы','Formats shown'],'Koʻrinish':['Вид','View'],'Kitob muqovalarini koʻrsatish':['Показывать обложки','Show covers'],'Oʻqish':['Чтение','Reading'],'Ovoz dvijogi':['Голосовой движок','Voice engine'],'Onlayn/oflayn, lex.uz, ayol/erkak ovozi':['Онлайн/офлайн, lex.uz, женский/мужской голос','Online/offline, lex.uz, female/male voice'],
 'Xotira':['Память','Storage'],'Kitoblar keshi':['Кэш книг','Book cache'],'Keshni tozalash':['Очистить кэш','Clear cache'],'Kutubxonani tozalash':['Очистить библиотеку','Clear library'],'Toʻr':['Сетка','Grid'],'Roʻyxat':['Список','List'],'Muqovalar':['Обложки','Covers'],
 'Shrift oʻlchami':['Размер шрифта','Font size'],'Qator oraligʻi':['Межстрочный интервал','Line spacing'],'Shrift':['Шрифт','Font'],'Mavzu':['Тема','Theme'],'Chekka':['Поля','Margins'],'Matnni ikki tomonga tekislash':['Выравнивание по ширине','Justify text'],'Ilova':['Как в приложении','App'],'Kun':['День','Day'],'Sepiya':['Сепия','Sepia'],'Tun':['Ночь','Night'],'Qora':['Чёрная','Black'],
 'Til':['Язык','Language'],'Tezlik':['Скорость','Speed'],'Ajratish rangi':['Цвет выделения','Highlight color'],'Avto':['Авто','Auto'],'Oʻqilayotgan gapga avtomatik aylantirish':['Автопрокрутка к читаемому предложению','Auto-scroll to the sentence being read'],'Keyingi bob/sahifaga oʻtib davom etish':['Продолжать со следующей главы/страницы','Continue to the next chapter/page'],
 'Mundarija':['Оглавление','Contents'],'Qidirish':['Поиск','Search'],'Xatchoʻp':['Закладка','Bookmark'],'Oldingi':['Назад','Previous'],'Keyingi':['Вперёд','Next'],'Oldingi gap':['Предыдущее предложение','Previous sentence'],'Keyingi gap':['Следующее предложение','Next sentence'],'Kichraytirish':['Уменьшить','Zoom out'],'Kattalashtirish':['Увеличить','Zoom in'],
 'Belgilash':['Выделить','Highlight'],'Qayd':['Заметка','Note'],'Shu yerdan':['Читать отсюда','Read from here'],'Nusxa':['Копия','Copy'],'Sahifa':['Страница','Page'],'Matn':['Текст','Text'],'Ochilmoqda…':['Открытие…','Opening…'],
 'DjVu formati hozircha qoʻllab-quvvatlanmaydi. Faylni PDF ga aylantirib qoʻshing.':['Формат DjVu пока не поддерживается. Конвертируйте файл в PDF.','DjVu is not supported yet. Convert the file to PDF.'],'PDF ni ochib boʻlmadi':['Не удалось открыть PDF','Could not open the PDF'],'Kitobni ochib boʻlmadi':['Не удалось открыть книгу','Could not open the book'],'Bob':['Глава','Chapter'],
 'Oʻqiladigan matn yoʻq':['Нет текста для чтения','No text to read'],'Bu funksiya ilovaning yangi versiyasida ishlaydi':['Функция работает в новой версии приложения','This works in the new app version'],'Kutubxonaga qoʻshildi':['Добавлено в библиотеку','Added to library'],'Bu kitoblar allaqachon bor':['Эти книги уже есть','These books are already there'],
 'Papka skanerlandi':['Папка просканирована','Folder scanned'],'ta fayl':['файлов','files'],'yangi':['новых','new'],'Kitob oxiri':['Конец книги','End of book'],'Belgilandi':['Выделено','Highlighted'],'Fikringizni yozing':['Напишите заметку','Write your note'],'Qayd saqlandi':['Заметка сохранена','Note saved'],
 'Belgi':['Выделение','Highlight'],'Qayd qoʻshish':['Добавить заметку','Add note'],'Shu yerdan oʻqish':['Читать отсюда','Read from here'],'Ovozli daftarga':['В голосовой блокнот','To voice notebook'],'Xatchoʻp olib tashlandi':['Закладка удалена','Bookmark removed'],'Xatchoʻp qoʻyildi':['Закладка добавлена','Bookmark added'],
 'Sahifaga oʻtish…':['Перейти к странице…','Go to page…'],'Sahifa raqami':['Номер страницы','Page number'],'Oʻtish':['Перейти','Go'],'hozir oʻqilmoqda':['читается сейчас','reading now'],'Kitobdan qidirish':['Поиск по книге','Search in book'],'Soʻz yoki ibora':['Слово или фраза','Word or phrase'],'Topilmadi':['Не найдено','Not found'],'Topildi':['Найдено','Found'],
 'Koʻrinish va ovoz':['Вид и голос','Display and voice'],'PDF ochilmoqda…':['Открытие PDF…','Opening PDF…'],'Fayl topilmadi':['Файл не найден','File not found'],'Bu sahifada matn qatlami yoʻq (skanerlangan rasm boʻlishi mumkin)':['На странице нет текстового слоя (возможно, скан)','No text layer on this page (may be a scan)'],
 'Saqlash':['Сохранить','Save'],'Bekor qilish':['Отмена','Cancel'],'Saqlash va oʻqish':['Сохранить и читать','Save and read'],'Matnni shu yerga yozing yoki joylang':['Напишите или вставьте текст сюда','Type or paste text here'],'Buferda matn yoʻq':['В буфере нет текста','Clipboard is empty'],'Teglar (vergul bilan)':['Теги (через запятую)','Tags (comma-separated)'],
 'Saralanganlarga qoʻshildi':['Добавлено в избранное','Added to favorites'],'Saralanganlardan olindi':['Убрано из избранного','Removed from favorites'],'Olib tashlandi':['Удалено','Removed'],'Oʻchirildi':['Удалено','Deleted'],'Qaytarish':['Вернуть','Undo'],'Nusxalandi':['Скопировано','Copied'],
 'Kitob kutubxonadan olib tashlansinmi?':['Убрать книгу из библиотеки?','Remove the book from the library?'],'Olib tashlash':['Убрать','Remove'],'Papka kutubxonadan olib tashlansinmi?':['Убрать папку из библиотеки?','Remove the folder from the library?'],'Fayllar qurilmada qoladi.':['Файлы останутся на устройстве.','Files stay on the device.'],
 'Kitoblar keshi tozalansinmi?':['Очистить кэш книг?','Clear the book cache?'],'Kitoblar keyingi ochilishda qayta tayyorlanadi.':['Книги подготовятся заново при следующем открытии.','Books will be re-prepared next time they open.'],'Tozalash':['Очистить','Clear'],'Kutubxona roʻyxati tozalansinmi?':['Очистить список библиотеки?','Clear the library list?'],
 'Yaqinda oʻqilganlar roʻyxati tozalansinmi?':['Очистить список недавних?','Clear the recent list?'],'Kitoblar va oʻqish joylari oʻchmaydi.':['Книги и позиции чтения сохранятся.','Books and reading positions are kept.'],'Katalog oʻchirilsinmi?':['Удалить каталог?','Delete the catalog?'],'OPDS katalog manzili':['Адрес каталога OPDS','OPDS catalog address'],
 'Qidirilmoqda…':['Поиск…','Searching…'],'Skanerlanmoqda…':['Сканирование…','Scanning…'],'Papka skanerlanmoqda…':['Сканирование папки…','Scanning folder…'],'Serif':['С засечками','Serif'],'Sans':['Без засечек','Sans'],'Fayl':['Файл','File'],'Papka':['Папка','Folder'],'Qoʻshilgan':['Добавлено','Added'],
 'Onlayn ovozga ulanib boʻlmadi — oflayn ovoz bilan davom etilmoqda':['Онлайн-голос недоступен — продолжаем офлайн-голосом','Online voice unavailable — continuing with the offline voice'],'Ovozli oʻqishda xatolik':['Ошибка чтения вслух','Read-aloud error'],
 'Fayl qurilmada qoladi (ilova yuklab olganlari bundan mustasno).':['Файл останется на устройстве (кроме загруженных приложением).','The file stays on the device (except files downloaded by the app).'],'Fayllar, qaydlar va oʻqish joylari oʻchmaydi; kitoblarni qayta qoʻshish mumkin.':['Файлы, заметки и позиции чтения сохранятся; книги можно добавить снова.','Files, notes and positions are kept; books can be re-added.'],
 'DjVu sahifalarini ilova hozircha chiza olmaydi (ochiq dekoderlar GPL litsenziyasida). Faylni telefondagi boshqa oʻquvchi ilovada ochishingiz mumkin.':['Приложение пока не отображает страницы DjVu (открытые декодеры под лицензией GPL). Файл можно открыть в другом приложении.','The app cannot render DjVu pages yet (open decoders are GPL-licensed). You can open the file in another reader app.'],'Boshqa ilovada ochish':['Открыть в другом приложении','Open in another app'],'Kutubxona':['Библиотека','Library'],'Matnni ovoz bilan oʻqish':['Чтение текста вслух','Read text aloud'],'Bufer · fayl · Drive':['Буфер · файл · Диск','Clipboard · file · Drive'],'PDF, EPUB, FB2, DOCX…':['PDF, EPUB, FB2, DOCX…','PDF, EPUB, FB2, DOCX…']};
for(const k in TR)I18.map.set(k,TR[k]);
try{I18PRE.ru.push([/^(\d+) ta kitob$/,'$1 книг'],[/^Oʻqish tili: (.+)$/,'Язык чтения: $1']);I18PRE.en.push([/^(\d+) ta kitob$/,'$1 books'],[/^Oʻqish tili: (.+)$/,'Reading language: $1'])}catch(e){}
function removeBook(id){const b=BOOKS[id];if(!b)return;if(/^file:/.test(b.uri))nat('libDeleteLocal',b.uri);delete BOOKS[id];ST.recent=ST.recent.filter(x=>x!==id);delete ST.fav[id];saveST();saveBooks();try{ktRender()}catch(e){}}
function opdsOpen(u,t){try{ensureKt();SET.tab='net';saveSet&&saveSet()}catch(e){}netStack.push({u,t:t||u});ktRender()}
/* 11.18: tashqi sinxron localStorage'ni yangilagach, xotiradagi holatni qayta oʻqish
   kerak — aks holda boshqa qurilmadagi oʻqilgan sahifa faqat qayta yuklashdan keyin koʻrinadi */
function stReload(){try{Object.assign(ST,LS.get('lbState',{}));const n=LS.get('lbNotes',[])||[];NOTES.length=0;n.forEach(x=>NOTES.push(x));
  try{const k=$('kt');if(k&&k.classList.contains('on'))render()}catch(e){}}catch(e){}}
window.__o34={stReload,showCh,play,addBooks,books:()=>BOOKS,addMenu,textBook,au,rdPlay:play,rdPause:pause,nextUnit,prevUnit,findSheet,removeBook,opdsOpen,applyRd,saveSet,rdBar,showPdfMode,zoom,closeRd,audioBook,inSheet,pdfOpen,gotoPage,cv:()=>({cvBusy,n:cvQ.length}),R,BOOKS:()=>BOOKS,addBooks,openBook,splitSent,wrapSents,render,ktOpen,NOTES:()=>NOTES,SET,pageText,ptClear:()=>ptCache.clear()};
})();
