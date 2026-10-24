/* ===================== 10.1.3 · ext60: tovush va harakat — onboarding fon musiqasi (WebAudio sintez), mayin tugma tovushi, animatsiyalar, «Tovushlar» sozlamasi ===================== */
(function(){
const T=s=>{try{return t18(s)}catch(e){return s}};
const get=(k,d)=>{try{const v=LS.get(k,null);return v==null?d:v}catch(e){return d}};
const put=(k,v)=>{try{LS.set(k,v)}catch(e){}};
const RM=()=>{try{return matchMedia('(prefers-reduced-motion: reduce)').matches}catch(e){return false}};
let ctx=null,master=null,verb=null,music=null,lastTick=0,idleT=0;
/* ovoz yoʻq paytda audio oqimini toʻxtatib qoʻyish (batareya, boshqa ilovalar ovozi) */
function idle(){clearTimeout(idleT);idleT=setTimeout(()=>{try{if(!music&&ctx&&ctx.state==='running')ctx.suspend()}catch(e){}},4000)}
const uiOn=()=>get('sndUi',true)!==false;
const muOn=()=>get('sndMusic',true)!==false;
function ac(){if(ctx)return ctx;try{const C=window.AudioContext||window.webkitAudioContext;if(!C)return null;ctx=new C();
  master=ctx.createGain();master.gain.value=1;master.connect(ctx.destination);
  /* yengil reverberatsiya: sintez qilingan impuls (2,6 s) */
  verb=ctx.createConvolver();const n=Math.floor(ctx.sampleRate*2.6),ir=ctx.createBuffer(2,n,ctx.sampleRate);
  for(let c=0;c<2;c++){const d=ir.getChannelData(c);for(let i=0;i<n;i++)d[i]=(Math.random()*2-1)*Math.pow(1-i/n,3.2)}
  verb.buffer=ir;const vg=ctx.createGain();vg.gain.value=.55;verb.connect(vg);vg.connect(master);
  }catch(e){ctx=null}return ctx}
function resume(){const c=ac();if(c&&c.state==='suspended')try{c.resume()}catch(e){}return c}
/* ---------- 1. Tugma tovushi: qisqa, past balandlikli «tomchi» ---------- */
function tick(pri){if(!uiOn())return;const now=performance.now();if(now-lastTick<45)return;lastTick=now;const c=resume();if(!c)return;
  try{const t=c.currentTime,o=c.createOscillator(),g=c.createGain(),f=c.createBiquadFilter();
    o.type='sine';const f0=pri?740:620;o.frequency.setValueAtTime(f0,t);o.frequency.exponentialRampToValueAtTime(f0*.62,t+.07);
    f.type='lowpass';f.frequency.value=2200;g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(pri?.05:.038,t+.006);g.gain.exponentialRampToValueAtTime(.0005,t+.11);
    o.connect(f);f.connect(g);g.connect(master);const s=c.createGain();s.gain.value=.25;g.connect(s);s.connect(verb);o.start(t);o.stop(t+.13)}catch(e){}idle()}
document.addEventListener('pointerdown',e=>{const b=e.target.closest&&e.target.closest('button,.tb,[role="button"],[role="tab"],.chips button,a.lnk,label.supchk');
  if(!b||b.disabled||b.getAttribute('aria-disabled')==='true')return;tick(b.classList.contains('pri')||b.classList.contains('big'))},{capture:true,passive:true});
/* ---------- 2. Onboarding musiqasi: Cmaj9 → Am9 → Fmaj7 → G6 (har biri 7 s), mayin qoʻngʻiroq ohangi ---------- */
const CH=[[48,55,59,62,64],[45,52,55,59,60],[41,48,52,55,57],[43,50,52,55,59]];
const PENT=[72,74,76,79,81,84];
const hz=m=>440*Math.pow(2,(m-69)/12);
function pad(c,bus,midi,t,dur){[0,7].forEach((det,k)=>{const o=c.createOscillator(),g=c.createGain();o.type=k?'triangle':'sine';o.frequency.value=hz(midi);o.detune.value=k?det:-4;
  g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(k?.018:.03,t+2.4);g.gain.setValueAtTime(k?.018:.03,t+dur-2.2);g.gain.linearRampToValueAtTime(0,t+dur+.6);
  o.connect(g);g.connect(bus);o.start(t);o.stop(t+dur+.8)})}
function bell(c,bus,t){const m=PENT[Math.floor(Math.random()*PENT.length)],o=c.createOscillator(),o2=c.createOscillator(),g=c.createGain();o.type='sine';o2.type='sine';o.frequency.value=hz(m);o2.frequency.value=hz(m)*2.01;
  const g2=c.createGain();g2.gain.value=.25;o2.connect(g2);g2.connect(g);o.connect(g);g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(.022,t+.03);g.gain.exponentialRampToValueAtTime(.0004,t+2.6);
  g.connect(bus);o.start(t);o2.start(t);o.stop(t+2.8);o2.stop(t+2.8)}
function musicStart(){if(music||!muOn())return;const c=resume();if(!c)return;
  try{const bus=c.createGain(),lp=c.createBiquadFilter();lp.type='lowpass';lp.frequency.value=1900;lp.Q.value=.4;bus.gain.setValueAtTime(0,c.currentTime);bus.gain.linearRampToValueAtTime(.9,c.currentTime+3);
    bus.connect(lp);lp.connect(master);const s=c.createGain();s.gain.value=.8;lp.connect(s);s.connect(verb);
    const M={bus,i:0,next:c.currentTime+.1,timer:null};
    const sched=()=>{if(!music)return;const t0=c.currentTime;while(M.next<t0+8){const ch=CH[M.i%CH.length];ch.forEach(n=>pad(c,bus,n,M.next,7));
        for(let k=0;k<3;k++)if(Math.random()<.75)bell(c,bus,M.next+1.2+k*2+Math.random()*.6);M.i++;M.next+=7}};
    music=M;sched();M.timer=setInterval(sched,1500);syncBtn()}catch(e){music=null}}
function musicStop(fast){if(!music)return;const M=music;music=null;clearInterval(M.timer);try{const t=ctx.currentTime;M.bus.gain.cancelScheduledValues(t);M.bus.gain.setValueAtTime(M.bus.gain.value,t);M.bus.gain.linearRampToValueAtTime(0,t+(fast?.4:2.5));setTimeout(()=>{try{M.bus.disconnect()}catch(e){}},(fast?600:2800))}catch(e){}idle();syncBtn()}
const onbOn=()=>{const o=$('onb');return !!(o&&o.classList.contains('on'))};
/* Onboarding ochiq boʻlsa, birinchi teginishda musiqa boshlanadi (brauzer avtomatik ovozni bloklaydi); yopilganda — sekin oʻchadi */
document.addEventListener('pointerdown',()=>{if(onbOn()&&!music&&muOn())setTimeout(musicStart,60)},{capture:true,passive:true});
function watch(){const on=onbOn();if(!on&&music)musicStop();if(on)addBtn()}
new MutationObserver(watch).observe(document.documentElement,{attributes:true,attributeFilter:['class'],subtree:true});
document.addEventListener('visibilitychange',()=>{if(!ctx)return;try{document.hidden?ctx.suspend():(onbOn()||!music)&&ctx.resume()}catch(e){}});
/* Onboarding yuqori qatoriga musiqa tugmasi */
function addBtn(){const top=document.querySelector('#onb .onbTop');if(!top||$('onbMus'))return;const b=document.createElement('button');b.className='ib onbMus';b.id='onbMus';
  b.onclick=e=>{e.stopPropagation();if(music){put('sndMusic',false);musicStop(true)}else{put('sndMusic',true);musicStart()}syncBtn()};
  const skip=$('onbSkip');if(skip)skip.before(b);else top.appendChild(b);syncBtn()}
function syncBtn(){const b=$('onbMus');if(!b)return;const on=!!music;b.textContent=on?'♪':'♪̸';b.classList.toggle('off',!on);b.setAttribute('aria-pressed',String(on));b.setAttribute('aria-label',T(on?'Musiqani oʻchirish':'Musiqani yoqish'))}
/* ---------- 3. Animatsiya: har bir onboarding qadami yumshoq paydo boʻladi ---------- */
function hookBody(){const B=$('onbBody');if(!B||B.__a)return;B.__a=1;new MutationObserver(()=>{if(RM())return;B.classList.remove('onbAnim');void B.offsetWidth;B.classList.add('onbAnim')}).observe(B,{childList:true})}
setInterval(hookBody,700);
/* ---------- 4. Sozlamalar → «Tovushlar» ---------- */
function sec(){return '<div class="sec" id="sndSec"><h4>'+T('Tovushlar')+'</h4>'+
  '<label class="sndRow"><span>'+T('Tugma tovushlari')+'<small>'+T('Bosilganda mayin, past ovoz')+'</small></span><input type="checkbox" id="sndUi"'+(uiOn()?' checked':'')+'></label>'+
  '<label class="sndRow"><span>'+T('Tanishuv musiqasi')+'<small>'+T('Ilova ilk ochilganda, bosh menyuda oʻchadi')+'</small></span><input type="checkbox" id="sndMu"'+(muOn()?' checked':'')+'></label></div>'}
function bind(){const a=$('sndUi'),m=$('sndMu');if(a)a.onchange=()=>{put('sndUi',a.checked);if(a.checked)tick(true)};if(m)m.onchange=()=>{put('sndMusic',m.checked);if(!m.checked)musicStop(true)}}
function inject(){if($('sndSec'))return;const set=$('set');if(!set)return;const after=$('accSec')||$('proSec'),first=set.querySelector('.sec');
  if(after)after.insertAdjacentHTML('afterend',sec());else if(first)first.insertAdjacentHTML('beforebegin',sec());else return;bind();try{i18Tree($('sndSec'))}catch(e){}}
try{const _sr=setRender;setRender=function(){const r=_sr.apply(this,arguments);try{inject()}catch(e){}return r}}catch(e){}
const TR={'Tovushlar':['Звуки','Sounds'],'Tugma tovushlari':['Звук нажатия','Button sounds'],'Bosilganda mayin, past ovoz':['Мягкий тихий щелчок при нажатии','A soft, quiet click on tap'],
 'Tanishuv musiqasi':['Музыка знакомства','Welcome music'],'Ilova ilk ochilganda, bosh menyuda oʻchadi':['При первом запуске, выключается в главном меню','On first launch; stops at the main menu'],
 'Musiqani oʻchirish':['Выключить музыку','Turn music off'],'Musiqani yoqish':['Включить музыку','Turn music on']};
try{for(const k in TR)I18.map.set(k,TR[k])}catch(e){}
window.__o60={tick,musicStart,musicStop,playing:()=>!!music,inject};
})();
