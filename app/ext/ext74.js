/* 10.3: Shaxsiy lugʻat — ichki lugʻatda yoʻq, tarjima orqali topilgan soʻzlarni bir bosishda lugʻatga qoʻshish.
   Saqlanish: localStorage 'myLex' (zaxira nusxaga kiradi). Qidiruv: lookup() oldidan shaxsiy lugʻat tekshiriladi,
   shuning uchun qoʻshilgan soʻz keyingi safar darhol (internetsiz, tarjima modelisiz) ochiladi.
   Kartada: «＋ Lugʻatga qoʻshish» (yangi), «✎ Tahrirlash» va «🗑 Lugʻatdan oʻchirish» (shaxsiy yozuv uchun). */
(function(){
const T=s=>{try{return t18(s)}catch(e){return s}};
const KEY='myLex',LANGS=['uz','ru','en'];
const nz=s=>String(s||'').toLowerCase().replace(/[ʻʼ’`ʻʼ]/g,"'").trim();
function load(){try{const a=JSON.parse(localStorage.getItem(KEY)||'[]');return Array.isArray(a)?a:[]}catch(e){return []}}
function save(a){try{localStorage.setItem(KEY,JSON.stringify(a))}catch(e){toast(T('Saqlab boʻlmadi'))}}
try{if(typeof BK_KEYS!=='undefined'&&!BK_KEYS.includes(KEY))BK_KEYS.push(KEY)}catch(e){}
function find(w,lang){const k=nz(w);if(!k)return null;const a=load();
  return a.find(e=>nz(e[lang])===k)||a.find(e=>LANGS.some(l=>nz(e[l])===k))||null}
function add(entry){const a=load(),src=entry.src||'uz';const k=nz(entry[src]);if(!k)return null;
  let e=a.find(x=>nz(x[src])===k);
  if(e){LANGS.forEach(l=>{if(entry[l])e[l]=entry[l]});e.at=Date.now()}else{e=Object.assign({id:'m'+Date.now().toString(36),at:Date.now(),t:T('Shaxsiy lugʻat')},entry);a.push(e)}
  save(a);return e}
function remove(id){save(load().filter(e=>e.id!==id))}
/* lookup(): shaxsiy lugʻat birinchi */
try{if(typeof lookup==='function'&&!lookup.__x74){const _lk=lookup;lookup=function(tok,lang){const e=find(tok,lang);
    if(e){const r={lem:nz(tok),a:[e],my:1};try{const o=_lk(tok,lang);if(o&&o.a&&!o.ap)r.a=[e].concat(o.a.slice(0,2))}catch(x){}return r}
    return _lk(tok,lang)};lookup.__x74=1}}catch(e){}
async function edit(e,cb){const K=window.__o34||{};if(!K.inSheet)return;
  const cur=LANGS.map(l=>l+': '+(e[l]||'')).join('\n');
  const v=await K.inSheet(T('Lugʻat yozuvi'),cur,'uz: …\nru: …\nen: …',true,T('Saqlash'));if(v==null)return;
  const o={src:e.src||'uz'};v.split('\n').forEach(l=>{const m=l.match(/^\s*(uz|ru|en)\s*:\s*(.*)$/i);if(m)o[m[1].toLowerCase()]=m[2].trim()});
  if(!o[o.src]){toast(T('Soʻz boʻsh boʻlmasin'));return}
  const a=load(),x=a.find(y=>y.id===e.id);if(x){LANGS.forEach(l=>{x[l]=o[l]||''});x.at=Date.now();save(a)}else add(o);
  toast('✓ '+T('Lugʻat yozuvi saqlandi'));cb&&cb()}
/* So'z kartasiga tugmalar: tarjima topilgach (🌐 blok paydo bo'lganda) yoki shaxsiy yozuv ochilganda */
function decorate(){const B=document.getElementById('wcB'),WCw=document.getElementById('wcW');if(!B||!WCw||B.querySelector('.my74'))return;
  const w=WCw.textContent.trim();if(!w)return;
  const info=(document.getElementById('wcI')||{}).textContent||'';
  const lang=/^RU/.test(info)?'ru':/^EN/.test(info)?'en':'uz';
  const mine=find(w,lang)||(()=>{try{const U=(window.__o51||{}).uzLat;return U?find(U(w),lang):null}catch(e){return null}})()||info.split(/[\s·→]+/).map(x=>find(x,lang)).find(Boolean)||null;
  const bar=document.createElement('div');bar.className='wca my74';
  if(mine){bar.innerHTML='<button class="tb" data-a="ed">✎ <span>'+T('Tahrirlash')+'</span></button><button class="tb" data-a="rm">🗑 <span>'+T('Lugʻatdan oʻchirish')+'</span></button><button class="tb" data-a="ls">📚 <span>'+T('Shaxsiy lugʻat')+'</span></button>';
    bar.querySelector('[data-a=ed]').onclick=()=>edit(mine,()=>{bar.remove()});
    bar.querySelector('[data-a=rm]').onclick=()=>{remove(mine.id);toast(T('Shaxsiy lugʻatdan oʻchirildi'));bar.remove()};
    bar.querySelector('[data-a=ls]').onclick=listSheet;
    B.insertBefore(bar,B.firstChild);return}
  const tr=[...B.querySelectorAll('.wce')].find(x=>/🌐/.test(x.textContent));if(!tr)return;
  const got={};tr.querySelectorAll('.o').forEach(o=>{const k=(o.querySelector('i')||{}).textContent||'';const v=(o.querySelector('span')||{}).textContent||'';
    const l=/^RU/i.test(k)?'ru':/^EN/i.test(k)?'en':/^UZ/i.test(k)?'uz':null;if(l&&v)got[l]=v});
  if(!Object.keys(got).length)return;
  const lat=(info.split('·').map(s=>s.trim()).filter(s=>s&&!/^(UZ|RU|EN)/.test(s)&&!/Lug|Нет|Not/.test(s)).pop())||w;
  const entry=Object.assign({src:lang},got);entry[lang]=lang==='uz'&&/[Ѐ-ӿ]/.test(w)?lat:w;
  const ctx=[...B.querySelectorAll('.wcx p')].map(p=>p.textContent).join(' ').slice(0,200);if(ctx)entry.ctx=ctx;
  bar.innerHTML='<button class="tb pri" data-a="add">＋ <span>'+T('Lugʻatga qoʻshish')+'</span></button><button class="tb" data-a="ed">✎ <span>'+T('Tahrirlab qoʻshish')+'</span></button>';
  bar.querySelector('[data-a=add]').onclick=()=>{const e=add(entry);if(e){toast('✓ '+T('Shaxsiy lugʻatga qoʻshildi')+': '+entry[lang],T('Tahrirlash'),()=>edit(e));bar.innerHTML='<small style="color:var(--accent)">✓ '+T('Lugʻatda saqlandi — keyingi safar darhol ochiladi')+'</small>'}};
  bar.querySelector('[data-a=ed]').onclick=()=>edit(entry,()=>{bar.innerHTML='<small style="color:var(--accent)">✓ '+T('Lugʻatda saqlandi — keyingi safar darhol ochiladi')+'</small>'});
  tr.after(bar)}
let mo=null;function hook(){const B=document.getElementById('wcB');if(!B||B.dataset.m74)return;B.dataset.m74=1;mo=new MutationObserver(()=>{try{decorate()}catch(e){}});mo.observe(B,{childList:true,subtree:true})}
setInterval(()=>{hook();try{const d=document.getElementById('wcard');if(d&&d.classList.contains('on'))decorate()}catch(e){}},1200);
/* Shaxsiy lugʻat roʻyxati (Soʻz daftari / sozlamalardan chaqiriladi) */
function listSheet(){const a=load().sort((x,y)=>y.at-x.at);if(typeof pickSheet!=='function')return;
  if(!a.length){toast(T('Shaxsiy lugʻat hozircha boʻsh — notanish soʻz kartasida «＋ Lugʻatga qoʻshish»ni bosing'));return}
  pickSheet(T('Shaxsiy lugʻat')+' ('+a.length+')',a.slice(0,200).map(e=>[e.id,(e.uz||e.ru||e.en),LANGS.filter(l=>e[l]).map(l=>l.toUpperCase()+': '+e[l]).join(' · ')]),null,id=>{const e=a.find(x=>x.id===id);if(e)edit(e)})}
const TR={'Lugʻatga qoʻshish':['В словарь','Add to dictionary'],'Tahrirlab qoʻshish':['Изменить и добавить','Edit and add'],'Tahrirlash':['Изменить','Edit'],
 'Lugʻatdan oʻchirish':['Удалить из словаря','Remove from dictionary'],'Shaxsiy lugʻat':['Личный словарь','Personal dictionary'],
 'Shaxsiy lugʻatga qoʻshildi':['Добавлено в личный словарь','Added to personal dictionary'],'Shaxsiy lugʻatdan oʻchirildi':['Удалено из личного словаря','Removed from personal dictionary'],
 'Lugʻatda saqlandi — keyingi safar darhol ochiladi':['Сохранено — в следующий раз откроется сразу','Saved — opens instantly next time'],
 'Lugʻat yozuvi':['Запись словаря','Dictionary entry'],'Lugʻat yozuvi saqlandi':['Запись сохранена','Entry saved'],'Soʻz boʻsh boʻlmasin':['Слово не должно быть пустым','The word must not be empty'],
 'Shaxsiy lugʻat hozircha boʻsh — notanish soʻz kartasida «＋ Lugʻatga qoʻshish»ni bosing':['Личный словарь пока пуст — нажмите «＋ В словарь» в карточке незнакомого слова','Your personal dictionary is empty — tap “＋ Add to dictionary” on an unknown word card']};
try{for(const k in TR)I18.map.set(k,TR[k])}catch(e){}
window.__o74={load,add,remove,find,edit,listSheet,decorate};
})();
