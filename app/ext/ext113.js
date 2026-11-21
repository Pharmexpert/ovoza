/* ===================== 11.13 · ext113: diktovkadan keyin «Tuzatish» paneli va «Bu gap notoʻgʻri yozildi» =====================
   Akmal tasdiqlagan takliflar (21.11.2026): nutqni tanish aniqligini oʻlchash va tuzatishni osonlashtirish.
   • Diktovka toʻxtagach matn ostida (#fx113) oxirgi gaplar chiqadi. Ishonchi past soʻzlar sariq bilan belgilanadi:
     – tanish xizmati ishonch bersa (Vosk «result[].conf» < 0,6; Google n-best boʻyicha farq qilgan soʻzlar) — shu boʻyicha;
     – bermasa — lugʻatda yoʻq soʻzlar (oʻzbekcha assets/uzw.txt + poslex, inglizcha va ruscha poslex + kartochkalar).
   • Soʻzni bosish → 3 tagacha variant (avval tanish xizmatining muqobil natijalari, keyin lugʻatdan yaqin soʻzlar — tahrir masofasi ≤ 2),
     «Oʻzim yozaman» (matn maydonida) va «Toʻgʻri». Tanlov darhol matnga qoʻllanadi va saqlanadi.
   • Har gap yonida ✎ «Bu gap notoʻgʻri yozildi» — gapni tuzatish oynasi; juftlik (tanilgan matn, tuzatilgan matn, dvigatel, til) telefonda
     saqlanadi (LS asrFb). Faqat Sozlamalar → Maxfiylik → «Diktovka tuzatishlarini yuborish» yoqilgan boʻlsa — navbatga qoʻyiladi va
     mavjud POST /api/stt_fix ga yuboriladi (ovoz yuborilmaydi). Rozilik boʻlmasa hech narsa tarmoqqa chiqmaydi.
   • Asosiy diktovka ekrani va qayd muharriri (ext37/ext107) uchun ishlaydi. */
