/* ext70 (10.2.1): diktovkada past ishonch bilan tanilgan soʻzlar — matn ostida «Tekshiring» qatori (chip). Bosilsa, soʻz matnda
   belgilanadi va darhol tuzatish mumkin. Ishonch Vosk natijasidagi «result[].conf» dan (MainActivity: recognizer.setWords(true)). */
(function(){
const T=s=>{try{return t18(s)}catch(e){return s}};
const LOW=0.6, MAX=12; let UNC=[];
function bar(){let b=document.getElementById('uncBar');const tx=document.getElementById('text');if(!tx)return null;
  if(!b){b=document.createElement('div');b.id='uncBar';b.className='uncbar';tx.after(b)}return b}
function render(){const b=bar();if(!b)return;const tx=document.getElementById('text');
  UNC=UNC.filter(w=>tx&&tx.value.toLowerCase().includes(w.toLowerCase()));
  if(!UNC.length){b.hidden=true;b.innerHTML='';return}
  b.hidden=false;b.innerHTML='<span class="ul">'+T('Tekshiring')+':</span>'+UNC.map((w,i)=>'<button class="uc" data-i="'+i+'">'+w.replace(/[<>&"]/g,'')+'</button>').join('')+'<button class="ux" aria-label="'+T('Yopish')+'">×</button>';
  b.querySelectorAll('.uc').forEach(x=>x.onclick=()=>pick(UNC[+x.dataset.i]));b.querySelector('.ux').onclick=()=>{UNC=[];render()}}
function pick(w){const tx=document.getElementById('text');if(!tx)return;const v=tx.value.toLowerCase(),k=v.lastIndexOf(w.toLowerCase());if(k<0){render();return}
  tx.focus();tx.setSelectionRange(k,k+w.length);UNC=UNC.filter(x=>x!==w);setTimeout(render,50)}
try{const A=window.App,_r=A.onResult;A.onResult=function(j){let low=[];
  try{const o=JSON.parse(j);if(Array.isArray(o.result))low=o.result.filter(r=>typeof r.conf==='number'&&r.conf<LOW&&String(r.word||'').length>2).map(r=>String(r.word))}catch(e){}
  const r=_r.apply(this,arguments);
  if(low.length){for(const w of low)if(!UNC.includes(w))UNC.push(w);UNC=UNC.slice(-MAX);setTimeout(render,30)}
  return r}}catch(e){}
document.addEventListener('input',e=>{if(e.target&&e.target.id==='text'&&UNC.length)render()});
const st=document.createElement('style');st.textContent='.uncbar{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:6px 0 2px;font-size:13px}.uncbar .ul{opacity:.7}.uncbar .uc{border:1px dashed #d08a00;background:rgba(255,183,0,.12);color:inherit;border-radius:12px;padding:3px 10px;font:inherit}.uncbar .ux{border:0;background:none;color:inherit;opacity:.6;font-size:16px;padding:0 6px}';
document.head.appendChild(st);
try{const m={'Tekshiring':['Проверьте','Check'],'Yopish':['Закрыть','Close']};for(const k in m)I18.map.set(k,m[k])}catch(e){}
window.__o70={render,get:()=>UNC.slice()};
})();
