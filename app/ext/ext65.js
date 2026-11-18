/* ===================== 10.1.5 · ext65: 🔔 Bildirishnomalar markazi · Profil va Sozlamalarni birlashtirish =====================
   1) Qoʻngʻiroqcha (🔔) asosiy ekranlar sarlavhasida (Bosh menyu, Qaydlar, Daftar) — oʻqilmaganlar soni bilan. Profil endi bildirishnoma joyi emas.
   2) Markaz: Hammasi · Eʼlonlar (paneldan: news/update/tip/alert, qadalganlari tepada) · Javoblar (murojaatlar) · Ilova (yangilanishlar).
      Maʼlumot: GET /notices (ishga tushgach ~5 s, qaytganda ≥15 daq, markaz ochilganda). Koʻrilgan oxirgi id — LS ntcSeen + N.noticesSeen.
      Faqat «Muhim» (alert) oʻqilmagan boʻlsa bir marta oyna boʻlib chiqadi; qolganlari faqat 🔔 orqali.
      Tizim xabaridan ochilganda (notices:<id>) markaz ochiladi va shu xabar yoyiladi.
   3) Sozlamalar — bitta tartibli sahifa: Hisob · Ovoza Premium · Til va koʻrinish · Ovoz va oʻqish · Oʻrganish va diktovka · Bildirishnomalar ·
      Tovushlar · Maxfiylik va maʼlumotlar · Yordam · Ilova haqida. Mavjud boʻlimlar koʻchiriladi (takrorlanmaydi, id lar saqlanadi).
   4) Profil — shaxs: ism, hisob holati, bugun/progress/reja, yutuqlar; Sozlamalar va Yordamga kirish. */
