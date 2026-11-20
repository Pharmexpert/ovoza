/* ===================== 10.1.3 · ext60: onboarding animatsiyasi =====================
   11.10 (Akmal, 21.11.2026): «Knopkani bosgandagi ovoz va dastur ishga tushgandagi ovoz kerak emas» —
   tugma tovushi, tanishuv musiqasi, musiqa tugmasi va Sozlamalardagi «Tovushlar» boʻlimi butunlay olib tashlandi.
   Ilova oʻzi hech qanday tovush chiqarmaydi (faqat foydalanuvchi soʻragan oʻqish/audio ijrosi). WebAudio konteksti yaratilmaydi. */
(function(){
const RM=()=>{try{return matchMedia('(prefers-reduced-motion: reduce)').matches}catch(e){return false}};
/* har bir onboarding qadami yumshoq paydo boʻladi */
function hookBody(){const B=$('onbBody');if(!B||B.__a)return;B.__a=1;new MutationObserver(()=>{if(RM())return;B.classList.remove('onbAnim');void B.offsetWidth;B.classList.add('onbAnim')}).observe(B,{childList:true})}
setInterval(hookBody,700);
try{localStorage.removeItem('sndUi');localStorage.removeItem('sndMusic')}catch(e){}
window.__o60={tick(){},musicStart(){},musicStop(){},playing:()=>false,inject(){},silent:true};
})();
