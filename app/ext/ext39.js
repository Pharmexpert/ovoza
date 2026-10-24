/* ===================== v8.7 · ext39: Kutubxona oʻquvchisida qoʻlyozma (qalam, marker, oʻchirgich) va «Qaydga» ===================== */
(function(){
const T=s=>{try{return t18(s)}catch(e){return s}};
const O=()=>window.__o34||{},R=()=>O().R||{};
const PAL=['#E5484D','#F5A524','#1F4FFF','#0E9F6E','#9B4DFF','#1C1C1C'],HPAL=['#F2D600','#7CFFB2','#7CC4FA','#FF9FCF'];
const P=Object.assign({tool:'hl',c:'#E5484D',w:3,hc:'#F2D600',hw:26},LS.get('krInkP',{}));
let on=false,cv=null,cx=null,box=null,key='',INK={},bid='',cur=null,undo=[];
const load=id=>{try{return JSON.parse(N.load('ink_'+id+'.json')||'{}')}catch(e){return {}}};
const save=()=>{try{N.save('ink_'+bid+'.json',JSON.stringify(INK))}catch(e){}};
function target(){const r=R();if(!r.b)return null;return r.kind==='pdf'?$('krPdf'):$('krText')}
const isPdf=()=>{const r=R();return r.kind==='pdf'&&!r.txt};
function keyNow(){const r=R();return r.kind==='pdf'?'pdf':'c'+(r.ch||0)}
/* PDF: har sahifaning chizigʻi oʻsha sahifaga bogʻlanadi (kalit 'p'+raqam, koordinata = sahifa kengligi 1000) —
   kattalashtirish/kichraytirishda chiziq sahifa bilan birga koʻchadi. Matnli kitoblarda — bob kengligiga nisbatan. */
const wrap=()=>$('krWrap');let raf=0;
function pages(){const b=$('krPdf');return b?b.children:[]}
function pageAt(x,y){const ps=pages();let lo=0,hi=ps.length-1;while(lo<=hi){const m=(lo+hi)>>1,r=ps[m].getBoundingClientRect();if(y<r.top)hi=m-1;else if(y>r.bottom)lo=m+1;else return {el:ps[m],n:+ps[m].dataset.p,r}}return null}
function migrate(){/* 8.9 gacha: butun PDF uchun bitta 'pdf' roʻyxati (krPdf kengligiga nisbatan, 1× masshtab) → sahifalarga */
  const old=INK.pdf;if(!old||!old.length||!R().ratio)return;const b=$('krPdf'),bw=b.clientWidth||innerWidth,W1=Math.min(bw,1400),H1=W1*R().ratio,left=(bw-W1)/2;
  old.forEach(s=>{const k=bw/1000,px=s.p.map((v,i)=>i%3===2?v:v*k),i0=Math.max(0,Math.floor((px[1]-8)/(H1+8))),top=8+i0*(H1+8);
    const q=px.map((v,i)=>i%3===2?v:(i%3===0?(v-left):(v-top))/W1*1000);const ns=Object.assign({},s,{p:q});delete ns._b;(INK['p'+(i0+1)]=INK['p'+(i0+1)]||[]).push(ns)});
  delete INK.pdf;save()}
function attach(){const r=R();if(!r.b)return;if(bid!==r.b.id){bid=r.b.id;INK=load(bid);undo=[]}box=target();if(!box)return;key=keyNow();
  if(isPdf())migrate();
  const has=isPdf()?Object.keys(INK).some(k=>k[0]==='p'&&INK[k].length):(INK[key]||[]).length;if(!has&&!on){if(cv)cv.style.display='none';return}
  const w=wrap();if(!w)return;
  if(!cv){cv=document.createElement('canvas');cv.className='krink';cx=cv.getContext('2d');bind();
    w.addEventListener('scroll',()=>{if(cv&&cv.style.display!=='none'&&!raf)raf=requestAnimationFrame(()=>{raf=0;size();draw()})},{passive:true})}
  if(cv.parentElement!==w){w.style.position='relative';w.appendChild(cv)}
  cv.style.display='';cv.classList.toggle('on',on);size();draw()}
function size(){const w=wrap();if(!cv||!w)return;const W=w.clientWidth,H=w.clientHeight,d=Math.min(2,devicePixelRatio||1);
  if(cv.width!==Math.round(W*d)||cv.height!==Math.round(H*d)){cv.width=Math.round(W*d);cv.height=Math.round(H*d)}
  cv.style.width=W+'px';cv.style.height=H+'px';cv.style.top=w.scrollTop+'px';cv.style.left=w.scrollLeft+'px'}
function wrapTx(g,t,maxW){const out=[];String(t).split('\n').forEach(par=>{let line='';par.split(' ').forEach(w=>{const tt=line?line+' '+w:w;if(g.measureText(tt).width>maxW&&line){out.push(line);line=w}else line=tt});out.push(line)});return out}
function stTx(g,s,sc){const fs=30*sc,pad=12*sc,x=s.p[0]*sc,y=s.p[1]*sc;g.save();g.font='500 '+fs+'px "Golos Text",system-ui,sans-serif';
  const L=wrapTx(g,s.s,440*sc),w=Math.max(...L.map(l=>g.measureText(l).width))+pad*2,h=L.length*fs*1.3+pad*1.6;s._h=h/sc;s._w=w/sc;
  g.globalAlpha=.96;g.fillStyle='#FFF4B8';g.strokeStyle=s.c;g.lineWidth=2*sc;g.beginPath();if(g.roundRect)g.roundRect(x,y,w,h,10*sc);else g.rect(x,y,w,h);g.fill();g.stroke();
  g.globalAlpha=1;g.fillStyle='#1C1C1C';g.textBaseline='top';L.forEach((l,i)=>g.fillText(l,x+pad,y+pad*.8+i*fs*1.3));g.restore()}
function st(g,s,sc){if(s.t==='tx'){stTx(g,s,sc);return}const p=s.p;if(p.length<3)return;g.save();g.globalAlpha=s.a;g.strokeStyle=s.c;g.lineWidth=s.w*sc;g.lineCap=s.t==='hl'?'butt':'round';g.lineJoin='round';
  if(s.t==='hl')g.globalCompositeOperation='multiply';g.beginPath();g.moveTo(p[0]*sc,p[1]*sc);for(let i=3;i<p.length;i+=3)g.lineTo(p[i]*sc,p[i+1]*sc);if(p.length===3)g.lineTo(p[0]*sc+.1,p[1]*sc);g.stroke();g.restore()}
function bb(s){if(s.t==='tx')return [s.p[1]-10,s.p[1]+(s._h||400)+10];if(s._b)return s._b;let y0=1e9,y1=-1e9;for(let i=1;i<s.p.length;i+=3){if(s.p[i]<y0)y0=s.p[i];if(s.p[i]>y1)y1=s.p[i]}return s._b=[y0-s.w,y1+s.w]}
function drawList(L,rect,cr,d,extra){const sc=rect.width/1000;cx.setTransform(d,0,0,d,(rect.left-cr.left)*d,(rect.top-cr.top)*d);const top=(cr.top-rect.top)/sc,bot=top+cr.height/sc;
  (L||[]).forEach(s=>{const b=bb(s);if(b[1]>=top&&b[0]<=bot)st(cx,s,sc)});if(extra)st(cx,extra,sc)}
function draw(){if(!cx||!box)return;const cr=cv.getBoundingClientRect(),d=cv.width/Math.max(1,cr.width);cx.setTransform(1,0,0,1,0,0);cx.clearRect(0,0,cv.width,cv.height);
  if(isPdf()){const ps=pages();for(const el of ps){const r=el.getBoundingClientRect();if(r.bottom<cr.top||r.top>cr.bottom)continue;const k='p'+el.dataset.p;drawList(INK[k],r,cr,d,cur&&!cur.er&&cur.k===k?cur:null)}}
  else drawList(INK[key],box.getBoundingClientRect(),cr,d,cur&&!cur.er?cur:null);
  cx.setTransform(1,0,0,1,0,0)}
/* nuqta: {k: kalit, p:[x,y,1]} — PDF da barmoq ostidagi sahifa */
function hit(e){if(isPdf()){const a=pageAt(e.clientX,e.clientY);if(!a)return null;const s=1000/a.r.width;return {k:'p'+a.n,p:[Math.round((e.clientX-a.r.left)*s*10)/10,Math.round((e.clientY-a.r.top)*s*10)/10,1]}}
  const r=box.getBoundingClientRect(),s=1000/r.width;return {k:key,p:[Math.round((e.clientX-r.left)*s*10)/10,Math.round((e.clientY-r.top)*s*10)/10,1]}}
function ptIn(e,k){if(isPdf()){const el=[...pages()].find(x=>'p'+x.dataset.p===k);if(!el)return null;const r=el.getBoundingClientRect(),s=1000/r.width;return [Math.round((e.clientX-r.left)*s*10)/10,Math.round((e.clientY-r.top)*s*10)/10,1]}
  const h=hit(e);return h&&h.p}
function pushUndo(k){undo.push({k,L:(INK[k]||[]).slice()});if(undo.length>60)undo.shift()}
function bind(){cv.addEventListener('pointerdown',e=>{if(!on)return;e.preventDefault();cv.setPointerCapture(e.pointerId);const h=hit(e);if(!h)return;const p=h.p;
    if(P.tool==='er'){cur={er:1,k:h.k};er(h.k,p);return}
    if(P.tool==='tx'){const L=INK[h.k]||[],ht=L.find(s=>s.t==='tx'&&p[0]>=s.p[0]&&p[0]<=s.p[0]+(s._w||300)&&p[1]>=s.p[1]&&p[1]<=s.p[1]+(s._h||60));
      window.__o34.inSheet(T(ht?'Matnni tahrirlash':'Sahifaga matn'),ht?ht.s:'',T('Izoh yozing…'),true,T('Saqlash')).then(v=>{if(v==null)return;pushUndo(h.k);
        if(ht){if(!v.trim())INK[h.k]=INK[h.k].filter(x=>x!==ht);else ht.s=v.trim()}else if(v.trim())(INK[h.k]=INK[h.k]||[]).push({t:'tx',p:[p[0],p[1],1],s:v.trim(),c:P.c,w:1,a:1});save();draw()});return}
    const hl=P.tool==='hl';cur={k:h.k,t:hl?'hl':'pen',c:hl?P.hc:P.c,w:hl?P.hw:P.w,a:hl?.38:1,p:p.slice()}});
  cv.addEventListener('pointermove',e=>{if(!cur)return;e.preventDefault();const p=ptIn(e,cur.k);if(!p)return;if(cur.er){er(cur.k,p);return}
    if(cur.t==='hl'&&cur.p.length>=3){const L=cur.p;cur.p=[L[0],L[1],1,p[0],L[1],1]}else cur.p.push(...p);delete cur._b;draw()});
  const end=()=>{if(!cur)return;if(!cur.er&&cur.p.length>=3){const k=cur.k;pushUndo(k);const s=Object.assign({},cur);delete s.k;(INK[k]=INK[k]||[]).push(s);save()}cur=null;draw()};
  cv.addEventListener('pointerup',end);cv.addEventListener('pointercancel',end)}
function er(k,p){const L=INK[k]||[];const kept=L.filter(s=>{if(s.t==='tx')return !(p[0]>=s.p[0]&&p[0]<=s.p[0]+(s._w||300)&&p[1]>=s.p[1]&&p[1]<=s.p[1]+(s._h||60));
    for(let i=0;i<s.p.length;i+=3){const dx=s.p[i]-p[0],dy=s.p[i+1]-p[1];if(dx*dx+dy*dy<200)return false}
    if(s.t==='hl'&&s.p.length>=6){const x0=Math.min(s.p[0],s.p[3]),x1=Math.max(s.p[0],s.p[3]);if(p[0]>=x0&&p[0]<=x1&&Math.abs(p[1]-s.p[1])<s.w/2+6)return false}return true});
  if(kept.length!==L.length){pushUndo(k);INK[k]=kept;save();draw()}}
/* asboblar paneli */
function bar(){let b=$('krInkBar');if(!b){b=document.createElement('div');b.id='krInkBar';b.className='krib';$('kr').appendChild(b)}
  const t=(k,ic,lab,col)=>'<button data-t="'+k+'" class="'+(P.tool===k?'on':'')+'" aria-label="'+T(lab)+'"><span class="qpi" style="--c:'+(col||'transparent')+'">'+svg(ic)+'</span></button>';
  const cols=(P.tool==='hl'?HPAL:PAL).map(c=>'<button data-c="'+c+'" class="dot'+((P.tool==='hl'?P.hc:P.c)===c?' on':'')+'" style="--c:'+c+'"></button>').join('');
  b.innerHTML='<div class="krib1">'+t('hl','hl','Marker',P.hc)+t('pen','pen','Qalam',P.c)+t('tx','note','Matn yozish',P.c)+t('er','eraser','Oʻchirgich')+'<button data-a="undo" aria-label="'+T('Bekor qilish')+'">'+svg('undo')+'</button><button data-a="clr" aria-label="'+T('Sahifadagi qoʻlyozmani oʻchirish')+'">'+svg('trash')+'</button><button data-a="x" class="x" aria-label="'+T('Yopish')+'">'+svg('check')+'</button></div>'+(P.tool==='er'?'':'<div class="krib2">'+cols+'<input type="range" min="'+(P.tool==='hl'?8:1)+'" max="'+(P.tool==='hl'?40:12)+'" value="'+(P.tool==='hl'?P.hw:P.w)+'" aria-label="Qalinlik"></div>');
  b.querySelectorAll('[data-t]').forEach(x=>x.onclick=()=>{P.tool=x.dataset.t;sv();bar()});
  b.querySelectorAll('[data-c]').forEach(x=>x.onclick=()=>{P.tool==='hl'?P.hc=x.dataset.c:P.c=x.dataset.c;sv();bar()});
  const r=b.querySelector('input[type=range]');if(r)r.oninput=()=>{P.tool==='hl'?P.hw=+r.value:P.w=+r.value;sv()};
  b.querySelector('[data-a="undo"]').onclick=()=>{if(!undo.length)return;const u=undo.pop();INK[u.k]=u.L;save();draw()};
  b.querySelector('[data-a="clr"]').onclick=()=>{let k=key;if(isPdf()){const w=wrap().getBoundingClientRect(),a=pageAt(w.left+w.width/2,w.top+w.height/3);if(!a)return;k='p'+a.n}if(!(INK[k]||[]).length)return;pushUndo(k);INK[k]=[];save();draw();toast(T('Qoʻlyozma oʻchirildi'))};
  b.querySelector('[data-a="x"]').onclick=()=>toggle(false);b.classList.add('on')}
const sv=()=>LS.set('krInkP',P);
function toggle(v){on=v==null?!on:v;const b=$('krInkBar');if(on){bar();if(window.__o34&&typeof hideSel==='function')try{hideSel()}catch(e){}}else if(b)b.classList.remove('on');
  const k=$('krInk');if(k)k.classList.toggle('on',on);$('kr').classList.toggle('inking',on);attach();if(on)toast(T('Qalam rejimi: sahifaga yozing. Varaqlash uchun ✓ ni bosing'))}
/* sarlavhaga tugma, tanlash paneliga «Qaydga» */
function hook(){const k=$('kr');if(!k||k.dataset.ink)return;k.dataset.ink=1;
  const aa=$('krAa');if(aa){const b=document.createElement('button');b.className='ib';b.id='krInk';b.setAttribute('aria-label',T('Qalam va marker'));b.innerHTML=svg('pen');aa.before(b);b.onclick=()=>toggle()}
  const sb=$('selBar');if(sb){const b=document.createElement('button');b.dataset.q='1';b.innerHTML=svg('notes')+'<span>'+T('Qaydga')+'</span>';sb.appendChild(b);
    b.onmousedown=e=>e.preventDefault();
    b.onclick=()=>{const r=R();const s=getSelection(),q=String(s||'').trim();if(!q||!r.b)return;
      const loc=r.kind==='pdf'?T('sahifa')+' '+(r.pg||''):((r.data&&r.data.chapters&&r.data.chapters[r.ch]&&r.data.chapters[r.ch].t)||'');
      const n=window.__o37&&window.__o37.bookNote(r.b,'<blockquote class="qq">'+esc(q)+'</blockquote><p class="qloc">— '+esc(loc)+'</p><p><br></p>');
      try{s.removeAllRanges()}catch(e){}sb.classList.remove('on');toast(T('Qaydga qoʻshildi'),T('Ochish'),()=>{if(n)window.__o37.edit(n.id)})}}
  const ro=new MutationObserver(()=>{clearTimeout(ro.t);ro.t=setTimeout(attach,120)});
  ['krText','krPdf'].forEach(id=>{const x=$(id);if(x)ro.observe(x,{childList:true})});
  const rz=new ResizeObserver(()=>{if(cv&&cv.style.display!=='none'){size();draw()}});['krText','krPdf'].forEach(id=>{const x=$(id);if(x)rz.observe(x)});
  new MutationObserver(()=>{if(!k.classList.contains('on')&&on)toggle(false);else if(k.classList.contains('on'))setTimeout(attach,300)}).observe(k,{attributes:true,attributeFilter:['class']})}
setTimeout(hook,500);onBodyChange(hook);
if(typeof App2.back==='function'){const _b=App2.back;App2.back=function(){if(on&&$('kr')&&$('kr').classList.contains('on')){toggle(false);return true}return _b.apply(this,arguments)}}
const TR={'Matn yozish':['Текст','Text'],'Sahifaga matn':['Текст на странице','Text on the page'],'Matnni tahrirlash':['Изменить текст','Edit text'],'Izoh yozing…':['Напишите заметку…','Write a note…'],'Qalam va marker':['Перо и маркер','Pen and highlighter'],'Qaydga':['В заметки','To notes'],'Qaydga qoʻshildi':['Добавлено в заметку','Added to note'],'Ochish':['Открыть','Open'],'Sahifadagi qoʻlyozmani oʻchirish':['Стереть рукопись на странице','Clear page ink'],
 'Qoʻlyozma oʻchirildi':['Рукопись стёрта','Ink cleared'],'Qalam rejimi: sahifaga yozing. Varaqlash uchun ✓ ni bosing':['Режим пера: пишите на странице. Чтобы листать, нажмите ✓','Pen mode: write on the page. Tap ✓ to scroll again'],'Yopish':['Закрыть','Close']};
try{for(const k in TR)I18.map.set(k,TR[k])}catch(e){}
window.__o39={toggle,attach,INK:()=>INK};
})();
