/* ===================== v10.0 · ext54: M3 dizayn — dinamik rang (Material You), mavzu, ripple, data-atributlar ===================== */
(function(){
const T=s=>{try{return t18(s)}catch(e){return s}};
const R=document.documentElement;
const ACC=[['lapis','#1F3FA8','Toʻq koʻk'],['blue','#2458E6','Koʻk'],['teal','#00796B','Yashil-koʻk'],['coral','#C2410C','Marjon'],['violet','#6A3DE8','Binafsha']];
const reduced=()=>{try{return matchMedia('(prefers-reduced-motion: reduce)').matches}catch(e){return false}};
/* --- rang preset --- */
function getAccent(){const a=LS.get('accent','lapis');return ACC.some(x=>x[0]===a)?a:'lapis'}
function setAccent(a,quiet){if(!ACC.some(x=>x[0]===a))a='lapis';LS.set('accent',a);R.dataset.accent=a;
  try{const c=getComputedStyle(R).getPropertyValue('--md-primary').trim();if(c&&N.setStatusColor)N.setStatusColor(c)}catch(e){}
  if(!quiet){try{vib(15)}catch(e){}}}
R.dataset.accent=getAccent();R.dataset.m3='54';
/* --- mavzu (auto|light|dark) — bazadagi themeMode/themeApply bilan uygʻun --- */
function setTheme(m){m=['auto','light','dark'].includes(m)?m:'auto';
  try{themeMode=m;LS.set('themeMode',m);themeApply()}catch(e){R.dataset.theme=m==='auto'?((N.isDark&&N.isDark())?'dark':'light'):m}}
function getTheme(){try{return themeMode}catch(e){return LS.get('themeMode','auto')}}
/* --- rejim atributi (pro|simple|kids|elder) — ext53 oʻrnatadi; bu yerda faqat yumshoq oʻqish --- */
try{const md=LS.get('appMode',null)||LS.get('mode',null);if(md&&!R.dataset.mode&&['simple','kids','elder'].includes(md))R.dataset.mode=md}catch(e){}
/* --- Sozlamalar: «Rang» qatori (Ilova mavzusi segmentidan keyin) --- */
function accRow(){const cur=getAccent();
  return '<h4 id="sgAccH">'+T('Asosiy rang')+'</h4><div class="accs" id="sgAcc" role="radiogroup" aria-label="'+T('Asosiy rang')+'">'+
    ACC.map(([k,c,n])=>'<button class="accd" data-a="'+k+'" role="radio" aria-checked="'+(k===cur)+'" aria-label="'+T(n)+'" style="--c:'+c+'"><i></i><span>'+T(n)+'</span></button>').join('')+'</div>'}
try{if(typeof setRender==='function'){const _s54=setRender;setRender=function(){const r=_s54.apply(this,arguments);try{
  const seg=$('sgTh');if(seg&&!$('sgAcc')){seg.insertAdjacentHTML('afterend',accRow());
    $('sgAcc').onclick=e=>{const b=e.target.closest('.accd');if(!b)return;setAccent(b.dataset.a);$('sgAcc').querySelectorAll('.accd').forEach(x=>x.setAttribute('aria-checked',String(x===b)));
      try{toast(T('Rang')+': '+T(ACC.find(x=>x[0]===b.dataset.a)[2]))}catch(e){}}}
  }catch(e){try{console.error('ext54 set',e)}catch(x){}}return r}}}catch(e){}
/* --- Ripple --- */
const RSEL='.tb,.tile,.row1,.pfqr,.pfw,.gsi,.ib,#tabbar button,.qdq button,.chips>button,.kttabs>button,.onb-btn,.onb-opt,.fab,.accd,.plan li button,.unit,.lesson,.gitem,.ritem,.aui,.lbk .cv,.qn .qth,.pwo,.seg button';
function ripple(e){if(e.button&&e.button!==0)return;if(reduced())return;
  const h=e.target.closest&&e.target.closest(RSEL);if(!h||h.disabled||h.classList.contains('skel'))return;
  const cs=getComputedStyle(h);if(cs.position==='static')h.style.position='relative';if(cs.overflow==='visible')h.style.overflow='hidden';
  const r=h.getBoundingClientRect(),d=Math.max(r.width,r.height)*2,s=document.createElement('span');s.className='rp';
  s.style.cssText='width:'+d+'px;height:'+d+'px;left:'+(e.clientX-r.left-d/2)+'px;top:'+(e.clientY-r.top-d/2)+'px';
  h.querySelectorAll('.rp').forEach(x=>{if(h.querySelectorAll('.rp').length>2)x.remove()});
  h.appendChild(s);s.addEventListener('animationend',()=>s.remove(),{once:true});setTimeout(()=>{if(s.parentNode)s.remove()},700)}
document.addEventListener('pointerdown',ripple,{passive:true,capture:true});
/* --- CSS: rang tanlagich (kichik, shu modulga tegishli) --- */
const st=document.createElement('style');st.textContent=
 '.accs{display:flex;gap:10px;padding:4px 16px 14px;flex-wrap:wrap}'+
 '.accd{display:flex;flex-direction:column;align-items:center;gap:6px;min-width:64px;min-height:64px;padding:6px 4px;border-radius:var(--md-radius-s,12px);color:var(--muted);font-size:12px;position:relative;overflow:hidden}'+
 '.accd i{width:32px;height:32px;border-radius:50%;background:var(--c);box-shadow:0 0 0 2px var(--surface),0 0 0 3px transparent;transition:box-shadow .15s}'+
 '.accd[aria-checked="true"]{color:var(--ink);font-weight:600}.accd[aria-checked="true"] i{box-shadow:0 0 0 3px var(--surface),0 0 0 5px var(--c)}'+
 '.accd[aria-checked="true"] i::after{content:"✓";color:#fff;display:grid;place-items:center;width:100%;height:100%;font-size:16px;font-weight:700}';
document.head.appendChild(st);
window.__o54={ACC,getAccent,setAccent,setTheme,getTheme,ripple,toast:(m,a,f)=>{try{toast(m,a,f)}catch(e){}}};
const TR={'Asosiy rang':['Основной цвет','Accent colour'],'Rang':['Цвет','Colour'],'Koʻk':['Синий','Blue'],'Toʻq koʻk':['Тёмно-синий','Deep blue'],'Yashil-koʻk':['Бирюзовый','Teal'],'Marjon':['Коралловый','Coral'],'Binafsha':['Фиолетовый','Violet']};
try{for(const k in TR)if(!I18.map.has(k))I18.map.set(k,TR[k])}catch(e){}
})();
