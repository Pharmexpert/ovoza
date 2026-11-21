/* ===================== 11.11 · ext100: talaffuzni soʻz va tovush darajasida baholash (English) =====================
   Akmal tasdiqlagan taklif (21.11.2026). Mavjud «Talaffuz» mashqi (prScore: matn mosligi) kengaytiriladi:
   • Oflayn tanishda (Vosk) har bir soʻzning ishonch darajasi (conf) olinadi: aniq aytilgan — yashil, tanildi-yu noaniq — sariq
     («qayta ayting»), aytilmagan/notoʻgʻri — qizil. Umumiy ball ishonchni hisobga oladi (internetli tanishda — avvalgidek).
   • Oʻzbek tilida soʻzlashuvchilar uchun tipik qiyin tovushlar boʻyicha aniq maslahat: th, w/v, -ed, -ing, h, wh, soʻz oxiridagi undoshlar.
   • «Qiyin soʻzlar» — 2 marta va undan koʻp qiynalgan soʻzlar eslab qolinadi; natija ekranida ularni alohida mashq qilish tugmasi. */
(function(){
const T=s=>{try{return t18(s)}catch(e){return s}};
const S=f=>{try{return f()}catch(e){return null}};
let CW=[];
const tok=s=>(String(s||'').toLowerCase().replace(/[’`ʼ‘]/g,"'").match(/[a-z0-9]+(?:'[a-z]+)?/g)||[]);
/* tanish natijasidagi soʻz ishonchi */
setTimeout(()=>S(()=>{const A=window.App;const _r=A.onResult;A.onResult=function(j){
  S(()=>{if(typeof sp!=='undefined'&&sp.on&&sp.mode==='pr'){const o=JSON.parse(j);(o.result||[]).forEach(x=>{if(x&&x.word!=null)CW.push({w:String(x.word).toLowerCase(),c:+x.conf})})}});
  return _r.apply(this,arguments)}}),700);
try{const _ss=spStart;spStart=function(){CW=[];LAST=null;return _ss.apply(this,arguments)}}catch(e){}
function pairs(a,b){const m=a.length,n=b.length,d=Array.from({length:m+1},()=>new Array(n+1).fill(0));
  for(let i=m-1;i>=0;i--)for(let j=n-1;j>=0;j--)d[i][j]=a[i]===b[j]?d[i+1][j+1]+1:Math.max(d[i+1][j],d[i][j+1]);
  const P=new Map();let i=0,j=0;while(i<m&&j<n){if(a[i]===b[j]){P.set(i,j);i++;j++}else if(d[i+1][j]>=d[i][j+1])i++;else j++}return P}
/* oʻzbekzabon oʻquvchi uchun tipik qiyinchiliklar (yozilishiga qarab) */
const TIPS=[[/th/,'«th»: til uchini yuqori tishlar orasiga qoʻyib, havo chiqaring — «t», «d» yoki «s» emas'],
 [/^wh|w/,'«w»: lablarni yumaloqlab oldinga choʻzing — «v» kabi lab tishga tegmaydi'],
 [/v/,'«v»: pastki lab yuqori tishlarga tegadi — «w» kabi lablar yumaloqlanmaydi'],
 [/[^aeiou]ed$/,'«-ed» oxiri: «worked» — [t], «played» — [d], «wanted» — [id]; alohida boʻgʻin qilib choʻzmang'],
 [/ing$/,'«-ing»: oxiridagi «g» aytilmaydi — burun orqali [ŋ]'],
 [/^h/,'«h»: tomoqdan emas, yengil nafas bilan — oʻzbekcha «x» emas'],
 [/(st|sk|sp|ts|nd|nt|ks|ps|ld)$/,'Soʻz oxiridagi undoshlar: ikkalasini ham aniq ayting, oxiriga unli qoʻshmang']];
function tipsFor(ws){const out=[];for(const w of ws)for(const [re,t] of TIPS){if(re.test(w)&&!out.includes(t)){out.push(t);break}}return out.slice(0,2)}
const hard=()=>S(()=>LS.get('pr100',{}))||{};
function note(w,okk){const h=hard();const x=h[w]||{n:0,bad:0};x.n++;if(!okk)x.bad++;else x.bad=Math.max(0,x.bad-1);h[w]=x;
  const ks=Object.keys(h);if(ks.length>400)ks.sort((a,b)=>h[a].n-h[b].n).slice(0,ks.length-400).forEach(k=>delete h[k]);S(()=>LS.set('pr100',h))}
function hardList(){const h=hard();return Object.keys(h).filter(w=>h[w].bad>=2).sort((a,b)=>h[b].bad-h[a].bad).slice(0,20)}
let LAST=null;
try{const _ps=prScore;prScore=function(target,heard){const key=target+'\u0001'+heard;if(LAST&&LAST.k===key)return LAST.r;const r=_ps.apply(this,arguments);
  const A=tok(target),B=tok(heard);if(!A.length)return r;const P=pairs(A,B);
  const conf=CW.length===B.length?CW.map(x=>x.c):null;  /* soʻzlar soni mos kelsa — ishonch shu tartibda */
  const st=A.map((w,i)=>{if(!P.has(i))return 'no';const c=conf?conf[P.get(i)]:1;return c>=0.75?'ok':'mid'});
  if(conf){let s=0;A.forEach((w,i)=>{if(P.has(i))s+=Math.min(1,conf[P.get(i)]/0.9)});r.p=Math.min(r.p,Math.round(100*s/A.length))}
  const words=target.match(/[A-Za-z0-9]+(?:['’][A-Za-z]+)?|[^A-Za-z0-9]+/g)||[];let wi=0,html='';
  words.forEach(w=>{if(/^[A-Za-z0-9]/.test(w)){const c=st[wi]||'no';html+='<span class="'+c+'"'+(c==='mid'?' title="'+esc(T('noaniq — qayta ayting'))+'"':'')+'>'+esc(w)+'</span>';wi++}else html+=esc(w)});
  r.html=html;r.unsure=A.filter((w,i)=>st[i]==='mid');r.miss=A.filter((w,i)=>st[i]==='no');
  A.forEach((w,i)=>{if(w.length>=3)note(w,st[i]==='ok')});
  r.tips=tipsFor(r.miss.concat(r.unsure));LAST={k:key,r};return r}}catch(e){}
try{const _pd=prDone;prDone=function(heard){const r=_pd.apply(this,arguments);S(()=>{const it=pr.q[pr.i];if(!it||!heard)return;const s=prScore(it.t,heard);
  const fb=document.getElementById('prFb');if(!fb)return;
  if(s.unsure&&s.unsure.length)fb.insertAdjacentHTML('beforeend','<div class="sub pr100u">'+esc(T('Sariq soʻzlar tanildi, lekin noaniq — sekinroq va aniqroq qayta ayting'))+': '+esc(s.unsure.slice(0,5).join(', '))+'</div>');
  if(s.tips&&s.tips.length)fb.insertAdjacentHTML('beforeend','<ul class="pr100t">'+s.tips.map(t=>'<li>'+esc(T(t))+'</li>').join('')+'</ul>');
  S(()=>i18Tree(fb))});return r}}catch(e){}
/* natija ekrani: qiyin soʻzlarni mashq qilish */
try{const _sh=prShow;prShow=function(){const r=_sh.apply(this,arguments);S(()=>{const fb=document.getElementById('prFb');if(!fb||pr.i<pr.q.length)return;const H=hardList();if(H.length<2)return;
  fb.innerHTML='<div class="sub">'+esc(T('Qiyin soʻzlaringiz'))+': '+esc(H.slice(0,8).join(', '))+'</div><button class="tb pri" id="pr100h">'+esc(T('Qiyin soʻzlarni mashq qilish'))+'</button>';
  document.getElementById('pr100h').onclick=()=>prStart(H.map(w=>({t:w,kind:'word',tr:''})),T('Qiyin soʻzlar'));S(()=>i18Tree(fb))});return r}}catch(e){}
const TR={'noaniq — qayta ayting':['неуверенно — повторите','unclear — say it again'],
 'Sariq soʻzlar tanildi, lekin noaniq — sekinroq va aniqroq qayta ayting':['Жёлтые слова распознаны неуверенно — повторите медленнее и чётче','Yellow words were recognised but unclear — say them again slower and clearer'],
 'Qiyin soʻzlaringiz':['Ваши трудные слова','Your difficult words'],'Qiyin soʻzlarni mashq qilish':['Тренировать трудные слова','Practise difficult words'],'Qiyin soʻzlar':['Трудные слова','Difficult words'],
 '«th»: til uchini yuqori tishlar orasiga qoʻyib, havo chiqaring — «t», «d» yoki «s» emas':['«th»: кончик языка между зубами, выдох — не «т», «д» или «с»','“th”: put the tongue tip between your teeth and breathe out — not t, d or s'],
 '«w»: lablarni yumaloqlab oldinga choʻzing — «v» kabi lab tishga tegmaydi':['«w»: губы округлены и вытянуты — губа не касается зубов, как в «в»','“w”: round your lips and push them forward — the lip does not touch the teeth as in v'],
 '«v»: pastki lab yuqori tishlarga tegadi — «w» kabi lablar yumaloqlanmaydi':['«v»: нижняя губа касается верхних зубов — губы не округляются, как в «w»','“v”: the lower lip touches the upper teeth — lips are not rounded as in w'],
 '«-ed» oxiri: «worked» — [t], «played» — [d], «wanted» — [id]; alohida boʻgʻin qilib choʻzmang':['Окончание «-ed»: worked — [t], played — [d], wanted — [id]; не добавляйте лишний слог','“-ed”: worked — [t], played — [d], wanted — [id]; do not add an extra syllable'],
 '«-ing»: oxiridagi «g» aytilmaydi — burun orqali [ŋ]':['«-ing»: «g» в конце не произносится — носовой [ŋ]','“-ing”: the final g is not pronounced — a nasal [ŋ]'],
 '«h»: tomoqdan emas, yengil nafas bilan — oʻzbekcha «x» emas':['«h»: лёгкий выдох, не горловой — не узбекское «x»','“h”: a light breath, not from the throat — not the Uzbek x'],
 'Soʻz oxiridagi undoshlar: ikkalasini ham aniq ayting, oxiriga unli qoʻshmang':['Согласные в конце слова: произносите обе чётко, не добавляйте гласную','Final consonants: say both clearly, do not add a vowel at the end']};
try{for(const k in TR)if(!I18.map.has(k))I18.map.set(k,TR[k])}catch(e){}
window.__o100={pairs,tipsFor,hardList,note,CW:()=>CW,start:(c,t)=>prStart(c,t)};
})();
