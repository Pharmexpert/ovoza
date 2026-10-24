/* ===================== v10.0 · ext55: integratsiya — zaxira/sinxronga OCR va paket fayllari, modullar oʻrtasidagi bogʻlanishlar ===================== */
(function(){
/* 1) Zaxira: ocr_<kitob>.json va pack_<id>.json fayllari (N.save) ext42 uslubida paketga qoʻshiladi */
function pack55(){const o={ocr:{},pack:{}};
  try{Object.keys((window.__o34&&window.__o34.BOOKS())||{}).forEach(id=>{const v=N.load('ocr_'+id+'.json');if(v&&v.length>2)o.ocr[id]=v})}catch(e){}
  try{const P=LS.get('packs',{})||{};Object.keys(P).forEach(id=>{const v=N.load('pack_'+id+'.json');if(v&&v.length>2)o.pack[id]=v})}catch(e){}
  return (Object.keys(o.ocr).length||Object.keys(o.pack).length)?o:null}
try{const _bd=bkData;bkData=function(){const s=_bd.apply(this,arguments);try{const p=pack55();if(!p)return s;const ps=JSON.stringify(p);
    if(!window.__bkFull&&ps.length>1500000)return s;const o=JSON.parse(s);o.x55=p;return JSON.stringify(o)}catch(e){return s}}}catch(e){}
try{const _ba=bkApply;bkApply=function(txt){let o=null;try{o=JSON.parse(txt)}catch(e){}const before=N.load('snap_before_restore.json');const r=_ba.apply(this,arguments);
    try{if(o&&o.x55&&N.load('snap_before_restore.json')!==before){for(const id in (o.x55.ocr||{}))if(!N.load('ocr_'+id+'.json'))N.save('ocr_'+id+'.json',o.x55.ocr[id]);
      for(const id in (o.x55.pack||{}))if(!N.load('pack_'+id+'.json'))N.save('pack_'+id+'.json',o.x55.pack[id]);try{window.__o52&&window.__o52.reindex&&window.__o52.reindex()}catch(x){}}}catch(e){}return r}}catch(e){}
/* 2) Google client ID: /config dan kelganda Java'ga beriladi (ext50 ham qiladi — zaxira) */
const GWEB='498232726322-05dk6p2l85dotvifctecueqe8r6hi85q.apps.googleusercontent.com';
try{if(window.Native&&N.googleClient){const c=LS.get('cfg10',null);N.googleClient((c&&c.googleClientId)||GWEB)}}catch(e){}
/* 2b) pdf.js oldindan isitiladi: ilova ochilgach 4 s dan keyin kutubxona va bitta umumiy worker yuklanadi.
   Oldin birinchi PDF 4–7 s oq ekran bilan ochilardi (har hujjat uchun yangi worker, 1 MB skript). */
setTimeout(()=>{const go=()=>{try{pdfLib().then(lib=>{try{if(!lib.GlobalWorkerOptions.workerPort&&typeof Worker==='function')lib.GlobalWorkerOptions.workerPort=new Worker(lib.GlobalWorkerOptions.workerSrc||'pdf/pdf.worker.min.js')}catch(e){}}).catch(()=>{})}catch(e){}};
  if(window.requestIdleCallback)requestIdleCallback(go,{timeout:3000});else go()},4000);
/* 3) Rejimni Java'ga bildirish (haptika/shrift) — ext53 yuklangan boʻlsa u qiladi, aks holda shu yerda */
try{const m=LS.get('mode','pro');if(window.Native&&N.appMode&&!(window.__o53))N.appMode(m)}catch(e){}
/* 4) Lugʻat roʻyxati: soʻz nomi (yoki tarjima qatori) bosilsa — soʻz kartasi ochiladi (maʼno, tarjima, sinonim, misol, talaffuz) */
function wordOf(li){const en=li&&li.querySelector(':scope > .en');if(!en)return '';let t='';en.childNodes.forEach(n=>{if(n.nodeType===3)t+=n.textContent});return t.trim()}
document.addEventListener('click',e=>{const ul=e.target.closest('#libList');if(!ul)return;if(e.target.closest('button,a,input,.xrf,.tools'))return;
  const li=e.target.closest('li');if(!li||li.classList.contains('lvh'))return;if(!e.target.closest('.en,.o'))return;const w=wordOf(li);if(!w||w==='—')return;
  try{if(window.__o51&&window.__o51.cardFor){window.__o51.cardFor(w,'en','');e.stopPropagation();return}}catch(x){}
  try{const r=lookup(w,'en');if(r)toast(w+' — '+(r.uz||r.ru||''))}catch(x){}},true);
/* Lugʻat qidiruvi: oʻzbek kirill (ўқғҳ harflari bor) soʻz lotinga oʻgiriladi — lugʻat lotin yozuvida */
document.addEventListener('input',e=>{const q=e.target;if(!q||q.id!=='q')return;const O=window.__o51;if(!O||!O.uzLat||!O.UZW.test(q.value))return;
  const v=O.uzLat(q.value);if(v!==q.value)q.value=v},true);
})();
/* 5) Kutubxona: fayl yoʻq yoki ruxsat yoʻqolgan kitoblar (masalan, Android zaxirasidan tiklanganda roʻyxat qaytadi, lekin
      papka ruxsati va ilova ichidagi fayllar qaytmaydi) — tushunarli tiklash yoʻli */
