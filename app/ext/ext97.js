/* ===================== 11.10 · ext97: modern minimal qobiq (Akmal, 21.11.2026) =====================
   «Bosh menyu va sozlamalar juda murakkab — soddalashtirish, ergonomika, minimalistik, modern uslub;
    500 mingdan ortiq lugʻat ilova ichida koʻrinmadi».
   1) Bosh ekran: kunlik reja va seriya bitta ixcham qatorga yigʻiladi (#sum97), bosilganda ochiladi.
   2) Sozlamalar: uzun (≈8 ekran) sahifa oʻrniga qisqa roʻyxat (#nav97) — boʻlim bosilganda faqat oʻsha boʻlim ochiladi;
      «Tovushlar» → Bildirishnomalar, «Yordam» + «Ilova haqida» birlashtirildi, kam ishlatiladiganlar «Qoʻshimcha» ostida;
      mahsulotga tegishli boʻlmagan sozlamalar (Reader'da oʻquv maqsadi, English'da diktovka…) koʻrsatilmaydi.
   3) Lugʻat: «Katta lugʻat» qatori (#big97go) va alohida ekran (#big97) — qidiruv, 46 mavzu, A–Z boʻyicha varaqlash, toʻliq soʻz kartasi. */
(function(){
const T=s=>{try{return t18(s)}catch(e){return s}};
const S=f=>{try{return f()}catch(e){return null}};
const E=s=>{try{return esc(s)}catch(e){return String(s)}};
const PR=window.OVZ_PRODUCT||{},PID=PR.id||'ovoza';
const hasTab=t=>!PR.tabs||PR.tabs.some(x=>x[0]===t);
const LEARN=PID==='ovoza'||(PR.hub||[]).some(n=>/Kurs|Oʻrganish|Takrorlash/.test(n));
const DICT=PID==='ovoza'||hasTab('main');
/* QA: eski sinovlar (t65, tm3, tstat, t59…) sozlama qatorlarining oʻzini tekshiradi — ular uchun yigʻilmagan (tekis) koʻrinish.
   qa/mock_native.js `set97flat` ni yoqadi; yangi koʻrinishni t101 tekshiradi. Foydalanuvchida bu kalit hech qachon oʻrnatilmaydi. */
const FLAT=(()=>{try{return !!LS.get('set97flat',0)}catch(e){return false}})();
if(FLAT)document.documentElement.dataset.flat97='1';
const fmt=n=>String(n).replace(/\B(?=(\d{3})+(?!\d))/g,' ');

/* ================= 1. Bosh ekran: reja — bitta ixcham qator ================= */
function hubFold(){const sum=$('hubSum');if(!sum)return;
  const pl=S(()=>todayPlan())||[],done=pl.filter(p=>p.ok).length,st=S(()=>streak())||0;
  let b=$('sum97');if(!b){b=document.createElement('button');b.type='button';b.id='sum97';b.className='sum97';sum.parentNode.insertBefore(b,sum);
    b.onclick=()=>{LS.set('sum97open',!LS.get('sum97open',false));hubFold();S(()=>vib(8))}}
  const open=FLAT||!!LS.get('sum97open',false),f=pl.length?Math.round(100*done/pl.length):0;
  const key=[done,pl.length,st,open,typeof uiLang!=='undefined'?uiLang:''].join('|');
  sum.classList.toggle('fold97',!open);b.setAttribute('aria-expanded',String(open));b.hidden=!pl.length;
  if(b.dataset.k===key)return;b.dataset.k=key;
  b.innerHTML='<span class="s97r" aria-hidden="true"><svg viewBox="0 0 36 36"><circle cx="18" cy="18" r="15"/><circle class="p" cx="18" cy="18" r="15" stroke-dasharray="94.2" stroke-dashoffset="'+(94.2*(1-f/100)).toFixed(1)+'"/></svg></span>'+
    '<span class="s97t"><b>'+E(T('Bugungi reja'))+' · <span class="noi18n">'+done+'/'+pl.length+'</span></b><small>'+(st>0?'<span class="noi18n">'+st+'</span> '+E(T('kunlik seriya')):E(T('Birinchi vazifa seriyani boshlaydi')))+'</small></span><i aria-hidden="true">'+(open?'▴':'▾')+'</i>';
  S(()=>i18Tree(b))}
try{const _hr=hubRender;hubRender=function(){const r=_hr.apply(this,arguments);S(hubFold);return r}}catch(e){}
setTimeout(()=>S(hubFold),600);

/* ================= 2. Sozlamalar: qisqa roʻyxat → boʻlim ================= */
const NAV={acc:['user','Hisob','Kirish va profil'],pro:['award','Ovoza Premium',''],look:['globe','Til va koʻrinish','Til, mavzu, shrift oʻlchami'],
  voice:['speaker','Ovoz va oʻqish','Ovoz, tezlik'],learn:['grad','Oʻrganish va diktovka','Maqsad, takrorlash, diktovka'],
  ntf:['bell','Bildirishnomalar','Eslatma, yangiliklar, tebranish'],priv:['backup','Maxfiylik va maʼlumotlar','Zaxira, xotira, hisobni oʻchirish'],
  help:['headset','Yordam va ilova haqida','Qoʻllanma, yangiliklar, versiya'],etc:['gear','Boshqa sozlamalar','']};
let OPEN=null;
const G=k=>$('stg_'+k);
function merge(){
  const mv=(from,to)=>{const a=G(from),b=G(to);if(!a||!b)return;[...a.children].forEach(c=>{if(!(c.tagName==='H4'&&c.parentNode===a))b.appendChild(c)});a.remove()};
  mv('snd','ntf');mv('about','help');
  const h=G('help');if(h){const t=h.querySelector(':scope>h4');if(t)t.textContent=T('Yordam va ilova haqida')}
  /* mahsulotga tegishli boʻlmagan sozlamalar */
  const L=G('learn');if(L){const sec=id=>{const e=$(id);return e?(e.closest('.sec')||e):null},rm=e=>{if(e&&L.contains(e))e.remove()};
    if(!LEARN)[$('sgLv'),sec('gTarget'),sec('setPos'),$('pkSec52'),sec('rpExp')].forEach(rm);
    if(!DICT)rm(L.querySelector(':scope>.stsubg'));
    const t=L.querySelector(':scope>h4');NAV.learn=LEARN&&DICT?['grad','Oʻrganish va diktovka','Maqsad, takrorlash, diktovka']:LEARN?['grad','Oʻrganish','Daraja, maqsad, takrorlash']:DICT?['mic','Diktovka va tarjima','Tinish belgilari, raqamlar, atamalar']:['lang','Takrorlash va tarjima','Takrorlash, tarjima sifati'];
    if(t)t.textContent=T(NAV.learn[1]);
    if(L.children.length<2)L.remove()}
  /* boʻlim ichidagi kichik boʻlimlar: uchtadan koʻp boʻlsa — yopiq sarlavhalar */
  document.querySelectorAll('#setBody>.stg').forEach(g=>{const secs=[...g.querySelectorAll(':scope>.sec')].filter(s=>s.querySelector(':scope>h4'));if(secs.length<3)return;
    secs.forEach(s=>{s.classList.add('c97','closed97');const h=s.querySelector(':scope>h4');h.setAttribute('role','button');h.tabIndex=0;h.setAttribute('aria-expanded','false');
      h.onclick=()=>{const c=s.classList.toggle('closed97');h.setAttribute('aria-expanded',String(!c))}})});
  adv();icons()}
/* minimal uslub: emoji oʻrniga bir xil chiziqli belgilar */
const RI={stGuide:'bookOpen',stNew:'spark',stUpd:'download',ntcSw:'flag',pingSw:'chart',stPriv:'eye',stDel:'trash',tips79:'spark',flow79:'share2'};
function icons(){for(const id in RI){const r=$(id),i=r&&r.querySelector('.ri');if(i&&!i.querySelector('svg'))S(()=>{i.innerHTML=svg(RI[id])})}}
/* kam ishlatiladigan qatorlar — «Qoʻshimcha» ostida */
function adv(){const h=G('help');if(!h)return;let d=$('adv97');
  if(!d){d=document.createElement('details');d.id='adv97';d.className='adv97';d.innerHTML='<summary>'+E(T('Qoʻshimcha'))+'</summary>';h.appendChild(d)}
  ['sgDiag','tips79'].forEach(id=>{const e=$(id);if(e&&e.parentNode!==d)d.appendChild(e)});
  if(d.children.length<2)d.hidden=true;else d.hidden=false;if(d.nextSibling)h.appendChild(d)}
function val(k){if(k==='acc'){const a=S(()=>window.__o49.acct());return a&&a.email?a.email:T('Hisob ulanmagan')}
  if(k==='look'){const v=S(()=>$('sgLang').querySelector('.val').textContent.trim());return v?v+' · '+T('mavzu, shrift'):''}
  if(k==='help'){const v=S(()=>N.appVersion());return v?T('Versiya')+' '+v:''}
  return ''}
function navBuild(){const B=$('setBody');if(!B||FLAT)return;const gs=[...B.querySelectorAll(':scope>.stg')];if(!gs.length)return;
  if(!B.dataset.m97done||!$('nav97')){S(merge);B.dataset.m97done='1'}
  let n=$('nav97');if(!n){n=document.createElement('div');n.id='nav97';n.className='nav97';B.insertBefore(n,B.firstChild)}
  n.innerHTML=[...B.querySelectorAll(':scope>.stg')].map(g=>{const k=g.dataset.g,c=NAV[k]||NAV.etc,v=val(k)||T(c[2]);
    return '<button type="button" class="n97" data-k="'+k+'"><span class="ri" aria-hidden="true">'+S(()=>svg(c[0]))+'</span><b>'+E(T(c[1]))+(v?'<small'+(k==='acc'&&/@/.test(v)?' class="noi18n"':'')+'>'+E(v)+'</small>':'')+'</b><span class="chev" aria-hidden="true">›</span></button>'}).join('');
  n.querySelectorAll('.n97').forEach(b=>b.onclick=()=>{S(()=>vib(8));go(b.dataset.k)});
  B.classList.add('m97');S(()=>i18Tree(n));paint()}
function paint(){const B=$('setBody');if(!B)return;if(OPEN&&!G(OPEN))OPEN=null;
  B.classList.toggle('sub97',!!OPEN);B.querySelectorAll(':scope>.stg').forEach(g=>g.classList.toggle('open97',g.dataset.g===OPEN));
  const h=document.querySelector('#set .top h2');if(h){const c=OPEN&&(NAV[OPEN]||NAV.etc);h.textContent=T(c?c[1]:'Sozlamalar')}}
function go(k){OPEN=k||null;paint();const B=$('setBody');if(B)B.scrollTop=0}
try{const _sr=setRender;setRender=function(){const r=_sr.apply(this,arguments);S(navBuild);return r}}catch(e){}
try{const _so=setOpen;setOpen=function(){OPEN=null;return _so.apply(this,arguments)}}catch(e){}
/* «Orqaga»: boʻlim ochiq boʻlsa — roʻyxatga qaytadi */
S(()=>{const top=document.querySelector('#set .top');top.addEventListener('click',e=>{if(OPEN&&e.target.closest('#setBack')){e.stopPropagation();e.preventDefault();go(null)}},true)});
S(()=>{if(typeof App2!=='undefined'&&typeof App2.back==='function'){const _b=App2.back;App2.back=function(){
  if(bigOn()&&!document.querySelector('.modal.on,#pkSheet.on')){bigBack();return true}
  if(OPEN&&$('set').classList.contains('on')&&!document.querySelector('.modal.on,#pkSheet.on,section.screen.on:not(#set):not(#hub)')){go(null);return true}return _b.apply(this,arguments)}}});
/* boshqa modullar boʻlimga olib borsa (Profil → «Eslatmalar», qidiruv) yoki qator keyinroq qoʻshilsa */
S(()=>new MutationObserver(ms=>{const B=$('setBody');if(!B)return;
  for(const m of ms){if(m.type==='attributes'){const t=m.target;if(t.classList&&t.classList.contains('pfhl')){const g=t.closest('.stg');if(g&&g.dataset.g!==OPEN)go(g.dataset.g)}}
    else if(m.addedNodes.length){if($('tips79')&&$('adv97')&&$('tips79').parentNode!==$('adv97'))S(adv);S(icons)}}}).observe($('setBody'),{subtree:true,childList:true,attributes:true,attributeFilter:['class']}));

/* ================= 3. Katta lugʻat: koʻrinadigan kirish va varaqlash ekrani ================= */
const O=()=>window.__o90||{};
/* 11.12: avval APK ichidagi baza tekshiriladi (Play'dan tashqari oʻrnatishda paket holati «none» boʻladi — bu «yuklanmoqda» degani emas) */
function bigState(){const o=O();if(!o.idx)return 'none';if(S(()=>o.idx(true)))return 'ok';
  const pad=S(()=>N.padState?JSON.parse(N.padState('lexpack')||'{}'):null);
  return pad&&pad.s&&pad.s!=='ready'&&pad.s!=='na'?'pad':'none'}
function libRow(){const lib=$('lib'),q=$('q');if(!lib||!q)return;let b=$('big97go');const st=bigState();
  if(st==='none'){if(b)b.remove();return}
  if(!b){b=document.createElement('button');b.type='button';b.id='big97go';b.className='big97go';q.insertAdjacentElement('afterend',b);b.onclick=()=>{S(()=>vib(8));bigOpen(($('q').value||'').trim())}}
  const I=st==='ok'?O().idx():null,k=st+'|'+(I?I.n:0)+'|'+(typeof uiLang!=='undefined'?uiLang:'');if(b.dataset.k===k)return;b.dataset.k=k;
  /* 11.17: I.n boʻlmasa «undefined soʻz va ibora» chiqib qolardi (veb'da indeks hali yoʻq) */
  b.innerHTML='<span class="ri" aria-hidden="true">'+S(()=>svg('bookOpen'))+'</span><b>'+E(T('Katta lugʻat'))+'<small>'+(I&&I.n?'<span class="noi18n">'+fmt(I.n)+'</span> '+E(T('soʻz va ibora · izoh, misol, transkripsiya')):E(T('Bir marta yuklab olinadi — keyin internetsiz ishlaydi')))+'</small></b><span class="chev" aria-hidden="true">›</span>';
  S(()=>i18Tree(b))}
try{const _lr=libRender;libRender=function(){const r=_lr.apply(this,arguments);S(libRow);return r}}catch(e){}
setTimeout(()=>S(libRow),900);

let V={tab:'th',q:'',th:'',L:'',sh:'',w:'',n:150,stack:[]},qT=0;
const bigOn=()=>{const s=$('big97');return !!(s&&s.classList.contains('on'))};
function ensureBig(){if($('big97'))return;const s=document.createElement('section');s.id='big97';s.className='screen xs big97';s.setAttribute('aria-label',T('Katta lugʻat'));
  s.innerHTML='<div class="top"><button class="ib" id="bgBack" aria-label="'+E(T('Orqaga'))+'">'+S(()=>svg('back'))+'</button><h2>'+E(T('Katta lugʻat'))+'</h2></div>'+
    '<input id="bgQ" class="gsq" type="search" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="'+E(T('Soʻz yoki ibora: inglizcha, oʻzbekcha, ruscha'))+'">'+
    '<div class="scroll" id="bgBody"></div>';
  document.body.appendChild(s);$('bgBack').onclick=bigBack;
  $('bgQ').oninput=()=>{clearTimeout(qT);qT=setTimeout(()=>{V.q=$('bgQ').value.trim();V.w='';V.n=150;bigRender()},180)};
  /* kartadagi sinonim/mavzu soʻzlari shu ekranning oʻzida ochiladi (Lugʻat qidiruviga oʻtib ketmaydi) */
  $('bgBody').addEventListener('click',e=>{const x=e.target.closest('.xrl');if(x&&x.dataset.w){e.stopPropagation();e.preventDefault();word(x.dataset.w)}},true);
  S(()=>i18Tree(s))}
function bigOpen(q){ensureBig();V={tab:'th',q:q&&q.length>1?q:'',th:'',L:'',sh:'',w:'',n:150,stack:[]};$('bgQ').value=V.q;S(()=>O().idx());scr('big97');S(()=>tabSync());bigRender()}
function bigClose(){scr('big97',false);S(()=>tabSync())}
function bigBack(){if(V.w){V.w=V.stack.pop()||'';bigRender();return}if(V.q){V.q='';$('bgQ').value='';bigRender();return}if(V.th){V.th='';bigRender();return}bigClose()}
function word(w){if(V.w)V.stack.push(V.w);V.w=w;bigRender();$('bgBody').scrollTop=0}
const gloss=r=>S(()=>window.__o98&&__o98.get(r.w))||(r.uz&&r.uz.length?r.uz.join(', '):r.gm||r.um||r.ut||(r.ru&&r.ru[0])||r.rm||S(()=>r.p[0].d[0])||'');
const rowH=(w,g)=>'<button type="button" class="w97" data-w="'+E(w)+'"><b class="noi18n">'+E(w)+'</b>'+(g?'<small class="noi18n">'+E(String(g).slice(0,90))+'</small>':'')+'</button>';
function find(q){const o=O();let hits=S(()=>o.lookup(q,40))||[];
  if(!hits.length||/[^\x00-\x7F]/.test(q)){const seen=new Set(hits.map(x=>x.w.toLowerCase()));
    for(const row of (S(()=>window.__o90r.revLookup(q))||[])){for(const en of (row[2]||[])){if(seen.has(String(en).toLowerCase()))continue;const e=(S(()=>o.lookup(en,1))||[])[0];if(e){hits.push(e);seen.add(String(en).toLowerCase())}if(hits.length>=40)break}if(hits.length>=40)break}}
  return hits}
function bigRender(){const B=$('bgBody');if(!B)return;const o=O(),I=S(()=>o.idx());
  if(!I){B.innerHTML='<p class="muted b97e">'+E(T(bigState()==='pad'?'Katta lugʻat yuklanmoqda — bir oz kuting. Yuklab boʻlingach shu yerda ochiladi.':'Katta lugʻat bu qurilmada topilmadi.'))+'</p>';setTimeout(()=>{if(bigOn()&&!S(()=>O().idx()))return;if(bigOn())bigRender()},3000);return}
  B.textContent='';
  /* --- bitta soʻz: toʻliq karta --- */
  if(V.w){const hs=S(()=>o.lookup(V.w,6))||[],r=hs.find(x=>x.w.toLowerCase()===V.w.toLowerCase())||hs[0];
    if(!r){B.innerHTML='<p class="muted b97e">«'+E(V.w)+'» — '+E(T('lugʻatda topilmadi'))+'</p>';return}
    const ul=document.createElement('ul');ul.className='items b97card';ul.appendChild(o.card(r));B.appendChild(ul);S(()=>i18Tree(B));return}
  /* --- qidiruv --- */
  if(V.q.length>1){const hits=find(V.q);
    if(!hits.length){B.innerHTML='<p class="muted b97e">«'+E(V.q)+'» — '+E(T('lugʻatda topilmadi'))+'</p>';return}
    const ex=hits[0].w.toLowerCase()===V.q.toLowerCase();
    if(ex){const ul=document.createElement('ul');ul.className='items b97card';ul.appendChild(o.card(hits[0]));B.appendChild(ul)}
    const rest=ex?hits.slice(1):hits;
    if(rest.length)B.insertAdjacentHTML('beforeend','<p class="b97h">'+E(T(ex?'Oʻxshash soʻzlar':'Topildi'))+' · <span class="noi18n">'+rest.length+'</span></p><div class="l97">'+rest.map(r=>rowH(r.w,gloss(r))).join('')+'</div>');
    bind(B);S(()=>i18Tree(B));return}
  /* --- mavzu ichidagi soʻzlar --- */
  const TI=S(()=>o.tidx())||{names:{},n:{}};
  if(V.th){const rows=S(()=>o.tlist(V.th))||[],tot=(TI.n||{})[V.th]||rows.length;
    B.innerHTML='<p class="b97h">'+E(T(TI.names[V.th]||''))+' · <span class="noi18n">'+fmt(tot)+'</span></p>'+
      '<button type="button" class="tb sm b97set" id="b97set">+ '+E(T('20 tasini oʻrganishga qoʻshish'))+'</button>'+
      '<div class="l97">'+rows.map(x=>rowH(x[0],x[1])).join('')+'</div>'+
      (tot>rows.length?'<p class="muted b97n">'+E(T('Bu yerda mavzuning eng kerakli soʻzlari. Qolganlari qidiruv va A–Z orqali topiladi.'))+'</p>':'');
    $('b97set').onclick=()=>S(()=>o.addSet(V.th,20));bind(B);S(()=>i18Tree(B));return}
  /* --- bosh koʻrinish: son, ikki yorliq --- */
  const nT=Object.keys(TI.names||{}).length;
  B.insertAdjacentHTML('beforeend','<p class="b97s"><b class="noi18n">'+fmt(I.n)+'</b> '+E(T('soʻz va ibora'))+' · <span class="noi18n">'+nT+'</span> '+E(T('mavzu'))+'</p>'+
    '<div class="seg97" role="tablist"><button type="button" role="tab" data-t="th" aria-selected="'+(V.tab==='th')+'">'+E(T('Mavzular'))+'</button><button type="button" role="tab" data-t="az" aria-selected="'+(V.tab==='az')+'">A–Z</button></div>');
  B.querySelectorAll('.seg97 button').forEach(b=>b.onclick=()=>{V.tab=b.dataset.t;V.n=150;bigRender()});
  if(V.tab==='th'){const ks=Object.keys(TI.names||{}).sort((a,b)=>((TI.n||{})[b]||0)-((TI.n||{})[a]||0));
    B.insertAdjacentHTML('beforeend','<div class="l97 th97">'+ks.map(k=>'<button type="button" class="w97 t97" data-th="'+E(k)+'"><b>'+E(T(TI.names[k]))+'</b><small class="noi18n">'+fmt((TI.n||{})[k]||0)+'</small></button>').join('')+'</div>');
    B.querySelectorAll('[data-th]').forEach(b=>b.onclick=()=>{V.th=b.dataset.th;bigRender();B.scrollTop=0})}
  else{const sh=I.shards||{},letters='abcdefghijklmnopqrstuvwxyz'.split('').filter(c=>Object.keys(sh).some(k=>k[0]===c));
    if(!V.L)V.L=letters[0]||'a';const subs=Object.keys(sh).filter(k=>k[0]===V.L).sort();if(!V.sh||V.sh[0]!==V.L)V.sh=subs[0]||'';
    B.insertAdjacentHTML('beforeend','<div class="az97 noi18n">'+letters.map(c=>'<button type="button" data-l="'+c+'" aria-pressed="'+(c===V.L)+'">'+c.toUpperCase()+'</button>').join('')+'</div>'+
      '<div class="chips sh97 noi18n">'+subs.map(k=>'<button type="button" data-sh="'+k+'" aria-pressed="'+(k===V.sh)+'">'+E(k.replace('_','…'))+'</button>').join('')+'</div>');
    B.querySelectorAll('[data-l]').forEach(b=>b.onclick=()=>{V.L=b.dataset.l;V.sh='';V.n=150;bigRender()});
    B.querySelectorAll('[data-sh]').forEach(b=>b.onclick=()=>{V.sh=b.dataset.sh;V.n=150;bigRender()});
    const seen=new Set(),rows=(S(()=>o.shard(V.sh))||[]).filter(r=>{const k=r.w.toLowerCase();if(seen.has(k))return false;seen.add(k);return true}).sort((a,b)=>a.w.toLowerCase()<b.w.toLowerCase()?-1:1);
    B.insertAdjacentHTML('beforeend','<p class="b97h noi18n">'+E(V.sh.replace('_','…'))+' · '+fmt(rows.length)+'</p><div class="l97">'+rows.slice(0,V.n).map(r=>rowH(r.w,gloss(r))).join('')+'</div>'+
      (rows.length>V.n?'<button type="button" class="tb b97more" id="b97more">'+E(T('Yana koʻrsatish'))+'</button>':''));
    if($('b97more'))$('b97more').onclick=()=>{const y=B.scrollTop;V.n+=300;bigRender();B.scrollTop=y}}
  bind(B);S(()=>i18Tree(B))}
function bind(B){B.querySelectorAll('.w97[data-w]').forEach(b=>b.onclick=()=>word(b.dataset.w))}

const TR={'Bugungi reja':['План на сегодня','Today’s plan'],'kunlik seriya':['дн. подряд','day streak'],'Birinchi vazifa seriyani boshlaydi':['Первая задача начнёт серию','The first task starts your streak'],
 'Kirish va profil':['Вход и профиль','Sign-in and profile'],'Til, mavzu, shrift oʻlchami':['Язык, тема, размер шрифта','Language, theme, font size'],'Ovoz, tezlik':['Голос, скорость','Voice, speed'],
 'Maqsad, takrorlash, diktovka':['Цель, повторение, диктовка','Goal, review, dictation'],'Eslatma, yangiliklar, tebranish':['Напоминание, новости, вибрация','Reminder, news, vibration'],
 'Zaxira, xotira, hisobni oʻchirish':['Резервная копия, память, удаление аккаунта','Backup, storage, account deletion'],'Yordam va ilova haqida':['Помощь и о приложении','Help and about'],
 'Qoʻllanma, yangiliklar, versiya':['Руководство, новости, версия','Guide, what’s new, version'],'Qoʻshimcha':['Дополнительно','Advanced'],'Hisob ulanmagan':['Аккаунт не подключён','No account connected'],
 'mavzu, shrift':['тема, шрифт','theme, font'],'Versiya':['Версия','Version'],'Oʻrganish':['Обучение','Learning'],'Daraja, maqsad, takrorlash':['Уровень, цель, повторение','Level, goal, review'],
 'Diktovka va tarjima':['Диктовка и перевод','Dictation and translation'],'Tinish belgilari, raqamlar, atamalar':['Пунктуация, числа, термины','Punctuation, numbers, terms'],
 'Takrorlash va tarjima':['Повторение и перевод','Review and translation'],'Takrorlash, tarjima sifati':['Повторение, качество перевода','Review, translation quality'],
 'Katta lugʻat':['Большой словарь','Full dictionary'],'soʻz va ibora · izoh, misol, transkripsiya':['слов и выражений · толкование, примеры, транскрипция','words and phrases · definitions, examples, IPA'],
 'Bir marta yuklab olinadi — keyin internetsiz ishlaydi':['Загружается один раз — потом работает без интернета','Downloaded once — then works offline'],
 'Soʻz yoki ibora: inglizcha, oʻzbekcha, ruscha':['Слово или выражение: английский, узбекский, русский','Word or phrase: English, Uzbek, Russian'],
 'Katta lugʻat yuklanmoqda — bir oz kuting. Yuklab boʻlingach shu yerda ochiladi.':['Большой словарь загружается — подождите. После загрузки он откроется здесь.','The full dictionary is downloading — it will open here when ready.'],
 'Katta lugʻat bu qurilmada topilmadi.':['Большой словарь на этом устройстве не найден.','The full dictionary was not found on this device.'],'lugʻatda topilmadi':['не найдено в словаре','not found in the dictionary'],
 'Oʻxshash soʻzlar':['Похожие слова','Similar words'],'Topildi':['Найдено','Found'],'soʻz va ibora':['слов и выражений','words and phrases'],'mavzu':['тем','topics'],'Mavzular':['Темы','Topics'],
 'Yana koʻrsatish':['Показать ещё','Show more'],'Bu yerda mavzuning eng kerakli soʻzlari. Qolganlari qidiruv va A–Z orqali topiladi.':['Здесь самые нужные слова темы. Остальные — через поиск и A–Z.','These are the topic’s most useful words. Find the rest via search and A–Z.']};
try{for(const k in TR)if(!I18.map.has(k))I18.map.set(k,TR[k])}catch(e){}
window.__o97={hubFold,navBuild,go,open:()=>OPEN,bigOpen,bigClose,bigBack,bigRender,word,state:()=>V,libRow,LEARN,DICT};
})();
