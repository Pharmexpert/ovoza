/* ===================== 11.13 · ext117: diktovka ekranida bir bosishli «Onlayn / Internetsiz» va faol dvigatel belgisi =====================
   Akmal tasdiqlagan taklif (21.11.2026): rejim bir bosishda almashsin va qaysi tanish xizmati ishlayotgani koʻrinib tursin.
   • Til tugmalari ostida #mode117: ikki tugmali almashtirgich (Onlayn | Internetsiz) — mavjud offOnly sozlamasini oʻzgartiradi
     (Sozlamalar → Diktovka → «Faqat oflayn tanish» bilan bir xil). Yozish davom etayotgan boʻlsa — toʻxtatilib, yangi rejimda qayta boshlanadi.
   • Yonida kichik belgi (role=status): faol dvigatel nomi — «Google (onlayn)», «Google — telefon ichida», «Ovoza modeli».
     Maʼlumot: N.asrInfo() (ext111 / MainActivity.choose qoidasi) + internet holati + tinglash paytida kelgan dvigatel (onState 'listening').
     Internetsiz model yuklanmagan boʻlsa — «model yuklanmagan» deb ochiq aytiladi.
   • Sarlavhadagi eski #eng tugmasi shu almashtirgich bilan almashtiriladi (yashiriladi). */
(function(){
const T=s=>{try{return t18(s)}catch(e){return s}};
const S=f=>{try{return f()}catch(e){return null}};
const E=s=>String(s==null?'':s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const info=()=>S(()=>N.asrInfo?JSON.parse(N.asrInfo()||'{}'):{})||{};
const online=()=>!!S(()=>N.isOnline());
const off=()=>typeof offOnly!=='undefined'&&!!offOnly;
const lang=()=>typeof cur!=='undefined'?cur:'uz';
/* MainActivity.choose(): vosk → Vosk; auto/google + internet → Google; auto/device + telefon ichida bor → Google (qurilmada); aks holda Vosk */
function active(){const I=info(),eng=I.engine||'auto',net=online()&&!off(),dev=!!I.device;
  /* 11.19.2 · brauzer: tanish serverda (tinyasr) — qurilmada model yoʻq, shuning uchun
     «Ovoza modeli» (oflayn Vosk) deb koʻrsatish notoʻgʻri edi. */
  if(eng==='srv')return {id:'srv',name:online()?'Ovoza serveri':'Internet yoʻq'};
  const listening=typeof state!=='undefined'&&state==='listening',e=typeof engine!=='undefined'?engine:'';
  if(listening&&e==='offline')return {id:'vosk',name:'Ovoza modeli'};
  if(eng==='vosk')return {id:'vosk',name:'Ovoza modeli'};
  if((eng==='auto'||eng==='google')&&net)return {id:'google',name:'Google (onlayn)'};
  if((eng==='auto'||eng==='device')&&dev)return {id:'device',name:'Google — telefon ichida'};
  return {id:'vosk',name:'Ovoza modeli'}}
function chipText(){const a=active();let t=T(a.name);
  if(!off()&&!online())t=T('Internet yoʻq')+' · '+t;
  if(a.id==='vosk'&&!S(()=>N.hasModel(lang())))t+=' · '+T('model yuklanmagan');
  return t}
function build(){const L=document.getElementById('langs');if(!L||document.getElementById('mode117'))return;
  const d=document.createElement('div');d.id='mode117';d.className='mode117';
  d.innerHTML='<div class="seg117" role="radiogroup" aria-label="'+E(T('Diktovka rejimi'))+'">'+
    '<button type="button" role="radio" data-m="on">'+(S(()=>svg('wifi'))||'')+'<span>'+E(T('Onlayn'))+'</span></button>'+
    '<button type="button" role="radio" data-m="off">'+(S(()=>svg('wifiOff'))||'')+'<span>'+E(T('Internetsiz'))+'</span></button></div>'+
    '<button type="button" class="chip117" id="chip117" aria-live="polite"></button>';
  L.after(d);document.body.classList.add('m117');
  /* brauzerda qurilma modeli yoʻq — «Onlayn/Internetsiz» almashtirgich hech narsani oʻzgartirmaydi */
  if(S(()=>info().engine)==='srv')d.querySelector('.seg117').style.display='none';
  d.querySelectorAll('.seg117 button').forEach(b=>b.onclick=()=>setMode(b.dataset.m));
  document.getElementById('chip117').onclick=()=>S(()=>window.__o111?__o111.engSheet():null);
  render()}
function render(){const d=document.getElementById('mode117');if(!d){S(build);return}const m=off()?'off':'on';
  d.querySelectorAll('.seg117 button').forEach(b=>{const on=b.dataset.m===m;b.setAttribute('aria-checked',String(on));b.classList.toggle('on',on)});
  const c=document.getElementById('chip117');if(c){const t=chipText();if(c.dataset.t!==t){c.dataset.t=t;c.innerHTML='<i aria-hidden="true"></i><span class="noi18n">'+E(t)+'</span>';c.setAttribute('aria-label',T('Faol dvigatel')+': '+t+'. '+T('Bosing — tanlash'))}
    c.classList.toggle('warn',active().id==='vosk'&&!S(()=>N.hasModel(lang())))}}
function setMode(m){const want=m==='off';if(want===off()){render();return}
  const was=typeof state!=='undefined'&&state!=='idle';
  try{offOnly=want;LS.set('offOnly',want)}catch(e){}S(()=>vib(10));
  if(was){S(()=>N.stop());setTimeout(()=>S(()=>{if(typeof state!=='undefined'&&state==='idle'&&typeof start==='function')start()}),450)}
  S(()=>paint());render();
  toast(T(want?'Internetsiz rejim — ovoz telefondan chiqmaydi':(online()?'Onlayn rejim — eng aniq tanish':'Internet yoʻq — hozircha internetsiz yoziladi')))}
try{const _p=paint;paint=function(){const r=_p.apply(this,arguments);S(render);return r}}catch(e){}
try{const A=window.App,_s=A.onState;A.onState=function(){const r=_s.apply(this,arguments);S(render);return r}}catch(e){}
window.addEventListener('online',()=>S(render));window.addEventListener('offline',()=>S(render));
document.addEventListener('visibilitychange',()=>{if(!document.hidden)S(render)});
setTimeout(()=>S(build),0);
const TR={'Diktovka rejimi':['Режим диктовки','Dictation mode'],'Onlayn':['Онлайн','Online'],'Internetsiz':['Без интернета','Offline'],
 'Ovoza modeli':['Модель Ovoza','Ovoza model'],'Google (onlayn)':['Google (онлайн)','Google (online)'],'Google — telefon ichida':['Google — на устройстве','Google — on device'],
 'Internet yoʻq':['Нет интернета','No internet'],'model yuklanmagan':['модель не загружена','model not downloaded'],'Faol dvigatel':['Активный движок','Active engine'],'Bosing — tanlash':['Нажмите, чтобы выбрать','Tap to choose'],
 'Internetsiz rejim — ovoz telefondan chiqmaydi':['Режим без интернета — звук не покидает телефон','Offline mode — audio never leaves the phone'],'Onlayn rejim — eng aniq tanish':['Онлайн-режим — самое точное распознавание','Online mode — most accurate recognition'],
 'Internet yoʻq — hozircha internetsiz yoziladi':['Нет интернета — пока запись без интернета','No internet — dictating offline for now']};
try{for(const k in TR)if(!I18.map.has(k))I18.map.set(k,TR[k])}catch(e){}
window.__o117={setMode,active,render,chipText};
})();
