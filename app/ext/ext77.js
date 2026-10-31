/* 10.4 · ext77: dizayn va ergonomika (31.10.2026, Artemis testlari va Akmal topshirig'i asosida).
   1) Yonga suriladigan teg qatorlari (Lug'at filtrlari, Kurs darajalari, so'z kartasi tugmalari): chetida yana elementlar borligi xiralashish bilan ko'rinadi.
   2) Bosh ekran plitkalarida takrorlangan ikonkalar ajratildi (Kurs/O'rganish, Mashqlar/Daraja testi, Natijalar/Bilim o'sishi, Lug'at/So'z daftari); «📅» ortiqcha belgisi olib tashlandi.
   3) Tinglash (karnay) tugmalari bosilganda darhol vizual javob beradi.
   4) Kichik tugmalar bosish maydoni ≥ 44 px (CSS: ext77.css). */
(function(){
const safe=f=>{try{return f()}catch(e){return null}};
/* 1) gorizontal qatorlar — chetdagi xiralashish */
const HS=['#flt','#flt2','#ksLv','#grLv','#rdLv','#dir','#stLv','.wnbt','.sal','.kttabs','#kvMg','.qdq'];
function hsMark(el){if(!el||el.dataset.hs77)return;el.dataset.hs77=1;el.classList.add('hs77');const f=()=>{const m=el.scrollWidth-el.clientWidth;el.classList.toggle('r77',m>4&&el.scrollLeft<m-4);el.classList.toggle('l77',el.scrollLeft>4)};
  el.addEventListener('scroll',f,{passive:true});f();setTimeout(f,300);try{new ResizeObserver(f).observe(el)}catch(e){}}
function hsScan(){HS.forEach(s=>document.querySelectorAll(s).forEach(hsMark));
  document.querySelectorAll('.hs77').forEach(el=>{const m=el.scrollWidth-el.clientWidth;el.classList.toggle('r77',m>4&&el.scrollLeft<m-4);el.classList.toggle('l77',el.scrollLeft>4)})}
let hsT=0;safe(()=>new MutationObserver(()=>{clearTimeout(hsT);hsT=setTimeout(hsScan,120)}).observe(document.body,{childList:true,subtree:true}));setTimeout(hsScan,500);
/* 2) ikonkalar */
safe(()=>Object.assign(IC,{
 trend77:'<path d="M3 17l6-6 4 4 8-8"/><path d="M15 7h6v6"/>',
 bulb77:'<path d="M9 18h6M10 21h4"/><path d="M12 3a6 6 0 0 0-3.6 10.8c.6.5 1 1.2 1.1 2V17h5v-1.2c.1-.8.5-1.5 1.1-2A6 6 0 0 0 12 3z"/>',
 quiz77:'<rect x="4" y="3" width="16" height="18" rx="2"/><path d="M8 8h1M8 12h1M8 16h1M12 8h4M12 12h4M12 16h4"/>',
 wnb77:'<path d="M5 4h11a3 3 0 0 1 3 3v13H8a3 3 0 0 1-3-3z"/><path d="M5 17a3 3 0 0 1 3-3h11"/><path d="M10 7v4l1.5-1 1.5 1V7"/>'}));
const REICON={'Oʻrganish':'bulb77','Daraja testi':'quiz77','Bilim oʻsishi':'trend77','Soʻz daftari':'wnb77'};
safe(()=>{if(typeof HUB==='undefined')return;HUB.forEach(h=>{if(!h||typeof h[1]!=='string')return;if(REICON[h[1]])h[0]=REICON[h[1]];if(/^📅\s*/.test(h[1]))h[1]=h[1].replace(/^📅\s*/,'')})});
/* 3) tinglash tugmalari — bosilganda «to'lqin» */
document.addEventListener('click',e=>{const b=e.target.closest&&e.target.closest('button');if(!b)return;
  const l=(b.getAttribute('aria-label')||'')+' '+(b.dataset.i||'')+' '+(b.dataset.a||'');
  if(/Tinglash|Talaffuz|speaker|Eshitish|Sekin|\bsl\b|\bsp\b/i.test(l)||b.querySelector('svg use[href*="speaker"]')){b.classList.remove('snd77');void b.offsetWidth;b.classList.add('snd77');setTimeout(()=>b.classList.remove('snd77'),900)}},true);
/* 5) yordam kartasi faqat o'z ekranida: boshqa ekranga o'tilganda yopiladi (ilgari «Bosh menyu» maslahati dars sahifasida ham qolardi) */
let scrKey='';
function topScreen(){const on=[...document.querySelectorAll('section.screen.on')];return on.length?on[on.length-1].id:'main'}
safe(()=>new MutationObserver(()=>{const k=topScreen();if(k!==scrKey){const was=scrKey;scrKey=k;if(was){const t=document.getElementById('tipC');if(t&&t.classList.contains('on')){const prev=t.textContent;setTimeout(()=>{if(t.classList.contains('on')&&t.textContent===prev&&topScreen()===k)t.classList.remove('on')},500)}}}}).observe(document.body,{subtree:true,attributes:true,attributeFilter:['class']}));
safe(()=>{scrKey=topScreen()});
/* 6) Takrorlash bo'sh bo'lsa: o'chirilgan tugmalar o'rniga «O'rganishni boshlash» */
function cardsEmpty(){const c=document.getElementById('cards'),no=document.getElementById('cNo'),yes=document.getElementById('cYes');if(!c||!no||!yes)return;
  const empty=no.disabled&&yes.disabled;c.classList.toggle('empty77',empty);let b=document.getElementById('cGo77');
  if(empty&&!b){b=document.createElement('button');b.id='cGo77';b.className='tb pri';b.innerHTML='<span>'+(typeof t18==='function'?t18('Oʻrganishni boshlash'):'Oʻrganishni boshlash')+'</span>';
    b.onclick=()=>safe(()=>{studyRender();scr('study')});const w=document.getElementById('cardWrap');(w&&w.parentNode?w.parentNode:c).insertBefore(b,w?w.nextSibling:null)}}
safe(()=>{const no=document.getElementById('cNo');if(no)new MutationObserver(cardsEmpty).observe(no,{attributes:true,attributeFilter:['disabled']});setTimeout(cardsEmpty,600)});
safe(()=>I18.map.set('Oʻrganishni boshlash',['Начать изучение','Start learning']));
window.__o77={hsScan,REICON,topScreen,cardsEmpty};
})();
