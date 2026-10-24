/* ===================== 10.0 · ext58: xato hisobotini serverga yuborish (foydalanuvchi roziligi bilan) ===================== */
(function(){
const O27=()=>window.__o27||{},O49=()=>window.__o49||{};
const nCrash=()=>{const t=(O27().crashTxt||(()=>''))();return (t.match(/^\d{4}-\d\d-\d\d /gm)||[]).length};
async function sendReport(silentOk){const o=O49();if(!o.api){toast('Server bilan aloqa yoʻq');return false}
  const rep=(O27().reportText||(()=>''))();
  const r=await o.api('/support',{dev:o.dev(),op:'new',cat:'bug',text:'Avtomatik xato hisoboti (ilovadan)',diag:{report:rep.slice(0,18000)},ver:o.ver(),lang:uiLang,ch:o.ch(),token:(o.acct()||{}).token});
  let ok=false;try{ok=!!(r&&(typeof r==='string'?JSON.parse(r):r).ok)}catch(e){} /* 10.1.4: __o49.api obyekt qaytaradi */
  if(ok){LS.set('crSent',nCrash());if(!silentOk)toast('Hisobot yuborildi — rahmat!')}else toast('Yuborib boʻlmadi — internetni tekshiring');
  return ok}
/* Diagnostika → «Xatolar jurnali» boʻlimiga «Serverga yuborish» tugmasi */
new MutationObserver(()=>{const s=$('dgErr');if(!s||$('dgSend'))return;const row=s.querySelector('.rowb');if(!row)return;
  const b=document.createElement('button');b.className='tb grow';b.id='dgSend';b.innerHTML=svg('share')+'<span>Dasturchiga yuborish</span>';
  b.onclick=async()=>{b.disabled=true;await sendReport();b.disabled=false};row.prepend(b)}).observe(document.body,{childList:true,subtree:true});
/* Ilova oldingi safar kutilmaganda yopilgan boʻlsa — bir marta taklif (yuborish faqat foydalanuvchi bossa) */
setTimeout(()=>{try{const n=nCrash(),seen=+(LS.get('crSeen',0)||0);if(n>seen){LS.set('crSeen',n);
  toast('Ilova oldingi safar kutilmaganda yopildi. Xato hisobotini dasturchiga yuborasizmi?','Yuborish',()=>sendReport())}}catch(e){}},6000);
window.__o58={sendReport};
})();