(function(){
const T=s=>{try{return t18(s)}catch(e){return s}};
const S=f=>{try{return f()}catch(e){return null}};
const E=s=>String(s==null?'':s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const AP=/[ʻʼ'’`‘]/g, APT=/[ʻʼ'’`‘]/, strip=w=>String(w||'').toLowerCase().replace(AP,'');
const LOW=0.6;
/* ---------- lugʻat ---------- */
const LX={};
function asset(n){return S(()=>N.asset(n))||''}
function lex(lang){if(LX[lang])return LX[lang];const set=new Set(),disp=new Map();
  const pl=S(()=>JSON.parse(asset('poslex.json')||'{}'))||{};
  for(const w of Object.keys(pl[lang]||{})){const k=strip(w);set.add(k);if(lang==='uz'&&APT.test(w))disp.set(k,w.toLowerCase().replace(AP,'ʻ'))}
  if(lang==='uz')asset('uzw.txt').split('\n').forEach(w=>{w=w.trim();if(w)set.add(strip(w))});
  /* kartochkalardagi soʻzlar (deck_a1…c2) — toʻgʻri yozilish shakli (oʻzbekcha tutuq belgisi bilan) */
  for(const lv of ['a1','a2','b1','b2']){const d=S(()=>JSON.parse(asset('deck_'+lv+'.json')||'[]'))||[];
    for(const r of d){const v=r&&r[lang];if(typeof v!=='string')continue;for(const w of v.split(/[^\p{L}ʻʼ'’-]+/u)){if(w.length<2)continue;const k=strip(w);set.add(k);if(lang==='uz'&&/[ʻʼ'’]/.test(w))disp.set(k,w.toLowerCase().replace(AP,'ʻ'))}}}
  const arr=[...set].sort();LX[lang]={set,arr,disp};return LX[lang]}
const UZSUF=/(lar|ning|ni|ga|ka|qa|da|dan|ta|tan|dagi|lik|li|siz|chi|imiz|ingiz|miz|niz|im|ing|si|i|lari|dir|man|san|mi|gina|ku|yu|u|ham|cha|roq|moqda|moq|di|gan|yotgan|yap|ib|ish|adi|ydi|ar|mas|may|sa|sin|aylik|ay)$/;
const UZS=['lar','ning','ni','ga','ka','qa','da','dan','ta','dagi','lik','li','siz','chi','imiz','ingiz','miz','niz','im','ing','si','i','lari','larni','larga','larda','lardan','larning','dir','man','san','mi','sizmi','misiz','mizmi','gina','dek','cha','roq','moqda','yapti','yapman','di','dim','ding','dik','dingiz','gan','ib','ish','adi','aman','asan','amiz','asiz','adilar','mas','may','sa','sin','ay','aylik','ingizni','imni'];
function stems(w,lang){const out=[w];let x=w;
  if(lang==='uz'){for(let i=0;i<5;i++){const m=x.match(UZSUF);if(!m||x.length-m[1].length<3)break;x=x.slice(0,-m[1].length);out.push(x)}}
  else if(lang==='en'){for(const re of [/'s$/,/ies$/,/es$/,/s$/,/ed$/,/ing$/,/ly$/,/er$/,/est$/])if(re.test(w)&&w.length>4)out.push(w.replace(re,re.source==='ies$'?'y':''))}
  else if(lang==='ru'){for(let k=1;k<=3&&w.length-k>=4;k++)out.push(w.slice(0,-k))}
  return out}
function bsearch(a,p){let lo=0,hi=a.length;while(lo<hi){const m=(lo+hi)>>1;if(a[m]<p)lo=m+1;else hi=m}return lo<a.length&&a[lo].startsWith(p)}
function known(w,lang,first){const raw=String(w||'');const k=strip(raw).replace(/[^\p{L}-]/gu,'');if(k.length<=2||/\d/.test(raw))return true;
  if(!first&&/^\p{Lu}/u.test(raw))return true;                                  /* gap oʻrtasidagi bosh harfli soʻz — atoqli ot */
  const L=lex(lang);if(!L.set.size)return true;
  for(const s of stems(k,lang)){if(L.set.has(s))return true;if(lang==='ru'&&s!==k&&bsearch(L.arr,s))return true}
  if(k.includes('-'))return k.split('-').every(p=>p.length<=2||known(p,lang,true));
  return false}
/* ---------- tahrir masofasi va tutuq belgisini tiklash ---------- */
/* Damerau (OSA): qoʻshni harflar oʻrin almashishi ham 1 xato («tset» → «test») */
function lev(a,b,max){if(Math.abs(a.length-b.length)>max)return max+1;let pp=null,p=Array(b.length+1).fill(0).map((x,i)=>i);
  for(let i=1;i<=a.length;i++){const c=[i];let mn=i;for(let j=1;j<=b.length;j++){let v=Math.min(p[j]+1,c[j-1]+1,p[j-1]+(a[i-1]===b[j-1]?0:1));
      if(pp&&i>1&&j>1&&a[i-1]===b[j-2]&&a[i-2]===b[j-1])v=Math.min(v,pp[j-2]+1);c[j]=v;if(v<mn)mn=v}if(mn>max)return max+1;pp=p;p=c}return p[b.length]}
function reAp(orig,cand){/* asl soʻzdagi oʻ/gʻ tutuq belgisini nomzodda mos harfdan keyin qayta qoʻyadi */
  const o=orig.toLowerCase();if(!/[ʻʼ'’]/.test(o))return cand;const marks=new Set();let k=0;for(let i=0;i<o.length;i++){if(/[ʻʼ'’]/.test(o[i])){marks.add(k-1);continue}k++}
  const os=strip(o);let out='';for(let i=0;i<cand.length;i++){out+=cand[i];if(marks.has(i)&&os[i]===cand[i]&&/[og]/.test(cand[i]))out+='ʻ'}return out}
function nearby(w,lang,n){const L=lex(lang),k=strip(w).replace(/[^\p{L}-]/gu,'');if(k.length<3)return[];
  const base=k;
  const max=k.length<=4?1:2,res=[];
  /* oʻzbekcha: oʻzak lugʻatda, qoʻshimcha 1 harf bilan farq qiladi («qalaysz» → «qalay» + «siz») */
  if(lang==='uz')for(let i=Math.max(3,k.length-8);i<k.length;i++){const st=k.slice(0,i),sf=k.slice(i);if(!L.set.has(st))continue;
    UZS.forEach((x,ri)=>{if(x!==sf&&lev(sf,x,1)<=1)res.push([0.5,st+x,ri])})}
  for(const c of L.arr){if(c[0]!==base[0]||Math.abs(c.length-base.length)>max||c===base)continue;const d=lev(base,c,max);if(d<=max)res.push([d,c,999])}
  res.sort((a,b)=>a[0]-b[0]||a[2]-b[2]||Math.abs(a[1].length-base.length)-Math.abs(b[1].length-base.length));
  const seen=new Set();const uq=res.filter(([d,c])=>!seen.has(c)&&seen.add(c));
  return uq.slice(0,n||3).map(([d,c])=>{let v=c;if(lang==='uz')v=L.disp.get(c)||reAp(w,v);return matchCase(w,v)})}
function matchCase(src,v){return /^\p{Lu}/u.test(src)?v[0].toUpperCase()+v.slice(1):v}
/* ---------- segmentlar (oxirgi diktovka) ---------- */
let SEG=[],CTX=null;   /* CTX: {kind:'main'|'qe', lang, eng, host, get(), set(old,new)} */
const words=t=>String(t||'').match(/[\p{L}\p{N}ʻʼ'’-]+|[^\p{L}\p{N}ʻʼ'’-]+/gu)||[];
function lowSet(seg){const low=new Set();
  if(Array.isArray(seg.res)){for(const r of seg.res)if(typeof r.conf==='number'&&r.conf<LOW&&String(r.word||'').length>1)low.add(strip(r.word))}
  if(seg.alts&&seg.alts.length){
    const tw=words(seg.raw).filter(w=>/\p{L}/u.test(w));for(const a of seg.alts){const aw=words(a).filter(w=>/\p{L}/u.test(w));if(aw.length===tw.length)tw.forEach((w,i)=>{if(strip(w)!==strip(aw[i]))low.add(strip(w))});
      else{const as=new Set(aw.map(strip));tw.forEach(w=>{if(!as.has(strip(w)))low.add(strip(w))})}}}
  seg.byConf=low.size>0;return low}
function altsFor(seg,w){const out=[],k=strip(w);
  if(seg.alts){const tw=words(seg.raw).filter(x=>/\p{L}/u.test(x));const i=tw.findIndex(x=>strip(x)===k);
    for(const a of seg.alts){const aw=words(a).filter(x=>/\p{L}/u.test(x));let c=null;if(aw.length===tw.length&&i>=0)c=aw[i];
      else{const ts=new Set(tw.map(strip));const cand=aw.filter(x=>!ts.has(strip(x)));cand.sort((x,y)=>lev(k,strip(x),9)-lev(k,strip(y),9));c=cand[0]}
      if(c&&strip(c)!==k&&!out.some(o=>strip(o)===strip(c)))out.push(matchCase(w,c))}}
  for(const c of nearby(w,seg.lang,3)){if(out.length>=3)break;if(!out.some(o=>strip(o)===strip(c))&&strip(c)!==k)out.push(c)}
  return out.slice(0,3)}
/* ---------- panel ---------- */
function panel(){let p=document.getElementById('fx113');if(!p){p=document.createElement('div');p.id='fx113';p.className='fx113';p.setAttribute('role','region');p.setAttribute('aria-label',T('Tuzatish'))}return p}
function hide(){const p=document.getElementById('fx113');if(p){p.hidden=true;p.innerHTML=''}document.body.classList.remove('fx113on')}
function render(){if(!CTX||!SEG.length){hide();return}const p=panel();if(p.parentNode!==CTX.host.parentNode||p.previousElementSibling!==CTX.host)CTX.host.after(p);
  const cur=CTX.get();SEG=SEG.filter(s=>s.text&&cur.includes(s.text));if(!SEG.length){hide();return}
  const rows=SEG.slice(-4);let nLow=0;
  const html=rows.map((s,ri)=>{const si=SEG.indexOf(s);const low=s.low||(s.low=lowSet(s));let first=true;
    const body=words(s.text).map(w=>{if(!/\p{L}/u.test(w)){if(/[.!?…]/.test(w))first=true;return E(w)}
      const isLow=low.has(strip(w))||(!s.byConf&&!known(w,s.lang,first));first=false;if(!isLow)return E(w);nLow++;
      return '<button type="button" class="fxw" data-s="'+si+'" data-w="'+E(w)+'" aria-label="'+E(T('Tekshirish kerak')+': '+w)+'">'+E(w)+'</button>'}).join('');
    return '<div class="fxr"><p class="fxt">'+body+'</p><button type="button" class="fxe" data-s="'+si+'" aria-label="'+E(T('Bu gap notoʻgʻri yozildi'))+'">'+(S(()=>svg('pen'))||'✎')+'<span>'+E(T('Bu gap notoʻgʻri yozildi'))+'</span></button></div>'}).join('');
  p.innerHTML='<div class="fxh"><b>'+E(T('Tuzatish'))+'</b><small>'+E(nLow?T('Sariq soʻzni bosing — variantlar chiqadi'):T('Xato boʻlsa — gapni tuzating'))+'</small>'+
    '<button type="button" class="fxx" aria-label="'+E(T('Panelni yopish'))+'">✕</button></div>'+html;
  p.hidden=false;document.body.classList.add('fx113on');
  p.querySelector('.fxx').onclick=()=>{SEG=[];hide()};
  p.querySelectorAll('.fxw').forEach(b=>b.onclick=()=>wordMenu(SEG[+b.dataset.s],b.dataset.w));
  p.querySelectorAll('.fxe').forEach(b=>b.onclick=()=>sentFix(SEG[+b.dataset.s]))}
function replaceIn(seg,newText){if(!CTX)return false;const cur=CTX.get();const i=cur.lastIndexOf(seg.text);if(i<0){toast(T('Matn oʻzgargan — shu joyni qoʻlda tuzating'));return false}
  CTX.set(cur.slice(0,i)+newText+cur.slice(i+seg.text.length));seg.text=newText;seg.low=null;return true}
function wordMenu(seg,w){if(!seg)return;const alts=altsFor(seg,w);
  const opts=alts.map(a=>['a:'+a,a,'']).concat([['edit','✎ '+T('Oʻzim yozaman'),''],['ok','✓ '+T('Toʻgʻri, oʻzgartirmaslik'),'']]);
  pickSheet(T('Soʻzni tuzatish')+': '+w,opts,null,async k=>{
    if(k==='ok'){(seg.low||new Set()).delete(strip(w));addKnown(w,seg.lang);render();return}
    let v=null;if(k==='edit'){v=await askInput(T('Soʻzni tuzatish'),w,{ok:T('Saqlash')});if(v==null)return;v=v.trim()}else v=k.slice(2);
    if(!v||v===w)return;const re=new RegExp('(^|[^\\p{L}\\p{N}ʻʼ\'’-])'+w.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')+'(?![\\p{L}\\p{N}ʻʼ\'’-])','u');
    const nt=seg.text.replace(re,(m,p)=>p+v);const before=seg.text;if(nt===before)return;
    if(replaceIn(seg,nt)){S(()=>vib(10));remember(seg,before,nt);render()}})}
function addKnown(w,lang){S(()=>lex(lang).set.add(strip(w)))}
/* gapni tahrirlash oynasi — askInput 120 belgi bilan cheklangan, shuning uchun alohida (textarea, cheklovsiz); Orqaga = bekor, qoralama eslab qolinadi */
function editSheet(title,val){return new Promise(res=>{let sh=document.getElementById('fxSheet');
  if(!sh){sh=document.createElement('div');sh.id='fxSheet';sh.className='pksh';sh.setAttribute('role','dialog');sh.setAttribute('aria-modal','true');document.body.appendChild(sh)}
  sh.innerHTML='<div class="pkb ask"><h4 id="fxST">'+E(title)+'</h4><textarea class="askin fxta" id="fxIn" rows="4" aria-labelledby="fxST" placeholder="'+E(T('Toʻgʻri matnni yozing'))+'"></textarea>'+
    '<div class="askb"><button type="button" class="tb" id="fxNo">'+E(T('Bekor qilish'))+'</button><button type="button" class="tb pri" id="fxOk">'+E(T('Saqlash'))+'</button></div></div>';
  const inp=sh.querySelector('#fxIn');inp.value=val||'';
  const done=v=>{if(!sh.classList.contains('on'))return;if(v==null)editSheet.lastDraft=inp.value;sh.classList.remove('on');editSheet.close=null;setTimeout(()=>res(v),100)};
  editSheet.close=()=>done(null);editSheet.draft=()=>inp.value;
  sh.onclick=e=>{if(e.target===sh)done(null)};sh.querySelector('#fxNo').onclick=()=>done(null);
  sh.querySelector('#fxOk').onclick=()=>{const t=inp.value.trim();if(!t){inp.focus();return}done(t)};
  S(()=>i18Tree(sh));requestAnimationFrame(()=>{sh.classList.add('on');setTimeout(()=>{S(()=>inp.focus());S(()=>inp.setSelectionRange(inp.value.length,inp.value.length))},120)})})}
S(()=>{const _b=App2.back;App2.back=function(){if(editSheet.close){editSheet.close();return true}return _b.apply(this,arguments)}});
async function sentFix(seg){if(!seg)return;const pre=seg.draft!=null?seg.draft:seg.text;const v=await editSheet(T('Bu gap notoʻgʻri yozildi'),pre);
  if(v==null){if(editSheet.lastDraft!=null&&editSheet.lastDraft!==seg.text)seg.draft=editSheet.lastDraft;editSheet.lastDraft=null;return}seg.draft=null;const nt=v.trim();if(!nt||nt===seg.text)return;const before=seg.text;if(!replaceIn(seg,nt))return;S(()=>vib(12));remember(seg,before,nt,true);render()}
/* ---------- telefonda saqlash va rozilik bilan yuborish ---------- */
const consent=()=>S(()=>LS.get('asrFbSend',false))===true;
const fbAll=()=>S(()=>LS.get('asrFb',[]))||[], fbQ=()=>S(()=>LS.get('asrFbQ',[]))||[];
function remember(seg,before,after,manual){const heard=(seg.raw||before).trim();const rec={heard:heard.slice(0,2000),shown:before.slice(0,2000),fixed:after.slice(0,2000),eng:seg.eng||'',lang:seg.lang||'uz',ts:Date.now()};
  const a=fbAll();a.push(rec);S(()=>LS.set('asrFb',a.slice(-300)));
  if(consent()){const q=fbQ();q.push({lang:rec.lang,raw:rec.heard,fixed:rec.fixed,eng:rec.eng});S(()=>LS.set('asrFbQ',q.slice(-300)));flush();if(manual)toast(T('Saqlandi va yuborildi — rahmat!'))}
  else if(manual){if(!S(()=>LS.get('asrFbHint',0))){S(()=>LS.set('asrFbHint',Date.now()));toast(T('Tuzatish shu telefonda saqlandi'),T('Yuborishni yoqish'),openPriv)}else toast(T('Tuzatish shu telefonda saqlandi'))}}
let busy=false;
async function flush(){if(busy||!consent())return;const q=fbQ();if(!q.length)return;const o=window.__o49;if(!o||!o.api)return;busy=true;
  const left=[];try{for(const x of q.slice(0,20)){if(!consent()){left.push(x);continue}
    const r=await o.api('/stt_fix',{dev:S(()=>o.dev())||'',lang:x.lang,raw:x.raw,fixed:x.fixed,eng:x.eng,ver:S(()=>o.ver())||''});
    if(!(r&&(r.ok||r.err==='text'||r.err==='dev')))left.push(x)}}finally{busy=false}
  const sent=q.slice(0,20).map(x=>JSON.stringify(x));const rest=fbQ().filter(x=>{const i=sent.indexOf(JSON.stringify(x));if(i>=0){sent.splice(i,1);return false}return true});
  S(()=>LS.set('asrFbQ',left.concat(rest)))}
function openPriv(){S(()=>setOpen());setTimeout(()=>{S(()=>window.__o97&&__o97.go('priv'));const r=document.getElementById('asrFb113');if(r)S(()=>r.scrollIntoView({block:'center'}))},120)}
function privRow(){const g=document.getElementById('stg_priv');if(!g||document.getElementById('asrFb113'))return;const on=consent();
  const b=document.createElement('button');b.type='button';b.className='row1';b.id='asrFb113';b.setAttribute('role','switch');b.setAttribute('aria-checked',String(on));
  b.innerHTML='<span class="ri" aria-hidden="true">'+(S(()=>svg('mic'))||'')+'</span><b>'+E(T('Diktovka tuzatishlarini yuborish'))+'<small>'+E(T('Faqat tanilgan va siz tuzatgan matn juftligi (ovoz emas) — nutqni tanishni yaxshilash uchun. Oʻchiq boʻlsa — faqat telefonda'))+'</small></b><span class="tgl'+(on?' on':'')+'" aria-hidden="true"></span>';
  b.onclick=()=>{const v=!consent();S(()=>LS.set('asrFbSend',v));b.setAttribute('aria-checked',String(v));b.querySelector('.tgl').classList.toggle('on',v);S(()=>vib(10));
    if(v){const a=fbAll().filter(x=>x.ts>(S(()=>LS.get('asrFbSent',0))||0));const q=fbQ();for(const x of a)q.push({lang:x.lang,raw:x.heard,fixed:x.fixed,eng:x.eng});S(()=>LS.set('asrFbQ',q.slice(-300)));S(()=>LS.set('asrFbSent',Date.now()));flush()}
    else S(()=>LS.set('asrFbQ',[]))};
  const after=document.getElementById('lfxSw')||document.getElementById('pingSw');if(after)after.after(b);else g.appendChild(b)}
S(()=>new MutationObserver(()=>{if(document.getElementById('stg_priv')&&!document.getElementById('asrFb113'))S(privRow)}).observe(document.body,{childList:true,subtree:true}));
setTimeout(flush,9000);document.addEventListener('visibilitychange',()=>{if(!document.hidden)setTimeout(flush,2000)});window.addEventListener('online',()=>setTimeout(flush,1500));
/* ---------- asosiy diktovka ekrani ---------- */
const mainCtx=()=>({kind:'main',host:document.getElementById('live')||document.getElementById('text'),
  get:()=>String((document.getElementById('text')||{}).value||''),
  set:v=>{const k=(typeof cur!=='undefined')?cur:'uz';try{texts[k]=v;store()}catch(e){}const t=document.getElementById('text');if(t)t.value=v;S(()=>label())}});
let sess=false;
try{const A=window.App,_r=A.onResult;A.onResult=function(j){let o={};try{o=JSON.parse(j)||{}}catch(e){}
  const lg=(typeof recLang!=='undefined')?recLang:'uz';const before=S(()=>texts[lg])||'';const r=_r.apply(this,arguments);
  S(()=>{if(typeof state!=='undefined'&&state!=='listening'&&!sess)return;const after=texts[lg]||'';
    if(after.length>before.length&&after.startsWith(before)){const ins=after.slice(before.length).trim();if(!ins)return;
      if(!sess){SEG=[];sess=true}SEG.push({raw:String(o.text||''),text:ins,lang:lg,eng:(typeof engine!=='undefined'?engine:'')||'',res:o.result,alts:Array.isArray(o.alts)?o.alts.slice(0,3):null,conf:o.conf});if(SEG.length>30)SEG.shift()}});
  return r}}catch(e){}
try{const A=window.App,_s=A.onState;A.onState=function(s){const r=_s.apply(this,arguments);
  S(()=>{if(s==='listening'){if(!sess)SEG=[];sess=true;hide();return}if(s==='loading')return;
    if(sess){sess=false;if(SEG.length&&!(document.getElementById('qeRec')&&!document.getElementById('qeRec').hidden)){CTX=mainCtx();setTimeout(render,150)}}})
  return r}}catch(e){}
document.addEventListener('input',e=>{if(e.target&&e.target.id==='text'&&CTX&&CTX.kind==='main'&&SEG.length){clearTimeout(render.t);render.t=setTimeout(render,400)}});
/* ---------- qayd muharriri (ext37): #qeRec yashirilganda — oxirgi ovozli paragraf ---------- */
let qp=null,qWas=false;
function qeWatch(){const r=document.getElementById('qeRec');if(!r)return;const on=!r.hidden;
  if(on&&!qWas){qp=S(()=>{const B=document.getElementById('qeB');const l=B&&B.querySelectorAll('.qdict');return l&&l.length?l[l.length-1]:null});if(CTX&&CTX.kind==='qe')hide()}
  if(!on&&qWas&&qp){const p=qp;qp=null;setTimeout(()=>S(()=>{if(!p.isConnected)return;const t=(p.textContent||'').trim();if(!t)return;
      const lg=S(()=>window.__o107.lang())||'uz';CTX={kind:'qe',host:r,get:()=>p.textContent||'',set:v=>{p.textContent=v;S(()=>window.__o37.dirty())}};
      SEG=(t.match(/[^.!?…\n]+[.!?…]*/g)||[t]).map(x=>x.trim()).filter(x=>x.length>1).map(x=>({raw:x,text:x,lang:lg,eng:'',res:null,alts:null}));render()}),120)}
  qWas=on}
let mq=0;S(()=>new MutationObserver(()=>{if(mq)return;mq=requestAnimationFrame(()=>{mq=0;S(qeWatch);
  if(CTX&&CTX.kind==='qe'){const qe=document.getElementById('qe');if(!qe||!qe.classList.contains('on')){SEG=[];CTX=null;hide()}}})}).observe(document.body,{childList:true,subtree:true,attributes:true,attributeFilter:['hidden','class']}));
const TR={'Tuzatish':['Исправление','Fix'],'Tekshirish kerak':['Проверьте','Check'],'Bu gap notoʻgʻri yozildi':['Это предложение записано неверно','This sentence is wrong'],
 'Sariq soʻzni bosing — variantlar chiqadi':['Нажмите на жёлтое слово — появятся варианты','Tap a yellow word to see options'],'Xato boʻlsa — gapni tuzating':['Если есть ошибка — исправьте предложение','If something is wrong, fix the sentence'],
 'Panelni yopish':['Закрыть панель','Close panel'],'Matn oʻzgargan — shu joyni qoʻlda tuzating':['Текст изменился — исправьте это место вручную','The text has changed — fix this place by hand'],
 'Oʻzim yozaman':['Напишу сам','Type it myself'],'Toʻgʻri, oʻzgartirmaslik':['Верно, не менять','Correct, keep it'],'Soʻzni tuzatish':['Исправить слово','Fix the word'],
 'Saqlash':['Сохранить','Save'],'Bekor qilish':['Отмена','Cancel'],'Toʻgʻri matnni yozing':['Напишите правильный текст','Type the correct text'],'Saqlandi va yuborildi — rahmat!':['Сохранено и отправлено — спасибо!','Saved and sent — thank you!'],
 'Tuzatish shu telefonda saqlandi':['Исправление сохранено на этом телефоне','The correction is saved on this phone'],'Yuborishni yoqish':['Включить отправку','Turn on sending'],
 'Diktovka tuzatishlarini yuborish':['Отправлять исправления диктовки','Send dictation corrections'],
 'Faqat tanilgan va siz tuzatgan matn juftligi (ovoz emas) — nutqni tanishni yaxshilash uchun. Oʻchiq boʻlsa — faqat telefonda':['Только пара «распознанный текст — ваш исправленный текст» (без звука) — для улучшения распознавания. Если выключено — только на телефоне','Only the recognised text and your corrected text (no audio) — to improve recognition. When off, they stay on the phone']};
try{for(const k in TR)if(!I18.map.has(k))I18.map.set(k,TR[k])}catch(e){}
window.__o113={render,hide,known,nearby,altsFor,lex,flush,consent,seg:()=>SEG,ctx:()=>CTX,openPriv,reAp,
  _test:{show:(segs,kind)=>{CTX=kind==='qe'?null:mainCtx();SEG=segs;render()}}};
})();
