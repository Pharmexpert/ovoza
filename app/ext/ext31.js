/* ===================== v8.5 · ext31: takror lugʻat yozuvlari oʻquv natijasini boʻlishadi ===================== */
(function(){
/* 134 ta yozuv juftligi (inglizcha soʻz, turkum va oʻzbekcha tarjima bir xil) turli darajalarda yoki bitta darajada ikki marta uchraydi.
   Indekslar (A1:477 kabi) kurs va sinonim bogʻlanishlarida ishlatilgani uchun ular oʻchirilmaydi: biri oʻrganilsa, qolganlari ham shu holatni oladi. */
let TW=null;
const key=e=>String(e.en||'').toLowerCase().trim()+'|'+(e.pos||'')+'|'+String(e.uz||'').toLowerCase().trim();
function twins(){if(TW)return TW;TW=new Map();const g=new Map();baseLoad().forEach(e=>{const k=key(e);if(!g.has(k))g.set(k,[]);g.get(k).push(e)});
  g.forEach(a=>{if(a.length>1)a.forEach(e=>TW.set(e.k,a))});return TW}
const better=(a,b)=>!b||(a&&(a[1]>b[1]||(a[1]===b[1]&&a[0]>b[0])));
function syncAll(){let n=0;const seen=new Set();twins().forEach(a=>{if(seen.has(a))return;seen.add(a);let best=null;a.forEach(e=>{const p=prog[e.k];if(better(p,best))best=p});
  if(best)a.forEach(e=>{const p=prog[e.k];if(!p||p[0]!==best[0]||p[1]!==best[1]){prog[e.k]=best.slice();n++}})});if(n)progSave();window.__twSync=n;return n}
const _setP31=setP;setP=function(e,st,box,due){_setP31.apply(this,arguments);try{const a=e&&e.k&&twins().get(e.k);if(a)a.forEach(t=>{if(t!==e){if(st===0)delete prog[t.k];else prog[t.k]=[st,box,due]}});if(a)progSave()}catch(x){}};
(window.requestIdleCallback||(f=>setTimeout(f,1)))(()=>{try{syncAll()}catch(x){}},{timeout:6000});
window.__qa=window.__qa||{};window.__qa.twins=()=>{const t=twins();return [...new Set(t.values())].map(a=>a.map(e=>e.k))};window.__qa.prog=k=>prog[k];window.__qa.setP=(k,st,b,d)=>{const e=baseLoad().find(x=>x.k===k);setP(e,st,b,d)};
})();
