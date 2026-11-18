/* ===================== v8.5 · ext26: tezlik — soʻz oynasi indeksini oldindan (fon rejimida) tayyorlash ===================== */
(function(){
/* xrBuild() barcha ~47 000 misol gapini indekslaydi: ilgari birinchi soʻz oynasi ochilganda bir necha soniya qotish boʻlardi.
   Endi u ilova ochilgandan keyin, foydalanuvchi hech narsa bosmayotgan paytda tayyorlanadi. */
const warm=()=>{try{const t=performance.now();idxBuild();xrBuild();window.__xrMs=Math.round(performance.now()-t)}catch(e){window.__xrErr=String(e)}};
const idle=window.requestIdleCallback||(f=>setTimeout(f,1));
setTimeout(()=>idle(warm,{timeout:4000}),1200);
window.__qaXr={warm};
})();