(function(){
const T=s=>{try{return t18(s)}catch(e){return s}};
const F=(t,v)=>{try{return t18f(t,v)}catch(e){return t}};
const Lg=(k,d)=>{try{const v=LS.get(k,null);return v==null?d:v}catch(e){return d}};
const Ls=(k,v)=>{try{LS.set(k,v)}catch(e){}};
const safe=f=>{try{return f()}catch(e){return null}};
const nat=(f,...a)=>{try{return typeof N[f]==='function'?N[f](...a):undefined}catch(e){return undefined}};
const lang=()=>{try{return (typeof uiLang!=='undefined'&&uiLang)||'uz'}catch(e){return 'uz'}};
const O49=()=>window.__o49||{};
const E=s=>String(s==null?'':s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const IC={bell:'<path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9M10.3 21a1.9 1.9 0 0 0 3.4 0"/>'};
const ico=k=>{try{return svg(k)}catch(e){return '<svg viewBox="0 0 24 24">'+(IC[k]||'')+'</svg>'}};
const KIND={news:['📣','Yangilik'],update:['⬆️','Yangilanish'],tip:['💡','Maslahat'],alert:['⚠️','Muhim']};

/* ======================= 1. Maʼlumot ======================= */
const pick=o=>{if(!o)return '';if(typeof o==='string')return o;const L=lang();return o[L]||o.uz||o.ru||o.en||''};
function norm(x){if(!x||x.id==null)return null;const id=+x.id;if(!id)return null;
  return {id,at:+x.at||0,kind:KIND[x.kind]?x.kind:'news',pinned:!!x.pinned,push:!!x.push,url:/^https?:\/\//i.test(x.url||'')?x.url:'',title:x.title||{},body:x.body||{}}}
let items=(Lg('ntcCache',[])||[]).map(norm).filter(Boolean),lastFetch=0,fetching=null,failed=false;
const seen=()=>+Lg('ntcSeen',0)||0;
const readSet=()=>new Set((Lg('ntcRead',[])||[]).map(Number));
function addRead(ids){const R=readSet();ids.forEach(i=>R.add(+i));Ls('ntcRead',[...R].sort((a,b)=>a-b).slice(-300))}
/* panel config dagi eski «news» (agar /notices hali ishlamagan boʻlsa) */
function cfgNews(){if(Lg('ntcOk',0))return [];const n=safe(()=>window.__o64.cfg().news)||[];return n.map(x=>norm(Object.assign({kind:'news'},x))).filter(Boolean)}
function all(){const m=new Map();cfgNews().forEach(i=>m.set(i.id,i));items.forEach(i=>m.set(i.id,i));return [...m.values()]}
/* birinchi yuklashda: ext64 orqali oyna boʻlib koʻrsatilganlar va 14 kundan eskilari oʻqilgan hisoblanadi */
function firstInit(list){if(Lg('ntcInit',0))return;Ls('ntcInit',1);const old=Lg('newsSeen',[]),cut=Date.now()/1000-14*864e2;
  addRead([...(Array.isArray(old)?old.filter(x=>typeof x==='number'):[]),...list.filter(i=>(+i.at||0)<cut).map(i=>+i.id)])}
async function fetchN(force){const now=Date.now();if(fetching)return fetching;if(!force&&now-lastFetch<15*60e3)return null;
  const o=O49();if(!o.api)return null;lastFetch=now;
  const q='/notices?since='+seen()+'&lang='+lang()+'&ch='+encodeURIComponent(safe(()=>N.appChannel())||'side')+'&code='+(+safe(()=>N.appCode())||0);
  fetching=Promise.resolve(o.api(q)).then(r=>{fetching=null;if(r&&r.ok&&Array.isArray(r.items)){failed=false;firstInit(r.items);items=r.items.map(norm).filter(Boolean);Ls('ntcCache',items);Ls('ntcOk',1);
      paint();if(isOpen())render();setTimeout(alertPop,600)}else{failed=true;if(isOpen())render()}return r}).catch(()=>{fetching=null;failed=true;return null});
  return fetching}
/* murojaat javoblari: /ping (ext64) natijasidan support_unread; «Mening murojaatlarim» ochilsa — 0 */
function setSup(n){n=Math.max(0,+n||0);const prev=+Lg('ntcSupN',0)||0;if(n>0&&n!==prev)Ls('ntcSupAt',Date.now());Ls('ntcSupN',n);if(!n)Ls('ntcSupAck',0);paint();if(isOpen())render()}
const supN=()=>+Lg('ntcSupN',0)||0;
const supNew=()=>{const n=supN();return n&&n!==(+Lg('ntcSupAck',0)||0)?n:0};
function hookApi(){const o=window.__o49;if(!o||!o.api||o.__h65)return;const a=o.api;o.__h65=1;
  o.api=function(path,body){const p=a.apply(this,arguments);try{const s=String(path||'');
    if(s.indexOf('/ping')===0)Promise.resolve(p).then(r=>{if(r&&r.ok&&r.support_unread!=null)setSup(r.support_unread)});
    else if(s==='/support'&&body&&body.op==='list')Promise.resolve(p).then(r=>{if(r&&r.ok)setSup(0)})}catch(e){}return p}}
hookApi();setTimeout(hookApi,0);
document.addEventListener('click',e=>{if(e.target.closest&&e.target.closest('#supS [data-t="my"]'))setSup(0)},true);
/* ilova holati: oflayn oʻzbekcha ovoz yangilanishi (ext61), eskirgan versiya (panel minCode) */
function appItems(){const out=[];const s=safe(()=>window.__o61.state());
  if(s&&s.upd)out.push({key:'uzv'+(s.mb||''),icon:'🔊',title:T('Oʻzbekcha ovozning yangi versiyasi'),body:F('Oflayn ovoz yaxshilandi. Yuklab olish hajmi: {n} MB.',{n:s.mb||0}),act:T('Yangilash'),go:()=>{close();safe(()=>window.__o61.offer(true))}});
  const mc=+(safe(()=>window.__o64.cfg().minCode)||0),code=+safe(()=>N.appCode())||0;
  if(mc&&code&&code<mc)out.push({key:'min'+mc,icon:'⬆️',title:T('Ilovani yangilang'),body:T('Bu versiya eskirgan. Toʻgʻri ishlashi uchun Google Play’da yangilang.'),act:T('Yangilash'),
    go:()=>nat('openUrl','https://play.google.com/store/apps/details?id='+(safe(()=>N.appPackage())||'uz.ovoza'))});
  return out}
const appSeen=()=>new Set(Lg('ntcAppSeen',[])||[]),appRead=()=>new Set(Lg('ntcAppRead',[])||[]);
/* 🔔 belgidagi son: oxirgi koʻrishdan keyingi yangilari */
function badgeN(){const s=seen(),A=appSeen();return all().filter(i=>i.id>s).length+(supNew()?1:0)+appItems().filter(a=>!A.has(a.key)).length}
function unreadN(){const R=readSet(),A=appRead();return all().filter(i=>!R.has(i.id)).length+(supN()?1:0)+appItems().filter(a=>!A.has(a.key)).length}

/* ======================= 2. 🔔 tugmasi ======================= */
const HOSTS=[['hubNtc',()=>document.querySelector('#hub .top'),()=>$('hubSet')],['qdNtc',()=>document.querySelector('#qd .top'),()=>$('qdMore')],['mainNtc',()=>{const s=$('openSaved');return s&&s.parentElement},()=>$('openSaved')]];
function bells(){for(const [id,host,before] of HOSTS){if($(id))continue;const top=safe(host);if(!top)continue;
    const b=document.createElement('button');b.className='ib ntcBell';b.id=id;b.type='button';b.innerHTML=ico('bell')+'<span class="ntcB" aria-hidden="true" hidden></span>';
    b.onclick=()=>open();const ref=safe(before);if(ref&&ref.parentElement===top)ref.before(b);else top.appendChild(b)}
  const pb=$('pfBell');if(pb)pb.remove();paint()}
function paint(){const n=badgeN(),lab=n?F('Bildirishnomalar: {n} ta yangi',{n}):T('Bildirishnomalar');
  document.querySelectorAll('.ntcBell').forEach(b=>{const s=b.querySelector('.ntcB');if(s){s.hidden=!n;s.textContent=n>9?'9+':String(n)}b.classList.toggle('has',!!n);if(b.getAttribute('aria-label')!==lab)b.setAttribute('aria-label',lab)});
  const r=$('ntcOpenV');if(r)r.textContent=n?String(n):'';const h=$('stHelpV');if(h)h.textContent=supN()?'● '+supN():''}

/* ======================= 3. Markaz (varaq) ======================= */
const isOpen=()=>{const s=$('ntcS');return !!(s&&s.classList.contains('on'))};
let V={f:'all',exp:new Set(),fresh:new Set()};
function ensure(){let sh=$('ntcS');if(sh)return sh;sh=document.createElement('div');sh.id='ntcS';sh.className='pksh ntcsh';
  sh.setAttribute('role','dialog');sh.setAttribute('aria-modal','true');sh.setAttribute('aria-labelledby','ntcH');
  sh.addEventListener('click',e=>{if(e.target===sh)close()});document.body.appendChild(sh);return sh}
function ago(at){const s=Math.max(0,Date.now()/1000-(+at||0));if(!at)return '';if(s<90)return T('Hozirgina');const m=Math.round(s/60);if(m<60)return F('{n} daqiqa oldin',{n:m});
  const h=Math.round(m/60);if(h<24)return F('{n} soat oldin',{n:h});const d=Math.round(h/24);if(d<=1)return T('Kecha');if(d<7)return F('{n} kun oldin',{n:d});
  const dt=new Date(at*1000),yr=d>300;
  if(lang()==='uz')return (yr?dt.getFullYear()+'-yil ':'')+dt.getDate()+'-'+UZM[dt.getMonth()];
  try{return dt.toLocaleDateString(lang()==='ru'?'ru-RU':'en-GB',{day:'numeric',month:'short',year:yr?'numeric':undefined})}catch(e){return dt.toISOString().slice(0,10)}}
const UZM=['yanvar','fevral','mart','aprel','may','iyun','iyul','avgust','sentabr','oktabr','noyabr','dekabr'];
function rows(){const R=readSet(),A=appRead(),now=Date.now()/1000,out=[];
  all().forEach(i=>out.push({t:'n',k:'n:'+i.id,i,at:i.at,pin:i.pinned,un:!R.has(i.id),ann:true,app:i.kind==='update'}));
  if(supN())out.push({t:'s',k:'s',at:(+Lg('ntcSupAt',0)||Date.now())/1000,un:true,rep:true});
  appItems().forEach(a=>out.push({t:'a',k:'a:'+a.key,a,at:now,un:!A.has(a.key),app:true}));
  return out.sort((x,y)=>(y.pin?1:0)-(x.pin?1:0)||(y.t==='n'&&y.i.kind==='alert'&&y.un?1:0)-(x.t==='n'&&x.i.kind==='alert'&&x.un?1:0)||y.at-x.at)}
const FILT=[['all','Hammasi',r=>true],['ann','Eʼlonlar',r=>r.ann],['rep','Javoblar',r=>r.rep],['app','Ilova',r=>r.app]];
function itemHtml(r){const open=V.exp.has(r.k);
  if(r.t==='n'){const i=r.i,[ic,kl]=KIND[i.kind],ti=pick(i.title),bd=pick(i.body);
    return '<div class="ntci k-'+i.kind+(r.un?' un':'')+(open?' open':'')+(i.pinned?' pin':'')+'" data-k="'+r.k+'" role="listitem"><button class="ntcih" type="button" aria-expanded="'+open+'">'+
      '<span class="ntcic" aria-hidden="true">'+ic+'</span><span class="ntcit"><span class="ntcm"><em>'+E(T(kl))+'</em>'+(i.at?' · <time>'+E(ago(i.at))+'</time>':'')+(i.pinned?' · <span class="ntcpin">📌 '+E(T('Qadalgan'))+'</span>':'')+'</span>'+
      (ti?'<b class="noi18n">'+E(ti)+'</b>':'')+(bd?'<span class="ntcbd noi18n">'+E(bd).replace(/\n/g,'<br>')+'</span>':'')+'</span>'+(r.un?'<i class="ntcdot" aria-label="'+E(T('Oʻqilmagan'))+'"></i>':'')+'</button>'+
      (i.url?'<div class="ntcx"><button class="tb sm" type="button" data-url="'+E(i.url)+'">'+E(T('Batafsil'))+' ↗</button></div>':'')+'</div>'}
  if(r.t==='s'){const n=supN();return '<div class="ntci k-sup un open" data-k="s" role="listitem"><div class="ntcih"><span class="ntcic" aria-hidden="true">💬</span><span class="ntcit"><span class="ntcm"><em>'+E(T('Javob'))+'</em> · <time>'+E(ago(r.at))+'</time></span>'+
      '<b>'+E(T('Murojaatingizga javob keldi'))+'</b><span class="ntcbd">'+E(F('Javob berilgan murojaatlar: {n}',{n}))+'</span></span><i class="ntcdot" aria-label="'+E(T('Oʻqilmagan'))+'"></i></div>'+
      '<div class="ntcx"><button class="tb sm pri" type="button" data-sup="my">'+E(T('Mening murojaatlarim'))+'</button></div></div>'}
  const a=r.a;return '<div class="ntci k-app'+(r.un?' un':'')+' open" data-k="'+r.k+'" role="listitem"><div class="ntcih"><span class="ntcic" aria-hidden="true">'+a.icon+'</span><span class="ntcit"><span class="ntcm"><em>'+E(T('Ilova'))+'</em></span>'+
    '<b>'+E(a.title)+'</b><span class="ntcbd">'+E(a.body)+'</span></span>'+(r.un?'<i class="ntcdot" aria-label="'+E(T('Oʻqilmagan'))+'"></i>':'')+'</div>'+
    '<div class="ntcx"><button class="tb sm pri" type="button" data-app="'+E(a.key)+'">'+E(a.act)+'</button></div></div>'}
function render(){const sh=ensure(),R=rows(),f=FILT.find(x=>x[0]===V.f)||FILT[0],L=R.filter(f[2]),un=R.filter(r=>r.un).length;
  const cnt=k=>{const g=FILT.find(x=>x[0]===k);return R.filter(r=>r.un&&g[2](r)).length};
  const empty=V.f==='rep'?'<div class="ntce"><span aria-hidden="true">💬</span><b>'+E(T('Yangi javob yoʻq'))+'</b><p>'+E(T('Murojaatingizga javob kelsa, shu yerda koʻrinadi.'))+'</p></div>'
    :'<div class="ntce"><span aria-hidden="true">🔕</span><b>'+E(T('Hozircha bildirishnoma yoʻq'))+'</b><p>'+E(T('Yangiliklar, eʼlonlar va muhim xabarlar shu yerda paydo boʻladi.'))+'</p></div>';
  sh.innerHTML='<div class="pkb ntcb"><div class="ntchd"><h4 id="ntcH" tabindex="-1">'+E(T('Bildirishnomalar'))+'</h4><button class="ib" type="button" id="ntcClose" aria-label="'+E(T('Yopish'))+'">✕</button></div>'+
    '<div class="ntcf" role="tablist" aria-label="'+E(T('Saralash'))+'">'+FILT.map(([k,t])=>{const c=k==='all'?0:cnt(k);return '<button type="button" role="tab" data-f="'+k+'" aria-selected="'+(k===V.f)+'">'+E(T(t))+(c?'<span class="ntcc">'+c+'</span>':'')+'</button>'}).join('')+'</div>'+
    '<div class="ntcbar"><span>'+(un?E(F('{n} ta oʻqilmagan',{n:un})):E(T('Hammasi oʻqilgan')))+'</span>'+(un?'<button class="lnk" type="button" id="ntcMark">'+E(T('Hammasini oʻqilgan deb belgilash'))+'</button>':'')+'</div>'+
    (failed&&!items.length&&V.f!=='rep'?'<p class="ntcoff">'+E(T('Internet yoʻq — yangi xabarlarni olib boʻlmadi.'))+'</p>':'')+
    '<div class="ntcl" id="ntcL" role="list">'+(L.length?L.map(itemHtml).join(''):empty)+
    (V.f==='rep'?'<div class="ntcsupb">'+(supN()?'':'<button class="tb" type="button" data-sup="my">'+E(T('Mening murojaatlarim'))+'</button>')+'<button class="tb" type="button" data-sup="new">'+E(T('Yangi murojaat'))+'</button></div>':'')+'</div></div>';
  $('ntcClose').onclick=close;
  sh.querySelectorAll('[data-f]').forEach(b=>b.onclick=()=>{V.f=b.dataset.f;render();const t=sh.querySelector('[data-f="'+V.f+'"]');if(t)t.focus()});
  if($('ntcMark'))$('ntcMark').onclick=markAll;
  sh.querySelectorAll('.ntci[data-k^="n:"] .ntcih').forEach(b=>b.onclick=()=>{const it=b.closest('.ntci'),k=it.dataset.k;if(V.exp.has(k))V.exp.delete(k);else V.exp.add(k);
    addRead([+k.slice(2)]);render();paint();const n=$('ntcS').querySelector('.ntci[data-k="'+k+'"] .ntcih');if(n)n.focus()});
  sh.querySelectorAll('[data-url]').forEach(b=>b.onclick=()=>{const u=b.dataset.url;if(nat('openUrl',u)===undefined&&typeof N.openUrl!=='function')safe(()=>window.open(u))});
  sh.querySelectorAll('[data-sup]').forEach(b=>b.onclick=()=>supGo(b.dataset.sup));
  sh.querySelectorAll('[data-app]').forEach(b=>b.onclick=()=>{const a=appItems().find(x=>x.key===b.dataset.app);const A=appRead();A.add(b.dataset.app);Ls('ntcAppRead',[...A].slice(-50));if(a)a.go();if(isOpen())render();paint()});
  try{i18Tree(sh)}catch(e){}}
function supGo(w){close();const o=O49();if(!o.supOpen)return;o.supOpen();if(w==='my')setTimeout(()=>{const t=document.querySelector('#supS [data-t="my"]');if(t)t.click()},60)}
function markSeen(){const mx=Math.max(seen(),0,...all().map(i=>i.id));if(mx>seen())Ls('ntcSeen',mx);nat('noticesSeen',mx);
  const A=appSeen();appItems().forEach(a=>A.add(a.key));Ls('ntcAppSeen',[...A].slice(-50));if(supN())Ls('ntcSupAck',supN());paint()}
function markAll(){addRead(all().map(i=>i.id));const A=appRead();appItems().forEach(a=>A.add(a.key));Ls('ntcAppRead',[...A].slice(-50));markSeen();render();paint();
  try{toast(T('Hammasi oʻqilgan deb belgilandi'))}catch(e){}const t=$('ntcS')&&$('ntcS').querySelector('[data-f="'+V.f+'"]');if(t)t.focus()}
function open(opt){opt=opt||{};const sh=ensure();V.f=opt.f||'all';V.exp=new Set();if(opt.id){V.exp.add('n:'+opt.id);addRead([opt.id])}
  render();requestAnimationFrame(()=>{sh.classList.add('on');setTimeout(()=>{const c=$('ntcH');if(c)try{c.focus({preventScroll:true})}catch(e){}},240)});markSeen();
  if(opt.id)setTimeout(()=>{const el=sh.querySelector('.ntci[data-k="n:'+opt.id+'"]');if(el)el.scrollIntoView({block:'center'})},280);
  Promise.resolve(fetchN(true)).then(()=>{if(!isOpen())return;if(opt.id&&!all().some(i=>i.id===opt.id))return;markSeen();render();
    if(opt.id){const el=sh.querySelector('.ntci[data-k="n:'+opt.id+'"]');if(el)el.scrollIntoView({block:'center'})}})}
function close(){const s=$('ntcS');if(s)s.classList.remove('on');const b=document.querySelector('section.on .ntcBell')||$('hubNtc');paint();if(b&&b.offsetParent)try{b.focus()}catch(e){}}
try{const _b=App2.back;App2.back=function(){if(isOpen()&&!document.querySelector('#askSheet.on')){close();return true}return _b.apply(this,arguments)}}catch(e){}
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&isOpen()&&!document.querySelector('#askSheet.on'))close()});

/* «Muhim» (alert) — oʻqilmagan boʻlsa bir marta oyna */
function alertPop(){if(window.feat&&!window.feat('news'))return;const R=readSet(),P=new Set(Lg('ntcPop',[])||[]);
  const a=all().filter(i=>i.kind==='alert'&&!R.has(i.id)&&!P.has(i.id)).sort((x,y)=>y.id-x.id)[0];if(!a)return;
  if(window.__askOpen||isOpen()||document.querySelector('#onb.on,.onb.on')){setTimeout(alertPop,20000);return}
  P.add(a.id);Ls('ntcPop',[...P].slice(-100));addRead([a.id]);paint();
  askSheet('⚠️ '+(pick(a.title)||T('Muhim')),pick(a.body),{ok:a.url?T('Batafsil'):T('Yaxshi'),cancel:T('Yopish')}).then(y=>{if(y&&a.url)nat('openUrl',a.url)})}

/* tizim xabaridan ochish: notices:<id> */
function fromScreen(s){s=String(s||'');if(s.indexOf('notices')!==0)return false;const id=parseInt(s.split(':')[1],10)||0;
  setTimeout(()=>open(id?{id}:{}),50);return true}
setTimeout(()=>{const A=window.App;if(!A)return;const o=A.onOpen;A.onOpen=function(sc){if(fromScreen(sc))return;return o&&o.apply(this,arguments)}},250);
setTimeout(()=>{const s=window.__st0;if(s&&String(s).indexOf('notices')===0){window.__st0='';setTimeout(()=>fromScreen(s),600)}},300);

/* native fon tekshiruvi: til va yoqilganlik */
const ntcOn=()=>Lg('ntcOn',true)!==false;
function config(){nat('noticesConfig',lang(),ntcOn())}
try{const _sul=setUiLang;setUiLang=function(){const r=_sul.apply(this,arguments);try{config();items.length&&paint();if(isOpen())render()}catch(e){}return r};if(window.__o8)window.__o8.setUiLang=setUiLang}catch(e){}
setTimeout(config,1200);
setTimeout(()=>{hookApi();fetchN(true)},5000);
document.addEventListener('visibilitychange',()=>{if(document.hidden)return;fetchN(false);permPaint();paint()});
setTimeout(bells,400);try{onBodyChange(()=>{if(!$('hubNtc')||!$('qdNtc')||!$('mainNtc')||$('pfBell'))bells()})}catch(e){}
setInterval(()=>{if(!document.hidden)paint()},60e3);

/* ======================= 4. Sozlamalar: bitta tartibli sahifa ======================= */
const GROUPS=[['acc','Hisob'],['pro','Ovoza Premium'],['look','Til va koʻrinish'],['voice','Ovoz va oʻqish'],['learn','Oʻrganish va diktovka'],['ntf','Bildirishnomalar'],
  ['snd','Tovushlar'],['priv','Maxfiylik va maʼlumotlar'],['help','Yordam'],['about','Ilova haqida'],['etc','Boshqa sozlamalar']];
function row(id,ic,title,sub,right,cls){return '<button type="button" class="row1'+(cls?' '+cls:'')+'" id="'+id+'"><span class="ri" aria-hidden="true">'+ic+'</span><b>'+E(T(title))+(sub?'<small>'+sub+'</small>':'')+'</b>'+(right==null?'<span class="chev" aria-hidden="true">›</span>':right)+'</button>'}
const tgl=(on)=>'<span class="tgl'+(on?' on':'')+'" aria-hidden="true"></span>';
function sw(el,on){if(!el)return;el.setAttribute('role','switch');el.setAttribute('aria-checked',String(!!on));const t=el.querySelector('.tgl');if(t)t.classList.toggle('on',!!on)}
const allowed=()=>{const v=nat('notifAllowed');return v===undefined?null:!!v};
function permHtml(){const a=allowed();if(a===null)return '';
  return '<div class="row1 stperm'+(a?' ok':'')+'" id="ntcPerm"><span class="ri" aria-hidden="true">'+(a?'✅':'⚠️')+'</span><b>'+E(T('Telefon ruxsati'))+'<small>'+
    E(T(a?'Bildirishnomalarga ruxsat berilgan':'Ruxsat yoʻq — eslatma va xabarlar telefonda koʻrinmaydi'))+'</small></b>'+(a?'':'<button type="button" class="tb sm pri" id="ntcPermBtn">'+E(T('Ruxsat berish'))+'</button>')+'</div>'}
function permPaint(){const r=$('ntcPerm');if(!r)return;r.outerHTML=permHtml();permBind();safe(()=>i18Tree($('ntcPerm')))}
function permAsk(){let rem=null;try{rem=LS.get('rem',null)}catch(e){}
  try{if(rem&&rem.on&&N.setReminder){N.setReminder(true,rem.h||20,rem.m||0);return}}catch(e){}
  /* eslatma oʻchiq: qayd eslatmasi mexanizmi orqali ruxsat soʻraladi va darhol bekor qilinadi (hech narsa rejalashtirilmaydi) */
  try{if(N.noteRemind){N.noteRemind('__perm65','Ovoza','',Date.now()+365*864e5);N.noteRemind('__perm65','','',0);return}}catch(e){}
  try{toast(T('Sozlamalar → Ilovalar → Ovoza → Bildirishnomalar'))}catch(e){}}
function permBind(){const b=$('ntcPermBtn');if(b)b.onclick=e=>{e.stopPropagation();permAsk();setTimeout(permPaint,1500)}}
setTimeout(()=>{const A=window.App;if(!A)return;const o=A.onNotifPerm;A.onNotifPerm=function(){const r=o&&o.apply(this,arguments);setTimeout(permPaint,50);return r}},250);
function organize(){const B=$('setBody');if(!B||B.querySelector(':scope>.stg'))return;
  const sec=id=>{const e=$(id);return e?e.closest('.sec'):null},rm=el=>{if(el)el.remove()};
  const G={};GROUPS.forEach(([k,t])=>{const g=document.createElement('div');g.className='grp stg';g.id='stg_'+k;g.dataset.g=k;g.innerHTML='<h4>'+E(T(t))+'</h4>';G[k]=g});
  const put=(k,...els)=>els.forEach(el=>{if(!el)return;if(el.classList&&el.classList.contains('sec')){el.classList.remove('acc','closed');const h=el.querySelector(':scope>h4');if(h)h.onclick=null}G[k].appendChild(el)});
  const blk=(cls,...els)=>{els=els.filter(Boolean);if(!els.length)return null;const d=document.createElement('div');d.className='stblk '+(cls||'');els.forEach(e=>d.appendChild(e));return d};
  const html=s=>{const d=document.createElement('div');d.innerHTML=s;return d.firstElementChild};
  const aboutOld=[...B.querySelectorAll(':scope>.sec')].find(s=>!s.id&&!s.querySelector('[id]'));
  /* Hisob */
  put('acc',$('accSec'),$('sgPf'));
  /* Premium */
  put('pro',$('proSec'));
  /* Til va koʻrinish */
  const th=$('sgTh'),fs=$('sgFs');
  put('look',$('sgLang'),$('modeSec'),blk('stlook',th&&th.previousElementSibling&&th.previousElementSibling.tagName==='H4'?th.previousElementSibling:null,th,$('sgAccH'),$('sgAcc'),fs&&fs.previousElementSibling&&fs.previousElementSibling.tagName==='H4'?fs.previousElementSibling:null,fs));
  /* Ovoz va oʻqish */
  put('voice',$('sgTts'),$('sgUzv'),sec('setRate'));
  /* Oʻrganish va diktovka */
  const dict=$('sgDict');let dictRows=null;if(dict){const h=dict.querySelector(':scope>h4');dictRows=blk('stsubg',...[...dict.children].filter(x=>x!==h));if(dictRows)dictRows.insertAdjacentHTML('afterbegin','<h5 class="stsub">'+E(T('Diktovka'))+'</h5>');dict.remove()}
  put('learn',$('sgLv'),sec('gTarget'),sec('setRet'),sec('setPos'),dictRows,$('pkSec52'),$('aiSec'),sec('rpExp'));
  /* Bildirishnomalar */
  rm($('sgNot'));
  G.ntf.insertAdjacentHTML('beforeend',row('ntcSw','📣','Yangiliklar va eʼlonlar',E(T('Muhim xabarlar telefonga ham keladi. 🔔 markazida har doim koʻrinadi.')),tgl(ntcOn()))+
    row('ntcOpen',ico('bell'),'Bildirishnomalar markazi',E(T('Eʼlonlar, murojaatlarga javoblar va yangilanishlar')),'<span class="val" id="ntcOpenV"></span><span class="chev" aria-hidden="true">›</span>'));
  put('ntf',sec('remOn'));G.ntf.insertAdjacentHTML('beforeend',permHtml());
  /* Tovushlar */
  put('snd',$('sndSec'),$('sgVib'));
  /* Maxfiylik va maʼlumotlar */
  G.priv.insertAdjacentHTML('beforeend',row('pingSw','📊','Anonim foydalanish statistikasi',E(T('Kuniga bir marta: versiya, til, oʻrnatish manbasi. Matn va shaxsiy maʼlumot yuborilmaydi.')),tgl(!Lg('pingOff',false))));
  put('priv',sec('bkNow'),$('syncSec'),$('sgSto'));
  G.priv.insertAdjacentHTML('beforeend',row('stPriv','🔒','Maxfiylik siyosati','')+row('stDel','🗑','Hisob va maʼlumotlarni oʻchirish',E(T('Hisob, profil va serverdagi maʼlumotlar')),null,'red'));
  /* Yordam */
  const help=$('sgHelp');if(help){const v=document.createElement('span');v.className='val';v.id='stHelpV';const ch=help.querySelector('.chev');ch?ch.before(v):help.appendChild(v)}
  put('help',help);G.help.insertAdjacentHTML('beforeend',row('stGuide','📖','Qoʻllanma',E(T('Ilovadan qanday foydalanish'))));put('help',$('sgDiag'));
  /* Ilova haqida */
  const ver=safe(()=>N.appVersion())||'';
  const ab=$('sgAb');if(ab){const t=ab.querySelector('b');if(t)t.innerHTML=E(T('Ovoza haqida'))+'<small>'+E(T('Foydalanish shartlari, litsenziyalar'))+'</small>'}
  put('about',ab);
  G.about.insertAdjacentHTML('beforeend',row('stNew','✨','Nima yangi?',E(T('Shu versiyadagi yangiliklar')))+row('stUpd','⬆️','Yangilanishni tekshirish',ver?'<span class="noi18n">'+E(F('Versiya {v}',{v:ver}))+'</span>':''));
  put('about',$('sgInv'));
  /* olib tashlanadi: Profil guruhidagi navigatsiya (Profilda bor), eski «Ilova haqida» matni, «Nima yangi?» kartasi, sarlavha */
  ['sgPfv','sgCrs','sgCert','sgSes','sgLb','sgAud','sgAct','nwSec'].forEach(id=>rm($(id)));rm(aboutOld);
  /* qolganlari: boʻsh guruhlar oʻchiriladi, nomaʼlum boʻlimlar — «Boshqa sozlamalar» */
  [...B.children].forEach(el=>{if(el.tagName==='H4'){el.remove();return}if(el.classList.contains('grp')&&!el.querySelector('.row1,.sec,input,button')){el.remove();return}
    if(el.classList.contains('grp')){const h=el.querySelector(':scope>h4');if(h)h.remove();[...el.children].forEach(c=>put('etc',c));el.remove();return}put('etc',el)});
  GROUPS.forEach(([k])=>{const g=G[k];if(g.children.length>1)B.appendChild(g)});
  bindSet();try{i18Tree(B)}catch(e){}paint()}
function bindSet(){
  const s=$('ntcSw');if(s){sw(s,ntcOn());s.onclick=()=>{const v=!ntcOn();Ls('ntcOn',v);sw(s,v);config();try{vib(10)}catch(e){}try{toast(T(v?'Yangiliklar telefonga keladi':'Yangiliklar faqat 🔔 markazida'))}catch(e){}if(v&&allowed()===false)permAsk()}}
  const p=$('pingSw');if(p){sw(p,!Lg('pingOff',false));p.onclick=()=>{const off=!Lg('pingOff',false);Ls('pingOff',off);sw(p,!off);try{vib(10)}catch(e){}}}
  if($('ntcOpen'))$('ntcOpen').onclick=()=>open();
  permBind();
  if($('stPriv'))$('stPriv').onclick=()=>{if(nat('openUrl','https://ovoza.cloud/privacy')===undefined&&typeof N.openUrl!=='function')safe(()=>window.open('https://ovoza.cloud/privacy'))};
  if($('stDel'))$('stDel').onclick=()=>{const a=safe(()=>O49().acct());if(a&&window.__o59)window.__o59.delAcct();else nat('openUrl','https://ovoza.cloud/delete-account')};
  if($('sgHelp'))$('sgHelp').onclick=()=>{const o=O49();if(o.supOpen)o.supOpen();else nat('openUrl','mailto:texnopharm@gmail.com?subject=Ovoza%20yordam')};
  if($('stGuide'))$('stGuide').onclick=()=>{try{window.__o50.helpOpen('set')}catch(e){}};
  if($('stNew'))$('stNew').onclick=()=>{try{window.__o44.newsShow(true)}catch(e){}};
  if($('stUpd'))$('stUpd').onclick=()=>{const o=O49();if(o.upd)o.upd(true)}}
try{const _sr=setRender;setRender=function(){const r=_sr.apply(this,arguments);try{organize()}catch(e){try{console.error('ext65 set',e)}catch(x){}}return r}}catch(e){}
/* Profil/qoʻllanma havolalari («Eslatmalar», «Bildirishnomalar») yangi guruhga olib boradi */
function setGo(k){try{setOpen()}catch(e){}setTimeout(()=>{const g=$('stg_'+k);if(g){g.scrollIntoView({block:'start'});g.classList.add('pfhl');setTimeout(()=>g.classList.remove('pfhl'),1600)}},140)}

/* ======================= 5. Profil: shaxs — bildirishnoma boshqaruvi yoʻq ======================= */
function pfFix(){const B=$('pfBody');if(!B)return;const pb=$('pfBell');if(pb)pb.remove();
  /* hisob holati */
  const h=B.querySelector('.pfh');if(h&&!$('pfAcc')){const a=safe(()=>O49().acct()),pro=safe(()=>window.__pro&&window.__pro.isPro&&window.__pro.isPro());
    h.insertAdjacentHTML('beforeend','<button type="button" class="pfacc'+(a?' on':'')+'" id="pfAcc">'+(a?'<span aria-hidden="true">✓</span> <span class="noi18n">'+E(a.email||'')+'</span>':E(T('Hisob ulanmagan')))+(pro?' · <b>★ Premium</b>':'')+'<span class="chev" aria-hidden="true">›</span></button>');
    $('pfAcc').onclick=()=>{try{scr('pf',false)}catch(e){}setGo('acc')}}
  /* «Sozlamalar» kartasi → «Sozlamalar va yordam»: takroriy tezkor havolalar oʻrniga bitta kirish */
  const q=B.querySelector('.pfq');if(q&&!$('pfAllSet')){const t=q.querySelector('h3');if(t)t.textContent=T('Sozlamalar va yordam');
    ['lang','theme','voice','rem','priv'].forEach(k=>{const r=q.querySelector('[data-q="'+k+'"]');if(r)r.remove()});
    const first=q.querySelector('.pfqr');const html='<button type="button" class="pfqr" id="pfAllSet" data-q="set"><span aria-hidden="true">⚙️</span><b>'+E(T('Barcha sozlamalar'))+'<small class="pfsub">'+E(T('Til, koʻrinish, ovoz, bildirishnomalar'))+'</small></b>'+ico('next')+'</button>';
    if(first)first.insertAdjacentHTML('beforebegin',html);else q.insertAdjacentHTML('beforeend',html);
    $('pfAllSet').onclick=e=>{e.stopPropagation();try{scr('pf',false)}catch(x){}try{setOpen()}catch(x){}}}
  /* faollik va yutuqlar: avval faqat Sozlamalarda boʻlgan Sessiyalar va Liderbord */
  if(!$('pfAct65')){const ref=q||null,o=window.__o12||{};
    const html='<div class="card2 pfq" id="pfAct65"><h3>'+E(T('Faollik va yutuqlar'))+'</h3>'+
      '<button type="button" class="pfqr" id="pfSes"><span aria-hidden="true">🗓</span><b>'+E(T('Sessiyalar'))+'<small class="pfsub">'+E(T('Kunlik oʻquv jurnali'))+'</small></b>'+ico('next')+'</button>'+
      '<button type="button" class="pfqr" id="pfLb"><span aria-hidden="true">🏆</span><b>'+E(T('Liderbord'))+'<small class="pfsub">'+E(T('Shaxsiy rekordlar'))+'</small></b>'+ico('next')+'</button>'+
      '<button type="button" class="pfqr" id="pfRes"><span aria-hidden="true">📈</span><b>'+E(T('Natijalar va maqsadlar'))+'<small class="pfsub">'+E(T('Haftalik faollik, maqsad va natijalar'))+'</small></b>'+ico('next')+'</button></div>';
    if(ref)ref.insertAdjacentHTML('beforebegin',html);else B.insertAdjacentHTML('beforeend',html);
    $('pfSes').onclick=()=>{try{(o.sesOpen||sesOpen)()}catch(e){}};$('pfLb').onclick=()=>{try{(o.lbOpen||lbOpen)()}catch(e){}};
    $('pfRes').onclick=()=>{try{window.__o63.open('trk')}catch(e){try{trkOpen()}catch(x){}}}}
  try{i18Tree(B)}catch(e){}}
try{const _pr=pfRender;pfRender=function(){const r=_pr.apply(this,arguments);try{pfFix()}catch(e){try{console.error('ext65 pf',e)}catch(x){}}return r}}catch(e){}

/* ======================= 6. Tarjimalar ======================= */
const TR={'Bildirishnomalar':['Уведомления','Notifications'],'Bildirishnomalar: {n} ta yangi':['Уведомления: новых — {n}','Notifications: {n} new'],
 'Hammasi':['Все','All'],'Eʼlonlar':['Объявления','Announcements'],'Javoblar':['Ответы','Replies'],'Ilova':['Приложение','App'],'Saralash':['Фильтр','Filter'],
 'Yangilik':['Новость','News'],'Yangilanish':['Обновление','Update'],'Maslahat':['Совет','Tip'],'Muhim':['Важно','Important'],'Qadalgan':['Закреплено','Pinned'],'Javob':['Ответ','Reply'],
 'Oʻqilmagan':['Не прочитано','Unread'],'{n} ta oʻqilmagan':['Непрочитанных: {n}','{n} unread'],'Hammasi oʻqilgan':['Всё прочитано','All caught up'],
 'Hammasini oʻqilgan deb belgilash':['Прочитать всё','Mark all as read'],'Hammasi oʻqilgan deb belgilandi':['Всё отмечено как прочитанное','All marked as read'],
 'Hozircha bildirishnoma yoʻq':['Пока нет уведомлений','No notifications yet'],'Yangiliklar, eʼlonlar va muhim xabarlar shu yerda paydo boʻladi.':['Здесь появятся новости, объявления и важные сообщения.','News, announcements and important messages will appear here.'],
 'Yangi javob yoʻq':['Новых ответов нет','No new replies'],'Murojaatingizga javob kelsa, shu yerda koʻrinadi.':['Когда на ваше обращение ответят, это появится здесь.','When your request gets a reply, it will appear here.'],
 'Javob berilgan murojaatlar: {n}':['Обращений с ответом: {n}','Requests with a reply: {n}'],'Internet yoʻq — yangi xabarlarni olib boʻlmadi.':['Нет интернета — не удалось получить новые сообщения.','No internet — could not load new messages.'],
 'Hozirgina':['Только что','Just now'],'{n} daqiqa oldin':['{n} {n:минуту|минуты|минут} назад','{n} {n:minute|minutes} ago'],'{n} soat oldin':['{n} {n:час|часа|часов} назад','{n} {n:hour|hours} ago'],
 'Kecha':['Вчера','Yesterday'],'{n} kun oldin':['{n} {n:день|дня|дней} назад','{n} {n:day|days} ago'],
 'Oʻzbekcha ovozning yangi versiyasi':['Новая версия узбекского голоса','New version of the Uzbek voice'],'Oflayn ovoz yaxshilandi. Yuklab olish hajmi: {n} MB.':['Офлайн-голос улучшен. Размер загрузки: {n} МБ.','The offline voice has been improved. Download size: {n} MB.'],
 'Til va koʻrinish':['Язык и оформление','Language and appearance'],'Ovoz va oʻqish':['Голос и чтение','Voice and reading'],'Oʻrganish va diktovka':['Обучение и диктовка','Learning and dictation'],
 'Maxfiylik va maʼlumotlar':['Конфиденциальность и данные','Privacy and data'],'Yordam':['Помощь','Help'],'Ilova haqida':['О приложении','About the app'],'Boshqa sozlamalar':['Другие настройки','Other settings'],
 'Ovoza Premium':['Ovoza Premium','Ovoza Premium'],'Diktovka':['Диктовка','Dictation'],
 'Yangiliklar va eʼlonlar':['Новости и объявления','News and announcements'],'Muhim xabarlar telefonga ham keladi. 🔔 markazida har doim koʻrinadi.':['Важные сообщения приходят и на телефон. В центре 🔔 они видны всегда.','Important messages also arrive on your phone. They are always in the 🔔 centre.'],
 'Bildirishnomalar markazi':['Центр уведомлений','Notification centre'],'Eʼlonlar, murojaatlarga javoblar va yangilanishlar':['Объявления, ответы на обращения и обновления','Announcements, replies to your requests and updates'],
 'Yangiliklar telefonga keladi':['Новости будут приходить на телефон','News will arrive on your phone'],'Yangiliklar faqat 🔔 markazida':['Новости — только в центре 🔔','News only in the 🔔 centre'],
 'Telefon ruxsati':['Разрешение телефона','Phone permission'],'Bildirishnomalarga ruxsat berilgan':['Уведомления разрешены','Notifications are allowed'],
 'Ruxsat yoʻq — eslatma va xabarlar telefonda koʻrinmaydi':['Нет разрешения — напоминания и сообщения не будут показаны на телефоне','Not allowed — reminders and messages will not show on your phone'],
 'Ruxsat berish':['Разрешить','Allow'],'Sozlamalar → Ilovalar → Ovoza → Bildirishnomalar':['Настройки → Приложения → Ovoza → Уведомления','Settings → Apps → Ovoza → Notifications'],
 'Anonim foydalanish statistikasi':['Анонимная статистика использования','Anonymous usage statistics'],
 'Kuniga bir marta: versiya, til, oʻrnatish manbasi. Matn va shaxsiy maʼlumot yuborilmaydi.':['Раз в день: версия, язык, источник установки. Тексты и личные данные не отправляются.','Once a day: version, language, install source. No texts or personal data are sent.'],
 'Maxfiylik siyosati':['Политика конфиденциальности','Privacy policy'],'Hisob va maʼlumotlarni oʻchirish':['Удаление аккаунта и данных','Delete account and data'],'Hisob, profil va serverdagi maʼlumotlar':['Аккаунт, профиль и данные на сервере','Account, profile and server data'],
 'Qoʻllanma':['Руководство','Guide'],'Ilovadan qanday foydalanish':['Как пользоваться приложением','How to use the app'],'Nima yangi?':['Что нового?','What’s new?'],'Shu versiyadagi yangiliklar':['Новое в этой версии','New in this version'],
 'Yangilanishni tekshirish':['Проверить обновления','Check for updates'],'Versiya {v}':['Версия {v}','Version {v}'],
 'Ovoza haqida':['Об Ovoza','About Ovoza'],'Foydalanish shartlari, litsenziyalar':['Условия использования, лицензии','Terms of use, licences'],
 'Sozlamalar va yordam':['Настройки и помощь','Settings and help'],'Barcha sozlamalar':['Все настройки','All settings'],'Til, koʻrinish, ovoz, bildirishnomalar':['Язык, оформление, голос, уведомления','Language, appearance, voice, notifications'],
 'Faollik va yutuqlar':['Активность и достижения','Activity and achievements'],'Sessiyalar':['Сессии','Sessions'],'Kunlik oʻquv jurnali':['Дневник занятий по дням','Daily study log'],'Liderbord':['Таблица рекордов','Leaderboard'],
 'Haftalik faollik, maqsad va natijalar':['Активность за неделю, цели и результаты','Weekly activity, goals and results'],'Shaxsiy rekordlar':['Личные рекорды','Personal records'],'Natijalar va maqsadlar':['Результаты и цели','Results and goals'],'Hisob ulanmagan':['Аккаунт не подключён','No account connected'],
 'Batafsil':['Подробнее','Details'],'Yaxshi':['Хорошо','OK'],'Yopish':['Закрыть','Close'],'Yangilash':['Обновить','Update'],'Ilovani yangilang':['Обновите приложение','Please update the app'],
 'Mening murojaatlarim':['Мои обращения','My requests'],'Yangi murojaat':['Новое обращение','New request'],'Murojaatingizga javob keldi':['Пришёл ответ на ваше обращение','You have a reply to your request']};
try{for(const k in TR)if(!I18.map.has(k))I18.map.set(k,TR[k])}catch(e){}
window.__o65={_set:l=>{items=(l||[]).map(norm).filter(Boolean);paint();if(isOpen())render()},open,close,fetch:fetchN,badge:badgeN,unread:unreadN,items:()=>all(),markAll,markSeen,alertPop,organize,setSup,setGo,fromScreen,config,rows,state:()=>({f:V.f,exp:[...V.exp],seen:seen()})};
})();
