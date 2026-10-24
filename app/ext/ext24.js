/* ===================== v8.5 · ext24: QA uchun ichki funksiyalarga kirish (faqat oʻqish; foydalanuvchiga taʼsir qilmaydi) ===================== */
window.__qa={exOpen:k=>exOpen(k),exBack:()=>{try{$('exBack')&&$('exBack').click()}catch(e){}},exStack:()=>exStack.slice(),ksOpen:L=>ksOpen(L),ksUnit:n=>ksUnit(n),ksLesson:(n,c)=>ksLesson(n,c),
  rdCur:()=>rdCur&&rdCur.id,grCur:()=>grCur&&grCur.id,course:()=>ksData(),todayPlan:()=>todayPlan().map(p=>({id:p.id,t:p.t,go:!!p.go}))};
/* QA: oxirgi yaratilgan test savollarini kuzatish (faqat oʻqish) */
{const _qh=quizHtml;quizHtml=function(qs,pre){window.__lastQs=qs;return _qh(qs,pre)}}
window.__qa.ksTest=n=>ksTest(n);
window.__qa.ieWriting=i=>{scr('ie');ieWriting(ieData().writing[i])};
window.__qa.ieN=()=>ieData().writing.length;window.__qa.setLang=l=>setUiLang(l);
window.__qa.toast=(m,a)=>toast(m,a,()=>{});
