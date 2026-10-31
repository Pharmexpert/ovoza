/* 10.4 · ext80: «Samarqand koshinlari» — bosh ekran qayta dizayni (31.10.2026, Akmal: «tubdan qayta koʻrib chiq»).
   Bitta yorqin element — «ovoz orbi»: lojuvard→firuza gradiyent, atrofida sakkiz qirrali girih yulduzi (Samarqand koshinlari).
   Bir bosishda Daftar ochiladi va yozish boshlanadi. Ostida — salomlashuv, bugungi sana va ikki tezkor amal.
   Pastki menyuda Daftar tugmasi koʻtarilgan yumaloq mikrofonga aylanadi. Qolgan hammasi tinch: diqqat faqat orbda.
   Harakat: orb sekin «nafas oladi»; prefers-reduced-motion da toʻxtaydi. */
(function(){
const safe=f=>{try{return f()}catch(e){}};
const T=s=>{try{return t18(s)}catch(e){return s}};
const TR={'Xayrli tong':['Доброе утро','Good morning'],'Xayrli kun':['Добрый день','Good afternoon'],'Xayrli kech':['Добрый вечер','Good evening'],'Xayrli tun':['Доброй ночи','Good night'],
 'Gapiring — yozib beraman':['Говорите — я запишу','Speak — I’ll write it down'],'Ovozli yozishni boshlash':['Начать голосовую запись','Start voice typing'],
 'Matnni oʻqib ber':['Прочитать текст вслух','Read text aloud'],'Soʻz oʻrganish':['Учить слова','Learn words'],'Bugun':['Сегодня','Today']};
try{for(const k in TR)if(!I18.map.has(k))I18.map.set(k,TR[k])}catch(e){}
const MON=['yanvar','fevral','mart','aprel','may','iyun','iyul','avgust','sentabr','oktabr','noyabr','dekabr'];
const DAYS=['Yakshanba','Dushanba','Seshanba','Chorshanba','Payshanba','Juma','Shanba'];
function greet(){const h=new Date().getHours();return h>=5&&h<11?'Xayrli tong':h>=11&&h<17?'Xayrli kun':h>=17&&h<23?'Xayrli kech':'Xayrli tun'}
function dateStr(){const d=new Date();try{if(typeof uiLang!=='undefined'&&uiLang!=='uz')return d.toLocaleDateString(uiLang==='ru'?'ru-RU':'en-GB',{weekday:'long',day:'numeric',month:'long'})}catch(e){}return DAYS[d.getDay()]+', '+d.getDate()+'-'+MON[d.getMonth()]}
function nameOf(){try{const p=LS.get('profile',{})||{};const n=String(p.name||'').trim().split(/\s+/)[0];return n}catch(e){return ''}}
/* sakkiz qirrali girih yulduzi: ikki kvadrat 45° ga burilgan, ichida 16 nurli halqa */
function girih(){let rays='';for(let i=0;i<16;i++){const a=i*Math.PI/8,x1=100+Math.cos(a)*62,y1=100+Math.sin(a)*62,x2=100+Math.cos(a)*74,y2=100+Math.sin(a)*74;rays+='<line x1="'+x1.toFixed(1)+'" y1="'+y1.toFixed(1)+'" x2="'+x2.toFixed(1)+'" y2="'+y2.toFixed(1)+'"/>'}
  return '<svg class="g80" viewBox="0 0 200 200" aria-hidden="true"><g class="g80s"><rect x="38" y="38" width="124" height="124" rx="6"/><rect x="38" y="38" width="124" height="124" rx="6" transform="rotate(45 100 100)"/></g><g class="g80r">'+rays+'</g><circle class="g80c" cx="100" cy="100" r="88"/></svg>'}
function micSvg(){return '<svg class="m80" viewBox="0 0 24 24" aria-hidden="true"><rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5.5 11a6.5 6.5 0 0 0 13 0M12 17.5V21M8.5 21h7"/></svg>'}
function startDict(){safe(()=>vib(18));try{navTo('main')}catch(e){try{scr('hub',false)}catch(_){}}
  setTimeout(()=>{safe(()=>{if(typeof state!=='undefined'&&state==='idle'){const m=document.getElementById('mic');m&&m.click()}})},420)}
function render(){const H=document.getElementById('hub');if(!H)return;const sc=H.querySelector('.scroll');if(!sc)return;
  let h=document.getElementById('hero80');
  if(!h){h=document.createElement('div');h.id='hero80';sc.insertBefore(h,sc.firstChild)}
  const n=nameOf(),g=T(greet())+(n?', '+n:'');
  const key=g+'|'+dateStr()+'|'+(typeof uiLang!=='undefined'?uiLang:'');if(h.dataset.k===key)return;h.dataset.k=key;
  h.innerHTML='<p class="h80g">'+esc(g)+'</p><p class="h80d">'+esc(T(dateStr()))+'</p>'+
   '<button type="button" id="orb80" aria-label="'+esc(T('Ovozli yozishni boshlash'))+'">'+girih()+'<span class="o80">'+micSvg()+'</span></button>'+
   '<p class="h80c">'+esc(T('Gapiring — yozib beraman'))+'</p>'+
   '<div class="h80q"><button type="button" class="q80" id="q80read">'+svg('speaker')+'<span>'+esc(T('Matnni oʻqib ber'))+'</span></button>'+
   '<button type="button" class="q80" id="q80learn">'+svg('target')+'<span>'+esc(T('Soʻz oʻrganish'))+'</span></button></div>';
  document.getElementById('orb80').onclick=startDict;
  document.getElementById('q80read').onclick=()=>{safe(()=>vib(10));try{navTo('kt')}catch(e){}setTimeout(()=>safe(()=>window.__o76.readSheet()),300)};
  document.getElementById('q80learn').onclick=()=>{safe(()=>vib(10));try{studyRender();scr('study')}catch(e){}};
  safe(()=>i18Tree(h))}
/* pastki menyu: Daftar — koʻtarilgan mikrofon */
function fab(){const b=document.querySelector('#tabbar button[data-t=main]');if(b&&!b.classList.contains('fab80'))b.classList.add('fab80')}
function tick(){safe(render);safe(fab)}
try{new MutationObserver(()=>{if(!document.getElementById('hero80')||!document.querySelector('#tabbar .fab80'))tick()}).observe(document.body,{childList:true,subtree:true})}catch(e){}
setTimeout(tick,300);setInterval(()=>{if(!document.hidden)safe(render)},60e3);
document.addEventListener('visibilitychange',()=>{if(!document.hidden)safe(render)});

/* Daftar: mikrofon atrofida jonli ovoz toʻlqini (native micLevel bor boʻlsa) + orb uslubidagi mikrofon */
let lv=0,raf=0;
function lvLoop(){const m=document.getElementById('mic');if(!m)return;
  const on=typeof state!=='undefined'&&state==='listening'&&typeof N!=='undefined'&&N.micLevel;
  if(!on){lv=0;m.style.removeProperty('--lv');raf=0;return}
  let v=0;try{v=+N.micLevel()||0}catch(e){}lv=lv*.6+Math.min(1,v)*.4;m.style.setProperty('--lv',lv.toFixed(3));raf=requestAnimationFrame(lvLoop)}
safe(()=>{const m=document.getElementById('mic');if(!m)return;new MutationObserver(()=>{if(m.classList.contains('listening')&&!raf)raf=requestAnimationFrame(lvLoop)}).observe(m,{attributes:true,attributeFilter:['class']})});
window.__o80={lvLoop,render,startDict,greet,girih};
})();
