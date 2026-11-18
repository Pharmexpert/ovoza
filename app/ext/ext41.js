/* ===================== v8.7 · ext41: hujjat skaneri (chetlarni topish, perspektiva, filtrlar, koʻp sahifa) va PDF yaratish ===================== */
(function(){
const T=s=>{try{return t18(s)}catch(e){return s}};
const Q=()=>window.__o37;
/* ---------- PDF (JPEG sahifalar) ---------- */
function b64bin(d){return atob(d.replace(/^data:[^,]+,/,''))}
function makePdf(pages){// pages: [{jpg:dataURL,w,h}]
  let out='%PDF-1.4\n%\xE2\xE3\xCF\xD3\n';const off=[];const obj=(n,body)=>{off[n]=out.length;out+=n+' 0 obj\n'+body+'\nendobj\n'};
  const n=pages.length,kids=[];let id=3;const plan=pages.map(()=>{const p={pg:id,ct:id+1,im:id+2};id+=3;kids.push(p.pg+' 0 R');return p});
  obj(1,'<< /Type /Catalog /Pages 2 0 R >>');obj(2,'<< /Type /Pages /Kids ['+kids.join(' ')+'] /Count '+n+' >>');
  pages.forEach((p,i)=>{const P=plan[i],W=595.28,H=841.89,r=Math.min(W/p.w,H/p.h),w=p.w*r,h=p.h*r,x=(W-w)/2,y=(H-h)/2;
    obj(P.pg,'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 '+W+' '+H+'] /Resources << /XObject << /Im'+i+' '+P.im+' 0 R >> >> /Contents '+P.ct+' 0 R >>');
    const cs='q '+w.toFixed(2)+' 0 0 '+h.toFixed(2)+' '+x.toFixed(2)+' '+y.toFixed(2)+' cm /Im'+i+' Do Q';obj(P.ct,'<< /Length '+cs.length+' >>\nstream\n'+cs+'\nendstream');
    const bin=b64bin(p.jpg);obj(P.im,'<< /Type /XObject /Subtype /Image /Width '+p.w+' /Height '+p.h+' /ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode /Length '+bin.length+' >>\nstream\n'+bin+'\nendstream')});
  const xr=out.length;let x='xref\n0 '+(id)+'\n0000000000 65535 f \n';for(let k=1;k<id;k++)x+=String(off[k]).padStart(10,'0')+' 00000 n \n';
  out+=x+'trailer\n<< /Size '+id+' /Root 1 0 R >>\nstartxref\n'+xr+'\n%%EOF';
  return b64join(out)}
function b64join(s){let r='';const CH=3*16384;for(let i=0;i<s.length;i+=CH){let part='';const e=Math.min(s.length,i+CH);for(let j=i;j<e;j++)part+=String.fromCharCode(s.charCodeAt(j)&255);r+=btoa(part)}return r}
function savePdf(name,pages){if(!N.saveB64){toast(T('Ilovaning yangi versiyasi kerak'));return}try{N.saveB64(name.replace(/[\\/:*?"<>|]+/g,'_')+'.pdf','application/pdf',makePdf(pages))}catch(e){toast('PDF: '+e.message)}}
setTimeout(()=>{if(window.App)window.App.onSaveB=(st,v)=>{if(st==='ok')toast(T('Saqlandi')+': '+(v||''));else if(st==='err')toast(T('Saqlab boʻlmadi')+': '+(v||''))}},120);
const imgOf=src=>new Promise((ok,no)=>{const i=new Image();i.onload=()=>ok(i);i.onerror=no;i.src=src});
/* ---------- qaydni PDF ga ---------- */
let h2c=null;function loadH2c(){return h2c||(h2c=new Promise((ok,no)=>{const s=document.createElement('script');s.src='js/html2canvas.min.js';s.onload=()=>ok(window.html2canvas);s.onerror=()=>no(new Error('html2canvas'));document.head.appendChild(s)}))}
/* html2canvas zamonaviy rang funksiyalarini (color-mix → color(srgb…)) tushunmaydi: klonda ularni rgba ga almashtiramiz */
const cvx=document.createElement('canvas').getContext('2d');
function rgb(v){if(!v||!/color\(|color-mix|oklch|lab\(/.test(v))return v;try{cvx.clearRect(0,0,1,1);cvx.fillStyle='#000';cvx.fillStyle=v;cvx.fillRect(0,0,1,1);const d=cvx.getImageData(0,0,1,1).data;return 'rgba('+d[0]+','+d[1]+','+d[2]+','+(d[3]/255).toFixed(3)+')'}catch(e){return 'transparent'}}
function fixColors(doc){const w=doc.defaultView;doc.querySelectorAll('*').forEach(el=>{const cs=w.getComputedStyle(el);
  ['color','backgroundColor','borderTopColor','borderRightColor','borderBottomColor','borderLeftColor','outlineColor','textDecorationColor','columnRuleColor','caretColor','fill','stroke'].forEach(k=>{const v=cs[k];if(v&&/color\(|color-mix|oklch|lab\(/.test(v))el.style[k]=rgb(v)});
  if(/color\(|color-mix/.test(cs.boxShadow))el.style.boxShadow='none';if(/color\(|color-mix/.test(cs.backgroundImage))el.style.backgroundImage='none'})}
async function notePdf(){const pg=$('qePg'),E=Q().E();if(!pg||!E)return;Q().saveNote();toast(T('PDF tayyorlanmoqda…'));
  try{const h=await loadH2c();pg.classList.add('qexport');const sel=getSelection();try{sel.removeAllRanges()}catch(e){}
    const c=await h(pg,{scale:Math.min(2,1240/pg.clientWidth),backgroundColor:'#ffffff',logging:false,useCORS:true,onclone:fixColors});pg.classList.remove('qexport');
    const W=c.width,PH=Math.round(W*1.414),pages=[];for(let y=0;y<c.height;y+=PH){const hh=Math.min(PH,c.height-y);if(hh<40&&pages.length)break;const p=document.createElement('canvas');p.width=W;p.height=PH;const g=p.getContext('2d');g.fillStyle='#fff';g.fillRect(0,0,W,PH);g.drawImage(c,0,y,W,hh,0,0,W,hh);pages.push({jpg:p.toDataURL('image/jpeg',.88),w:W,h:PH})}
    savePdf(E.n.title||T('Qayd'),pages)}catch(e){pg.classList.remove('qexport');toast(T('PDF yaratib boʻlmadi')+': '+e.message)}}
/* ---------- skaner ---------- */
let S=null;// {pages:[{src,q,rot,f}], i, cb}
function ensure(){if($('scn'))return;const s=document.createElement('section');s.id='scn';s.className='screen';
  s.innerHTML='<div class="top"><button class="ib" id="scnX" aria-label="Yopish">'+svg('x')+'</button><h2>'+T('Hujjatni skanerlash')+'</h2><button class="ib" id="scnRot" aria-label="Aylantirish">'+svg('refresh')+'</button></div>'+
   '<div class="scnv" id="scnV"><canvas id="scnC"></canvas></div><div class="chips scnf" id="scnF"></div><div class="scnp" id="scnP"></div>'+
   '<div class="rowb scnb"><button class="tb grow" id="scnMore">'+svg('cam')+'<span>'+T('Yana sahifa')+'</span></button><button class="tb pri grow" id="scnOk">'+svg('check')+'<span>'+T('Tayyor')+'</span></button></div>';
  document.body.appendChild(s);$('scnX').onclick=()=>{S=null;scr('scn',false)};$('scnRot').onclick=()=>{cur().rot=((cur().rot||0)+90)%360;cur().q=null;load()};
  $('scnMore').onclick=async()=>{const d=await Q().want('camera');if(d){S.pages.push({src:d,f:'doc'});S.i=S.pages.length-1;load()}};
  $('scnOk').onclick=finish;$('scnF').onclick=e=>{const b=e.target.closest('button');if(b){cur().f=b.dataset.f;chips()}};bindDrag();i18Tree(s)}
const cur=()=>S.pages[S.i];
let IMG=null,view={s:1,ox:0,oy:0};
async function load(){const p=cur();let im=await imgOf(p.src);if(p.rot){const c=document.createElement('canvas'),r=p.rot%180;c.width=r?im.height:im.width;c.height=r?im.width:im.height;const g=c.getContext('2d');g.translate(c.width/2,c.height/2);g.rotate(p.rot*Math.PI/180);g.drawImage(im,-im.width/2,-im.height/2);im=await imgOf(c.toDataURL('image/jpeg',.9))}
  IMG=im;if(!p.q)p.q=detect(im);draw();chips();thumbs()}
function chips(){const F=[['orig',T('Asl rang')],['gray',T('Kulrang')],['doc',T('Hujjat (oq-qora)')]];$('scnF').innerHTML=F.map(([k,l])=>'<button data-f="'+k+'" class="'+(cur().f===k?'on':'')+'">'+l+'</button>').join('')}
function thumbs(){$('scnP').innerHTML=S.pages.map((p,i)=>'<button data-i="'+i+'" class="'+(i===S.i?'on':'')+'" style="background-image:url('+p.src+')"><b>'+(i+1)+'</b></button>').join('');
  $('scnP').querySelectorAll('[data-i]').forEach(b=>b.onclick=()=>{S.i=+b.dataset.i;load()})}
function draw(){const c=$('scnC'),V=$('scnV'),W=V.clientWidth,H=V.clientHeight,s=Math.min(W/IMG.width,H/IMG.height);c.width=W;c.height=H;view={s,ox:(W-IMG.width*s)/2,oy:(H-IMG.height*s)/2};
  const g=c.getContext('2d');g.clearRect(0,0,W,H);g.drawImage(IMG,view.ox,view.oy,IMG.width*s,IMG.height*s);const q=cur().q.map(([x,y])=>[view.ox+x*s,view.oy+y*s]);
  g.fillStyle='rgba(0,0,0,.35)';g.beginPath();g.rect(0,0,W,H);g.moveTo(q[0][0],q[0][1]);for(let i=3;i>=0;i--)g.lineTo(q[i][0],q[i][1]);g.closePath();g.fill('evenodd');
  g.strokeStyle='#3B9EFF';g.lineWidth=2.5;g.beginPath();q.forEach((p,i)=>i?g.lineTo(p[0],p[1]):g.moveTo(p[0],p[1]));g.closePath();g.stroke();
  q.forEach(p=>{g.fillStyle='#fff';g.beginPath();g.arc(p[0],p[1],13,0,7);g.fill();g.strokeStyle='#3B9EFF';g.lineWidth=3;g.stroke()})}
function bindDrag(){const c=$('scnC');let k=-1;
  c.addEventListener('pointerdown',e=>{const r=c.getBoundingClientRect(),x=e.clientX-r.left,y=e.clientY-r.top;let best=900;cur().q.forEach(([qx,qy],i)=>{const d=(view.ox+qx*view.s-x)**2+(view.oy+qy*view.s-y)**2;if(d<best*4){best=d/4;k=i}});if(k>=0){c.setPointerCapture(e.pointerId);e.preventDefault()}});
  c.addEventListener('pointermove',e=>{if(k<0)return;const r=c.getBoundingClientRect();const x=(e.clientX-r.left-view.ox)/view.s,y=(e.clientY-r.top-view.oy)/view.s;cur().q[k]=[Math.max(0,Math.min(IMG.width,x)),Math.max(0,Math.min(IMG.height,y))];draw()});
  const up=()=>{k=-1};c.addEventListener('pointerup',up);c.addEventListener('pointercancel',up);window.addEventListener('resize',()=>{if(S&&IMG)draw()})}
/* chetlarni topish: kichraytirilgan tasvirda yorugʻ (qogʻoz) hududi, Otsu chegarasi, eng katta bogʻlangan qism, burchaklar */
function detect(im){const s=Math.min(1,240/Math.max(im.width,im.height)),w=Math.max(8,Math.round(im.width*s)),h=Math.max(8,Math.round(im.height*s));
  const c=document.createElement('canvas');c.width=w;c.height=h;const g=c.getContext('2d');g.drawImage(im,0,0,w,h);const fb=[[im.width*.05,im.height*.05],[im.width*.95,im.height*.05],[im.width*.95,im.height*.95],[im.width*.05,im.height*.95]];
  try{const d=g.getImageData(0,0,w,h).data,Y=new Float32Array(w*h),hist=new Array(256).fill(0);for(let i=0;i<w*h;i++){const y=d[i*4]*.3+d[i*4+1]*.59+d[i*4+2]*.11;Y[i]=y;hist[y|0]++}
    let sum=0;for(let i=0;i<256;i++)sum+=i*hist[i];let sB=0,wB=0,best=0,th=128;for(let t=0;t<256;t++){wB+=hist[t];if(!wB)continue;const wF=w*h-wB;if(!wF)break;sB+=t*hist[t];const mB=sB/wB,mF=(sum-sB)/wF,v=wB*wF*(mB-mF)**2;if(v>best){best=v;th=t}}
    const lab=new Int32Array(w*h).fill(-1);let bigN=0,big=-1,id=0;const st=[];
    for(let i=0;i<w*h;i++){if(Y[i]<=th||lab[i]>=0)continue;let n=0;st.push(i);lab[i]=id;while(st.length){const p=st.pop();n++;const x=p%w,y=(p/w)|0;for(const q of [x>0?p-1:-1,x<w-1?p+1:-1,y>0?p-w:-1,y<h-1?p+w:-1])if(q>=0&&lab[q]<0&&Y[q]>th){lab[q]=id;st.push(q)}}if(n>bigN){bigN=n;big=id}id++}
    if(bigN<w*h*.12||bigN>w*h*.97)return fb;let a=[1e9,0],b=[-1e9,0],cc=[-1e9,0],dd=[1e9,0];const P=[[0,0],[0,0],[0,0],[0,0]];
    for(let i=0;i<w*h;i++){if(lab[i]!==big)continue;const x=i%w,y=(i/w)|0;if(x+y<a[0]){a=[x+y];P[0]=[x,y]}if(x-y>b[0]){b=[x-y];P[1]=[x,y]}if(x+y>cc[0]){cc=[x+y];P[2]=[x,y]}if(x-y<dd[0]){dd=[x-y];P[3]=[x,y]}}
    return P.map(([x,y])=>[x/s,y/s])}catch(e){return fb}}
/* perspektivani tekislash */
function homography(src,dst){const A=[],B=[];for(let i=0;i<4;i++){const [x,y]=dst[i],[u,v]=src[i];A.push([x,y,1,0,0,0,-u*x,-u*y]);B.push(u);A.push([0,0,0,x,y,1,-v*x,-v*y]);B.push(v)}
  for(let c=0;c<8;c++){let m=c;for(let r=c+1;r<8;r++)if(Math.abs(A[r][c])>Math.abs(A[m][c]))m=r;[A[c],A[m]]=[A[m],A[c]];[B[c],B[m]]=[B[m],B[c]];
    for(let r=0;r<8;r++){if(r===c)continue;const f=A[r][c]/A[c][c];for(let k=c;k<8;k++)A[r][k]-=f*A[c][k];B[r]-=f*B[c]}}return B.map((b,i)=>b/A[i][i])}
function warp(im,q,f){const dist=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);let W=Math.max(dist(q[0],q[1]),dist(q[3],q[2])),H=Math.max(dist(q[0],q[3]),dist(q[1],q[2]));const k=Math.min(1,1754/Math.max(W,H));W=Math.round(W*k);H=Math.round(H*k);
  const sc=document.createElement('canvas');sc.width=im.width;sc.height=im.height;const sg=sc.getContext('2d');sg.drawImage(im,0,0);const sd=sg.getImageData(0,0,im.width,im.height).data;
  const h=homography(q,[[0,0],[W,0],[W,H],[0,H]]),oc=document.createElement('canvas');oc.width=W;oc.height=H;const og=oc.getContext('2d'),od=og.createImageData(W,H),o=od.data,iw=im.width,ih=im.height;
  for(let y=0;y<H;y++)for(let x=0;x<W;x++){const z=h[6]*x+h[7]*y+1,u=(h[0]*x+h[1]*y+h[2])/z,v=(h[3]*x+h[4]*y+h[5])/z;const xi=u|0,yi=v|0,j=(y*W+x)*4;
    if(xi<0||yi<0||xi>=iw-1||yi>=ih-1){o[j]=o[j+1]=o[j+2]=255;o[j+3]=255;continue}const fx=u-xi,fy=v-yi,i0=(yi*iw+xi)*4,i1=i0+4,i2=i0+iw*4,i3=i2+4;
    for(let ch=0;ch<3;ch++)o[j+ch]=(sd[i0+ch]*(1-fx)+sd[i1+ch]*fx)*(1-fy)+(sd[i2+ch]*(1-fx)+sd[i3+ch]*fx)*fy;o[j+3]=255}
  og.putImageData(od,0,0);if(f!=='orig')filter(oc,f);return {jpg:oc.toDataURL('image/jpeg',.85),w:W,h:H}}
function filter(c,f){const g=c.getContext('2d'),W=c.width,H=c.height,im=g.getImageData(0,0,W,H),a=im.data;
  if(f==='gray'){for(let i=0;i<a.length;i+=4){const y=a[i]*.3+a[i+1]*.59+a[i+2]*.11;a[i]=a[i+1]=a[i+2]=y}g.putImageData(im,0,0);return}
  const s=document.createElement('canvas');s.width=Math.max(4,W>>4);s.height=Math.max(4,H>>4);const sg=s.getContext('2d');sg.drawImage(c,0,0,s.width,s.height);const b=document.createElement('canvas');b.width=W;b.height=H;const bg=b.getContext('2d');bg.imageSmoothingQuality='high';bg.drawImage(s,0,0,W,H);
  const bd=bg.getImageData(0,0,W,H).data;for(let i=0;i<a.length;i+=4){const y=a[i]*.3+a[i+1]*.59+a[i+2]*.11,bl=bd[i]*.3+bd[i+1]*.59+bd[i+2]*.11||1;let v=y/bl*255;v=v>215?255:v<60?0:(v-60)*255/155;a[i]=a[i+1]=a[i+2]=v}g.putImageData(im,0,0)}
async function finish(){toast(T('Sahifalar tayyorlanmoqda…'));const out=[];for(const p of S.pages){let im=await imgOf(p.src);if(p.rot){const c=document.createElement('canvas'),r=p.rot%180;c.width=r?im.height:im.width;c.height=r?im.width:im.height;const g=c.getContext('2d');g.translate(c.width/2,c.height/2);g.rotate(p.rot*Math.PI/180);g.drawImage(im,-im.width/2,-im.height/2);im=await imgOf(c.toDataURL('image/jpeg',.9))}
    out.push(warp(im,p.q||detect(im),p.f||'doc'))}
  const cb=S.cb;pickSheet(T('Skan')+' · '+out.length+' '+T('sahifa'),[['note',T('Qaydga qoʻshish')],['pdf',T('PDF fayl sifatida saqlash')],['both',T('Ikkalasi ham')]],null,k=>{
    if(k!=='pdf'&&cb)cb(out);if(k!=='note')savePdf(T('Skan')+' '+new Date().toISOString().slice(0,10),out);S=null;scr('scn',false)})}
async function start(cb){const d=await Q().want('camera');if(!d)return;ensure();S={pages:[{src:d,f:'doc'}],i:0,cb};scr('scn');setTimeout(load,60)}
if(typeof App2.back==='function'){const _b=App2.back;App2.back=function(){if($('scn')&&$('scn').classList.contains('on')&&!document.querySelector('#pkSheet.on')){S=null;scr('scn',false);return true}return _b.apply(this,arguments)}}
const TR={'Yana sahifa':['Ещё страница','Add page'],'Tayyor':['Готово','Done'],'Asl rang':['Оригинал','Original'],'Kulrang':['Оттенки серого','Greyscale'],'Hujjat (oq-qora)':['Документ (ч/б)','Document (B/W)'],'Sahifalar tayyorlanmoqda…':['Готовлю страницы…','Preparing pages…'],
 'Skan':['Скан','Scan'],'sahifa':['стр.','pages'],'Qaydga qoʻshish':['Добавить в заметку','Add to note'],'PDF fayl sifatida saqlash':['Сохранить как PDF','Save as PDF'],'Ikkalasi ham':['И то, и другое','Both'],'PDF tayyorlanmoqda…':['Готовлю PDF…','Making PDF…'],
 'PDF yaratib boʻlmadi':['Не удалось создать PDF','Could not create PDF'],'Saqlandi':['Сохранено','Saved'],'Saqlab boʻlmadi':['Не удалось сохранить','Could not save'],'Qayd':['Заметка','Note'],'PDF sifatida saqlash':['Сохранить как PDF','Save as PDF']};
try{for(const k in TR)I18.map.set(k,TR[k])}catch(e){}
window.__scan={start,notePdf,makePdf,savePdf,detect,warp};
})();
