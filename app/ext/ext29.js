/* ===================== v8.5 · ext29: pastki panel — tor ekran yoki katta shriftda qisqa nomlar ===================== */
(function(){
const SHORT={hub:'Menyu',main:'Daftar'};
try{const pt=(window.OVZ_PRODUCT||{}).tabs;if(Array.isArray(pt))pt.forEach(x=>{delete SHORT[x[0]]})}catch(e){}
const T={'Markaz':['Центр','Hub'],'Menyu':['Меню','Menu'],'Daftar':['Блокнот','Notes']};for(const k in T)I18.map.set(k,T[k]);
function apply(){const bar=$('tabbar');if(!bar)return false;
  bar.querySelectorAll('button[data-t]').forEach(b=>{const s=SHORT[b.dataset.t],l=b.querySelector('.tbl');if(!s||!l||l.querySelector('.ts'))return;
    const full=l.innerHTML;l.innerHTML='<span class="tl">'+full+'</span><span class="ts">'+s+'</span>';b.setAttribute('aria-label',l.querySelector('.tl').textContent)});
  const short=(typeof fontScale!=='undefined'&&fontScale>=1.15)||innerWidth<480;document.documentElement.classList.toggle('tbshort',short);i18Tree(bar);return true}
let n=0;const t=setInterval(()=>{if(apply()||++n>40)clearInterval(t)},150);
addEventListener('resize',apply);
const _af29=applyFont;applyFont=function(){_af29.apply(this,arguments);try{apply()}catch(e){}};
})();
