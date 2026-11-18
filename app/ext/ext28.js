/* ===================== v8.5 · ext28: sinonim/antonimlarni maʼno boʻyicha guruhlash ===================== */
(function(){
/* synant.json: [sinonimlar, antonimlar, {s:[maʼno indeksi…], a:[…]}] — indeks soʻzning baza tartibidagi maʼnolari roʻyxatiga ishora qiladi; −1 = barcha maʼnolar */
const POSL={noun:['ot','сущ.','noun'],verb:['feʼl','глаг.','verb'],adjective:['sifat','прил.','adj.'],adverb:['ravish','нареч.','adv.'],'phrasal verb':['frazali feʼl','фраз. глаг.','phr. verb'],phrase:['ibora','фраза','phrase']};
const posL=p=>{const v=POSL[p];return v?v[uiLang==='ru'?1:uiLang==='en'?2:0]:''};
const gloss=e=>{const g=(uiLang==='ru'?e.ru:uiLang==='en'?(e.g||'').toLowerCase():e.uz)||e.uz||'';return String(g).split(/[;(]/)[0].trim()};
/* sinonim tarjimasi: maqsad soʻzning shu maʼnoga eng mos maʼnosi tanlanadi (ilgari — shu soʻz turkumidagi birinchi maʼno; masalan sack → fire «oʻq uzmoq» oʻrniga «ishdan boʻshatmoq») */
const STOP=new Set('qilmo boʻlmo etmoq kelmo bermo qolmo olmoq chiqm haqid kimni birov biror narsa bilan uchun kishi odam кого чего что быть себя кому чем для что-т кто-т нибуд чтобы очень juda ham'.split(' '));
const toks=e=>new Set(((e.uz||'')+' '+(e.ru||'')).toLowerCase().match(/[a-zа-яёʻʼ]{3,}/g)?.map(w=>w.slice(0,5)).filter(w=>!STOP.has(w))||[]);
let SRC=null;
const _saSense28=saSense;saSense=function(k,pos){if(!SRC)return _saSense28(k,pos);const sl=xrInfo(k).sl||[];let c=sl.filter(e=>e.pos===pos);if(!c.length)c=sl;if(c.length<2)return c[0]||_saSense28(k,pos);
  const st=toks(SRC);let best=c[0],bs=0;c.forEach(e=>{let n=0;toks(e).forEach(t=>{if(st.has(t))n++});if(n>bs){bs=n;best=e}});return best};
function groups(list,idx,sl){const order=[],G=new Map();
  list.forEach((x,i)=>{const s=idx?idx[i]:-1;const key=(s>=0&&sl[s])?s:-1;if(!G.has(key)){G.set(key,[]);order.push(key)}G.get(key).push(x)});
  order.sort((a,b)=>(a<0)-(b<0)||a-b);return order.map(k=>[k,G.get(k)])}
function block(title,list,idx,sl,basePos,syn){const gs=groups(list,idx,sl);
  if(gs.length<2&&gs[0]&&gs[0][0]<0)return '<div class="sah">'+svg('list')+'<span>'+title+'</span><small>eng yaqinidan →</small></div><div class="sal">'+saChips(list,basePos)+'</div>';
  return '<div class="sah">'+svg('list')+'<span>'+title+'</span><small>maʼnolar boʻyicha</small></div>'+gs.map(([k,l])=>{const e=k>=0?sl[k]:null;SRC=syn&&e?e:null;
    return '<div class="sag"><div class="sagh">'+(e?'<b class="noi18n">'+esc(gloss(e))+'</b>'+(e.pos?' <em>'+esc(posL(e.pos))+'</em>':''):'<b>barcha maʼnolarda</b>')+'</div><div class="sal">'+saChips(l,e?e.pos:basePos)+'</div></div>'}).join('')+(SRC=null,'')}
const _exR28=exRender;exRender=function(){_exR28();const k=exStack[exStack.length-1],d=saData()[k];if(!d||!d[2])return;
  const sl=xrInfo(k).sl||[];const li=$('exList').querySelector('li.sa');if(!li)return;const bp=(sl[0]||{}).pos;
  li.innerHTML=(d[0].length?block('Sinonimlar',d[0],d[2].s,sl,bp,1):'')+(d[1].length?block('Antonimlar',d[1],d[2].a,sl,bp):'');i18Tree(li)};
const T={'maʼnolar boʻyicha':['по значениям','by meaning'],'barcha maʼnolarda':['во всех значениях','in all meanings']};for(const x in T)I18.map.set(x,T[x]);
})();
