/* ===================== 8.7: yagona body kuzatuvchisi — kengaytmalar oʻz ilgaklarini shu yerga qoʻshadi (bitta MutationObserver, kadr boʻyicha jamlanadi) ===================== */
const BODY_HOOKS=[];let bhRaf=0;
function onBodyChange(fn){BODY_HOOKS.push(fn);if(BODY_HOOKS.length===1)new MutationObserver(()=>{if(bhRaf)return;bhRaf=requestAnimationFrame(()=>{bhRaf=0;for(const f of BODY_HOOKS){try{f()}catch(e){}}})}).observe(document.body,{childList:true})}
/* ===================== v8.5 · ext22: ilova uslubidagi tasdiqlash/kiritish oynalari + undo ===================== */
(function(){
/** askSheet(title, msg, {ok, cancel, danger}) → Promise<boolean>. Orqaga tugmasi/Escape = bekor. */
window.askSheet=function(title,msg,o){o=o||{};return new Promise(res=>{
  let sh=$('askSheet');if(!sh){sh=document.createElement('div');sh.id='askSheet';sh.className='pksh';document.body.appendChild(sh);}
  const done=v=>{if(!sh.classList.contains('on'))return;sh.classList.remove('on');sh.onclick=null;window.__askOpen=null;setTimeout(()=>res(v),120)};
  sh.innerHTML='<div class="pkb ask"><h4>'+esc(title)+'</h4>'+(msg?'<p class="askm">'+esc(msg).replace(/\n/g,'<br>')+'</p>':'')+
    '<div class="askb"><button class="tb" id="askNo">'+esc(o.cancel||'Bekor qilish')+'</button><button class="tb pri'+(o.danger?' dng':'')+'" id="askOk">'+esc(o.ok||'Ha')+'</button></div></div>';
  sh.onclick=e=>{if(e.target===sh)done(false)};
  sh.querySelector('#askNo').onclick=()=>done(false);sh.querySelector('#askOk').onclick=()=>{vib(12);done(true)};
  window.__askOpen=()=>done(false);i18Tree(sh);requestAnimationFrame(()=>sh.classList.add('on'));
  setTimeout(()=>{try{sh.querySelector(o.danger?'#askNo':'#askOk').focus()}catch(e){}},250)})};
/** askInput(title, value, {ok, placeholder}) → Promise<string|null> */
window.askInput=function(title,val,o){o=o||{};return new Promise(res=>{
  let sh=$('askSheet');if(!sh){sh=document.createElement('div');sh.id='askSheet';sh.className='pksh';document.body.appendChild(sh);}
  const done=v=>{if(!sh.classList.contains('on'))return;sh.classList.remove('on');sh.onclick=null;window.__askOpen=null;setTimeout(()=>res(v),120)};
  sh.innerHTML='<div class="pkb ask"><h4>'+esc(title)+'</h4><input class="askin" id="askIn" type="text" maxlength="120" placeholder="'+esc(o.placeholder||'')+'">'+
    '<div class="askb"><button class="tb" id="askNo">'+esc(o.cancel||'Bekor qilish')+'</button><button class="tb pri" id="askOk">'+esc(o.ok||'Saqlash')+'</button></div></div>';
  const inp=sh.querySelector('#askIn');inp.value=val||'';
  sh.onclick=e=>{if(e.target===sh)done(null)};
  sh.querySelector('#askNo').onclick=()=>done(null);
  const ok=()=>{const t=inp.value.trim();if(!t){inp.focus();return}vib(12);done(t)};
  sh.querySelector('#askOk').onclick=ok;inp.onkeydown=e=>{if(e.key==='Enter'){e.preventDefault();ok()}};
  window.__askOpen=()=>done(null);i18Tree(sh);requestAnimationFrame(()=>{sh.classList.add('on');setTimeout(()=>{inp.focus();inp.select()},260)})})};
/* Orqaga tugmasi va Escape ask-oynani yopadi */
if(typeof App2!=='undefined'&&typeof App2.back==='function'){const _bk22=App2.back;App2.back=function(){if(window.__askOpen){window.__askOpen();return true}return _bk22.apply(this,arguments)}}
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&window.__askOpen)window.__askOpen()});
})();