(function(){
const T=s=>{try{return t18(s)}catch(e){return s}};
const treeOf=u=>{const m=/^(content:\/\/[^/]+\/tree\/[^/]+)/.exec(u||'');return m?m[1]:''};
const treeName=t=>{try{return decodeURIComponent(t.split('/tree/')[1]||'').replace(/^primary:/,'')||'?'}catch(e){return '?'}};
const OKC=new Map();function okSizeCached(b){if(OKC.has(b.uri))return OKC.get(b.uri);return false}
function okSize(b){if(!window.Native||!N.libSize)return true;try{return +N.libSize(b.uri)>0}catch(e){return true}}
function fix(b,retry){const tr=treeOf(b.uri),O=window.__o34,opts=[];
  if(tr)opts.push(['dir','📁 '+T('Papkaga ruxsatni qayta berish'),'«'+treeName(tr)+'» — '+T('shu papkani tanlang, barcha kitoblari qayta ochiladi')]);
  opts.push(['file','📄 '+T('Faylni qayta tanlash'),T('Telefon xotirasidan shu kitobni toping')]);
  opts.push(['del','🗑 '+T('Roʻyxatdan olib tashlash'),T('Faylning oʻzi oʻchmaydi')]);
  pickSheet(/^file:/.test(b.uri)?T('Kitob fayli topilmadi'):T('Kitobga ruxsat yoʻq'),opts,null,k=>{
    if(k==='dir'){toast(T('«'+treeName(tr)+'» papkasini tanlang'));N.libPickFolder()}
    else if(k==='file')N.libPick();
    else if(k==='del'&&O&&O.removeBook){O.removeBook(b.id);toast(T('Olib tashlandi'))}})}
function precheck(b,retry){if(okSize(b))return true;fix(b,retry);return false}
/* Kutubxona ochilganda bir marta: muammoli kitoblar soni + bitta tugma bilan tiklash */
let lastScan=0;
function scan(){const kt=document.getElementById('kt');if(!kt||!kt.classList.contains('on')||Date.now()-lastScan<60000)return;lastScan=Date.now();
  const O=window.__o34;if(!O||!O.BOOKS||!window.Native||!N.libSize)return;const B=Object.values(O.BOOKS());
  /* tezlik: papka (tree) kitoblari uchun har papkadan 3 ta namuna tekshiriladi — ruxsat papka darajasida beriladi */
  const tv={};B.forEach(b=>{const t=treeOf(b.uri);if(!t)return;const v=tv[t]||(tv[t]={n:0,bad:0});if(v.n<3){v.n++;if(!okSize(b))v.bad++}});
  const bad=B.filter(b=>{const t=treeOf(b.uri);if(t){const v=tv[t];return v.bad===v.n&&!okSizeCached(b)}return !okSize(b)});
  let bar=document.getElementById('ktFix');if(!bad.length){if(bar)bar.remove();return}
  const trees=[...new Set(bad.map(b=>treeOf(b.uri)).filter(Boolean))];
  /* «×» bilan yopilgan boʻlsa — ochilmaydigan kitoblar soni oʻzgarmaguncha qayta chiqmaydi */
  const sig=bad.length+'|'+trees.join(',');if(LS.get('ktFixHide','')===sig){if(bar)bar.remove();return}
  if(!bar){bar=document.createElement('div');bar.id='ktFix';bar.className='card2 ktfix';const body=document.getElementById('ktBody');if(!body)return;body.parentNode.insertBefore(bar,body)}
  bar.innerHTML='<button class="ktfx" id="ktFixX" aria-label="'+T('Yopish')+'">×</button><b>⚠️ '+bad.length+' '+T('ta kitob ochilmaydi')+'</b><p class="muted">'+T('Ilova qayta oʻrnatilgan yoki zaxiradan tiklangan: papka ruxsati yoki fayl yoʻq.')+'</p><div class="rowb wrap">'+
    trees.map((t,i)=>'<button class="tb pri" data-t="'+i+'">📁 '+esc(treeName(t))+' — '+T('ruxsat berish')+'</button>').join('')+'<button class="tb" id="ktFixDel">'+T('Ochilmaydiganlarni roʻyxatdan olib tashlash')+'</button></div>';
  $('ktFixX').onclick=()=>{LS.set('ktFixHide',sig);bar.remove();toast(T('Ogohlantirish yashirildi. Kitob ochilmasa, uni bosing — tiklash yoʻllari chiqadi.'))};
  bar.querySelectorAll('[data-t]').forEach(x=>x.onclick=()=>{toast(T('«'+treeName(trees[+x.dataset.t])+'» papkasini tanlang'));N.libPickFolder();lastScan=0});
  document.getElementById('ktFixDel').onclick=()=>askSheet(T('Ochilmaydigan kitoblar roʻyxatdan olinsinmi?'),bad.length+' '+T('ta kitob. Fayllarning oʻzi oʻchmaydi.'),{ok:'Olib tashlash',danger:true}).then(y=>{if(!y)return;bad.forEach(b=>O.removeBook(b.id));bar.remove();toast(T('Olib tashlandi'))});
  try{i18Tree(bar)}catch(e){}}
try{onBodyChange(scan)}catch(e){setInterval(scan,3000)}
/* papka qayta tanlanib skanerlangach — ogohlantirish darhol yangilanadi */
try{const _sc=App.onLibScan;App.onLibScan=function(){const r=_sc&&_sc.apply(this,arguments);lastScan=0;OKC.clear();setTimeout(scan,300);return r}}catch(e){}
try{const _sd=App.onLibScanDone;App.onLibScanDone=function(){const r=_sd&&_sd.apply(this,arguments);lastScan=0;try{Object.values(window.__o34.BOOKS()).forEach(b=>{if(b.nocv)delete b.nocv})}catch(e){}setTimeout(scan,300);return r}}catch(e){}
document.addEventListener('visibilitychange',()=>{if(!document.hidden){lastScan=0;setTimeout(scan,500)}});
window.__o55={precheck,fix,scan};
const TR={'Papkaga ruxsatni qayta berish':['Заново дать доступ к папке','Grant folder access again'],'shu papkani tanlang, barcha kitoblari qayta ochiladi':['выберите эту папку — все её книги снова откроются','pick this folder — all its books will open again'],
 'Faylni qayta tanlash':['Выбрать файл заново','Pick the file again'],'Telefon xotirasidan shu kitobni toping':['Найдите эту книгу в памяти телефона','Find this book in phone storage'],'Roʻyxatdan olib tashlash':['Убрать из списка','Remove from list'],
 'Faylning oʻzi oʻchmaydi':['Сам файл не удаляется','The file itself is not deleted'],'Kitob fayli topilmadi':['Файл книги не найден','Book file not found'],'Kitobga ruxsat yoʻq':['Нет доступа к книге','No access to the book'],
 'ta kitob ochilmaydi':['книг не открываются','books cannot be opened'],'Ilova qayta oʻrnatilgan yoki zaxiradan tiklangan: papka ruxsati yoki fayl yoʻq.':['Приложение переустановлено или восстановлено из резервной копии: нет доступа к папке или файла.','The app was reinstalled or restored from backup: folder access or the file is missing.'],
 'ruxsat berish':['дать доступ','grant access'],'Yopish':['Закрыть','Close'],'Ogohlantirish yashirildi. Kitob ochilmasa, uni bosing — tiklash yoʻllari chiqadi.':['Предупреждение скрыто. Если книга не открывается, нажмите на неё — появятся способы восстановления.','Warning hidden. If a book does not open, tap it to see recovery options.'],'Ochilmaydiganlarni roʻyxatdan olib tashlash':['Убрать неоткрывающиеся из списка','Remove unavailable books'],'Ochilmaydigan kitoblar roʻyxatdan olinsinmi?':['Убрать неоткрывающиеся книги из списка?','Remove unavailable books from the list?'],
 'ta kitob. Fayllarning oʻzi oʻchmaydi.':['книг. Сами файлы не удаляются.','books. The files themselves are not deleted.'],'Olib tashlandi':['Удалено','Removed']};
try{for(const k in TR)if(!I18.map.has(k))I18.map.set(k,TR[k])}catch(e){}
})();
