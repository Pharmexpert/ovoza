/* ===================== v8.5 · ext30: kichik tuzatishlar (a11y nomlari) ===================== */
(function(){
/* belgisi bor, lekin nomi yoʻq tugmalar ekran oʻquvchi (TalkBack) uchun nomlanadi */
const NAMES={pfTrk:'Natijalar va maqsadlar'};
const fix=()=>{for(const id in NAMES){const b=$(id);if(b&&!b.getAttribute('aria-label'))b.setAttribute('aria-label',t18(NAMES[id]))}};
/* 8.7: endi patches.py da belgilanadi — har bir DOM oʻzgarishida ishlaydigan kuzatuvchi olib tashlandi */fix();
})();
/* bildirishnoma (toast) «Ovozli daftar» ekranida mikrofon tugmasini yopib qoʻymasin — har doim pastki boshqaruvlardan yuqorida chiqadi */
(function(){const _t30=toast;toast=function(){const r=_t30.apply(this,arguments);try{const t=$('toast');if(document.body.classList.contains('kb')){t.style.bottom='';return r}
  let top=innerHeight;for(const e of document.querySelectorAll('footer,#tabbar,.cbtns')){const b=e.getBoundingClientRect();if(b.height>0&&b.top>innerHeight*.5){const h=document.elementsFromPoint(b.left+b.width/2,b.top+Math.min(b.height-1,20)).find(x=>!t.contains(x));if(h&&(e===h||e.contains(h)))top=Math.min(top,b.top)}}
  t.style.bottom=Math.max(112,Math.round(innerHeight-top+10))+'px'}catch(e){}return r};})();
