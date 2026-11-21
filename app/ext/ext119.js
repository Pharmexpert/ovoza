/* ===================== 11.13 · ext119: Ovoza Diary — ovoz bilan voqea qoʻshish =====================
   Akmal tasdiqlagan taklif (21.11.2026). Kalendar (Kundalik) → kun jadvalidagi tez qoʻshish qatorida 🎙:
   «Ertaga soat 10 da shifokor» → sana, vaqt va nom ajratiladi → ext110 voqea muharriri toʻldirilgan holda ochiladi.
   Voqea faqat foydalanuvchi «Saqlash» ni bosganda saqlanadi. Yozib kiritilgan matn ham (+ tugmasi) xuddi shunday tahlil qilinadi.
   Tillar: oʻzbekcha (lotin/kirill), ruscha, inglizcha — bugun/ertaga/indinga, hafta kunlari, «N kundan keyin», «25-noyabr»,
   «soat 10 da», «15:30», «besh yarimda», ertalab/tushdan keyin/kechqurun/kechasi va ularning ru/en muqobillari.
   Qoidaga asoslangan, internetsiz; nutqni tanish — mavjud N.start (internet yoki oflayn til modeli). */
(function(){
const PID=(window.OVZ_PRODUCT&&OVZ_PRODUCT.id)||'ovoza';
const T=s=>{try{return t18(s)}catch(e){return s}};
const S=f=>{try{return f()}catch(e){return null}};
const A=s=>String(s==null?'':s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
/* ---------------- tahlil (barcha mahsulotlarda mavjud — sinov va boshqa modullar uchun) ---------------- */
const AP="['ʻʼ’‘`]?";
const L0='(?<![\\p{L}\\p{N}])',R0='(?![\\p{L}\\p{N}])';
const UZN={'bir':1,'ikki':2,'uch':3,'tort':4,'besh':5,'olti':6,'yetti':7,'sakkiz':8,'toqqiz':9,'on':10,'on bir':11,'on ikki':12};
const RUN={'час':1,'один':1,'два':2,'три':3,'четыре':4,'пять':5,'шесть':6,'семь':7,'восемь':8,'девять':9,'десять':10,'одиннадцать':11,'двенадцать':12};
const ENN={'one':1,'two':2,'three':3,'four':4,'five':5,'six':6,'seven':7,'eight':8,'nine':9,'ten':10,'eleven':11,'twelve':12};
const CNT={'bir':1,'ikki':2,'uch':3,'tort':4,'besh':5,'один':1,'два':2,'три':3,'четыре':4,'пять':5,'one':1,'two':2,'three':3,'four':4,'five':5};
const MON={uz:['yanvar','fevral','mart','aprel','may','iyun','iyul','avgust','sent[ay]{1,2}br','oktabr','noyabr','dekabr'],
 ru:['январ[яьe]','феврал[яь]','марта?','апрел[яь]','ма[яй]','июн[яь]','июл[яь]','августа?','сентябр[яь]','октябр[яь]','ноябр[яь]','декабр[яь]'],
 en:['jan(?:uary)?','feb(?:ruary)?','mar(?:ch)?','apr(?:il)?','may','june?','july?','aug(?:ust)?','sep(?:t(?:ember)?)?','oct(?:ober)?','nov(?:ember)?','dec(?:ember)?']};
const WD={uz:[['yakshanba',0],['dushanba',1],['seshanba',2],['chorshanba',3],['payshanba',4],['juma',5],['shanba',6]],
 ru:[['воскресень[еяю]',0],['понедельник[ау]?',1],['вторник[ау]?',2],['сред[уаы]',3],['четверг[ау]?',4],['пятниц[уаы]',5],['суббот[уаы]',6]],
 en:[['sunday',0],['monday',1],['tuesday',2],['wednesday',3],['thursday',4],['friday',5],['saturday',6]]};
const nz=s=>String(s).toLowerCase().replace(/[ʻʼ’‘`']/g,'');
function detect(t){if(/[ўқғҳ]/i.test(t))return 'uz';if(/[а-яё]/i.test(t)){const lat=uzLat(t).toLowerCase();if(/(ertaga|bugun|indin|soat|kuni|kechqurun|ertalab)/.test(lat))return 'uz';return 'ru'}
  if(/(^|\s)(today|tomorrow|tonight|at|on|next|in|am|pm|monday|tuesday|wednesday|thursday|friday|saturday|sunday|morning|evening|afternoon|meeting|with)(\s|$)/i.test(t)&&!/(soat|ertaga|bugun|indin|kuni)/i.test(t))return 'en';return 'uz'}
function uzLat(s){const f=S(()=>window.__o51&&window.__o51.uzLat);if(f)return f(s);return s}
function parse(text,now){now=now||new Date();let src=String(text||'').replace(/\s+/g,' ').trim();const lang=detect(src);
  if(lang==='uz'&&/[а-яёўқғҳ]/i.test(src))src=uzLat(src);
  let s=' '+src+' ';const cut=(re,fn)=>{s=s.replace(re,(...m)=>{const r=fn(m);return r===false?m[0]:' '})};
  let day=null,h=null,mi=0,part=null,days=null,wd=null,dm=null;
  const ri=p=>new RegExp(p,'giu');
  /* buyruq soʻzlari */
  cut(ri(L0+'(eslat(?:ib\\s+qo'+AP+'y|ma)?|qo'+AP+'sh|напомни(?:те)?(?:\\s+мне)?|добавь(?:те)?|remind\\s+me(?:\\s+to)?|add(?:\\s+an?)?\\s+event|add)'+R0+':?'),()=>{});
  if(lang==='uz'){
    cut(ri(L0+'(?:ertadan\\s+keyin|indin(?:g?a|ga)?|indinga)'+R0),()=>{days=2});
    cut(ri(L0+'ertaga(?:gi)?'+R0),()=>{days=1});
    cut(ri(L0+'bugun(?:gi)?'+R0),()=>{days=0});
    cut(ri(L0+'(\\d{1,2}|bir|ikki|uch|to'+AP+'rt|besh)\\s+kun(?:dan\\s+keyin|\\s+o'+AP+'tib)'+R0),m=>{days=+m[1]||CNT[nz(m[1])]||1});
    cut(ri(L0+'(?:keyingi|kelasi)\\s+hafta(?:da|ga)?'+R0),()=>{if(days==null)days=7});
    WD.uz.forEach(([w,i])=>cut(ri(L0+'(?:(?:keyingi|kelasi)\\s+)?'+w+'(?:\\s+kuni(?:ga)?|da|ga|ni)?'+R0),()=>{if(wd==null)wd=i;else return false}));
    cut(ri(L0+'(\\d{1,2})[-\\s]?('+MON.uz.join('|')+')(?:da|ga|dan|kuni)?'+R0),m=>{dm=[+m[1],MON.uz.findIndex(x=>new RegExp('^'+x+'$','i').test(m[2]))]});
    cut(ri(L0+'(ertalab|erta\\s+bilan|tong(?:da|la)|tushdan\\s+keyin|tush(?:da|lik(?:da)?)|kunduzi|kechqurun|kechki|oqshom(?:da)?|kechasi|tun(?:da|gi))'+R0),m=>{const w=nz(m[1]);part=/^(ertalab|erta|tong)/.test(w)?'m':/^tushdan/.test(w)?'a':/^(tush|kunduz)/.test(w)?'n':/^(kechqurun|kechki|oqshom)/.test(w)?'e':'x'});
    const NUMW='o'+AP+'n\\s+(?:bir|ikki)|bir|ikki|uch|to'+AP+'rt|besh|olti|yetti|sakkiz|to'+AP+'qqiz|o'+AP+'n';
    cut(ri(L0+'soat\\s+(\\d{1,2})(?:[:.](\\d{2}))?(?:\\s*(?:da|ga|dan|larda|lar))?(?:\\s+yarim(?:da|ga)?)?'+R0),m=>{h=+m[1];mi=m[2]?+m[2]:(/yarim/i.test(m[0])?30:0)});
    cut(ri(L0+'soat\\s+('+NUMW+')(?:da|ga|dan)?(?:\\s+yarim(?:da|ga)?)?'+R0),m=>{h=UZN[nz(m[1]).replace(/\s+/g,' ')];mi=/yarim/i.test(m[0])?30:0});
    cut(ri(L0+'(\\d{1,2}):(\\d{2})(?:\\s*(?:da|ga|dan))?'+R0),m=>{if(h!=null)return false;h=+m[1];mi=+m[2]});
    cut(ri(L0+'(\\d{1,2})\\s+yarim(?:da|ga)'+R0),m=>{if(h!=null)return false;h=+m[1];mi=30});
    cut(ri(L0+'(\\d{1,2})(?:da|ga)'+R0),m=>{if(h!=null||+m[1]>24)return false;h=+m[1];mi=0});
    cut(ri(L0+'(\\d{1,2})\\.(\\d{1,2})(?:\\.(\\d{2,4}))?'+R0),m=>{if(+m[2]>12||+m[1]>31)return false;dm=[+m[1],+m[2]-1]});
  }else if(lang==='ru'){
    cut(ri(L0+'послезавтра'+R0),()=>{days=2});cut(ri(L0+'завтра'+R0),()=>{days=1});cut(ri(L0+'сегодня'+R0),()=>{days=0});
    cut(ri(L0+'через\\s+(\\d{1,2}|один|два|три|четыре|пять)\\s+(?:дн(?:я|ей)|день)'+R0),m=>{days=+m[1]||CNT[m[1].toLowerCase()]||1});
    cut(ri(L0+'на\\s+следующей\\s+неделе'+R0),()=>{if(days==null)days=7});
    WD.ru.forEach(([w,i])=>cut(ri(L0+'(?:во?\\s+)?(?:(?:следующ(?:ий|ую|ее)|этот|эту)\\s+)?'+w+R0),()=>{if(wd==null)wd=i;else return false}));
    cut(ri(L0+'(\\d{1,2})\\s+('+MON.ru.join('|')+')'+R0),m=>{dm=[+m[1],MON.ru.findIndex(x=>new RegExp('^'+x+'$','i').test(m[2]))]});
    cut(ri(L0+'(?:в\\s+)?(\\d{1,2})(?:[:.](\\d{2}))?\\s*(?:час(?:а|ов)?|ч\\.?)?\\s+(утра|дня|вечера|ночи)'+R0),m=>{h=+m[1];mi=m[2]?+m[2]:0;const w=m[3].toLowerCase();part=w==='утра'?'m':w==='дня'?'a':w==='вечера'?'e':'x'});
    cut(ri(L0+'(?:в|к)\\s+(\\d{1,2})(?:[:.](\\d{2}))?(?:\\s*(?:час(?:а|ов)?|ч\\.?))?'+R0),m=>{if(h!=null)return false;h=+m[1];mi=m[2]?+m[2]:0});
    cut(ri(L0+'(?:в|к)\\s+('+Object.keys(RUN).join('|')+')(?:\\s*час(?:а|ов)?)?'+R0),m=>{if(h!=null)return false;h=RUN[m[1].toLowerCase()];mi=0});
    cut(ri(L0+'(\\d{1,2}):(\\d{2})'+R0),m=>{if(h!=null)return false;h=+m[1];mi=+m[2]});
    cut(ri(L0+'(?:в\\s+)?полдень'+R0),()=>{h=12;mi=0});
    cut(ri(L0+'(утром|днём|днем|вечером|ночью|сегодня\\s+вечером)'+R0),m=>{const w=m[1].toLowerCase();part=w==='утром'?'m':/^дн/.test(w)?'a':/вечер/.test(w)?'e':'x'});
    cut(ri(L0+'(\\d{1,2})\\.(\\d{1,2})(?:\\.(\\d{2,4}))?'+R0),m=>{if(+m[2]>12||+m[1]>31)return false;dm=[+m[1],+m[2]-1]});
  }else{
    cut(ri(L0+'(?:the\\s+)?day\\s+after\\s+tomorrow'+R0),()=>{days=2});cut(ri(L0+'tomorrow'+R0),()=>{days=1});
    cut(ri(L0+'tonight'+R0),()=>{days=0;part='e'});cut(ri(L0+'today'+R0),()=>{days=0});
    cut(ri(L0+'in\\s+(\\d{1,2}|one|two|three|four|five)\\s+days?'+R0),m=>{days=+m[1]||CNT[m[1].toLowerCase()]||1});
    cut(ri(L0+'next\\s+week'+R0),()=>{if(days==null)days=7});
    WD.en.forEach(([w,i])=>cut(ri(L0+'(?:on\\s+)?(?:(?:next|this)\\s+)?'+w+R0),()=>{if(wd==null)wd=i;else return false}));
    cut(ri(L0+'(?:on\\s+)?('+MON.en.join('|')+')\\.?\\s+(\\d{1,2})(?:st|nd|rd|th)?'+R0),m=>{dm=[+m[2],MON.en.findIndex(x=>new RegExp('^'+x+'$','i').test(m[1]))]});
    cut(ri(L0+'(?:on\\s+)?(?:the\\s+)?(\\d{1,2})(?:st|nd|rd|th)?\\s+(?:of\\s+)?('+MON.en.join('|')+')'+R0),m=>{dm=[+m[1],MON.en.findIndex(x=>new RegExp('^'+x+'$','i').test(m[2]))]});
    cut(ri(L0+'(?:at\\s+)?(\\d{1,2})(?::(\\d{2}))?\\s*(a\\.?m\\.?|p\\.?m\\.?)(?![\\p{L}])'),m=>{h=+m[1]%12+(/^p/i.test(m[3])?12:0);mi=m[2]?+m[2]:0;part='fixed'});
    cut(ri(L0+'(?:at\\s+)?(\\d{1,2})(?::(\\d{2}))?\\s*o'+AP+'clock'+R0),m=>{if(h!=null)return false;h=+m[1];mi=m[2]?+m[2]:0});
    cut(ri(L0+'at\\s+(\\d{1,2})(?::(\\d{2}))?'+R0),m=>{if(h!=null)return false;h=+m[1];mi=m[2]?+m[2]:0});
    cut(ri(L0+'at\\s+('+Object.keys(ENN).join('|')+')'+R0),m=>{if(h!=null)return false;h=ENN[m[1].toLowerCase()];mi=0});
    cut(ri(L0+'(\\d{1,2}):(\\d{2})'+R0),m=>{if(h!=null)return false;h=+m[1];mi=+m[2]});
    cut(ri(L0+'(?:at\\s+)?noon'+R0),()=>{h=12;mi=0;part='fixed'});
    cut(ri(L0+'(?:in\\s+the\\s+|this\\s+)?(morning|afternoon|evening)|at\\s+night'+R0),m=>{const w=(m[1]||'night').toLowerCase();if(part!=='fixed')part=w==='morning'?'m':w==='afternoon'?'a':w==='evening'?'e':'x'});
  }
  /* vaqt: kun qismi boʻyicha tuzatish */
  if(h!=null&&h>24)h=null;
  if(h!=null&&part!=='fixed'){if((part==='a'||part==='e')&&h<12)h+=12;else if(part==='n'&&h<=6)h+=12;else if(part==='x'&&h>=6&&h<12)h+=12;else if(!part&&h>=1&&h<=5)h+=12}
  if(h===24)h=0;
  if(h==null&&part&&part!=='fixed'){h={m:9,n:13,a:15,e:19,x:22}[part];mi=0}
  /* sana */
  const base=new Date(now.getFullYear(),now.getMonth(),now.getDate());
  if(dm&&dm[1]>=0){day=new Date(now.getFullYear(),dm[1],dm[0]);if(day<base)day=new Date(now.getFullYear()+1,dm[1],dm[0])}
  else if(wd!=null){let a=(wd-base.getDay()+7)%7;if(a===0&&days!==0)a=7;day=new Date(base.getTime());day.setDate(day.getDate()+a)}
  else if(days!=null){day=new Date(base.getTime());day.setDate(day.getDate()+days)}
  else if(h!=null){day=new Date(base.getTime());if(h*60+mi<=now.getHours()*60+now.getMinutes())day.setDate(day.getDate()+1)}
  const found=!!(day||h!=null);if(!day)day=base;
  /* chetda qolgan yordamchi soʻzlar (soat, kuni, da; в, на; at, on…) */
  const FILL={uz:/^(soat|kuni|da|ga|va|,)$/i,ru:/^(в|во|на|к|часов|часа|и|,)$/i,en:/^(at|on|for|in|the|and|o'clock|,)$/i}[lang];
  let tw=s.trim().split(/\s+/).filter(Boolean);while(tw.length&&FILL.test(tw[0]))tw.shift();while(tw.length&&FILL.test(tw[tw.length-1]))tw.pop();s=tw.join(' ');
  let title=s.replace(/\s+([,.;:!?])/g,'$1').replace(/^[\s,.;:–—-]+|[\s,.;:–—-]+$/g,'').replace(/\s{2,}/g,' ').trim();
  if(title)title=title[0].toUpperCase()+title.slice(1);
  return {title,date:day,h,m:h!=null?mi:null,allDay:h==null,lang,found}}
const ymd=d=>d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0');
const two=n=>String(n).padStart(2,'0');
window.__o119={parse,ymd};
if(PID!=='diary')return;
const O110=()=>window.__o110||null;
/* ---------------- toʻldirilgan muharrir ---------------- */
let pending=null;
function openEditor(r,heard){const o=O110();if(!o)return;
  if(!S(()=>N.calPerm())){pending={r,heard};S(()=>N.calAsk());return}
  S(()=>{o.state().sel=ymd(r.date);o.state().m=new Date(r.date.getFullYear(),r.date.getMonth(),1)});
  o.editor(null,r.title||T('Voqea'));
  const m=document.getElementById('ev110');if(!m)return;const g=id=>m.querySelector('#'+id);
  if(g('evSd'))g('evSd').value=ymd(r.date);if(g('evEd'))g('evEd').value=ymd(r.date);
  if(g('evA')){g('evA').checked=!!r.allDay;g('evA').dispatchEvent(new Event('change'))}
  if(!r.allDay&&g('evSt')){const e=new Date(r.date.getFullYear(),r.date.getMonth(),r.date.getDate(),r.h,r.m+60);g('evSt').value=two(r.h)+':'+two(r.m);g('evEt').value=two(e.getHours())+':'+two(e.getMinutes());if(e.getDate()!==r.date.getDate())g('evEd').value=ymd(e)}
  if(heard){const t=g('evT');const p=document.createElement('p');p.className='ev119h';p.id='ev119h';p.innerHTML=S(()=>svg('mic'))+'<span>'+A(T('Ovozdan'))+': «<span class="noi18n">'+A(heard)+'</span>» — '+A(T('tekshirib, «Saqlash» ni bosing'))+'</span>';if(t)t.after(p);S(()=>i18Tree(p))}
  S(()=>o.render&&setTimeout(()=>{},0))}
setTimeout(()=>S(()=>{const Ap=window.App;const o=Ap.onCalPerm;Ap.onCalPerm=function(st){const r=o&&o.apply(this,arguments);if(st==='ok'&&pending){const p=pending;pending=null;setTimeout(()=>openEditor(p.r,p.heard),300)}else if(st!=='ok')pending=null;return r}}),900);
/* ---------------- tinglash oynasi ---------------- */
const LANGS=[['uz','UZ','Oʻzbekcha'],['ru','RU','Русский'],['en','EN','English']];
let V=null;
const lang0=()=>S(()=>LS.get('vo119lang',null))||(typeof uiLang==='string'&&uiLang!=='uz'?uiLang:'uz');
const EX={uz:'Ertaga soat 10 da shifokor',ru:'Завтра в 10 утра врач',en:'Tomorrow at 10 am doctor'};
function online(){try{return typeof N.isOnline==='function'?N.isOnline()!==false:navigator.onLine!==false}catch(e){return true}}
function sheet(){let d=document.getElementById('vo119');if(d)d.remove();const lg=lang0();
  d=document.createElement('div');d.id='vo119';d.className='vo119';d.setAttribute('role','dialog');d.setAttribute('aria-modal','true');d.setAttribute('aria-label',T('Ovoz bilan voqea qoʻshish'));
  d.innerHTML='<div class="vo119b"><h4>'+A(T('Ovoz bilan voqea qoʻshish'))+'</h4>'+
   '<p class="vo119x">'+A(T('Masalan'))+': «<span id="voEx" class="noi18n">'+A(EX[lg])+'</span>»</p>'+
   '<div class="vo119l" role="group" aria-label="'+A(T('Tanish tili'))+'">'+LANGS.map(([k,s,n])=>'<button type="button" data-l="'+k+'" aria-pressed="'+(k===lg)+'" aria-label="'+A(n)+'" class="noi18n">'+s+'</button>').join('')+'</div>'+
   '<div class="vo119t" id="voTxt" aria-live="polite"></div><p class="vo119s" id="voSt" role="status"></p>'+
   '<label class="vo119i"><span>'+A(T('yoki yozing'))+'</span><input id="voIn" maxlength="200" autocomplete="off" placeholder="'+A(EX[lg])+'"></label>'+
   '<div class="vo119f"><button type="button" class="tb" id="voCan">'+A(T('Bekor qilish'))+'</button><button type="button" class="tb" id="voMic" aria-label="'+A(T('Qayta tinglash'))+'">'+S(()=>svg('mic'))+'</button><button type="button" class="tb pri" id="voOk">'+A(T('Tayyor'))+'</button></div></div>';
  document.body.appendChild(d);S(()=>i18Tree(d));requestAnimationFrame(()=>d.classList.add('on'));
  d.querySelectorAll('[data-l]').forEach(b=>b.onclick=()=>{S(()=>LS.set('vo119lang',b.dataset.l));d.querySelectorAll('[data-l]').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));
    const ex=document.getElementById('voEx');if(ex)ex.textContent=EX[b.dataset.l];stopRec();startRec(b.dataset.l)});
  d.querySelector('#voCan').onclick=()=>close(false);d.onclick=e=>{if(e.target===d)close(false)};
  d.querySelector('#voOk').onclick=()=>finish();d.querySelector('#voMic').onclick=()=>{stopRec();startRec(lang0())};
  d.querySelector('#voIn').onkeydown=e=>{if(e.key==='Enter'){e.preventDefault();finish()}};
  return d}
function status(t){const e=document.getElementById('voSt');if(e)e.textContent=t}
function open(){S(()=>vib(12));sheet();startRec(lang0())}
function startRec(lg){if(V&&V.rec)return;V=V||{buf:'',lg};V.lg=lg;
  if(!online()&&!S(()=>N.hasModel(lg))){status(T('Internet yoʻq va bu til uchun oflayn nutq modeli yuklanmagan — matnni yozib kiriting.'));const i=document.getElementById('voIn');if(i)setTimeout(()=>S(()=>i.focus()),200);return}
  const Ap=window.App;V.o=[Ap.onPartial,Ap.onResult,Ap.onState];V.rec=true;
  const paint=p=>{const e=document.getElementById('voTxt');if(e)e.textContent=(V.buf+' '+(p||'')).trim()};
  Ap.onPartial=j=>{if(!V||!V.rec)return;let p='';try{p=JSON.parse(j).partial||''}catch(e){}paint(p)};
  Ap.onResult=j=>{if(!V||!V.rec)return;let t='';try{t=JSON.parse(j).text||''}catch(e){}if(t){V.buf=(V.buf+' '+t).trim();paint('')}};
  Ap.onState=(st,m)=>{if(!V||!V.rec)return;if(st==='listening')status(T('Tinglayapman… gapiring'));
    else if(st==='error'){status(m||T('Nutqni tanishda xato — yozib kiritishingiz mumkin'));stopRec()}
    else if(st==='denied'){status(T('Mikrofonga ruxsat berilmadi — yozib kiritishingiz mumkin'));stopRec()}
    else if(st==='idle'&&V.buf){stopRec(true);finish()}};
  status(T('Tinglayapman… gapiring'));
  try{N.start(lg,!online())}catch(e){status(T('Mikrofonni ishga tushirib boʻlmadi — yozib kiritishingiz mumkin'));stopRec()}}
function stopRec(noStop){if(!V||!V.rec)return;V.rec=false;if(!noStop)S(()=>N.stop());const Ap=window.App;if(V.o){[Ap.onPartial,Ap.onResult,Ap.onState]=V.o;V.o=null}}
function close(keep){stopRec();const d=document.getElementById('vo119');if(d){d.classList.remove('on');setTimeout(()=>d.remove(),180)}if(!keep)V=null}
function finish(){const inp=document.getElementById('voIn');const typed=inp&&inp.value.trim();const heard=(typed||(V&&V.buf)||(document.getElementById('voTxt')||{}).textContent||'').trim();
  if(!heard){status(T('Hech narsa eshitilmadi — qayta gapiring yoki yozing'));return}
  stopRec();const r=parse(heard);close(false);S(()=>window.__o125&&__o125.count('diary_voice_event'));
  if(!r.found)toast(T('Sana va vaqt topilmadi — muharrirda tanlang'));openEditor(r,heard)}
/* ---------------- kalendar tugmalari ---------------- */
function attach(){const q=document.querySelector('#cal110 .c110q');if(!q||q.querySelector('#c119mic'))return;
  const b=document.createElement('button');b.type='button';b.className='ib c119mic';b.id='c119mic';b.setAttribute('aria-label',T('Ovoz bilan voqea qoʻshish'));b.innerHTML=S(()=>svg('mic'));b.onclick=open;
  const plus=q.querySelector('#c110qa');if(plus)q.insertBefore(b,plus);else q.appendChild(b);
  /* yozilgan matn ham tahlil qilinadi: «ertaga 10 da majlis» → toʻldirilgan muharrir */
  const smart=e=>{const i=q.querySelector('#c110qi');const t=i&&i.value.trim();if(!t)return;const r=parse(t);if(!r.found)return;e.stopImmediatePropagation();e.preventDefault();i.value='';openEditor(r,null)};
  if(plus)plus.addEventListener('click',smart,true);const qi=q.querySelector('#c110qi');if(qi)qi.addEventListener('keydown',e=>{if(e.key==='Enter')smart(e)},true)}
let mq=0;S(()=>new MutationObserver(()=>{if(mq)return;mq=requestAnimationFrame(()=>{mq=0;S(attach)})}).observe(document.body,{childList:true,subtree:true}));
S(()=>{if(typeof App2!=='undefined'&&typeof App2.back==='function'){const _b=App2.back;App2.back=function(){if(document.getElementById('vo119')){close(false);return true}return _b.apply(this,arguments)}}});
const TR={'Voqea':['Событие','Event'],'Ovozdan':['Из голоса','From voice'],'tekshirib, «Saqlash» ni bosing':['проверьте и нажмите «Сохранить»','check and tap “Save”'],
 'Ovoz bilan voqea qoʻshish':['Добавить событие голосом','Add event by voice'],'Masalan':['Например','For example'],'Tanish tili':['Язык распознавания','Recognition language'],
 'yoki yozing':['или напишите','or type'],'Bekor qilish':['Отмена','Cancel'],'Qayta tinglash':['Слушать снова','Listen again'],'Tayyor':['Готово','Done'],
 'Internet yoʻq va bu til uchun oflayn nutq modeli yuklanmagan — matnni yozib kiriting.':['Нет интернета, и офлайн-модель речи для этого языка не загружена — введите текст.','No internet and no offline speech model for this language — type the text.'],
 'Tinglayapman… gapiring':['Слушаю… говорите','Listening… speak now'],'Nutqni tanishda xato — yozib kiritishingiz mumkin':['Ошибка распознавания — можно ввести текст','Recognition error — you can type instead'],
 'Mikrofonga ruxsat berilmadi — yozib kiritishingiz mumkin':['Нет доступа к микрофону — можно ввести текст','Microphone permission denied — you can type instead'],
 'Mikrofonni ishga tushirib boʻlmadi — yozib kiritishingiz mumkin':['Не удалось включить микрофон — можно ввести текст','Could not start the microphone — you can type instead'],
 'Hech narsa eshitilmadi — qayta gapiring yoki yozing':['Ничего не услышано — повторите или напишите','Nothing heard — speak again or type'],
 'Sana va vaqt topilmadi — muharrirda tanlang':['Дата и время не найдены — выберите в редакторе','No date or time found — choose them in the editor']};
try{for(const k in TR)if(!I18.map.has(k))I18.map.set(k,TR[k])}catch(e){}
Object.assign(window.__o119,{open,openEditor,close,finish});
})();
