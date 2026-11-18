/* ===================== v8.5 · ext23: ergonomika — yengil haptik javob, ikki marta bosishdan himoya ===================== */
(function(){
/* Har bir tugma bosilganda juda qisqa tebranish (sozlamalardagi «Tebranish» kaliti bilan oʻchiriladi).
   Muhim amallar (mikrofon, karta, oʻchirish) oʻzining kuchliroq tebranishini saqlab qoladi. */
let lastHap=0;
document.addEventListener('pointerdown',e=>{
  const b=e.target.closest('button,[role=button],.tile,.aui,.row1,.seg2,#tabbar button');if(!b||b.disabled)return;
  const now=Date.now();if(now-lastHap<80)return;lastHap=now;
  try{vib(6)}catch(_){}
},{passive:true,capture:true});
/* Ikki marta tez bosishdan himoya: bitta tugma 350 ms ichida ikkinchi marta bosilsa, ikkinchi bosish eʼtiborsiz qoldiriladi
   (faqat «ogʻir» amallar: yuklab olish, aylantirish, ulashish, eksport, saqlash). */
const HEAVY=/^(auDoc|dpStart|dpGo|bkExp|bkImp|share|save|toLib|uzDl|mtDl|sgMt|sgUzv|certGet|pfCert)$/;
const lastClick=new Map();
document.addEventListener('click',e=>{
  const b=e.target.closest('button');if(!b||!b.id||!HEAVY.test(b.id))return;
  const t=Date.now(),p=lastClick.get(b.id)||0;lastClick.set(b.id,t);
  if(t-p<350){e.stopImmediatePropagation();e.preventDefault()}
},true);
})();
/* ---------- Kartochkalarda svayp: oʻngga = «Bilaman», chapga = «Bilmayman» (Takrorlash); Oʻrganish: oʻngga = «Oʻrganaman», chapga = «Keyinroq» ---------- */
(function(){
function swipe(cardId,wrapId,onRight,onLeft,labR,labL){
  const card=$(cardId),wrap=$(wrapId);if(!card||!wrap)return;
  let hint=wrap.querySelector('.swh');if(!hint){hint=document.createElement('div');hint.className='swh';hint.innerHTML='<span class="l">'+esc(labL)+'</span><span class="r">'+esc(labR)+'</span>';wrap.appendChild(hint)}
  let x0=0,y0=0,dx=0,dy=0,on=false,horiz=null,id=null;
  card.addEventListener('pointerdown',e=>{if(e.pointerType==='mouse'&&e.button!==0)return;if(e.target.closest('button'))return;x0=e.clientX;y0=e.clientY;dx=dy=0;on=true;horiz=null;id=e.pointerId;card.style.transition='none'},{passive:true});
  card.addEventListener('pointermove',e=>{if(!on||e.pointerId!==id)return;dx=e.clientX-x0;dy=e.clientY-y0;
    if(horiz===null&&(Math.abs(dx)>10||Math.abs(dy)>10))horiz=Math.abs(dx)>Math.abs(dy)*1.3;
    if(!horiz)return;try{card.setPointerCapture(id)}catch(_){}
    card.style.transform='translateX('+dx+'px) rotate('+(dx/22)+'deg)';
    const k=Math.min(1,Math.abs(dx)/110);hint.style.opacity=k;hint.classList.toggle('r',dx>0);hint.classList.toggle('l',dx<0)});
  const end=e=>{if(!on||e.pointerId!==id)return;on=false;card.style.transition='transform .22s';hint.style.opacity=0;
    if(horiz&&Math.abs(dx)>95){const right=dx>0;card.style.transform='translateX('+(right?520:-520)+'px) rotate('+(right?24:-24)+'deg)';vib(15);
      setTimeout(()=>{card.style.transition='none';card.style.transform='';(right?onRight:onLeft)();requestAnimationFrame(()=>{card.style.transition='transform .22s'})},160)}
    else card.style.transform='';horiz=null};
  card.addEventListener('pointerup',end);card.addEventListener('pointercancel',end);
  card.style.touchAction='pan-y';
}
swipe('card','cardWrap',()=>$('cYes').click(),()=>$('cNo').click(),'Bilaman','Bilmayman');
swipe('stCard','cardWrap2',()=>$('sLearn').click(),()=>$('sSkip').click(),'Oʻrganaman','Keyinroq');
})();
/* «Tekshirish» boʻsh javob bilan bosilsa — jim qolmasdan, maydonni silkitib, qisqa izoh beriladi */
document.addEventListener('click',e=>{
  const b=e.target.closest('[data-chk], #dicChk');if(!b)return;
  const inp=b.id==='dicChk'?$('dicIn'):(b.closest('.q')||document).querySelector('[data-in]');
  if(!inp||inp.disabled||inp.value.trim())return;
  if(b.id==='dicChk'&&/Keyingi|Natija/.test(b.textContent))return;
  inp.classList.remove('shake');void inp.offsetWidth;inp.classList.add('shake');try{vib(30)}catch(_){}
  toast('Avval javobni yozing')},true);
