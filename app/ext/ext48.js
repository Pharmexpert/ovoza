/* ===================== v9.0 · ext48: Librera uslubidagi pastki panel — sahifa shkalasi + asboblar qatori, audio boshqaruvi 🎧 bilan ochiladi ===================== */
(function(){
const T=s=>{try{return t18(s)}catch(e){return s}};
const MOON='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/></svg>';
const SUN='<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4" fill="none" stroke="currentColor" stroke-width="2"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>';
const o=()=>window.__o34||{};
let aud=false;try{aud=!!JSON.parse(localStorage.getItem('krAud')||'false')}catch(e){}
function setAud(v){aud=v;try{localStorage.setItem('krAud',JSON.stringify(v))}catch(e){}const k=$('kr');if(k)k.classList.toggle('aud',v);const b=$('krAud');if(b){b.classList.toggle('on',v);b.setAttribute('aria-pressed',v)}}
function night(){const S=o().SET;if(!S)return false;const th=S.theme==='auto'?(document.documentElement.dataset.theme==='dark'?'night':'day'):S.theme;return th==='night'||th==='black'}
function thBtn(){const b=$('krNight');if(b){const n=night();b.innerHTML=n?SUN:MOON;b.setAttribute('aria-label',T(n?'Kunduzgi rejim':'Tungi rejim'))}}
function more(){const R=o().R,b=R&&R.b;if(!b)return;const pdf=R.kind==='pdf';
  const items=[];if(pdf&&!R.txt)items.push(['go',T('Sahifaga oʻtish'),R.pg+' / '+R.pages]);
  items.push(['share',T('Faylni yuborish'),pdf&&window.__o47&&window.__o47.hasInk(b.id)?T('Qaydlar bilan yoki asl fayl'):T('Telegram, pochta, Bluetooth…')]);
  items.push(['aa',T('Koʻrinish'),T('Shrift, qator oraligʻi, mavzu')]);
  if(pdf)items.push(['mode',T(R.txt?'Sahifa koʻrinishi':'Matn koʻrinishi'),T(R.txt?'Asl PDF sahifalari':'Ovozli oʻqish uchun qulay')]);
  pickSheet(T('Kitob'),items,null,k=>{
    if(k==='go')o().inSheet(T('Sahifa raqami')+' (1–'+R.pages+')',String(R.pg),'1').then(v=>{const n=parseInt(v,10);if(n>=1&&n<=R.pages)o().gotoPage(n)});
    else if(k==='share'){const B=o().BOOKS()[b.id]||b;if(window.__o47)window.__o47.share(Object.assign({},B,{title:B.title||B.name}));else nat('shareUri',B.uri,B.name)}
    else if(k==='aa')$('krAa').click();else if(k==='mode')$('krMode').click()})}
function build(){const k=$('kr'),bar=$('krBar');if(!k||!bar||bar.dataset.l48)return;bar.dataset.l48=1;
  const tools=document.createElement('div');tools.className='rdtools';tools.setAttribute('role','toolbar');tools.setAttribute('aria-label',T('Oʻqish asboblari'));
  const btn=(id,ic,lab)=>{const b=document.createElement('button');b.className='ib';b.id=id;b.setAttribute('aria-label',T(lab));b.innerHTML=ic;return b};
  const toc=$('krToc'),bm=$('krBm');tools.append(toc,bm);
  const pen=btn('krPen48',svg('pen'),'Qalam va marker');pen.onclick=()=>{const x=$('krInk');if(x)x.click();else if(window.__o39)window.__o39.toggle()};tools.append(pen);
  const nb=btn('krNight',MOON,'Tungi rejim');nb.onclick=()=>{const S=o().SET;S.theme=night()?'day':'night';o().saveSet();o().applyRd();thBtn()};tools.append(nb);
  ['krMode','krZo','krZi'].forEach(id=>{const x=$(id);if(x)tools.append(x)});
  const au=btn('krAud',svg('headset'),'Ovozli oʻqish paneli');au.onclick=()=>setAud(!aud);tools.append(au);
  const mo=btn('krMore',svg('more'),'Yana');mo.onclick=more;tools.append(mo);
  bar.querySelector('.rdprog').after(tools);
  /* ✎ ni sarlavhadan pastga: sarlavhadagi nusxasini yashiramiz */
  const hide=()=>{const x=$('krInk');if(x&&x.parentElement&&x.parentElement.classList.contains('rdtop')&&!x.classList.contains('h48'))x.classList.add('h48');const v=!!(x&&x.classList.contains('on'));if(pen.classList.contains('on')!==v)pen.classList.toggle('on',v)};
  hide();new MutationObserver(hide).observe(k.querySelector('.rdtop'),{subtree:true,attributes:true,attributeFilter:['class'],childList:true});
  /* ovoz boshlansa audio panel oʻzi ochiladi */
  const pl=$('krPlay');new MutationObserver(()=>{if(pl.classList.contains('on')&&!aud)setAud(true)}).observe(pl,{attributes:true,attributeFilter:['class']});
  /* PDF sahifasining oʻrtasiga bosilsa — panellar yashiriladi/ochiladi (Librera kabi) */
  $('krPdf').addEventListener('click',e=>{if(k.classList.contains('inking'))return;const w=$('krWrap').getBoundingClientRect(),y=(e.clientY-w.top)/w.height,x=(e.clientX-w.left)/w.width;
    if(x>.2&&x<.8&&y>.25&&y<.75)k.classList.toggle('imm')});
  setAud(aud);thBtn();i18Tree(bar)}
setTimeout(build,600);onBodyChange(()=>setTimeout(build,60));
new MutationObserver(thBtn).observe(document.documentElement,{attributes:true,attributeFilter:['data-theme']});
const TR={'Kunduzgi rejim':['Дневной режим','Day mode'],'Tungi rejim':['Ночной режим','Night mode'],'Sahifaga oʻtish':['Перейти на страницу','Go to page'],'Qaydlar bilan yoki asl fayl':['С пометками или исходный файл','With annotations or the original file'],
 'Koʻrinish':['Вид','Appearance'],'Shrift, qator oraligʻi, mavzu':['Шрифт, интервал, тема','Font, spacing, theme'],'Sahifa koʻrinishi':['Вид страницы','Page view'],'Matn koʻrinishi':['Текстовый вид','Text view'],'Asl PDF sahifalari':['Исходные страницы PDF','Original PDF pages'],
 'Ovozli oʻqish uchun qulay':['Удобно для чтения вслух','Convenient for read-aloud'],'Kitob':['Книга','Book'],'Sahifa raqami':['Номер страницы','Page number'],'Oʻqish asboblari':['Инструменты чтения','Reading tools'],'Ovozli oʻqish paneli':['Панель чтения вслух','Read-aloud panel'],'Yana':['Ещё','More']};
try{for(const k in TR)if(!I18.map.has(k))I18.map.set(k,TR[k])}catch(e){}
})();
