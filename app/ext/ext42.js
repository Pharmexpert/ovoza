/* ===================== v8.7 · ext42: zaxirada Qaydlar, qayd shablonlari, eslatmalar, farmakopeya rejimi ===================== */
(function(){
const T=s=>{try{return t18(s)}catch(e){return s}};
const Q=()=>window.__o37;
/* ---------- 1. Zaxira va sinxron: Qaydlar (matn, rasm, qoʻlyozma) va kitobdagi qoʻlyozma ham ---------- */
function qdPack(){const o={index:null,bodies:{},ink:{}};try{o.index=JSON.parse(N.load('qd_index.json')||'null')}catch(e){}
  if(o.index&&o.index.notes){const R=new Set();o.index.notes.forEach(n=>{const b=N.load('qd_n_'+n.id+'.json');if(b){o.bodies[n.id]=b;Q().mRefs(b).forEach(h=>R.add(h))}if(n.thumb&&n.thumb.startsWith('qdm:'))R.add(n.thumb.slice(4))});
    o.media={};R.forEach(h=>{const d=Q().mGet(h);if(d)o.media[h]=d})}
  try{Object.keys((window.__o34&&window.__o34.BOOKS())||{}).forEach(id=>{const v=N.load('ink_'+id+'.json');if(v&&v.length>2)o.ink[id]=v})}catch(e){}
  return o.index?o:null}
/* ikki qurilma: har bir qayd alohida birlashtiriladi — yangirogʻi qoladi, faqat bir tomonda borlari saqlanadi, oʻchirilganlar (gone) qaytmaydi */
function qdMerge(R){let L=null;try{L=JSON.parse(N.load('qd_index.json')||'null')}catch(e){}
  if(!L||!L.notes){N.save('qd_index.json',JSON.stringify(R.index));for(const h in (R.media||{}))N.save('qdm_'+h+'.txt',R.media[h]);for(const id in R.bodies)N.save('qd_n_'+id+'.json',R.bodies[id]);return {added:R.index.notes.length,upd:0,kept:0}}
  const ri=R.index,gone=Object.assign({},ri.gone||{},L.gone||{});for(const id in (ri.gone||{}))gone[id]=Math.max(ri.gone[id],(L.gone||{})[id]||0);
  const lm=new Map(L.notes.map(n=>[n.id,n])),out=[],st={added:0,upd:0,kept:0};
  const take=n=>{const b=R.bodies[n.id];if(b!=null)N.save('qd_n_'+n.id+'.json',b);Q().mRefs(b||'').forEach(h=>{if(R.media&&R.media[h])N.save('qdm_'+h+'.txt',R.media[h])});if(n.thumb&&n.thumb.startsWith('qdm:')){const h=n.thumb.slice(4);if(R.media&&R.media[h])N.save('qdm_'+h+'.txt',R.media[h])}};
  (ri.notes||[]).forEach(rn=>{if(gone[rn.id]&&gone[rn.id]>=(rn.updated||0)){return}const ln=lm.get(rn.id);
    if(!ln){take(rn);out.push(rn);st.added++}else{lm.delete(rn.id);if((rn.updated||0)>(ln.updated||0)){take(rn);out.push(rn);st.upd++}else{out.push(ln);st.kept++}}});
  lm.forEach(ln=>{if(!(gone[ln.id]&&gone[ln.id]>=(ln.updated||0))){out.push(ln);st.kept++}else{try{N.save('qd_n_'+ln.id+'.json','')}catch(e){}}});
  out.sort((a,b)=>(b.updated||0)-(a.updated||0));
  const fm=new Map((L.folders||[]).map(f=>[f.id,f]));(ri.folders||[]).forEach(f=>{if(!fm.has(f.id))fm.set(f.id,f)});
  const M=Object.assign({},L,{notes:out,folders:[...fm.values()],gone});if(!M.lock&&ri.lock)M.lock=ri.lock;
  N.save('qd_index.json',JSON.stringify(M));try{Q().load();Q().render&&$('qd')&&$('qd').classList.contains('on')&&Q().render()}catch(e){}
  if(st.added||st.upd)setTimeout(()=>toast(T('Qaydlar birlashtirildi')+': +'+st.added+' · ↻'+st.upd),600);return st}
try{const _bd=bkData;bkData=function(){const s=_bd.apply(this,arguments);try{const p=qdPack();if(!p)return s;const ps=JSON.stringify(p);
    if(!window.__bkFull&&ps.length>1500000)return s;/* kunlik ichki nusxalar uchun juda katta boʻlsa — faqat qoʻlda eksport va sinxronda */
    const o=JSON.parse(s);o.qd=p;return JSON.stringify(o)}catch(e){return s}}}catch(e){}
try{const _ba=bkApply;bkApply=function(txt){let o=null;try{o=JSON.parse(txt)}catch(e){}const before=N.load('snap_before_restore.json');const r=_ba.apply(this,arguments);
    try{if(o&&o.qd&&o.qd.index&&N.load('snap_before_restore.json')!==before){qdMerge(o.qd);for(const id in (o.qd.ink||{}))N.save('ink_'+id+'.json',o.qd.ink[id])}}catch(e){}return r}}catch(e){}
/* ---------- 2. Qayd shablonlari ---------- */
const today=()=>new Date().toLocaleDateString();
const TPL=[
 ['meet','🗓️','Majlis bayoni',()=>'<h2>'+T('Majlis bayoni')+'</h2><p><b>'+T('Sana')+':</b> '+today()+' · <b>'+T('Joy')+':</b> </p><p><b>'+T('Ishtirokchilar')+':</b> </p><h3>'+T('Kun tartibi')+'</h3><ol><li><br></li></ol><h3>'+T('Muhokama')+'</h3><p><br></p><h3>'+T('Qarorlar')+'</h3><ul><li><br></li></ul><h3>'+T('Topshiriqlar')+'</h3><ul class="qchk"><li>'+T('Kim — nima — qachongacha')+'</li></ul>'],
 ['day','☀️','Kunlik reja',()=>'<h2>'+T('Kunlik reja')+' · '+today()+'</h2><h3>'+T('Eng muhim 3 ta ish')+'</h3><ul class="qchk"><li><br></li><li><br></li><li><br></li></ul><h3>'+T('Uchrashuv va qoʻngʻiroqlar')+'</h3><ul><li><br></li></ul><h3>'+T('Oʻqish / IELTS')+'</h3><ul class="qchk"><li>'+T('20 ta yangi soʻz')+'</li><li>'+T('1 ta reading matni')+'</li></ul><h3>'+T('Kun yakuni')+'</h3><p><br></p>'],
 ['ielts','✍️','IELTS writing tahlili',()=>'<h2>IELTS Writing · '+today()+'</h2><p><b>Task:</b> 1 / 2 · <b>'+T('Mavzu')+':</b> </p><h3>'+T('Mening matnim')+'</h3><p><br></p><h3>'+T('Baholash (0–9)')+'</h3><table class="qtbl"><tbody><tr><th>Task Response</th><th>Coherence & Cohesion</th><th>Lexical Resource</th><th>Grammar</th></tr><tr><td><br></td><td><br></td><td><br></td><td><br></td></tr></tbody></table><h3>'+T('Xatolar va tuzatishlar')+'</h3><ul class="qchk"><li><br></li></ul><h3>'+T('Yangi iboralar')+'</h3><ul><li><br></li></ul>'],
 ['mono','⚕️','Monografiya tahriri varagʻi',()=>'<h2>'+T('Monografiya tahriri')+'</h2><p><b>'+T('Monografiya')+':</b> · <b>'+T('Manba')+':</b> Ph. Eur. / USP / EAEU · <b>'+T('Sana')+':</b> '+today()+'</p><h3>'+T('Tekshiruv roʻyxati')+'</h3><ul class="qchk"><li>'+T('Tuzilma va boʻlimlar tartibi')+'</li><li>'+T('Nomlanish (INN, IUPAC, CAS)')+'</li><li>'+T('Reaktivlar (R) kursivda')+'</li><li>'+T('Birliklar va raqamlar (SI)')+'</li><li>'+T('Havolalar mundarija boʻyicha')+'</li><li>'+T('Kelishilgan terminlar')+'</li><li>'+T('Tarjima toʻliqligi (tushib qolgan/ortiqcha)')+'</li></ul><h3>'+T('Kamchiliklar')+'</h3><table class="qtbl"><tbody><tr><th>№</th><th>'+T('Boʻlim')+'</th><th>'+T('Kamchilik')+'</th><th>'+T('Tuzatish')+'</th></tr><tr><td>1</td><td><br></td><td><br></td><td><br></td></tr></tbody></table><h3>'+T('Xulosa')+'</h3><p><br></p>'],
 ['book','📖','Kitob konspekti',()=>'<h2>'+T('Kitob konspekti')+'</h2><p><b>'+T('Kitob')+':</b> · <b>'+T('Muallif')+':</b> </p><h3>'+T('Asosiy gʻoya')+'</h3><p><br></p><h3>'+T('Boblar boʻyicha')+'</h3><ul><li><br></li></ul><h3>'+T('Iqtiboslar')+'</h3><blockquote class="qq"><br></blockquote><h3>'+T('Amaliy xulosalar')+'</h3><ul class="qchk"><li><br></li></ul>'],
 ['todo','☑️','Vazifalar roʻyxati',()=>'<h2>'+T('Vazifalar')+'</h2><ul class="qchk"><li><br></li><li><br></li><li><br></li></ul>']];
function tplSheet(){pickSheet(T('Shablondan yaratish'),[['blank','📝 '+T('Boʻsh qayd')],...TPL.map(t=>[t[0],t[1]+' '+T(t[2])])],null,k=>{if(k==='blank'){Q().edit(null);return}const t=TPL.find(x=>x[0]===k);Q().edit(null,{title:T(t[2])+' · '+today(),html:t[3]()})})}
function hookFab(){const f=$('qdNew');if(!f||f.dataset.tpl)return;f.dataset.tpl=1;let tm=0,lp=false;
  f.addEventListener('touchstart',()=>{lp=false;tm=setTimeout(()=>{lp=true;vib&&vib(15);tplSheet()},480)},{passive:true});['touchend','touchmove','touchcancel'].forEach(e=>f.addEventListener(e,()=>clearTimeout(tm)));
  f.addEventListener('click',e=>{if(lp){e.stopImmediatePropagation();e.preventDefault();lp=false}},true);f.addEventListener('contextmenu',e=>{e.preventDefault();tplSheet()});
  const h=$('qdMore');if(h&&!h.dataset.tpl){h.dataset.tpl=1;h.addEventListener('click',()=>setTimeout(()=>{const P=$('pkSheet');if(!P||!P.classList.contains('on')||P.querySelector('[data-k="tpl"]'))return;
    const first=P.querySelector('[data-k]');if(!first)return;const b=first.cloneNode(true);b.dataset.k='tpl';b.innerHTML='<b>📋 '+T('Shablondan yaratish')+'</b>';first.before(b);b.onclick=e=>{e.stopPropagation();P.classList.remove('on');tplSheet()}},60))}}
/* ---------- 3. Qayd eslatmasi ---------- */
function rems(){try{return JSON.parse(N.noteReminders?N.noteReminders():'{}')}catch(e){return {}}}
function remindSheet(n){if(!N.noteRemind){toast(T('Ilovaning yangi versiyasi kerak'));return}const r=rems()[n.id],d=new Date();
  const at=(h,m,add)=>{const x=new Date();x.setDate(x.getDate()+(add||0));x.setHours(h,m,0,0);return x.getTime()};
  const opts=[['h1','⏱️ '+T('1 soatdan keyin'),''],['eve','🌆 '+T('Bugun 20:00'),''],['tm9','🌅 '+T('Ertaga 09:00'),''],['wk','📅 '+T('Bir haftadan keyin, 09:00'),''],['pick','🕓 '+T('Sana va vaqtni tanlash'),'']];
  if(r)opts.unshift(['off','🔕 '+T('Eslatmani bekor qilish'),new Date(r.t).toLocaleString()]);
  pickSheet(T('Eslatma'),opts,null,k=>{if(k==='off'){N.noteRemind(n.id,'','',0);n.rem=0;Q().DB&&saveIdx();toast(T('Eslatma bekor qilindi'));return}
    if(k==='pick'){pickWhen().then(t=>t&&set(t));return}
    set(k==='h1'?Date.now()+3600e3:k==='eve'?(d.getHours()>=20?at(20,0,1):at(20,0)):k==='tm9'?at(9,0,1):at(9,0,7))});
  function set(t){if(t<Date.now()+30e3){toast(T('Vaqt oʻtib ketgan'));return}const body=(n.prev||'').slice(0,160);N.noteRemind(n.id,'🔔 '+(n.title||T('Qayd')),body,t);n.rem=t;saveIdx();toast(T('Eslatma qoʻyildi')+': '+new Date(t).toLocaleString())}}
function saveIdx(){try{const db=Q().DB();N.save('qd_index.json',JSON.stringify(db))}catch(e){}}
function pickWhen(){return new Promise(res=>{let s=$('qdWhen');if(!s){s=document.createElement('div');s.id='qdWhen';s.className='pksh';document.body.appendChild(s)}
  const d=new Date(Date.now()+3600e3),v=new Date(d-d.getTimezoneOffset()*6e4).toISOString().slice(0,16);
  s.innerHTML='<div class="pkb"><h4>'+T('Sana va vaqt')+'</h4><input type="datetime-local" id="qdWhenI" value="'+v+'" style="width:100%;font-size:18px;padding:10px"><div class="rowb" style="margin-top:12px"><button class="tb grow" id="qdWhenN">'+T('Bekor qilish')+'</button><button class="tb pri grow" id="qdWhenY">'+T('Saqlash')+'</button></div></div>';
  const done=t=>{s.classList.remove('on');res(t)};$('qdWhenN').onclick=()=>done(null);$('qdWhenY').onclick=()=>{const t=new Date($('qdWhenI').value).getTime();done(isNaN(t)?null:t)};s.onclick=e=>{if(e.target===s)done(null)};
  requestAnimationFrame(()=>s.classList.add('on'))})}
/* muharrir ⋮ menyusiga «Eslatma» va «Farmakopeya tekshiruvi» qoʻshish */
function hookMore(){const m=$('qeMore');if(!m||m.dataset.x42)return;m.dataset.x42=1;m.addEventListener('click',()=>setTimeout(()=>{const P=$('pkSheet'),E=Q().E();if(!P||!P.classList.contains('on')||!E||P.querySelector('[data-k="rem"]'))return;
  const first=P.querySelector('[data-k]');if(!first)return;const r=rems()[E.n.id];
  const mk=(k,html,fn)=>{const b=first.cloneNode(true);b.dataset.k=k;b.innerHTML=html;first.before(b);b.onclick=e=>{e.stopPropagation();P.classList.remove('on');fn()}};
  mk('rem','<b>🔔 '+T('Eslatma')+'</b>'+(r?'<small> · '+new Date(r.t).toLocaleString()+'</small>':''),()=>remindSheet(E.n));
  mk('pharm','<b>⚕️ '+T('Farmakopeya matnini tekshirish')+'</b>',()=>pharmCheck())},60))}
/* ---------- 4. Farmakopeya rejimi ---------- */
const PH_LEX=['# Farmakopeya terminlari (oʻqilishi)','Ph. Eur. = Yevropa farmakopeyasi','Ph.Eur. = Yevropa farmakopeyasi','USP = AQSH farmakopeyasi','USP–NF = AQSH farmakopeyasi va Milliy formulyar','Ph. Int. = Xalqaro farmakopeya','BP = Britaniya farmakopeyasi','JP = Yaponiya farmakopeyasi','EAEU = Yevroosiyo iqtisodiy ittifoqi','YeOII = Yevroosiyo iqtisodiy ittifoqi',
 'DF = Davlat farmakopeyasi','EDQM = i di kyu em','WHO = Jahon sogʻliqni saqlash tashkiloti','ICH = ay si eych','GMP = jey em pi','GLP = jey el pi','GDP = jey di pi','INN = xalqaro patentlanmagan nom','CAS = kas','IUPAC = yupak','HPLC = yuqori samarali suyuqlik xromatografiyasi','UPLC = ultra samarali suyuqlik xromatografiyasi',
 'GC = gaz xromatografiyasi','TLC = yupqa qatlamli xromatografiya','UV = ultrabinafsha','IR = infraqizil','NMR = yadro magnit rezonansi','MS = mass-spektrometriya','LC-MS = suyuqlik xromatografiyasi mass-spektrometriya','RSD = nisbiy standart ogʻish','SD = standart ogʻish','LOD = aniqlash chegarasi','LOQ = miqdoriy aniqlash chegarasi',
 'API = faol farmatsevtik substansiya','CRS = kimyoviy standart namuna','BRP = biologik standart namuna','RS = standart namuna','EP = Yevropa farmakopeyasi','IU = xalqaro birlik','q.s. = yetarli miqdorda','ad = gacha','w/w = massa massaga','w/v = massa hajmga','v/v = hajm hajmga','ppm = million ulush','rpm = aylanish minutiga','R1 = er bir','R2 = er ikki'].join('\n');
function addPharmLex(){let cur='';try{cur=N.uzLexGet?N.uzLexGet():''}catch(e){}const have=new Set(cur.split('\n').map(l=>l.split('=')[0].trim().toLowerCase()));
  const add=PH_LEX.split('\n').filter(l=>l.startsWith('#')?!cur.includes(l):!have.has(l.split('=')[0].trim().toLowerCase()));if(!add.length){toast(T('Farmakopeya terminlari allaqachon qoʻshilgan'));return}
  const v=(cur.trim()+'\n'+add.join('\n')).trim();try{N.uzLexSet(v);localStorage.setItem('uzLex',v)}catch(e){}toast(add.filter(l=>!l.startsWith('#')).length+' '+T('ta farmakopeya termini talaffuz lugʻatiga qoʻshildi'))}
/* offlayn tekshiruv: gomogliflar, birliklar, boʻshliqlar, oʻnli ajratkich, qavslar, takroriy soʻzlar */
const LAT2CYR={a:'а',c:'с',e:'е',o:'о',p:'р',x:'х',y:'у',A:'А',B:'В',C:'С',E:'Е',H:'Н',K:'К',M:'М',O:'О',P:'Р',T:'Т',X:'Х'};const CYR2LAT={};for(const k in LAT2CYR)CYR2LAT[LAT2CYR[k]]=k;
function pharmIssues(t){const I=[];const add=(type,m,fix)=>I.push({type,m,fix});
  const seen=new Set();t.split(/\n+/).forEach(par=>{const DOM=(par.match(/\p{Script=Cyrillic}/gu)||[]).length>=(par.match(/[A-Za-z]/g)||[]).length?'c':'l';
  (par.split(/[\s,.;:()«»"“”\[\]\/]+/)).forEach(w=>{if(!w||seen.has(w))return;const cy=(w.match(/\p{Script=Cyrillic}/gu)||[]).length,la=(w.match(/[A-Za-z]/g)||[]).length;if(!cy||!la)return;seen.add(w);
    const mn=Math.min(cy,la),mx=Math.max(cy,la),safe=mn<=2&&(mx>=3*mn||mx+mn<=3)&&!/[-–]/.test(w);if(cy>la||(cy===la&&DOM==='c')){const f=w.replace(/[A-Za-z]/g,c=>LAT2CYR[c]||c);if(f!==w)add(T('Gomoglif (lotin harfi kirill soʻzida)'),w,safe?[w,f]:null)}else{const f=w.replace(/\p{Script=Cyrillic}/gu,c=>CYR2LAT[c]||c);if(f!==w)add(T('Gomoglif (kirill harfi lotin soʻzida)'),w,safe?[w,f]:null)}})});
  (t.match(/\d(?:mg|g|kg|ml|mL|l|L|µg|mcg|mm|cm|nm|µm|°C|mol|mmol|IU|МЕ|мг|г|мл|л|мкг|мм|нм)\b/g)||[]).forEach(m=>add(T('Son va birlik orasida boʻshliq yoʻq'),m,[m,m.replace(/^(\d)/,'$1 ')]));
  (t.match(/[ ]{2,}/g)||[]).length&&add(T('Ortiqcha boʻshliqlar'),'␣␣',[/[ ]{2,}/g,' ']);
  (t.match(/ [,.;:)]/g)||[]).length&&add(T('Tinish belgisidan oldin boʻshliq'),' ,',[/ +([,.;:)])/g,'$1']);
  const dc=(t.match(/\d,\d/g)||[]).length,dp=(t.match(/\d\.\d/g)||[]).length;if(dc&&dp)add(T('Oʻnli ajratkich aralash (vergul va nuqta)'),dc+' «,» · '+dp+' «.»',null);
  const ob=(t.match(/\(/g)||[]).length,cb=(t.match(/\)/g)||[]).length;if(ob!==cb)add(T('Qavslar juft emas'),'( '+ob+' · ) '+cb,null);
  (t.match(/(?<!\p{L})(\p{L}{2,})\s+\1(?!\p{L})/giu)||[]).forEach(m=>add(T('Takroriy soʻz'),m,null));
  (t.match(/[oOgG][‘’`´'ʼ](?=\p{L})/gu)||[]).length&&add(T('Oʻ/gʻ apostrofi notoʻgʻri belgi bilan'),'o\' → oʻ',[/([oOgG])[‘’`´'ʼ](?=\p{L})/gu,'$1ʻ']);
  (t.match(/\b\d+\s?-\s?\d+\s?(?:°C|%|mg|ml|мг|мл)/g)||[]).forEach(m=>add(T('Oraliqda chiziqcha oʻrniga «–» (en dash) tavsiya etiladi'),m,[m,m.replace(/\s?-\s?/,'–')]));
  return I}
function pharmCheck(){const b=$('qeB');if(!b)return;const txt=b.innerText;const I=pharmIssues(txt);
  if(!I.length){toast('✅ '+T('Kamchilik topilmadi'));return}
  const grp={};I.forEach(x=>{(grp[x.type]=grp[x.type]||[]).push(x)});const fixable=I.filter(x=>x.fix).length;
  Q().addHtml('<div class="qtr qph"><b>⚕️ '+T('Farmakopeya matni tekshiruvi')+': '+I.length+'</b><ul>'+Object.entries(grp).map(([k,a])=>'<li><b>'+esc(k)+'</b> ('+a.length+'): '+a.slice(0,6).map(x=>'<code>'+esc(String(x.m))+'</code>').join(', ')+(a.length>6?' …':'')+'</li>').join('')+'</ul></div>',true);
  if(fixable)toast(fixable+' '+T('ta kamchilikni avtomatik tuzatish mumkin'),T('Tuzatish'),()=>{const w=document.createTreeWalker(b,NodeFilter.SHOW_TEXT,{acceptNode:n=>n.parentElement.closest('.qph,[contenteditable="false"]')?NodeFilter.FILTER_REJECT:NodeFilter.FILTER_ACCEPT});let n,c=0;
    while((n=w.nextNode())){let v=n.nodeValue;I.forEach(x=>{if(!x.fix)return;const [a,r]=x.fix;v=typeof a==='string'?v.split(a).join(r):v.replace(a,r)});if(v!==n.nodeValue){n.nodeValue=v;c++}}Q().dirty();toast(T('Tuzatildi')+': '+c)})}
/* talaffuz lugʻati oynasiga «Farmakopeya terminlari» tugmasi */
try{const _ps=pickSheet;pickSheet=function(ttl,items,cur,cb){if(ttl==='Oʻzbekcha ovoz (oflayn)'&&Array.isArray(items)&&!items.some(x=>x[0]==='phl')){items=items.slice();const i=items.findIndex(x=>x[0]==='lexd'),j=items.findIndex(x=>x[0]==='test');items.splice(i>=0?i+1:j>=0?j:items.length,0,['phl','⚕️ '+T('Farmakopeya terminlari toʻplami'),T('Ph. Eur., USP, HPLC, LOD… — toʻgʻri oʻqilishi uchun lugʻatga qoʻshish')]);
    const c0=cb;cb=k=>{if(k==='phl'){addPharmLex();return}return c0&&c0(k)}}return _ps.call(this,ttl,items,cur,cb)}}catch(e){}
/* ---------- 5. Bildirishnomadan qaydni ochish ---------- */
setTimeout(()=>{const A=window.App;if(!A)return;const o=A.onOpen;A.onOpen=function(sc){if(sc&&String(sc).indexOf('note:')===0){try{window.qdOpen();Q().edit(String(sc).slice(5))}catch(e){}return}return o&&o.apply(this,arguments)}},200);
const hk=()=>{hookFab();hookMore()};setTimeout(hk,500);onBodyChange(hk);
const TR={'Qaydlar birlashtirildi':['Заметки объединены','Notes merged'],'Majlis bayoni':['Протокол совещания','Meeting minutes'],'Sana':['Дата','Date'],'Joy':['Место','Place'],'Ishtirokchilar':['Участники','Attendees'],'Kun tartibi':['Повестка','Agenda'],'Muhokama':['Обсуждение','Discussion'],'Qarorlar':['Решения','Decisions'],'Topshiriqlar':['Поручения','Action items'],
 'Kim — nima — qachongacha':['Кто — что — к какому сроку','Who — what — by when'],'Kunlik reja':['План на день','Daily plan'],'Eng muhim 3 ta ish':['3 главных дела','Top 3 tasks'],'Uchrashuv va qoʻngʻiroqlar':['Встречи и звонки','Meetings and calls'],'Oʻqish / IELTS':['Учёба / IELTS','Study / IELTS'],
 '20 ta yangi soʻz':['20 новых слов','20 new words'],'1 ta reading matni':['1 текст для чтения','1 reading text'],'Kun yakuni':['Итог дня','End of day'],'IELTS writing tahlili':['Разбор IELTS Writing','IELTS writing review'],'Mavzu':['Тема','Topic'],'Mening matnim':['Мой текст','My text'],'Baholash (0–9)':['Оценка (0–9)','Scores (0–9)'],
 'Xatolar va tuzatishlar':['Ошибки и исправления','Errors and fixes'],'Yangi iboralar':['Новые выражения','New phrases'],'Monografiya tahriri varagʻi':['Лист редактирования монографии','Monograph review sheet'],'Monografiya tahriri':['Редактирование монографии','Monograph review'],'Monografiya':['Монография','Monograph'],'Manba':['Источник','Source'],
 'Tekshiruv roʻyxati':['Чек-лист','Checklist'],'Tuzilma va boʻlimlar tartibi':['Структура и порядок разделов','Structure and section order'],'Nomlanish (INN, IUPAC, CAS)':['Наименования (МНН, IUPAC, CAS)','Naming (INN, IUPAC, CAS)'],'Reaktivlar (R) kursivda':['Реактивы (R) курсивом','Reagents (R) in italics'],
 'Birliklar va raqamlar (SI)':['Единицы и числа (СИ)','Units and numbers (SI)'],'Havolalar mundarija boʻyicha':['Ссылки по оглавлению','References against the ToC'],'Kelishilgan terminlar':['Согласованные термины','Agreed terms'],'Tarjima toʻliqligi (tushib qolgan/ortiqcha)':['Полнота перевода (пропуски/лишнее)','Translation completeness'],
 'Kamchiliklar':['Замечания','Findings'],'Boʻlim':['Раздел','Section'],'Kamchilik':['Замечание','Finding'],'Tuzatish':['Исправление','Fix'],'Xulosa':['Заключение','Conclusion'],'Kitob konspekti':['Конспект книги','Book summary'],'Kitob':['Книга','Book'],'Muallif':['Автор','Author'],'Asosiy gʻoya':['Главная идея','Main idea'],
 'Boblar boʻyicha':['По главам','By chapter'],'Iqtiboslar':['Цитаты','Quotes'],'Amaliy xulosalar':['Практические выводы','Takeaways'],'Vazifalar roʻyxati':['Список задач','To-do list'],'Vazifalar':['Задачи','Tasks'],'Shablondan yaratish':['Создать из шаблона','New from template'],'Boʻsh qayd':['Пустая заметка','Blank note'],
 'Eslatma':['Напоминание','Reminder'],'1 soatdan keyin':['Через 1 час','In 1 hour'],'Bugun 20:00':['Сегодня 20:00','Today 20:00'],'Ertaga 09:00':['Завтра 09:00','Tomorrow 09:00'],'Bir haftadan keyin, 09:00':['Через неделю, 09:00','In a week, 09:00'],'Sana va vaqtni tanlash':['Выбрать дату и время','Pick date and time'],
 'Eslatmani bekor qilish':['Отменить напоминание','Cancel reminder'],'Eslatma bekor qilindi':['Напоминание отменено','Reminder cancelled'],'Vaqt oʻtib ketgan':['Время уже прошло','That time has passed'],'Eslatma qoʻyildi':['Напоминание установлено','Reminder set'],'Sana va vaqt':['Дата и время','Date and time'],
 'Farmakopeya matnini tekshirish':['Проверить фармакопейный текст','Check pharmacopoeia text'],'Farmakopeya terminlari allaqachon qoʻshilgan':['Фармакопейные термины уже добавлены','Pharmacopoeia terms already added'],'ta farmakopeya termini talaffuz lugʻatiga qoʻshildi':['фармакопейных терминов добавлено в словарь произношения','pharmacopoeia terms added to the pronunciation dictionary'],
 'Gomoglif (lotin harfi kirill soʻzida)':['Гомоглиф (латиница в кириллическом слове)','Homoglyph (Latin letter in Cyrillic word)'],'Gomoglif (kirill harfi lotin soʻzida)':['Гомоглиф (кириллица в латинском слове)','Homoglyph (Cyrillic letter in Latin word)'],'Son va birlik orasida boʻshliq yoʻq':['Нет пробела между числом и единицей','No space between number and unit'],
 'Ortiqcha boʻshliqlar':['Лишние пробелы','Extra spaces'],'Tinish belgisidan oldin boʻshliq':['Пробел перед знаком препинания','Space before punctuation'],'Oʻnli ajratkich aralash (vergul va nuqta)':['Смешанный десятичный разделитель','Mixed decimal separator'],'Qavslar juft emas':['Непарные скобки','Unbalanced brackets'],'Takroriy soʻz':['Повтор слова','Repeated word'],
 'Oʻ/gʻ apostrofi notoʻgʻri belgi bilan':['Неверный апостроф в oʻ/gʻ','Wrong apostrophe in oʻ/gʻ'],'Oraliqda chiziqcha oʻrniga «–» (en dash) tavsiya etiladi':['В диапазонах рекомендуется «–»','Use an en dash in ranges'],'Kamchilik topilmadi':['Замечаний нет','No issues found'],'Farmakopeya matni tekshiruvi':['Проверка фармакопейного текста','Pharmacopoeia text check'],
 'ta kamchilikni avtomatik tuzatish mumkin':['замечаний можно исправить автоматически','issues can be fixed automatically'],'Tuzatildi':['Исправлено','Fixed'],'Farmakopeya terminlari toʻplami':['Набор фармакопейных терминов','Pharmacopoeia term pack'],'Ph. Eur., USP, HPLC, LOD… — toʻgʻri oʻqilishi uchun lugʻatga qoʻshish':['Ph. Eur., USP, HPLC, LOD… — добавить для правильного чтения','Ph. Eur., USP, HPLC, LOD… — add for correct reading'],
 'Ilovaning yangi versiyasi kerak':['Нужна новая версия приложения','Needs the new app version']};
try{for(const k in TR)I18.map.set(k,TR[k])}catch(e){}
window.__o42={qdMerge,tplSheet,remindSheet,pharmIssues,pharmCheck,addPharmLex,qdPack};
})();
