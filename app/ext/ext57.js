/* ===================== v10.0 · ext57: fonda/bloklangan ekranda ijro — bildirishnoma, bloklangan ekran va quloqchin tugmalari ===================== */
(function(){
const O=()=>window.__o34||{};
/* Java PlaybackService → App.onMedia(cmd, src): play | pause | stop | next | prev */
const prevMedia=App.onMedia;
App.onMedia=function(c,src){try{prevMedia&&prevMedia.apply(this,arguments)}catch(e){}
  try{
    if(src==='au'){try{typeof apTick==='function'&&apTick()}catch(e){}return}
    const R=O().R||{};if(!R.b)return;
    if(c==='sleep'){try{toast('⏲ '+t18('Uyqu taymeri: oʻqish toʻxtatildi'))}catch(e){}return}
    if(c==='pause'||c==='stop'){if(R.playing){R.playing=false;try{O().rdBar()}catch(e){}}}
    else if(c==='play'){if(!R.playing&&O().rdPlay)O().rdPlay(R.cur>=0?R.cur:null)}
    else if(c==='next'){O().nextUnit&&O().nextUnit(true)}
    else if(c==='prev'){O().prevUnit&&O().prevUnit(true)}
  }catch(e){}};
/* Audio pleyer: bildirishnomada audio nomi koʻrinsin */
try{const _ap=apOpen;apOpen=function(id){try{const m=JSON.parse(N.auMeta(id)||'{}');N.auTitle&&N.auTitle(String(m.title||m.name||''))}catch(e){}return _ap.apply(this,arguments)}}catch(e){}
/* ---------- Uyqu taymeri (Java hisoblaydi — fonda ham aniq; «Bob oxirida» — JS) ---------- */
const T=s=>{try{return t18(s)}catch(e){return s}};
let eoc=false;
function sleepLabel(){let m=0;try{m=Math.ceil((+N.sleepLeft()||0)/60000)}catch(e){}return eoc?T('Bob oxirida'):m>0?m+' '+T('daq'):T('Oʻchiq')}
function sleepSheet(){const opts=[['15','15 '+T('daqiqa')],['30','30 '+T('daqiqa')],['45','45 '+T('daqiqa')],['60','60 '+T('daqiqa')],['eoc',T('Bob (bet) oxirida')],['0',T('Oʻchirish')]];
  pickSheet('⏲ '+T('Uyqu taymeri'),opts,null,k=>{eoc=k==='eoc';try{N.sleepTimer&&N.sleepTimer(k==='eoc'?0:+k)}catch(e){}
    toast(k==='0'?T('Uyqu taymeri oʻchirildi'):'⏲ '+(eoc?T('Bob oxirida toʻxtaydi'):k+' '+T('daqiqadan keyin toʻxtaydi')));updBtn()})}
function updBtn(){const b=document.getElementById('aaSleep');if(b)b.querySelector('small').textContent=sleepLabel()}
new MutationObserver(()=>{const sh=document.getElementById('krAaS');if(!sh||!sh.classList.contains('on'))return;const pk=sh.querySelector('.pkb');if(!pk||document.getElementById('aaSleep'))return;
  const b=document.createElement('button');b.className='row1';b.id='aaSleep';b.innerHTML='<span class="ri">⏲</span><b>'+T('Uyqu taymeri')+'<small></small></b><span class="chev">›</span>';
  b.onclick=()=>{sh.classList.remove('on');sleepSheet()};pk.appendChild(b);updBtn()}).observe(document.body,{subtree:true,attributes:true,attributeFilter:['class']});
/* ext34 App.onRead ni 60 ms da, ext51 200 ms da oʻraydi — biz ulardan keyin oʻraymiz */
setTimeout(()=>{const _rd=App.onRead;
App.onRead=function(ev,a){if(ev==='done'&&eoc){const R=O().R||{};if(R.playing){eoc=false;R.playing=false;try{O().rdBar()}catch(e){}try{N.playEnd&&N.playEnd()}catch(e){}toast('⏲ '+T('Bob oxiri — oʻqish toʻxtatildi'));return}}
  return _rd&&_rd.apply(this,arguments)};},400);
window.__o57={sleepSheet,sleepLabel};
const TR={'Uyqu taymeri':['Таймер сна','Sleep timer'],'daqiqa':['мин','min'],'daq':['мин','min'],'Bob (bet) oxirida':['В конце главы (страницы)','At end of chapter (page)'],'Bob oxirida':['В конце главы','End of chapter'],'Oʻchirish':['Выключить','Turn off'],'Oʻchiq':['Выкл.','Off'],
 'Uyqu taymeri oʻchirildi':['Таймер сна выключен','Sleep timer off'],'Bob oxirida toʻxtaydi':['Остановится в конце главы','Will stop at end of chapter'],'daqiqadan keyin toʻxtaydi':['мин — затем остановка','min — then stops'],'Bob oxiri — oʻqish toʻxtatildi':['Конец главы — чтение остановлено','End of chapter — reading stopped'],'Uyqu taymeri: oʻqish toʻxtatildi':['Таймер сна: чтение остановлено','Sleep timer: reading stopped']};
try{for(const k in TR)if(!I18.map.has(k))I18.map.set(k,TR[k])}catch(e){}

})();
