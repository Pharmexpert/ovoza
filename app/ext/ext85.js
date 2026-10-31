/* 10.7 · ext85: yagona dizayn tili (31.10.2026, Akmal: «dizayn va qulaylikni tubdan qayta koʻrib chiq»).
   1) Daftar: «Xatoni belgilash» pastki qatordan matn oynasi asboblariga koʻchdi (bayroqcha) — mikrofon qatori toza: Saqlash · 🎙 · Avto tinish.
      Sarlavhadagi qoʻngʻiroqcha olib tashlandi (bildirishnomalar Bosh menyuda). Asboblar bir rangda (kamalak ranglar oʻrniga).
   2) Kutubxona boʻsh holati: ikkita rasm va ikki marta takrorlangan «qoʻshish» tugmasi oʻrniga — bitta rasm, bitta asosiy tugma.
      Sarlavhadagi 📒 emoji — chiziqli ikonka.
   3) Barcha ekranlarda: ikonka ranglari lojuvard/oddiy matn rangida; xavfli amal (oʻchirish) bosilganda qizil. */
(function(){
const safe=f=>{try{return f()}catch(e){}};
const T=s=>{try{return t18(s)}catch(e){return s}};
function daftar(){const fx=document.getElementById('sttFix'),tools=document.querySelector('#srcPane .ph .tools');
  if(fx&&tools&&fx.parentElement!==tools){fx.classList.remove('fb');fx.classList.add('ib','fix85');
    const lab=fx.querySelector('span');if(lab)lab.classList.add('sr79');if(!fx.querySelector('svg'))fx.insertAdjacentHTML('afterbegin',svg('flag'));
    fx.setAttribute('aria-label',T('Xatoni belgilash'));const cl=document.getElementById('clear');if(cl)cl.before(fx);else tools.appendChild(fx)}
  document.body.classList.add('ds85')}
function kutub(){const w=document.getElementById('ktWnb');if(w&&!w.dataset.d85){w.dataset.d85='1';w.textContent='';w.innerHTML=svg('book')}
  const add=document.getElementById('e51Add'),body=document.getElementById('ktBody');
  if(add&&body&&[...body.querySelectorAll('.tb.pri')].some(b=>b!==add)){add.classList.add('dup85');let p=add.parentElement;for(let i=0;i<3&&p;i++,p=p.parentElement){const big=p.querySelector(':scope>.big');if(big){big.classList.add('dup85');break}}}}
let q=0;try{new MutationObserver(()=>{clearTimeout(q);q=setTimeout(()=>{safe(daftar);safe(kutub)},80)}).observe(document.body,{childList:true,subtree:true})}catch(e){}
setTimeout(()=>{safe(daftar);safe(kutub)},400);
window.__o85={daftar,kutub};
})();
