/* ===================== v8.7 · ext37: «Qaydlar» — Samsung Notes uslubidagi qaydlar (papkalar, matn formatlash, qoʻlyozma, rasm/kamera/PDF/audio, AI yordamchi) ===================== */
(function(){
const T=s=>{try{return t18(s)}catch(e){return s}};
Object.assign(IC,{
 notes:'<path d="M6 3h9l4 4v14H6z"/><path d="M15 3v4h4"/><path d="M9 12h7M9 16h5"/>',
 menu:'<path d="M4 7h16M4 12h16M4 17h16"/>',
 kbd:'<rect x="3" y="6" width="18" height="12" rx="2"/><path d="M7 10h.01M11 10h.01M15 10h.01M7 14h10"/>',
 eraser:'<path d="m7 21-4-4L14 6l6 6-9 9z"/><path d="M11 21h9"/>',
 undo:'<path d="M9 14 4 9l5-5"/><path d="M4 9h11a5 5 0 0 1 0 10h-3"/>',
 redo:'<path d="m15 14 5-5-5-5"/><path d="M20 9H9a5 5 0 0 0 0 10h3"/>',
 chk:'<rect x="4" y="4" width="16" height="16" rx="3"/><path d="m8 12 3 3 5-6"/>',
 txt:'<path d="M5 6h14M12 6v13M9 19h6"/>',
 tcol:'<rect x="4" y="3" width="16" height="16" rx="3"/><path d="M9 15l3-8 3 8M10 12.5h4"/><path d="M5 22h14"/>',
 img:'<rect x="3" y="4" width="18" height="16" rx="2"/><circle cx="9" cy="10" r="2"/><path d="m21 17-5-5-9 8"/>',
 cam:'<path d="M4 8h3l2-3h6l2 3h3v11H4z"/><circle cx="12" cy="13" r="3.5"/>',
 scan:'<path d="M4 8V5a1 1 0 0 1 1-1h3M16 4h3a1 1 0 0 1 1 1v3M20 16v3a1 1 0 0 1-1 1h-3M8 20H5a1 1 0 0 1-1-1v-3"/><path d="M8 10h8M8 14h6"/>',
 music:'<path d="M9 18V5l11-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="17" cy="16" r="3"/>',
 palette:'<path d="M12 3a9 9 0 1 0 0 18c1 0 1.5-.8 1.5-1.5 0-1.2-1-1.5-1-2.5S13.5 15 15 15h2a4 4 0 0 0 4-4c0-4.4-4-8-9-8z"/><circle cx="7.5" cy="11" r="1"/><circle cx="10" cy="7" r="1"/><circle cx="15" cy="7.5" r="1"/>',
 sticker:'<path d="M5 4h14v9l-6 7H5z"/><path d="M13 20v-5a2 2 0 0 1 2-2h4"/>',
 table:'<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 10h18M3 15h18M9 5v14M15 5v14"/>',
 pdf:'<path d="M6 3h9l4 4v14H6z"/><path d="M15 3v4h4"/><text x="7.4" y="17" font-size="5.5" font-family="sans-serif" stroke="none" fill="currentColor">PDF</text>',
 lasso:'<ellipse cx="12" cy="10" rx="8" ry="5" stroke-dasharray="3 2"/><path d="M8 14c-1 2 0 4 2 5"/>',
 folderPlus:'<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><path d="M12 11v5M9.5 13.5h5"/>',
 read:'<path d="M3 5h7a2 2 0 0 1 2 2v13a2 2 0 0 0-2-2H3zM21 5h-7a2 2 0 0 0-2 2v13a2 2 0 0 1 2-2h7z"/>'
});
const PAL=['#E5484D','#F5A524','#F2D600','#2BD4BD','#3B9EFF','#1F4FFF','#9B4DFF','#1C1C1C'];
const FCOL=['#3DDC97','#F5C04A','#F28CB1','#7CC4FA','#B39DFF','#FF9F6E','#9AD25B','#C6C9CE'];
const NOW=()=>Date.now(),uid=()=>Date.now().toString(36)+Math.random().toString(36).slice(2,6);
/* ---------- saqlash ---------- */
let DB={folders:[],notes:[]};
function load(){try{const t=N.load('qd_index.json');if(t)DB=Object.assign({folders:[],notes:[]},JSON.parse(t))}catch(e){}
  if(!DB.inited){DB.inited=1;const pf37=(window.OVZ_PRODUCT||{}).folders;const f=Array.isArray(pf37)?pf37.map(x=>[T(x[0]),x[1]]):[[T('Ingliz tili'),'#3DDC97'],[T('Ish'),'#7CC4FA'],[T('Shaxsiy'),'#F28CB1']];
    f.forEach(([n,c])=>DB.folders.push({id:uid(),name:n,color:c,parent:null}));saveDB()}}
let svT=0;function saveDB(){clearTimeout(svT);svT=setTimeout(()=>{try{N.save('qd_index.json',JSON.stringify(DB))}catch(e){}try{N.backupChanged&&N.backupChanged()}catch(e){}},250)}
/* media (rasm, audio, eskiz) alohida fayllarda: qdm_<xesh>.txt — qayd JSON kichik qoladi, avtosaqlash faqat matnni yozadi */
const MW=new Set(),MC=new Map();
function mh(s){let h1=0xdeadbeef^s.length,h2=0x41c6ce57^s.length;for(let i=0;i<s.length;i+=7){const c=s.charCodeAt(i);h1=Math.imul(h1^c,2654435761);h2=Math.imul(h2^c,1597334677)}
  h1=Math.imul(h1^(h1>>>16),2246822507)^Math.imul(h2^(h2>>>13),3266489909);h2=Math.imul(h2^(h2>>>16),2246822507)^Math.imul(h1^(h1>>>13),3266489909);
  return (h2>>>0).toString(36)+(h1>>>0).toString(36)+s.length.toString(36)}
function mPut(d){const h=mh(d);if(!MW.has(h)){try{if(N.save('qdm_'+h+'.txt',d)===false)return null}catch(e){return null}MW.add(h)}MC.set(h,d);return 'qdm:'+h}
function mGet(h){if(MC.has(h))return MC.get(h);let d='';try{d=N.load('qdm_'+h+'.txt')||''}catch(e){}if(d){if(MC.size>60)MC.delete(MC.keys().next().value);MC.set(h,d);MW.add(h)}return d}
const mOut=html=>(html||'').replace(/(src|data-u)="(data:[^"]{1500,})"/g,(m,a,d)=>{const r=mPut(d);return r?a+'="'+r+'"':m});
const mIn=html=>(html||'').replace(/(src|data-u)="qdm:([a-z0-9]+)"/g,(m,a,h)=>{const d=mGet(h);return d?a+'="'+d+'"':m});
const mRefs=t=>{const r=new Set();(t||'').replace(/qdm:([a-z0-9]+)/g,(m,h)=>r.add(h));return [...r]};
/* ishlatilmay qolgan media faylni oʻchirish (boshqa qaydda ham boʻlmasa) */
function mGc(hs,except){hs=hs.filter(Boolean);if(!hs.length)return;const used=new Set();
  DB.notes.forEach(n=>{if(n.thumb&&n.thumb.startsWith('qdm:'))used.add(n.thumb.slice(4));if(n.id===except)return;try{mRefs(N.load('qd_n_'+n.id+'.json')).forEach(h=>used.add(h))}catch(e){}});
  hs.forEach(h=>{if(!used.has(h)){try{N.save('qdm_'+h+'.txt','')}catch(e){}MW.delete(h);MC.delete(h)}})}
const thumbUrl=t=>!t?'':t.startsWith('qdm:')?mGet(t.slice(4)):t;
const body=id=>{try{const t=N.load('qd_n_'+id+'.json');if(!t)return {html:'',ink:[]};const b=JSON.parse(t);if(b.enc)return (window.__qdL&&__qdL.get(id))||{html:'',ink:[],locked:1};b.html=mIn(b.html);return b}catch(e){return {html:'',ink:[]}}};
const isLk=id=>{const n=DB.notes.find(x=>x.id===id);return !!(n&&n.lock)};
const putBody=(id,b)=>{if(isLk(id))return window.__qdL?__qdL.put(id,b):false;try{return N.save('qd_n_'+id+'.json',JSON.stringify(Object.assign({},b,{html:mOut(b.html)})))}catch(e){return false}};
/* bir martalik koʻchirish: eski qaydlardagi ichki rasm va eskizlarni alohida faylga */
function migrate(){if(LS.get('qdMig',0)>=1)return;let ch=0;
  DB.notes.forEach(n=>{try{if(n.thumb&&n.thumb.startsWith('data:')){const r=mPut(n.thumb);if(r){n.thumb=r;ch=1}}
    const t=N.load('qd_n_'+n.id+'.json');if(t&&/(src|data-u)=\\?"data:/.test(t)){const b=JSON.parse(t);putBody(n.id,b)}}catch(e){}});
  if(ch)saveDB();LS.set('qdMig',1)}
setTimeout(()=>{try{load();migrate()}catch(e){}},2500);
/* ---------- holat ---------- */
const ST=Object.assign({view:'grid',sort:'upd',fold:'all',open:{}},LS.get('qdSt',{}));
const saveSt=()=>LS.set('qdSt',ST);
let q='',sel=null;
const fById=id=>DB.folders.find(f=>f.id===id);
const kids=id=>DB.folders.filter(f=>(f.parent||null)===(id||null));
const inTree=(fid,root)=>{for(let f=fById(fid);f;f=fById(f.parent))if(f.id===root)return true;return false};
const live=()=>DB.notes.filter(n=>!n.trash);
function listNotes(){let L;
  if(ST.fold==='trash')L=DB.notes.filter(n=>n.trash);
  else if(ST.fold==='fav')L=live().filter(n=>n.fav);
  else if(ST.fold==='books')L=live().filter(n=>n.book);
  else if(ST.fold==='all')L=live();
  else L=live().filter(n=>n.folder===ST.fold);
  if(q)L=L.filter(n=>((n.title||'')+' '+(n.prev||'')).toLowerCase().includes(q));
  const k=ST.sort;L=L.slice().sort((a,b)=>k==='title'?(a.title||'').localeCompare(b.title||''):k==='cr'?b.created-a.created:b.updated-a.updated);
  if(ST.favTop)L.sort((a,b)=>(b.fav?1:0)-(a.fav?1:0));return L}
const countIn=fid=>live().filter(n=>n.folder===fid||inTree(n.folder,fid)).length;
const MON=['yanvar','fevral','mart','aprel','may','iyun','iyul','avgust','sentabr','oktabr','noyabr','dekabr'];
const monthOf=t=>{const d=new Date(t),n=new Date();return T(MON[d.getMonth()])+(d.getFullYear()!==n.getFullYear()?' '+d.getFullYear():'')};
const dshort=t=>{const d=new Date(t);return d.getDate()+' '+T(MON[d.getMonth()]).slice(0,3)};
/* ---------- ekran: roʻyxat ---------- */
function ensure(){if($('qd'))return;const s=document.createElement('section');s.id='qd';s.className='screen';
  s.innerHTML='<div class="top"><button class="ib" id="qdMenu" aria-label="Papkalar">'+svg('menu')+'</button><h2 id="qdH">Qaydlar</h2><button class="ib" id="qdS" aria-label="Qidiruv">'+svg('search')+'</button><button class="ib" id="qdMore" aria-label="Yana">'+svg('more')+'</button></div>'+
   '<div class="qdsb" id="qdSB" hidden><label class="ktq">'+svg('search')+'<input id="qdQ" type="search" placeholder="Qaydlarda qidirish"></label></div>'+
   '<div class="qdsel" id="qdSel" hidden><button class="tb" id="qdSelX">'+svg('x')+'</button><b id="qdSelN"></b><button class="tb" id="qdSelFav">'+svg('star')+'</button><button class="tb" id="qdSelMv">'+svg('folder')+'</button><button class="tb" id="qdSelDel">'+svg('trash')+'</button></div>'+
   '<div class="scroll" id="qdBody"></div><button class="qdfab" id="qdNew" aria-label="Yangi qayd">'+svg('pen')+'</button>'+
   '<div class="qdrw" id="qdDr"><div class="qdrb" id="qdDrB"></div></div>';
  document.body.appendChild(s);
  $('qdMenu').onclick=drawer;$('qdMore').onclick=moreMenu;$('qdNew').onclick=()=>edit(null);
  $('qdS').onclick=()=>{const b=$('qdSB');b.hidden=!b.hidden;if(!b.hidden)setTimeout(()=>$('qdQ').focus(),50);else{q='';$('qdQ').value='';render()}};
  let t;$('qdQ').oninput=()=>{clearTimeout(t);t=setTimeout(()=>{q=$('qdQ').value.trim().toLowerCase();render()},160)};
  $('qdSelX').onclick=()=>{sel=null;render()};
  $('qdSelFav').onclick=()=>{const all=[...sel].every(id=>DB.notes.find(n=>n.id===id).fav);sel.forEach(id=>{DB.notes.find(n=>n.id===id).fav=!all});saveDB();sel=null;render()};
  $('qdSelMv').onclick=()=>pickFolder(f=>{sel.forEach(id=>{DB.notes.find(n=>n.id===id).folder=f});saveDB();sel=null;render();toast(T('Koʻchirildi'))});
  $('qdSelDel').onclick=()=>{if(!sel||!sel.size)return;const n=sel.size,hard=ST.fold==='trash',ids=[...sel];ids.forEach(id=>del(id,hard));sel=null;render();
    /* 10.4 (Artemis testi): korzinaga o'chirilganda «Qaytarish» */
    if(hard)toast(n+' '+T('ta qayd oʻchirildi'));else toast(n+' '+T('ta qayd korzinaga oʻtkazildi'),T('Qaytarish'),()=>{ids.forEach(id=>{const x=DB.notes.find(z=>z.id===id);if(x){delete x.trash;x.updated=NOW()}});saveDB();render()})};
  $('qdDr').onclick=e=>{if(e.target.id==='qdDr')$('qdDr').classList.remove('on')};i18Tree(s)}
function title(){if(ST.fold==='all')return T('Barcha qaydlar');if(ST.fold==='fav')return T('Saralangan');if(ST.fold==='trash')return T('Korzina');if(ST.fold==='books')return T('Kitob qaydlari');const f=fById(ST.fold);return f?f.name:T('Qaydlar')}
function crumbs(){if(!fById(ST.fold))return '';const path=[];for(let f=fById(ST.fold);f;f=fById(f.parent))path.unshift(f);
  return '<div class="qdcr"><button data-f="all" aria-label="Barcha qaydlar">'+svg('home')+'</button>'+path.map(f=>'<span>›</span><button data-f="'+f.id+'"><i style="background:'+f.color+'"></i>'+esc(f.name)+'</button>').join('')+'</div>'}
function thumbHtml(n){if(n.lock)return '<div class="qth txt lk"><b class="noi18n">'+esc(n.title||'')+'</b><p class="qlk" aria-label="'+T('Qulflangan')+'">🔒</p></div>';const tu=thumbUrl(n.thumb);if(tu)return '<div class="qth img" style="background-image:url('+tu+')"></div>';
  if(!(n.prev||'').trim()){const ic=/ovoz|audio|dikt/i.test(n.title||'')||n.kind==='voice'?'🎙️':n.book?'📚':'📝';return '<div class="qth txt emp"><span class="qthic" aria-hidden="true">'+ic+'</span><p>'+T('Matn hali yoʻq — ochib, yozing yoki tinglang')+'</p></div>'}
  return '<div class="qth txt"><b class="noi18n">'+esc(n.title||'')+'</b><p class="noi18n">'+esc((n.prev||'').slice(0,240))+'</p></div>'}
function render(){ensure();const B=$('qdBody'),L=listNotes();$('qdH').textContent=title();
  $('qdSel').hidden=!sel;if(sel)$('qdSelN').textContent=sel.size+' '+T('ta tanlandi');
  const sub=fById(ST.fold)||ST.fold==='all'?kids(ST.fold==='all'?null:ST.fold):[];
  let h=crumbs();
  if(ST.fold==='all'&&!q){const qq=(window.OVZ_PRODUCT||{}).qdQuick,qb={dict:'<button data-a="dict"><span class="qi" style="--c:#E5484D">'+svg('mic')+'</span><span>'+T('Diktovka')+'</span></button>',doc:'<button data-a="doc"><span class="qi" style="--c:#3B9EFF">'+svg('doc')+'</span><span>'+T('Hujjatdan audio')+'</span></button>',au:'<button data-a="au"><span class="qi" style="--c:#9B4DFF">'+svg('headset')+'</span><span>'+T('Audiolar')+'</span></button>',books:'<button data-a="books"><span class="qi" style="--c:#F5A524">'+svg('book')+'</span><span>'+T('Kitob qaydlari')+'</span></button>'},ql=(Array.isArray(qq)?qq:['dict','doc','au','books']).filter(k=>qb[k]);if(ql.length)h+='<div class="qdq">'+ql.map(k=>qb[k]).join('')+'</div>'}
  if(sub.length&&!q)h+='<div class="qdf">'+sub.map(f=>'<button class="qfo" data-f="'+f.id+'" style="--c:'+f.color+'"><span class="qfn">'+countIn(f.id)+'</span><b class="noi18n">'+esc(f.name)+'</b></button>').join('')+'</div>';
  if(!L.length)h+='<div class="qdempty">'+svg(ST.fold==='trash'?'trash':'notes')+'<p>'+(ST.fold==='trash'?T('Korzina boʻsh'):q?T('Hech narsa topilmadi'):T('Hozircha qayd yoʻq. Pastdagi qalam tugmasini bosib birinchi qaydni yarating — matn, qoʻlyozma, rasm, PDF yoki ovoz qoʻshish mumkin.'))+'</p></div>';
  else{let last='';h+='<div class="qdn '+(ST.view==='list'?'list':'grid')+'">';
    L.forEach(n=>{const m=ST.sort==='title'?'':monthOf(ST.sort==='cr'?n.created:n.updated);if(m!==last){h+='<h5 class="qdm">'+esc(m)+'</h5>';last=m}
      const f=fById(n.folder);h+='<button class="qn'+(sel&&sel.has(n.id)?' sel':'')+'" data-n="'+n.id+'">'+thumbHtml(n)+'<span class="qnt noi18n">'+(n.fav?'<i class="qfav">★</i>':'')+esc(n.title||T('Nomsiz qayd'))+'</span><span class="qnd">'+(f?'<i style="background:'+f.color+'"></i>':'')+dshort(n.updated)+(n.rem&&n.rem>Date.now()?' · 🔔':'')+(n.hasAu?' · 🎙':'')+(n.book?' · 📖':'')+'</span></button>'});h+='</div>'}
  B.innerHTML=h;
  B.querySelectorAll('[data-f]').forEach(b=>b.onclick=()=>{ST.fold=b.dataset.f;saveSt();render()});
  B.querySelectorAll('.qfo').forEach(b=>lp(b,()=>folderMenu(fById(b.dataset.f))));
  B.querySelectorAll('[data-a]').forEach(b=>b.onclick=()=>{const a=b.dataset.a;
    if(a==='dict')dictNote();else if(a==='doc'){if(typeof docPick==='function')docPick();else toast('Tez orada')}else if(a==='au')auSub();else{ST.fold='books';saveSt();render()}});
  B.querySelectorAll('.qn').forEach(b=>{const id=b.dataset.n;
    b.onclick=()=>{if(sel){sel.has(id)?sel.delete(id):sel.add(id);if(!sel.size)sel=null;render();return}if(ST.fold==='trash')trashMenu(id);else edit(id)};
    lp(b,()=>{sel=sel||new Set();sel.add(id);vib&&vib(15);render()})});
  i18Tree(B)}
function lp(el,cb){let t=0;el.addEventListener('touchstart',()=>{t=setTimeout(()=>{t=-1;cb()},520)},{passive:true});
  ['touchend','touchmove','touchcancel'].forEach(e=>el.addEventListener(e,ev=>{if(t===-1&&e==='touchend')ev.preventDefault();clearTimeout(t);t=0}));
  el.addEventListener('contextmenu',e=>{e.preventDefault();cb()})}
/* ---------- chap panel (papkalar daraxti) ---------- */
function drawer(){ensure();const D=$('qdDrB'),c=k=>k==='all'?live().length:k==='fav'?live().filter(n=>n.fav).length:k==='trash'?DB.notes.filter(n=>n.trash).length:live().filter(n=>n.book).length;
  const row=(k,ic,l)=>'<button class="qdr'+(ST.fold===k?' on':'')+'" data-k="'+k+'">'+svg(ic)+'<span>'+T(l)+'</span><em>'+c(k)+'</em></button>';
  const tree=(pid,dep)=>kids(pid).map(f=>{const ch=kids(f.id).length,op=ST.open[f.id];
    return '<div class="qdt" style="--d:'+dep+'"><button class="qdtg" data-t="'+f.id+'" aria-label="Ochish">'+(ch?(op?'⌄':'›'):'')+'</button><button class="qdr'+(ST.fold===f.id?' on':'')+'" data-k="'+f.id+'"><i class="qdc" style="--c:'+f.color+'">'+svg('folder')+'</i><span class="noi18n">'+esc(f.name)+'</span><em>'+countIn(f.id)+'</em></button></div>'+(ch&&op?tree(f.id,dep+1):'')}).join('');
  D.innerHTML='<div class="qdrh"><b>'+T('Qaydlar')+'</b><button class="ib" id="qdDrSet" aria-label="Sozlamalar">'+svg('gear')+'</button></div>'+row('all','notes','Barcha qaydlar')+row('fav','star','Saralangan')+((window.OVZ_PRODUCT||{}).noBooks?'':row('books','book','Kitob qaydlari'))+
   '<button class="qdr" data-x="au">'+svg('headset')+'<span>'+T('Audiolar')+'</span></button>'+row('trash','trash','Korzina')+'<hr>'+
   '<div class="qdrh2"><span>'+svg('folder')+' '+T('Papkalar')+'</span><em>'+DB.folders.length+'</em></div>'+tree(null,0)+
   '<button class="tb grow" id="qdDrNew" style="margin-top:10px">'+svg('folderPlus')+'<span>'+T('Papka yaratish')+'</span></button>';
  D.querySelectorAll('[data-k]').forEach(b=>b.onclick=()=>{ST.fold=b.dataset.k;saveSt();$('qdDr').classList.remove('on');render()});
  D.querySelectorAll('[data-t]').forEach(b=>b.onclick=()=>{ST.open[b.dataset.t]=!ST.open[b.dataset.t];saveSt();drawer()});
  D.querySelectorAll('.qdt [data-k]').forEach(b=>lp(b,()=>folderMenu(fById(b.dataset.k))));
  D.querySelector('[data-x]').onclick=()=>{$('qdDr').classList.remove('on');auSub()};
  $('qdDrNew').onclick=()=>newFolder(fById(ST.fold)?ST.fold:null);
  $('qdDrSet').onclick=()=>{$('qdDr').classList.remove('on');moreMenu()};
  $('qdDr').classList.add('on');i18Tree(D)}
function newFolder(parent,cb){window.__o34.inSheet('Yangi papka nomi','',fById(parent)?T('Ichki papka')+': '+fById(parent).name:'Masalan: IELTS',false,'Yaratish').then(v=>{if(!v||!v.trim())return;
  const f={id:uid(),name:v.trim(),color:FCOL[DB.folders.length%FCOL.length],parent:parent||null};DB.folders.push(f);if(parent)ST.open[parent]=1;saveSt();saveDB();
  if($('qdDr').classList.contains('on'))drawer();render();cb&&cb(f.id);toast(T('Papka yaratildi'))})}
function folderMenu(f){if(!f)return;pickSheet(f.name,[['open',T('Ochish')],['sub',T('Ichki papka yaratish')],['ren',T('Nomini oʻzgartirish')],['col',T('Rangini oʻzgartirish')],['mv',T('Boshqa papkaga koʻchirish')],['del',T('Papkani oʻchirish'),T('Ichidagi qaydlar «Barcha qaydlar»da qoladi')]],null,k=>{
  if(k==='open'){ST.fold=f.id;saveSt();$('qdDr').classList.remove('on');render()}
  else if(k==='sub')newFolder(f.id);
  else if(k==='ren')window.__o34.inSheet('Papka nomi',f.name,'',false,'Saqlash').then(v=>{if(v&&v.trim()){f.name=v.trim();saveDB();render();if($('qdDr').classList.contains('on'))drawer()}});
  else if(k==='col')pickSheet(T('Rang'),FCOL.map((c,i)=>['c'+i,'<i class="qdcol" style="background:'+c+'"></i>']),null,k2=>{f.color=FCOL[+k2.slice(1)];saveDB();render();if($('qdDr').classList.contains('on'))drawer()});
  else if(k==='mv')pickFolder(p=>{if(p===f.id||inTree(p,f.id)){toast(T('Papkani oʻz ichiga koʻchirib boʻlmaydi'));return}f.parent=p||null;saveDB();render();if($('qdDr').classList.contains('on'))drawer()},true);
  else if(k==='del'){const ids=new Set([f.id]);DB.folders.forEach(x=>{if(inTree(x.id,f.id))ids.add(x.id)});DB.notes.forEach(n=>{if(ids.has(n.folder))n.folder=null});DB.folders=DB.folders.filter(x=>!ids.has(x.id));if(ids.has(ST.fold))ST.fold='all';saveSt();saveDB();render();if($('qdDr').classList.contains('on'))drawer();toast(T('Papka oʻchirildi'))}})}
function pickFolder(cb,allowRoot){const opts=[];const walk=(pid,d)=>kids(pid).forEach(f=>{opts.push([f.id,' '.repeat(d)+'📁 '+f.name]);walk(f.id,d+1)});walk(null,0);
  pickSheet(T('Papkani tanlang'),[[ '_none',allowRoot?T('Asosiy daraja'):T('Papkasiz')],...opts,['_new','➕ '+T('Yangi papka')]],null,k=>{if(k==='_new'){newFolder(null,id=>cb(id));return}cb(k==='_none'?null:k)})}
function moreMenu(){pickSheet(T('Qaydlar'),[['sel',T('Tanlash')],['view',T('Koʻrinish')+': '+(ST.view==='grid'?T('Plitka'):T('Roʻyxat'))],['sort',T('Saralash')+': '+({upd:T('Oʻzgartirilgan sana'),cr:T('Yaratilgan sana'),title:T('Nomi')})[ST.sort]],['fold',T('Papka yaratish')],['fav',ST.favTop?T('Saralanganlarni tepada koʻrsatmaslik'):T('Saralanganlarni tepaga qadash')],['exp',T('Barcha qaydlarni eksport qilish'),T('Matn fayli (TXT)')]],null,k=>{
  if(k==='sel'){sel=new Set();render()}else if(k==='view'){ST.view=ST.view==='grid'?'list':'grid';saveSt();render()}
  else if(k==='sort')pickSheet(T('Saralash'),[['upd',T('Oʻzgartirilgan sana')],['cr',T('Yaratilgan sana')],['title',T('Nomi')]],ST.sort,v=>{ST.sort=v;saveSt();render()});
  else if(k==='fold')newFolder(fById(ST.fold)?ST.fold:null);else if(k==='fav'){ST.favTop=!ST.favTop;saveSt();render()}
  else if(k==='exp'){const txt=live().map(n=>'# '+(n.title||T('Nomsiz qayd'))+'\n'+plain(body(n.id).html)).join('\n\n———\n\n');try{N.exportFile('Ovoza-qaydlar-'+new Date().toISOString().slice(0,10)+'.txt',txt)}catch(e){toast('Saqlab boʻlmadi')}}})}
function trashMenu(id){const n=DB.notes.find(x=>x.id===id);pickSheet(n.title||T('Nomsiz qayd'),[['rest',T('Tiklash')],['del',T('Butunlay oʻchirish')]],null,k=>{if(k==='rest'){n.trash=0;saveDB();render();toast(T('Tiklandi'))}else{del(id,true);render()}})}
function del(id,hard){const i=DB.notes.findIndex(n=>n.id===id);if(i<0)return;if(hard){const old=DB.notes[i];let hs=[];try{hs=mRefs(N.load('qd_n_'+id+'.json'))}catch(e){}if(old.thumb&&old.thumb.startsWith('qdm:'))hs.push(old.thumb.slice(4));DB.notes.splice(i,1);DB.gone=DB.gone||{};DB.gone[id]=NOW();try{N.save('qd_n_'+id+'.json','')}catch(e){}mGc(hs,id)}else{DB.notes[i].trash=1;DB.notes[i].updated=NOW()}saveDB()}
function addHtml(h,top){const b=$('qeB');if(top)b.insertAdjacentHTML('afterbegin',h);else b.insertAdjacentHTML('beforeend',h);dirty();setTimeout(()=>{sizeInk();drawInk()},200)}
const plain=h=>{const d=document.createElement('div');d.innerHTML=(h||'').replace(/<(br|\/p|\/div|\/li|\/h\d|\/blockquote)[^>]*>/gi,'\n$&').replace(/<\/b>(?=[^\s<])/gi,'</b>\n');return d.textContent.replace(/\n{3,}/g,'\n\n').trim()};
/* ---------- muharrir ---------- */
let E=null; // {id,n,b,mode,tool,undo,redo}
const PEN=Object.assign({type:0,w:3,c:'#9B4DFF',hw:22,hc:'#F2D600',ha:.4,eraser:'stroke'},LS.get('qdPen',{}));
const PENS=[['Pero',1,1],['Fontan',.8,1],['Sharikli',.6,1],['Qalam',.7,.75],['Moʻyqalam',1.6,.85]];
function ensureEd(){if($('qe'))return;const s=document.createElement('section');s.id='qe';s.className='screen';
  s.innerHTML='<div class="top"><button class="ib" id="qeBack" aria-label="Orqaga">'+svg('back')+'</button><input id="qeT" class="qet noi18n" placeholder="Nomi" maxlength="120"><button class="ib" id="qeRead" aria-label="Oʻqish rejimi">'+svg('read')+'</button><button class="ib" id="qeAdd" aria-label="Qoʻshish">'+svg('plus')+'</button><button class="ib" id="qeMore" aria-label="Yana">'+svg('more')+'</button></div>'+
   '<div class="scroll qesc" id="qeSc"><div class="qepg" id="qePg"><div id="qeB" class="qeb noi18n" contenteditable="true" data-ph="Matn yozing yoki qalam bilan chizing…"></div><canvas id="qeInk" class="qeink"></canvas></div></div>'+
   '<div class="qerec" id="qeRec" hidden><span class="qdot"></span><span id="qeRecT">'+T('Tinglanmoqda…')+'</span><button class="tb" id="qeRecX">'+svg('stop')+'<span>'+T('Toʻxtatish')+'</span></button></div>'+
   '<div class="qetb" id="qeTB"></div><div class="qepop" id="qePop"></div>';
  document.body.appendChild(s);
  $('qeBack').onclick=closeEd;$('qeAdd').onclick=insMenu;$('qeMore').onclick=edMore;
  $('qeRead').onclick=()=>{E.read=!E.read;$('qeB').contentEditable=String(!E.read);$('qeRead').classList.toggle('on',E.read);if(E.read)setMode('text');tb();toast(E.read?T('Oʻqish rejimi'):T('Tahrirlash rejimi'))};
  $('qeT').oninput=dirty;
  const b=$('qeB');b.addEventListener('input',()=>{dirty();sizeInk()});
  b.addEventListener('click',e=>{const li=e.target.closest('ul.qchk>li');if(li&&e.offsetX<28){li.classList.toggle('done');dirty()}
    const a=e.target.closest('.qau');if(a&&e.target.closest('button'))playAu(a)});
  b.addEventListener('paste',e=>{const t=e.clipboardData&&e.clipboardData.getData('text/plain');if(t!=null){e.preventDefault();document.execCommand('insertText',false,t)}});
  inkInit();$('qeRecX').onclick=stopDict;$('qePop').onclick=e=>{if(e.target.id==='qePop')pop(null)};i18Tree(s)}
function edit(id,opt){load();ensureEd();opt=opt||{};let n=id?DB.notes.find(x=>x.id===id):null;
  if(n&&n.lock&&window.__qdL&&!__qdL.has(n.id)){__qdL.open(n.id).then(ok=>{if(ok)edit(id,opt)});return}
  if(!n){n={id:uid(),title:opt.title||'',folder:opt.folder!==undefined?opt.folder:(fById(ST.fold)?ST.fold:null),created:NOW(),updated:NOW(),prev:'',book:opt.book||null};DB.notes.unshift(n);E={id:n.id,n,b:{html:opt.html||'',ink:[]},fresh:1}}
  else{E={id:n.id,n,b:body(n.id)};try{E.refs=mRefs(N.load('qd_n_'+n.id+'.json'))}catch(e){E.refs=[]}}
  E.undo=[];E.redo=[];E.read=false;$('qeRead').classList.remove('on');
  $('qeT').value=n.title||'';$('qeB').innerHTML=E.b.html||'';$('qeB').contentEditable='true';
  scr('qe');setMode(opt.mode||'text');requestAnimationFrame(()=>{sizeInk();drawInk()});
  if(!id&&!opt.html&&opt.mode!=='pen')setTimeout(()=>{$('qeB').focus()},120)}
let dt=0;function dirty(){if(!E)return;E.dirty=1;clearTimeout(dt);dt=setTimeout(saveNote,900)}
function saveNote(){if(!E)return;clearTimeout(dt);const b=$('qeB'),n=E.n;
  E.b.html=b.innerHTML;n.title=$('qeT').value.trim();const txt=plain(E.b.html);n.prev=txt.slice(0,400);
  if(!n.title)n.title='';n.hasAu=/class="qau"/.test(E.b.html);
  const img=b.querySelector('img');if(n.lock){n.prev='';if(n.thumb&&n.thumb.startsWith('qdm:'))E.gone=(E.gone||[]).concat(n.thumb.slice(4));n.thumb=''}else{const th=img?shrink(img):(E.b.ink.length?inkThumb():''),ot=n.thumb;n.thumb=th?(mPut(th)||th):'';if(ot&&ot!==n.thumb&&ot.startsWith('qdm:'))E.gone=(E.gone||[]).concat(ot.slice(4))}
  const empty=!txt&&!E.b.ink.length&&!img&&!n.hasAu&&!n.title;
  if(empty&&E.fresh){const i=DB.notes.indexOf(n);if(i>=0)DB.notes.splice(i,1);saveDB();return}
  if(E.dirty){n.updated=NOW();E.dirty=0}putBody(n.id,E.b);saveDB();
  const nr=new Set(n.lock?[]:mRefs(mOut(E.b.html))),gone=(E.refs||[]).filter(h=>!nr.has(h)).concat(E.gone||[]);E.refs=[...nr];E.gone=[];
  if(gone.length){const id=n.id;setTimeout(()=>{try{mGc(gone,id)}catch(e){}},50)}}
function shrink(img){try{const c=document.createElement('canvas'),w=320,r=(img.naturalHeight||240)/(img.naturalWidth||320);c.width=w;c.height=Math.min(420,Math.round(w*r));c.getContext('2d').drawImage(img,0,0,w,w*r);return c.toDataURL('image/jpeg',.7)}catch(e){return ''}}
function closeEd(){stopDict();saveNote();pop(null);scr('qe',false);if(E&&E.n.lock&&window.__qdL)__qdL.drop(E.id);E=null;if($('qd')&&$('qd').classList.contains('on'))render()}
/* ---------- asboblar paneli ---------- */
function setMode(m){E.mode=m;E.tool=m==='pen'?(E.tool&&E.tool!=='text'?E.tool:'pen'):'text';$('qeInk').classList.toggle('on',m==='pen');$('qeB').contentEditable=String(m!=='pen'&&!E.read);
  if(m==='pen')try{document.activeElement.blur()}catch(e){}tb()}
function tb(){const B=$('qeTB'),b=(id,ic,lab,on)=>'<button class="qtb'+(on?' on':'')+'" data-b="'+id+'" aria-label="'+T(lab)+'">'+(ic.startsWith('<')?ic:svg(ic))+'</button>';
  if(E.read){B.innerHTML=b('tts','speaker','Ovoz bilan oʻqish')+b('ai','spark','AI yordamchi')+b('edit','pen','Tahrirlash');}
  else if(E.mode==='pen')B.innerHTML=b('kbd','kbd','Klaviatura')+b('pen','<span class="qpi" style="--c:'+PEN.c+'">'+svg('pen')+'</span>','Qalam',E.tool==='pen')+b('hl','<span class="qpi" style="--c:'+PEN.hc+'">'+svg('hl')+'</span>','Marker',E.tool==='hl')+b('er','eraser','Oʻchirgich',E.tool==='er')+b('ai','spark','AI yordamchi')+b('undo','undo','Bekor qilish')+b('redo','redo','Qaytarish');
  else B.innerHTML=b('penm','<span class="qpi" style="--c:'+PEN.c+'">'+svg('pen')+'</span>','Qoʻlyozma')+b('chk','chk','Roʻyxat (belgi)')+b('sty','txt','Uslub')+b('col','tcol','Matn rangi')+b('size','<span class="qtx">Aa▾</span>','Shrift')+b('ai','spark','AI yordamchi')+b('undo','undo','Bekor qilish');
  B.querySelectorAll('[data-b]').forEach(x=>x.onmousedown=e=>e.preventDefault());
  B.querySelectorAll('[data-b]').forEach(x=>x.onclick=()=>act(x.dataset.b));i18Tree(B)}
function act(k){const ex=(c,v)=>{try{$('qeB').focus();document.execCommand('styleWithCSS',false,true);document.execCommand(c,false,v)}catch(e){}dirty()};
  if(k==='kbd'){setMode('text');setTimeout(()=>$('qeB').focus(),50)}
  else if(k==='penm'){setMode('pen')}
  else if(k==='pen'||k==='hl'||k==='er'){if(E.tool===k)penPop(k);else{E.tool=k;tb()}}
  else if(k==='undo'){if(E.mode==='pen')inkUndo();else ex('undo')}else if(k==='redo')inkRedo();
  else if(k==='chk'){const bd=$('qeB');bd.focus();const sl=getSelection();const nd=sl.anchorNode&&(sl.anchorNode.nodeType===1?sl.anchorNode:sl.anchorNode.parentElement);
    const ul=nd&&nd.closest&&nd.closest('ul');
    if(ul&&bd.contains(ul)){ul.classList.toggle('qchk');dirty();return}
    document.execCommand('insertHTML',false,'<ul class="qchk"><li id="qcaret">\u200b</li></ul>');const li=document.getElementById('qcaret');
    if(li){li.removeAttribute('id');const r=document.createRange();r.setStart(li.firstChild||li,1);r.collapse(true);sl.removeAllRanges();sl.addRange(r)}dirty()}
  else if(k==='sty')pop('<div class="qps"><button data-s="h2"><b style="font-size:20px">'+T('Sarlavha 2')+'</b></button><button data-s="h3"><b>'+T('Sarlavha 3')+'</b></button><button data-s="p">'+T('Matn 1')+'</button><button data-s="small"><small>'+T('Matn 2')+'</small></button>'+
     '<div class="qprow"><button data-x="bold"><b>B</b></button><button data-x="italic"><i>I</i></button><button data-x="underline"><u>U</u></button><button data-x="strikeThrough"><s>S</s></button><button data-x="insertOrderedList">1.</button><button data-x="insertUnorderedList">•</button><button data-x="justifyCenter">≡</button></div></div>',P=>{
     P.querySelectorAll('[data-s]').forEach(b=>b.onclick=()=>{const s=b.dataset.s;if(s==='small'){ex('formatBlock','p');ex('fontSize','2')}else ex('formatBlock',s);pop(null)});
     P.querySelectorAll('[data-x]').forEach(b=>b.onclick=()=>ex(b.dataset.x))});
  else if(k==='col')pop('<div class="qps"><h5>'+T('Shrift rangi')+'</h5><div class="qdots">'+[...PAL,'#ffffff'].map(c=>'<button data-c="'+c+'" style="--c:'+c+'"></button>').join('')+'</div><h5>'+T('Shrift foni')+'</h5><div class="qdots"><button data-h="transparent" class="none">✓</button>'+['#FFE45C','#FFB3B3','#B7F5C9','#B8DBFF','#E5C8FF','#FFD6A5'].map(c=>'<button data-h="'+c+'" style="--c:'+c+'"></button>').join('')+'</div></div>',P=>{
     P.querySelectorAll('[data-c]').forEach(b=>b.onclick=()=>{ex('foreColor',b.dataset.c);pop(null)});P.querySelectorAll('[data-h]').forEach(b=>b.onclick=()=>{ex('hiliteColor',b.dataset.h);pop(null)})});
  else if(k==='size')pop('<div class="qps qsz">'+[[1,'12'],[2,'14'],[3,'16'],[4,'18'],[5,'24'],[6,'32']].map(([v,l])=>'<button data-z="'+v+'"><span style="font-size:'+l+'px">Aa</span> '+l+'</button>').join('')+'</div>',P=>P.querySelectorAll('[data-z]').forEach(b=>b.onclick=()=>{ex('fontSize',b.dataset.z);pop(null)}));
  else if(k==='ai')aiMenu();else if(k==='tts')ttsNote();else if(k==='edit')$('qeRead').click()}
function pop(html,bind){const P=$('qePop');if(!html){P.classList.remove('on');P.innerHTML='';return}P.innerHTML='<div class="qpb">'+html+'</div>';bind&&bind(P);P.classList.add('on');i18Tree(P)}
function penPop(k){if(k==='er'){pop('<div class="qps"><h5>'+T('Qoʻlyozmani oʻchirish')+'</h5><label class="qrad"><input type="radio" name="qer" value="stroke"'+(PEN.eraser!=='area'?' checked':'')+'> '+T('Chiziq boʻyicha')+'</label><label class="qrad"><input type="radio" name="qer" value="area"'+(PEN.eraser==='area'?' checked':'')+'> '+T('Hudud boʻyicha')+'</label><button class="tb grow" data-clr style="margin-top:10px">'+svg('trash')+'<span>'+T('Barcha qoʻlyozmani oʻchirish')+'</span></button></div>',P=>{
    P.querySelectorAll('input').forEach(i=>i.onchange=()=>{PEN.eraser=i.value;LS.set('qdPen',PEN)});P.querySelector('[data-clr]').onclick=()=>{if(!E.b.ink.length)return;E.undo.push(E.b.ink.slice());E.b.ink=[];drawInk();dirty();pop(null)}});return}
  const hl=k==='hl';pop('<div class="qps">'+(hl?'':'<div class="qpens">'+PENS.map((p,i)=>'<button data-t="'+i+'" class="'+(PEN.type===i?'on':'')+'"><span class="qpen" style="--c:'+PEN.c+';--w:'+p[1]+'"></span><small>'+T(p[0])+'</small></button>').join('')+'</div>')+
   '<label class="qsl">'+T('Qalinlik')+' <input type="range" min="1" max="'+(hl?60:20)+'" value="'+(hl?PEN.hw:PEN.w)+'" data-w><b>'+(hl?PEN.hw:PEN.w)+'</b></label>'+(hl?'<label class="qsl">'+T('Shaffoflik')+' <input type="range" min="15" max="90" value="'+Math.round(PEN.ha*100)+'" data-a><b>'+Math.round(PEN.ha*100)+'</b></label>':'')+
   '<div class="qdots">'+(hl?['#F2D600','#7CFFB2','#7CC4FA','#FF9FCF','#FFB36B','#C9A7FF']:PAL).map(c=>'<button data-c="'+c+'" style="--c:'+c+'" class="'+((hl?PEN.hc:PEN.c)===c?'on':'')+'"></button>').join('')+'<label class="qcpick" style="--c:'+(hl?PEN.hc:PEN.c)+'"><input type="color" value="'+(hl?PEN.hc:PEN.c)+'" data-cc></label></div></div>',P=>{
   const sv=()=>{LS.set('qdPen',PEN);tb()};
   P.querySelectorAll('[data-t]').forEach(b=>b.onclick=()=>{PEN.type=+b.dataset.t;sv();penPop(k)});
   const w=P.querySelector('[data-w]');w.oninput=()=>{hl?PEN.hw=+w.value:PEN.w=+w.value;w.nextElementSibling.textContent=w.value;sv()};
   const a=P.querySelector('[data-a]');if(a)a.oninput=()=>{PEN.ha=a.value/100;a.nextElementSibling.textContent=a.value;sv()};
   P.querySelectorAll('[data-c]').forEach(b=>b.onclick=()=>{hl?PEN.hc=b.dataset.c:PEN.c=b.dataset.c;sv();penPop(k)});
   P.querySelector('[data-cc]').oninput=e=>{hl?PEN.hc=e.target.value:PEN.c=e.target.value;sv()}})}
/* ---------- qoʻlyozma (vektor chiziqlar, kenglik 1000 ga normallashtirilgan) ---------- */
let cv,cx,drawing=null;
function inkInit(){cv=$('qeInk');cx=cv.getContext('2d');
  cv.addEventListener('pointerdown',e=>{if(E.mode!=='pen')return;e.preventDefault();cv.setPointerCapture(e.pointerId);const p=pt(e);
    if(E.tool==='er'){drawing={er:1};erase(p);return}
    const pn=PENS[PEN.type]||PENS[0];drawing={t:E.tool==='hl'?'hl':'pen',c:E.tool==='hl'?PEN.hc:PEN.c,w:E.tool==='hl'?PEN.hw:PEN.w*pn[1],a:E.tool==='hl'?PEN.ha:pn[2],k:PEN.type,p:[p[0],p[1],p[2]]}});
  cv.addEventListener('pointermove',e=>{if(!drawing)return;e.preventDefault();const ev=e.getCoalescedEvents?e.getCoalescedEvents():[e];
    ev.forEach(x=>{const p=pt(x);if(drawing.er){erase(p);return}const L=drawing.p;const dx=p[0]-L[L.length-3],dy=p[1]-L[L.length-2];if(dx*dx+dy*dy<1.5)return;L.push(p[0],p[1],p[2])});if(!drawing.er)drawInk(drawing)});
  const end=()=>{if(!drawing)return;if(!drawing.er&&drawing.p.length>=3){E.undo.push(E.b.ink.slice());E.redo=[];E.b.ink.push(drawing);dirty()}drawing=null;drawInk()};
  cv.addEventListener('pointerup',end);cv.addEventListener('pointercancel',end);
  window.addEventListener('resize',()=>{if(E){sizeInk();drawInk()}})}
function pt(e){const r=cv.getBoundingClientRect(),s=1000/r.width;return [Math.round((e.clientX-r.left)*s*10)/10,Math.round((e.clientY-r.top)*s*10)/10,Math.round((e.pressure||.5)*100)/100]}
function sizeInk(){const pg=$('qePg'),b=$('qeB');if(!pg)return;const maxY=E&&E.b.ink.length?Math.max(...E.b.ink.map(s=>{let m=0;for(let i=1;i<s.p.length;i+=3)m=Math.max(m,s.p[i]);return m})):0;
  const w=pg.clientWidth,needH=Math.max(b.scrollHeight+40,maxY*w/1000+200,$('qeSc').clientHeight);pg.style.minHeight=needH+'px';
  const d=window.devicePixelRatio||1;if(cv.width!==Math.round(w*d)||cv.height!==Math.round(needH*d)){cv.width=Math.round(w*d);cv.height=Math.round(needH*d);cv.style.height=needH+'px'}}
function stroke(g,s,sc){const P=s.p;if(P.length<3)return;g.save();g.globalAlpha=s.a||1;g.strokeStyle=s.c;g.lineCap=s.t==='hl'?'butt':'round';g.lineJoin='round';
  if(s.t==='hl')g.globalCompositeOperation='multiply';
  if(s.t==='hl'||s.k===2||P.length<9){g.lineWidth=s.w*sc;g.beginPath();g.moveTo(P[0]*sc,P[1]*sc);for(let i=3;i<P.length;i+=3)g.lineTo(P[i]*sc,P[i+1]*sc);if(P.length===3)g.lineTo(P[0]*sc+.1,P[1]*sc);g.stroke()}
  else for(let i=3;i<P.length;i+=3){const pr=s.k===0||s.k===1?(.55+P[i+2]*.9):1;g.lineWidth=Math.max(.6,s.w*sc*pr);g.beginPath();g.moveTo(P[i-3]*sc,P[i-2]*sc);g.lineTo(P[i]*sc,P[i+1]*sc);g.stroke()}
  g.restore()}
function drawInk(extra){if(!cx||!E)return;const sc=cv.width/1000;cx.clearRect(0,0,cv.width,cv.height);E.b.ink.forEach(s=>stroke(cx,s,sc));if(extra&&extra.p)stroke(cx,extra,sc)}
function erase(p){const r=PEN.eraser==='area'?26:12;const keep=[];let hit=false;
  E.b.ink.forEach(s=>{let h=false;for(let i=0;i<s.p.length;i+=3){const dx=s.p[i]-p[0],dy=s.p[i+1]-p[1];if(dx*dx+dy*dy<r*r){h=true;break}}if(h)hit=true;else keep.push(s)});
  if(hit){E.undo.push(E.b.ink.slice());E.b.ink=keep;drawInk();dirty()}}
function inkUndo(){if(!E.undo.length)return;E.redo.push(E.b.ink.slice());E.b.ink=E.undo.pop();drawInk();dirty()}
function inkRedo(){if(!E.redo.length)return;E.undo.push(E.b.ink.slice());E.b.ink=E.redo.pop();drawInk();dirty()}
function inkThumb(){try{const c=document.createElement('canvas');c.width=320;c.height=400;const g=c.getContext('2d');g.fillStyle='#fff';g.fillRect(0,0,320,400);E.b.ink.forEach(s=>stroke(g,s,.32));return c.toDataURL('image/jpeg',.7)}catch(e){return ''}}
/* ---------- qoʻshish menyusi ---------- */
const PEND={};let pq=0;
function want(kind){return new Promise(res=>{if(!N.qPick){toast(T('Bu funksiya ilovaning yangi versiyasida ishlaydi'));res(null);return}const r='q'+(++pq);PEND[r]=res;N.qPick(kind,r)})}
setTimeout(()=>{if(window.App)window.App.onQPick=(r,st,v)=>{const f=PEND[r];delete PEND[r];if(st==='err')toast(v||T('Xatolik'));f&&f(st==='ok'?v:null)}},90);
function insHtml(h){const b=$('qeB');b.contentEditable='true';if(E.mode==='pen')setMode('text');b.focus();
  const s=getSelection();if(!s.rangeCount||!b.contains(s.anchorNode)){const r=document.createRange();r.selectNodeContents(b);r.collapse(false);s.removeAllRanges();s.addRange(r)}
  document.execCommand('insertHTML',false,h);dirty();setTimeout(()=>{sizeInk();drawInk()},300)}
function insMenu(){pickSheet(T('Qoʻshish'),[['pdf','📄 PDF',T('Sahifalar rasm sifatida qoʻshiladi, ustiga yozish mumkin')],['rec','🎙️ '+T('Ovozli yozuv'),T('Gapiring — matnga aylanadi (diktovka)')],['img','🖼️ '+T('Rasm')],['cam','📷 '+T('Kamera')],['scan','🧾 '+T('Hujjatni skanerlash'),T('Suratga oling — oq-qora, aniq koʻrinishda')],['au','🎵 '+T('Audio fayl')],['draw','🎨 '+T('Rasm chizish'),T('Qoʻlyozma rejimi')],['stk','🙂 '+T('Stiker')],['tbl','▦ '+T('Jadval')],['link','🔗 '+T('Kutubxonadagi kitob')]],null,async k=>{
  if(k==='scan'&&window.__scan){window.__scan.start(pp=>insHtml(pp.map(x=>'<p><img src="'+x.jpg+'" class="qimg qscan"></p>').join('')+'<p><br></p>'));return}
  if(k==='img'||k==='cam'||k==='scan'){const d=await want(k==='img'?'image':'camera');if(!d)return;const u=k==='scan'?await scanify(d):d;insHtml('<p><img src="'+u+'" class="qimg'+(k==='scan'?' qscan':'')+'"></p><p><br></p>')}
  else if(k==='au'){const d=await want('audio');if(!d)return;const [u,nm]=d.split('\n');insHtml(auHtml(u,nm||T('Audio')))}
  else if(k==='pdf'){const d=await want('pdf');if(!d)return;const [u,nm]=d.split('\n');pdfPages(u,nm)}
  else if(k==='rec')startDict();else if(k==='draw')setMode('pen');
  else if(k==='stk')pop('<div class="qstk">'+'😀 😂 🥰 😎 🤔 👍 👏 🙏 💪 🎉 ✅ ❌ ⭐ 🔥 💡 📌 📚 ✏️ 🧪 💊 🩺 🎯 🚀 ❤️ 🌟 ☕ 🌸 ⚠️ ❓ ➡️'.split(' ').map(s=>'<button>'+s+'</button>').join('')+'</div>',P=>P.querySelectorAll('button').forEach(b=>b.onclick=()=>{pop(null);insHtml('<span class="qst">'+b.textContent+'</span>&nbsp;')}));
  else if(k==='tbl')insHtml('<table class="qtbl"><tbody>'+[0,1,2].map(r=>'<tr>'+[0,1,2].map(()=>r?'<td><br></td>':'<th><br></th>').join('')+'</tr>').join('')+'</tbody></table><p><br></p>');
  else if(k==='link'){const B=Object.values((window.__o34&&window.__o34.BOOKS&&window.__o34.BOOKS())||{});if(!B.length){toast(T('Kutubxona boʻsh'));return}
    pickSheet(T('Kitobni tanlang'),B.slice(0,80).map(b=>[b.id,'📖 '+(b.title||b.name)]),null,id=>{const b=B.find(x=>x.id===id);E.n.book=id;insHtml('<p class="qbk" data-b="'+esc(id)+'">📖 '+esc(b.title||b.name)+'</p><p><br></p>')})}})}
function auHtml(u,nm){return '<div class="qau" contenteditable="false" data-u="'+u+'"><button type="button" aria-label="Ijro">▶</button><span class="noi18n">'+esc(nm)+'</span><audio preload="none" src="'+u+'"></audio></div><p><br></p>'}
function playAu(el){const a=el.querySelector('audio'),b=el.querySelector('button');if(!a)return;if(a.paused){a.play().catch(()=>toast(T('Audioni ijro etib boʻlmadi')));b.textContent='❚❚';a.onended=()=>b.textContent='▶'}else{a.pause();b.textContent='▶'}}
function scanify(d){return new Promise(res=>{const i=new Image();i.onload=()=>{const c=document.createElement('canvas');c.width=i.width;c.height=i.height;const g=c.getContext('2d');g.drawImage(i,0,0);
  try{const im=g.getImageData(0,0,c.width,c.height),a=im.data;let s=0;for(let k=0;k<a.length;k+=4)s+=a[k]*.3+a[k+1]*.59+a[k+2]*.11;const mean=s/(a.length/4);
    for(let k=0;k<a.length;k+=4){let y=a[k]*.3+a[k+1]*.59+a[k+2]*.11;y=(y-mean*.78)*1.9+128;y=y>235?255:y<0?0:y;a[k]=a[k+1]=a[k+2]=y}g.putImageData(im,0,0)}catch(e){}
  res(c.toDataURL('image/jpeg',.82))};i.onerror=()=>res(d);i.src=d})}
async function pdfPages(uri,nm){if(!window.__o34||!window.__o34.pdfOpen){toast(T('PDF moduli topilmadi'));return}
  toast(T('PDF sahifalari qoʻshilmoqda…'));try{const doc=await window.__o34.pdfOpen(uri),n=Math.min(doc.numPages,30);let h='<p class="qpdfh">📄 '+esc(nm||'PDF')+(doc.numPages>n?' ('+n+' / '+doc.numPages+')':'')+'</p>';
    for(let p=1;p<=n;p++){const pg=await doc.getPage(p),vp=pg.getViewport({scale:1}),sc=Math.min(2,1100/vp.width),v2=pg.getViewport({scale:sc});const c=document.createElement('canvas');c.width=v2.width;c.height=v2.height;
      await pg.render({canvasContext:c.getContext('2d'),viewport:v2}).promise;h+='<p><img class="qimg qpdf" src="'+c.toDataURL('image/jpeg',.8)+'"></p>'}
    try{doc.destroy()}catch(e){}insHtml(h+'<p><br></p>');toast(T('PDF qoʻshildi — qalam bilan ustiga yozishingiz mumkin'))}catch(e){toast(T('PDF ni ochib boʻlmadi'))}}
/* ---------- ovozli yozuv (diktovka → matn) ---------- */
let DI=null;
function startDict(lang){if(DI)return;const langs=[['uz','Oʻzbekcha'],['ru','Русский'],['en','English']];
  const go=lg=>{const onl=N.isOnline();if(!onl&&!N.hasModel(lg)){toast(T('Internet yoʻq. Oflayn tanish uchun til modeli kerak (Daftar → sozlamalar)'));return}
    setMode('text');insHtml('<p class="qdict"><span class="qlive"></span></p>');const el=$('qeB').querySelector('.qdict:last-of-type .qlive')||$('qeB').querySelector('.qlive');
    DI={el,buf:'',lg};$('qeRec').hidden=false;const A=window.App;DI.o=[A.onPartial,A.onResult,A.onState];
    A.onPartial=j=>{if(!DI)return DI&&DI.o[0](j);let p='';try{p=JSON.parse(j).partial||''}catch(e){}DI.el.textContent=(DI.buf+' '+p).trim()};
    A.onResult=j=>{if(!DI)return;let t='';try{t=JSON.parse(j).text||''}catch(e){}if(t&&(window.__dictPost||DI.lg==='uz'&&window.__uzPost)){try{t=(window.__dictPost?(x,o)=>window.__dictPost(x,DI.lg,o):(x,o)=>window.__uzPost.post(x,o))(t,{itn:LS.get('itn',true),punct:LS.get('punct',true),undo:k=>{DI.buf=k==='word'?DI.buf.replace(/\s*\S+\s*$/,''):DI.buf.replace(/\s*[^.!?\n]+[.!?…]*\s*$/,'');DI.el.textContent=DI.buf;dirty()}})}catch(e){}}if(t){DI.buf=(DI.buf+' '+t).trim();DI.el.textContent=DI.buf;dirty()}};
    A.onState=(s,m)=>{if(!DI)return;if(s==='error'){toast(m||T('Nutqni tanishda xato'));stopDict()}else if(s==='denied'){toast(T('Mikrofonga ruxsat berilmadi'));stopDict()}};
    try{N.start(lg,!onl)}catch(e){toast(T('Mikrofonni ishga tushirib boʻlmadi'));stopDict()}};
  if(lang)go(lang);else pickSheet(T('Qaysi tilda gapirasiz?'),langs,null,go)}
function stopDict(){if(!DI)return;const d=DI;DI=null;try{N.stop()}catch(e){}const A=window.App;[A.onPartial,A.onResult,A.onState]=d.o;$('qeRec').hidden=true;
  if(d.el){const t=d.el.textContent.trim();const p=d.el.parentElement;if(t){p.textContent=t;p.classList.remove('qdict')}else p.remove()}dirty()}
function dictNote(){edit(null,{title:T('Ovozli qayd')+' '+new Date().toLocaleDateString()});setTimeout(()=>startDict(),250)}
/* ---------- AI yordamchi (qurilmada ishlaydi) ---------- */
function sents(t){return (t.match(/[^.!?…\n]+[.!?…]*/g)||[]).map(s=>s.trim()).filter(s=>s.length>2)}
function summary(t,k){const S=sents(t);if(S.length<=k)return S;const W=s=>(s.toLowerCase().match(/[\p{L}ʻ']{3,}/gu)||[]);const f={};S.forEach(s=>new Set(W(s)).forEach(w=>f[w]=(f[w]||0)+1));
  const sc=S.map((s,i)=>{const w=W(s);return [i,(w.reduce((a,x)=>a+Math.log(1+f[x]),0)/Math.sqrt(w.length+1))*(i===0?1.25:1)]});
  return sc.sort((a,b)=>b[1]-a[1]).slice(0,k).sort((a,b)=>a[0]-b[0]).map(x=>S[x[0]])}
function autoFormat(t){return t.split(/\n+/).map(l=>l.trim()).filter(Boolean).map(l=>{if(/^[-•*–]\s+/.test(l))return '<li>'+esc(l.replace(/^[-•*–]\s+/,''))+'</li>';
  if(/^\d+[.)]\s+/.test(l))return '<li class="ol">'+esc(l.replace(/^\d+[.)]\s+/,''))+'</li>';
  if(l.length<60&&!/[.,;!?]$/.test(l))return '<h3>'+esc(l)+'</h3>';return '<p>'+esc(l)+'</p>'}).join('').replace(/(<li>.*?<\/li>)+/g,m=>'<ul>'+m+'</ul>').replace(/(<li class="ol">.*?<\/li>)+/g,m=>'<ol>'+m.replace(/ class="ol"/g,'')+'</ol>')}
function fixText(t){return t.replace(/([oOgG])[‘’`´ʼ'](?=\p{L})/gu,'$1ʻ').replace(/[ \t]{2,}/g,' ').replace(/ +([,;:!?])/g,'$1').replace(/([,;:])(?=\p{L})/gu,'$1 ').replace(/([.!?])(?=\p{Lu}\p{Ll})/gu,'$1 ').replace(/(^|[.!?]\s+)(\p{Ll})/gu,(m,a,b)=>a+b.toUpperCase())}
function aiMenu(){const txt=plain($('qeB').innerHTML);if(!txt){toast(T('Avval matn yozing yoki ovozli yozuv qiling'));return}
  const CI=window.__ai?window.__ai.noteItems():[];
  pickSheet('✨ '+T('AI yordamchi'),[...CI,['sum','📝 '+T('Xulosa'),T('Asosiy gaplar qayd boshiga qoʻshiladi')],['fmt','🗂️ '+T('Avto-format'),T('Sarlavha, roʻyxat va xatboshilarga ajratish')],['fix','✔️ '+T('Imlo va tinish belgilarini tuzatish'),T('Oʻ/gʻ apostrofi, boʻshliqlar, katta harflar')],['tr','🌐 '+T('Tarjima'),T('Qayd oxiriga tarjima qoʻshiladi')],['tts','🔊 '+T('Ovoz bilan oʻqish')],['kw','🏷️ '+T('Kalit soʻzlar')]],null,k=>{
  if(k.startsWith('c_')){window.__ai.noteAct(k,txt);return}
  if(k==='sum'){const S=summary(txt,Math.max(2,Math.min(6,Math.round(sents(txt).length/5))));$('qeB').insertAdjacentHTML('afterbegin','<div class="qsum"><b>✨ '+T('Xulosa')+'</b><ul>'+S.map(s=>'<li>'+esc(s)+'</li>').join('')+'</ul></div>');dirty();toast(T('Xulosa qoʻshildi'))}
  else if(k==='fmt'){E.undo.push(E.b.ink.slice());$('qeB').innerHTML=autoFormat(txt);dirty();toast(T('Formatlandi'))}
  else if(k==='fix'){const w=document.createTreeWalker($('qeB'),NodeFilter.SHOW_TEXT,{acceptNode:n=>n.parentElement.closest('[contenteditable="false"],table')?NodeFilter.FILTER_REJECT:NodeFilter.FILTER_ACCEPT});let n,c=0;while((n=w.nextNode())){const v=fixText(n.nodeValue);if(v!==n.nodeValue){n.nodeValue=v;c++}}dirty();toast(c?T('Tuzatildi')+': '+c:T('Xato topilmadi'))}
  else if(k==='tr')pickSheet(T('Qaysi tilga?'),[['uz','Oʻzbekcha'],['ru','Русский'],['en','English']],null,tg=>{const src=typeof docLang==='function'?docLang(txt):(window.__o11?window.__o11.docLang(txt):'en');
    if(src===tg){toast(T('Matn allaqachon shu tilda'));return}toast(T('Tarjima qilinmoqda…'));
    try{tr(txt.slice(0,4000),src,tg,(ok,out)=>{if(ok==='ok'){$('qeB').insertAdjacentHTML('beforeend','<div class="qtr"><b>🌐 '+({uz:'Oʻzbekcha',ru:'Русский',en:'English'})[tg]+'</b><p>'+esc(out).replace(/\n/g,'<br>')+'</p></div>');dirty();sizeInk()}else if(ok!=='skip')toast(T('Tarjima qilib boʻlmadi')+': '+out)},true)}catch(e){toast(T('Tarjima moduli mavjud emas'))}});
  else if(k==='tts')ttsNote();
  else if(k==='kw'){const f={};(txt.toLowerCase().match(/[\p{L}ʻ']{5,}/gu)||[]).forEach(w=>f[w]=(f[w]||0)+1);const K=Object.entries(f).sort((a,b)=>b[1]-a[1]).slice(0,8).map(x=>'#'+x[0]);
    $('qeB').insertAdjacentHTML('beforeend','<p class="qkw">'+esc(K.join(' '))+'</p>');dirty()}})}
function ttsNote(){const t=plain($('qeB').innerHTML);if(!t)return;const S=sents(t);const lg=typeof docLang==='function'?docLang(t):(window.__o11?window.__o11.docLang(t):'uz');
  try{N.readStart(JSON.stringify(S),lg,0);toast(T('Oʻqilmoqda…'),T('Toʻxtatish'),()=>{try{N.readStop()}catch(e){}})}catch(e){toast(T('Ovozli oʻqish mavjud emas'))}}
function edMore(){const n=E.n;pickSheet(n.title||T('Nomsiz qayd'),[['fav',n.fav?T('Saralanganlardan olish'):T('Saralanganlarga qoʻshish')],['mv',T('Papkaga koʻchirish'),(fById(n.folder)||{}).name||T('Papkasiz')],['share',T('Matnni ulashish')],['copy',T('Matnni nusxalash')],['pdf',T('PDF sifatida saqlash'),T('Matn, rasm va qoʻlyozma bilan')],['exp',T('Fayl sifatida saqlash'),'TXT'],['mp3','🎧 '+T('Audio (MP3) qilish'),T('Ovozda oʻqib, MP3 fayl yaratiladi — Telegram va boshqa ilovalarga ulashish mumkin')],['lock',n.lock?T('Qulfni olish'):T('Qulflash'),n.lock?T('Qayd shifrsiz saqlanadi'):T('Barmoq izi yoki PIN bilan ochiladi, shifrlab saqlanadi')],['daftar',T('Daftarga oʻtkazish')],['del',T('Oʻchirish'),T('Korzinaga')]],null,k=>{
  if(k==='fav'){n.fav=!n.fav;saveDB();toast(n.fav?T('Saralanganlarga qoʻshildi'):T('Olib tashlandi'))}
  else if(k==='mv')pickFolder(f=>{n.folder=f;saveDB();toast(T('Koʻchirildi'))});
  else if(k==='share')nat('share',(n.title?n.title+'\n\n':'')+plain($('qeB').innerHTML));
  else if(k==='copy'){try{navigator.clipboard.writeText(plain($('qeB').innerHTML));toast(T('Nusxalandi'))}catch(e){}}
  else if(k==='pdf'){if(window.__scan)window.__scan.notePdf()}
  else if(k==='exp'){try{N.exportFile((n.title||'qayd').replace(/[\\/:*?"<>|]+/g,'_')+'.txt',plain($('qeB').innerHTML))}catch(e){toast('Saqlab boʻlmadi')}}
  else if(k==='mp3'){const t=plain($('qeB').innerHTML).trim();if(t.length<2){toast(T('Qayd boʻsh'));return}const nm=(n.title||T('Qayd')).replace(/[\\/:*?"<>|]+/g,'_').slice(0,60);
    closeEd();setTimeout(()=>{try{docLoaded(nm+'.txt',(n.title?n.title+'.\n\n':'')+t)}catch(e){toast(T('Bu funksiya ilovaning yangi versiyasida ishlaydi'))}},200)}
  else if(k==='lock'){if(window.__qdL)__qdL.toggle(n)}
  else if(k==='daftar'){const t=plain($('qeB').innerHTML);closeEd();try{navTo('main');setTimeout(()=>{const x=document.getElementById('text');if(x){x.value=t;x.dispatchEvent(new Event('input',{bubbles:true}))}},200)}catch(e){}}
  else if(k==='del'){del(n.id,false);E=null;scr('qe',false);pop(null);render();toast(T('Korzinaga oʻtkazildi'))}})}
function nat(k,v){try{if(k==='share'&&N.share)N.share(v);else if(N[k])N[k](v)}catch(e){}}
/* ---------- kitob qaydi (Kutubxonadan) ---------- */
function bookNote(b,html){load();let n=live().find(x=>x.book===b.id&&!x.lock);
  let f=DB.folders.find(x=>x.name==='Kutubxona'&&!x.parent);if(!f){f={id:uid(),name:'Kutubxona',color:'#F5C04A',parent:null};DB.folders.push(f)}
  if(!n){n={id:uid(),title:'📖 '+(b.title||b.name),folder:f.id,created:NOW(),updated:NOW(),prev:'',book:b.id};DB.notes.unshift(n);putBody(n.id,{html:'',ink:[]})}
  const bd=body(n.id);bd.html=(bd.html||'')+html;putBody(n.id,bd);n.updated=NOW();n.prev=plain(bd.html).slice(0,400);saveDB();return n}
/* ---------- tab va orqaga ---------- */
function auSub(){scr('au');try{auRender()}catch(e){}try{tabSync()}catch(e){}}
function qdOpen(){load();ensure();scr('qd');render();try{tabSync()}catch(e){}}
window.qdOpen=qdOpen;
try{ROOTS.add('qd');ROOTS.delete('au')}catch(e){}
(function fixTab(){const bar=$('tabbar');if(!bar){setTimeout(fixTab,200);return}const b=bar.querySelector('[data-t="au"]');if(b){b.dataset.t='qd';b.querySelector('.tbi').innerHTML=svg('notes');b.querySelector('.tbl').textContent=T('Qaydlar')}})();
const _nav=navTo;navTo=function(t){if(t==='qd'){document.querySelectorAll('.modal.on,#pkSheet.on').forEach(m=>m.classList.remove('on'));document.querySelectorAll('section.on').forEach(s=>s.classList.remove('on'));qdOpen();vib&&vib(8);tabSync();return}return _nav.apply(this,arguments)};
if(typeof App2.back==='function'){const _b=App2.back;App2.back=function(){
  const P=$('qePop');if(P&&P.classList.contains('on')){pop(null);return true}
  if($('qdDr')&&$('qdDr').classList.contains('on')){$('qdDr').classList.remove('on');return true}
  if($('qe')&&$('qe').classList.contains('on')&&!document.querySelector('#pkSheet.on,#lbIn.on')){if(E&&E.mode==='pen'){setMode('text');return true}closeEd();return true}
  if(sel&&$('qd')&&$('qd').classList.contains('on')){sel=null;render();return true}
  if($('qd')&&$('qd').classList.contains('on')&&fById(ST.fold)&&!document.querySelector('#pkSheet.on')){const f=fById(ST.fold);ST.fold=f.parent||'all';saveSt();render();return true}
  return _b.apply(this,arguments)}}
document.addEventListener('visibilitychange',()=>{if(document.hidden&&E)saveNote()});
/* ---------- tarjimalar ---------- */
const TR={'Matn hali yoʻq — ochib, yozing yoki tinglang':['Текста пока нет — откройте, чтобы написать или прослушать','No text yet — open to write or listen'],'Qaydlar':['Заметки','Notes'],'Barcha qaydlar':['Все заметки','All notes'],'Saralangan':['Избранное','Favourites'],'Korzina':['Корзина','Trash'],'Kitob qaydlari':['Заметки к книгам','Book notes'],'Papkalar':['Папки','Folders'],
 'Papka yaratish':['Создать папку','Create folder'],'Diktovka':['Диктовка','Dictation'],'Hujjatdan audio':['Аудио из документа','Audio from document'],'Audiolar':['Аудио','Audio'],'Nomsiz qayd':['Без названия','Untitled'],
 'Hozircha qayd yoʻq. Pastdagi qalam tugmasini bosib birinchi qaydni yarating — matn, qoʻlyozma, rasm, PDF yoki ovoz qoʻshish mumkin.':['Заметок пока нет. Нажмите на карандаш внизу — можно добавить текст, рукопись, фото, PDF или голос.','No notes yet. Tap the pen button to create one — add text, handwriting, photos, PDF or voice.'],
 'Korzina boʻsh':['Корзина пуста','Trash is empty'],'Hech narsa topilmadi':['Ничего не найдено','Nothing found'],'ta tanlandi':['выбрано','selected'],'Koʻchirildi':['Перемещено','Moved'],'Ish':['Работа','Work'],'Shaxsiy':['Личное','Personal'],'ta qayd korzinaga oʻtkazildi':['заметок перемещено в корзину','notes moved to trash'],'ta qayd oʻchirildi':['заметок удалено','notes deleted'],
 'Yangi papka nomi':['Название новой папки','New folder name'],'Ichki papka':['Вложенная папка','Subfolder'],'Papka yaratildi':['Папка создана','Folder created'],'Ochish':['Открыть','Open'],'Ichki papka yaratish':['Создать вложенную папку','Create subfolder'],
 'Nomini oʻzgartirish':['Переименовать','Rename'],'Rangini oʻzgartirish':['Изменить цвет','Change colour'],'Boshqa papkaga koʻchirish':['Переместить в другую папку','Move to another folder'],'Papkani oʻchirish':['Удалить папку','Delete folder'],
 'Ichidagi qaydlar «Barcha qaydlar»da qoladi':['Заметки останутся во «Всех заметках»','Notes stay in All notes'],'Papka nomi':['Название папки','Folder name'],'Rang':['Цвет','Colour'],'Papkani oʻz ichiga koʻchirib boʻlmaydi':['Нельзя переместить папку в саму себя','Cannot move a folder into itself'],
 'Papka oʻchirildi':['Папка удалена','Folder deleted'],'Papkani tanlang':['Выберите папку','Choose a folder'],'Asosiy daraja':['Верхний уровень','Top level'],'Papkasiz':['Без папки','No folder'],'Yangi papka':['Новая папка','New folder'],
 'Tanlash':['Выбрать','Select'],'Koʻrinish':['Вид','View'],'Plitka':['Плитки','Grid'],'Roʻyxat':['Список','List'],'Saralash':['Сортировать','Sort'],'Oʻzgartirilgan sana':['Дата изменения','Date modified'],'Yaratilgan sana':['Дата создания','Date created'],'Nomi':['Название','Title'],
 'Saralanganlarni tepaga qadash':['Закрепить избранное вверху','Pin favourites to top'],'Saralanganlarni tepada koʻrsatmaslik':['Не закреплять избранное','Unpin favourites'],'Barcha qaydlarni eksport qilish':['Экспортировать все заметки','Export all notes'],'Matn fayli (TXT)':['Текстовый файл (TXT)','Text file (TXT)'],
 'Tiklash':['Восстановить','Restore'],'Butunlay oʻchirish':['Удалить навсегда','Delete forever'],'Tiklandi':['Восстановлено','Restored'],'Tinglanmoqda…':['Слушаю…','Listening…'],'Toʻxtatish':['Остановить','Stop'],
 'Oʻqish rejimi':['Режим чтения','Reading mode'],'Tahrirlash rejimi':['Режим правки','Editing mode'],'Ovoz bilan oʻqish':['Прочитать вслух','Read aloud'],'AI yordamchi':['ИИ-помощник','AI assist'],'Tahrirlash':['Редактировать','Edit'],
 'Klaviatura':['Клавиатура','Keyboard'],'Qalam':['Перо','Pen'],'Marker':['Маркер','Highlighter'],'Oʻchirgich':['Ластик','Eraser'],'Bekor qilish':['Отменить','Undo'],'Qaytarish':['Повторить','Redo'],'Qoʻlyozma':['Рукопись','Handwriting'],
 'Roʻyxat (belgi)':['Чек-лист','Checklist'],'Uslub':['Стиль','Style'],'Matn rangi':['Цвет текста','Text colour'],'Shrift':['Шрифт','Font'],'Sarlavha 2':['Заголовок 2','Heading 2'],'Sarlavha 3':['Заголовок 3','Heading 3'],'Matn 1':['Текст 1','Body 1'],'Matn 2':['Текст 2','Body 2'],
 'Shrift rangi':['Цвет шрифта','Font colour'],'Shrift foni':['Фон шрифта','Highlight'],'Qoʻlyozmani oʻchirish':['Стирание рукописных данных','Erase handwriting'],'Chiziq boʻyicha':['Штриховой корректор','Stroke eraser'],'Hudud boʻyicha':['Корректор областей','Area eraser'],
 'Barcha qoʻlyozmani oʻchirish':['Удалить весь рукописный текст','Erase all handwriting'],'Pero':['Перо','Nib pen'],'Fontan':['Перьевая','Fountain pen'],'Sharikli':['Шариковая','Ballpoint'],'Moʻyqalam':['Кисть','Brush'],'Qalinlik':['Толщина','Size'],'Shaffoflik':['Прозрачность','Opacity'],
 'Qoʻshish':['Добавить','Insert'],'Matn, rasm va qoʻlyozma bilan':['С текстом, фото и рукописью','With text, images and ink'],'Ovozli yozuv':['Запись голоса','Voice recording'],'Rasm':['Картинка','Image'],'Kamera':['Камера','Camera'],'Hujjatni skanerlash':['Скан. документа','Scan document'],'Audio fayl':['Звуковой файл','Audio file'],
 'Rasm chizish':['Рисунок','Drawing'],'Stiker':['Стикер','Sticker'],'Jadval':['Таблица','Table'],'Kutubxonadagi kitob':['Книга из библиотеки','Library book'],'Sahifalar rasm sifatida qoʻshiladi, ustiga yozish mumkin':['Страницы добавляются как изображения, по ним можно писать','Pages are added as images you can write on'],
 'Gapiring — matnga aylanadi (diktovka)':['Говорите — речь превращается в текст','Speak — it turns into text'],'Suratga oling — oq-qora, aniq koʻrinishda':['Снимок станет чётким чёрно-белым сканом','Photo becomes a crisp black-and-white scan'],'Qoʻlyozma rejimi':['Режим рукописи','Handwriting mode'],
 'Kitobni tanlang':['Выберите книгу','Choose a book'],'Kutubxona boʻsh':['Библиотека пуста','Library is empty'],'Audioni ijro etib boʻlmadi':['Не удалось воспроизвести аудио','Could not play audio'],'PDF sahifalari qoʻshilmoqda…':['Добавляю страницы PDF…','Adding PDF pages…'],
 'PDF qoʻshildi — qalam bilan ustiga yozishingiz mumkin':['PDF добавлен — можно писать пером поверх','PDF added — you can write on it with the pen'],'PDF ni ochib boʻlmadi':['Не удалось открыть PDF','Could not open the PDF'],'Qaysi tilda gapirasiz?':['На каком языке будете говорить?','Which language will you speak?'],
 'Ovozli qayd':['Голосовая заметка','Voice note'],'Avval matn yozing yoki ovozli yozuv qiling':['Сначала напишите текст или запишите голос','Write some text or record your voice first'],'Xulosa':['Краткое изложение','Summary'],'Asosiy gaplar qayd boshiga qoʻshiladi':['Главные предложения добавятся в начало','Key sentences are added at the top'],
 'Avto-format':['Автоформат','Auto format'],'Sarlavha, roʻyxat va xatboshilarga ajratish':['Заголовки, списки и абзацы','Headings, lists and paragraphs'],'Imlo va tinish belgilarini tuzatish':['Исправить орфографию и пунктуацию','Fix spelling and punctuation'],
 'Oʻ/gʻ apostrofi, boʻshliqlar, katta harflar':['Апостроф в oʻ/gʻ, пробелы, заглавные буквы','oʻ/gʻ apostrophes, spacing, capitals'],'Tarjima':['Перевод','Translate'],'Qayd oxiriga tarjima qoʻshiladi':['Перевод добавится в конец заметки','The translation is added at the end'],'Kalit soʻzlar':['Ключевые слова','Keywords'],
 'Xulosa qoʻshildi':['Изложение добавлено','Summary added'],'Formatlandi':['Отформатировано','Formatted'],'Tuzatildi':['Исправлено','Fixed'],'Xato topilmadi':['Ошибок не найдено','No issues found'],'Qaysi tilga?':['На какой язык?','Into which language?'],
 'Matn allaqachon shu tilda':['Текст уже на этом языке','The text is already in that language'],'Tarjima qilinmoqda…':['Перевожу…','Translating…'],'Tarjima qilib boʻlmadi':['Не удалось перевести','Could not translate'],'Oʻqilmoqda…':['Читаю…','Reading…'],
 'Saralanganlardan olish':['Убрать из избранного','Remove from favourites'],'Saralanganlarga qoʻshish':['В избранное','Add to favourites'],'Papkaga koʻchirish':['Переместить в папку','Move to folder'],'Matnni ulashish':['Поделиться текстом','Share text'],'Matnni nusxalash':['Копировать текст','Copy text'],
 'Fayl sifatida saqlash':['Сохранить как файл','Save as file'],'Daftarga oʻtkazish':['Перенести в блокнот','Send to notebook'],'Oʻchirish':['Удалить','Delete'],'Korzinaga':['В корзину','To trash'],'Korzinaga oʻtkazildi':['Перемещено в корзину','Moved to trash'],
 'Saralanganlarga qoʻshildi':['Добавлено в избранное','Added to favourites'],'Olib tashlandi':['Убрано','Removed'],'Nusxalandi':['Скопировано','Copied'],'Matn yozing yoki qalam bilan chizing…':['Пишите текст или рисуйте пером…','Type or draw with the pen…'],
 'Qaydlarda qidirish':['Поиск в заметках','Search notes'],'Yangi qayd':['Новая заметка','New note'],'yanvar':['января','Jan'],'fevral':['февраля','Feb'],'mart':['марта','Mar'],'aprel':['апреля','Apr'],'may':['мая','May'],'iyun':['июня','Jun'],'iyul':['июля','Jul'],'avgust':['августа','Aug'],'sentabr':['сентября','Sep'],'oktabr':['октября','Oct'],'noyabr':['ноября','Nov'],'dekabr':['декабря','Dec'],
 'Bu funksiya ilovaning yangi versiyasida ishlaydi':['Функция работает в новой версии приложения','Available in the new app version'],'Kutubxona':['Библиотека','Library'],'Qaydlarga':['В заметки','To notes'],'Qaydga qoʻshildi':['Добавлено в заметку','Added to note'],
 'Internet yoʻq. Oflayn tanish uchun til modeli kerak (Daftar → sozlamalar)':['Нет интернета. Для офлайн-распознавания нужна языковая модель','No internet. Offline recognition needs a language model'],'Nutqni tanishda xato':['Ошибка распознавания','Recognition error'],
 'Mikrofonga ruxsat berilmadi':['Нет доступа к микрофону','Microphone permission denied'],'Mikrofonni ishga tushirib boʻlmadi':['Не удалось включить микрофон','Could not start the microphone'],'Ovozli oʻqish mavjud emas':['Чтение вслух недоступно','Read-aloud is unavailable'],'Tarjima moduli mavjud emas':['Модуль перевода недоступен','Translation unavailable'],'PDF moduli topilmadi':['Модуль PDF не найден','PDF module not found']};
try{for(const k in TR)I18.map.set(k,TR[k])}catch(e){}
window.__o37={putBody,body,saveDB,closeEd,isLk,mOut,mIn,mRefs,mGet,mPut,thumbUrl,migrate,addHtml,insHtml,plain,want,dirty,pop,scanify,qdOpen,edit,render,bookNote,DB:()=>DB,load,saveNote,summary,autoFormat,fixText,E:()=>E,act,setMode,startDict,stopDict};
/* 10.0: koʻrinish matnini (prev) bir marta qayta hisoblash — sarlavha va matn yopishib qolmasin («sahifa 4МУЦАДДИМА») */
setTimeout(()=>{try{if(LS.get('prevFix10',0))return;let k=0;DB.notes.forEach(n=>{if(n.lock)return;const b=body(n.id);if(b&&b.html){const v=plain(b.html).slice(0,400);if(v!==n.prev){n.prev=v;k++}}});if(k)saveDB();LS.set('prevFix10',1)}catch(e){}},4000);
})();
