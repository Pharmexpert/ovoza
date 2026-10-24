/* ===================== v8.7 · ext40: Claude AI (foydalanuvchi API kaliti bilan), kitob qaydlari, lugʻatga qoʻshish, ovozli qayd audiosi ===================== */
(function(){
const T=s=>{try{return t18(s)}catch(e){return s}};
const Q=()=>window.__o37,K=()=>window.__o34||{};
/* Claude API hozircha oʻchiq (keyingi bosqichda yoqiladi): localStorage aiOn=1 boʻlsagina koʻrinadi */
const ON=()=>{try{return localStorage.getItem('aiOn')==='1'}catch(e){return false}};
const has=()=>{try{return ON()&&!!(N.aiKeyInfo&&N.aiKeyInfo())}catch(e){return false}};
const PEND={};let rq=0;
setTimeout(()=>{if(window.App)window.App.onAi=(r,st,v)=>{const f=PEND[r];delete PEND[r];f&&f(st,v)}},100);
/** Claude ga soʻrov: system — koʻrsatma, parts — matn yoki {img:dataURL} */
function ask(system,parts,opt){opt=opt||{};return new Promise((ok,no)=>{if(!N.aiAsk){no(new Error(T('Ilovaning yangi versiyasi kerak')));return}
  const content=(Array.isArray(parts)?parts:[parts]).map(p=>typeof p==='string'?{type:'text',text:p}:{type:'image',source:{type:'base64',media_type:'image/jpeg',data:p.img.replace(/^data:[^,]+,/,'')}});
  const body={system,max_tokens:opt.max||2048,messages:[{role:'user',content}]};const r='a'+(++rq);
  PEND[r]=(st,v)=>{if(st==='ok')ok(v);else if(st==='nokey'){keySheet();no(new Error(T('Claude API kaliti kiritilmagan')))}else no(new Error(v||'xato'))};
  try{N.aiAsk(r,JSON.stringify(body))}catch(e){delete PEND[r];no(e)}})}
const UIL=()=>({uz:'Uzbek (Latin script)',ru:'Russian',en:'English'})[typeof uiLang==='string'?uiLang:'uz']||'Uzbek (Latin script)';
const md=t=>esc(t).replace(/^### (.*)$/gm,'<h3>$1</h3>').replace(/^## (.*)$/gm,'<h3>$1</h3>').replace(/^# (.*)$/gm,'<h2>$1</h2>').replace(/\*\*(.+?)\*\*/g,'<b>$1</b>')
  .replace(/^\s*[-*•] (.*)$/gm,'<li>$1</li>').replace(/^\s*\d+[.)] (.*)$/gm,'<li>$1</li>').replace(/(<li>.*<\/li>\n?)+/g,m=>'<ul>'+m.replace(/\n/g,'')+'</ul>')
  .split(/\n{2,}/).map(b=>/^<(h\d|ul)/.test(b)?b:'<p>'+b.replace(/\n/g,'<br>')+'</p>').join('');
function busy(msg){toast('✨ '+(msg||T('Claude oʻylayapti…')))}
function fail(e){toast(T('AI xatosi')+': '+(e&&e.message||e))}
/* ---------- kalit oynasi ---------- */
function keySheet(){const info=has()?N.aiKeyInfo():'';
  pickSheet('✨ Claude AI',[['key',info?T('API kaliti')+': '+info:T('API kalitini kiritish'),T('console.anthropic.com → API Keys. Kalit faqat shu telefonda saqlanadi')],
    ['model',T('Model')+': '+modelName(N.aiModel?N.aiModel():''),T('Sifat va narx nisbati')],['test',T('Ulanishni tekshirish')],...(info?[['del',T('Kalitni oʻchirish')]]:[])],null,k=>{
    if(k==='key')K().inSheet('Anthropic API kaliti','',"sk-ant-…",false,'Saqlash').then(v=>{if(v==null)return;v=v.trim();if(v&&!/^sk-/.test(v)){toast(T('Kalit «sk-» bilan boshlanishi kerak'));return}N.aiKeySet(v);toast(v?T('Kalit saqlandi'):T('Kalit oʻchirildi'))});
    else if(k==='model')pickSheet(T('Model'),MODELS.map(m=>[m[0],m[1],T(m[2])]),N.aiModel(),v=>{N.aiModelSet(v);toast(T('Model')+': '+modelName(v))});
    else if(k==='test'){busy(T('Tekshirilmoqda…'));ask('Reply with one short friendly sentence in '+UIL()+'.','Salom!',{max:60}).then(t=>toast('✅ '+t)).catch(fail)}
    else if(k==='del'){N.aiKeySet('');toast(T('Kalit oʻchirildi'))}})}
const MODELS=[['claude-sonnet-5-5','Claude Sonnet 5.5','Tavsiya: tez va sifatli'],['claude-haiku-4-5-20251001','Claude Haiku 4.5','Eng tez va arzon'],['claude-opus-5-5','Claude Opus 5.5','Eng kuchli, qimmatroq']];
const modelName=id=>(MODELS.find(m=>m[0]===id)||[0,id||'—'])[1];
/* ---------- Qaydlar: AI menyusi ---------- */
function noteItems(){if(!ON())return [];if(!has())return [['c_key','🔑 '+T('Claude AI ni ulash'),T('Haqiqiy AI: xulosa, savol-javob, tahrir, OCR')]];
  return [['c_sum','✨ '+T('Claude: xulosa'),T('Qisqa mazmun va asosiy fikrlar')],['c_ask','💬 '+T('Claude: savol berish'),T('Qayd boʻyicha istalgan savol')],['c_edit','🪄 '+T('Claude: tahrir'),T('Imlo, grammatika va uslub (rasmiy yoki oddiy)')],
   ['c_tr','🌐 '+T('Claude: tarjima')],['c_todo','☑️ '+T('Claude: vazifalar roʻyxati'),T('Matndan qilinadigan ishlarni ajratadi')],['c_ocr','🔍 '+T('Claude: rasmdagi matnni aniqlash'),T('Qayddagi rasmlar va PDF sahifalaridan')]]}
async function noteAct(k,txt){const o=Q();
  try{
  if(k==='c_key')return keySheet();
  if(k==='c_sum'){busy();const t=await ask('You summarise notes. Answer in '+UIL()+'. Format: a one-sentence gist, then 3-7 bullet points with the key facts, numbers and decisions. No preamble.',txt.slice(0,60000));o.addHtml('<div class="qsum"><b>✨ '+T('Xulosa')+' · Claude</b>'+md(t)+'</div>',true);toast(T('Xulosa qoʻshildi'))}
  else if(k==='c_ask'){const q=await K().inSheet('Qayd boʻyicha savol','','Masalan: asosiy muddatlar qaysilar?',true,'Soʻrash');if(!q||!q.trim())return;busy();
    const t=await ask('Answer the question using only the note. If the note does not contain the answer, say so. Answer in the language of the question.',[txt.slice(0,60000),'\n\nSavol: '+q]);o.addHtml('<div class="qtr"><b>💬 '+esc(q)+'</b>'+md(t)+'</div>')}
  else if(k==='c_edit')pickSheet(T('Tahrir uslubi'),[['fix',T('Faqat xatolarni tuzatish')],['off',T('Rasmiy (idoraviy) uslub')],['simple',T('Soddaroq va ravon')]],null,async st=>{busy();
    const how={fix:'Correct only spelling, grammar and punctuation; keep wording.',off:'Rewrite in a formal, official administrative register.',simple:'Rewrite in simpler, clear, fluent language.'}[st];
    try{const t=await ask(how+' Keep the original language and script (Uzbek Latin uses oʻ and gʻ). Keep paragraphs and lists. Return only the edited text.',txt.slice(0,60000),{max:4096});
      o.addHtml('<div class="qtr"><b>🪄 '+T('Tahrirlangan matn')+'</b>'+md(t)+'</div>');toast(T('Tahrirlangan matn qoʻshildi'))}catch(e){fail(e)}});
  else if(k==='c_tr')pickSheet(T('Qaysi tilga?'),[['Uzbek (Latin script)','Oʻzbekcha'],['Uzbek (Cyrillic script)','Ўзбекча (кирилл)'],['Russian','Русский'],['English','English']],null,async lg=>{busy();
    try{const t=await ask('Translate the text into '+lg+'. Keep formatting, numbers and terminology accurate (pharmaceutical and regulatory terms where relevant). Return only the translation.',txt.slice(0,60000),{max:4096});o.addHtml('<div class="qtr"><b>🌐 '+esc(lg)+'</b>'+md(t)+'</div>')}catch(e){fail(e)}});
  else if(k==='c_todo'){busy();const t=await ask('Extract the action items (tasks, deadlines, owners) from the note as a plain list, one per line, starting each line with "- ". Answer in '+UIL()+'. If none, reply "-".',txt.slice(0,60000));
    const items=t.split('\n').map(l=>l.replace(/^\s*[-*•]\s*/,'').trim()).filter(l=>l&&l!=='-');if(!items.length){toast(T('Vazifa topilmadi'));return}
    o.addHtml('<ul class="qchk">'+items.map(i=>'<li>'+esc(i)+'</li>').join('')+'</ul>');toast(items.length+' '+T('ta vazifa qoʻshildi'))}
  else if(k==='c_ocr'){const imgs=[...document.querySelectorAll('#qeB img')].slice(0,8);if(!imgs.length){toast(T('Qaydda rasm yoki PDF sahifasi yoʻq'));return}busy(T('Matn aniqlanmoqda…'));
    const parts=imgs.map(i=>({img:jpeg(i)})).filter(p=>p.img);
    const t=await ask('Transcribe all text from the images exactly, in reading order, keeping the original language and script. Separate images with a blank line. Return only the text.',[...parts,'Matnni aniqlang.'],{max:4096});
    o.addHtml('<div class="qtr"><b>🔍 '+T('Aniqlangan matn')+'</b>'+md(t)+'</div>')}
  }catch(e){fail(e)}}
function jpeg(img,max){try{const c=document.createElement('canvas'),s=Math.min(1,(max||1600)/Math.max(img.naturalWidth,img.naturalHeight));c.width=Math.round(img.naturalWidth*s);c.height=Math.round(img.naturalHeight*s);
  c.getContext('2d').drawImage(img,0,0,c.width,c.height);return c.toDataURL('image/jpeg',.85)}catch(e){return null}}
/* ---------- Oʻquvchi: AI va kitob qaydlari ---------- */
function rdText(){const r=K().R||{};if(r.kind==='pdf'){const t=document.querySelector('#krPdf');return ''}const el=$('krText');return el?el.innerText:''}
async function pdfPageImg(){const r=K().R||{};if(!r.pdf)return null;const pg=await r.pdf.getPage(r.pg||1),v0=pg.getViewport({scale:1}),v=pg.getViewport({scale:Math.min(2.2,1600/v0.width)});
  const c=document.createElement('canvas');c.width=v.width;c.height=v.height;await pg.render({canvasContext:c.getContext('2d'),viewport:v}).promise;return c.toDataURL('image/jpeg',.85)}
async function pdfPageText(){const r=K().R||{};if(!r.pdf||!K().pageText)return '';try{return await K().pageText(r.pg||1,r.pdf,r.b.id)}catch(e){return ''}}
function rdAi(){const r=K().R||{};if(!r.b)return;const pdf=r.kind==='pdf';
  const items=[['sum','📝 '+(pdf?T('Sahifa xulosasi'):T('Bob xulosasi'))],...(ON()?[['ask','💬 '+T('Matn boʻyicha savol')]]:[]),['tr','🌐 '+(pdf?T('Sahifani tarjima qilish'):T('Bobni tarjima qilish'))]];
  if(pdf&&ON())items.push(['ocr','🔍 '+T('Sahifa matnini aniqlash (skanerlangan PDF)')]);items.push(['notes','📒 '+T('Kitob qaydlari')]);try{const X=window.__o56;if(X){items.push(['voc','📚 '+T('Kitob lugʻati'),T('Eng koʻp uchraydigan soʻzlar — tarjimasi bilan, bir bosishda daftarga')]);if(X.canLat())items.push(['lat','🔤 '+T(X.isLat()?'Kirill yozuvida oʻqish':'Lotin yozuvida oʻqish')])}}catch(e){}if(ON()&&!has())items.unshift(['key','🔑 '+T('Claude AI ni ulash'),T('Usiz: xulosa qurilmada (asosiy gaplar)')]);
  pickSheet('✨ '+T('AI yordamchi'),items,null,async k=>{if(k==='key')return keySheet();if(k==='voc')return window.__o56.voc();if(k==='lat')return window.__o56.toggleLat();if(k==='notes')return bookNotes();
    const title=r.b.title||r.b.name,loc=pdf?T('sahifa')+' '+r.pg:((r.data&&r.data.chapters&&r.data.chapters[r.ch]||{}).t||'');
    try{let txt=pdf?await pdfPageText():rdText();
      if(k==='ocr'||(pdf&&!txt.trim()&&k!=='ocr')){if(!has()){if(ON())keySheet();else toast(T('Bu sahifada matn qatlami yoʻq (skanerlangan). Matnni aniqlash keyingi versiyada'));return}busy(T('Matn aniqlanmoqda…'));const im=await pdfPageImg();txt=await ask('Transcribe all text from this book page exactly, keeping language, script and paragraph breaks. Return only the text.',[{img:im},'Matnni aniqlang.'],{max:4096});
        if(k==='ocr'){const n=Q().bookNote(r.b,'<h3>🔍 '+esc(loc)+'</h3>'+md(txt));toast(T('Matn Qaydlarga yozildi'),T('Ochish'),()=>Q().edit(n.id));return}}
      if(!txt.trim()){toast(T('Bu sahifada matn yoʻq'));return}
      if(k==='sum'){let html;if(has()){busy();const t=await ask('Summarise this part of the book «'+title+'». Answer in '+UIL()+': a one-sentence gist and 3-7 bullet points with key ideas and terms.',txt.slice(0,80000));html=md(t)}
        else html='<ul>'+Q().summary(txt,6).map(s=>'<li>'+esc(s)+'</li>').join('')+'</ul>';
        const n=Q().bookNote(r.b,'<div class="qsum"><b>✨ '+T('Xulosa')+' · '+esc(loc)+'</b>'+html+'</div><p><br></p>');toast(T('Xulosa kitob qaydiga yozildi'),T('Ochish'),()=>Q().edit(n.id))}
      else if(k==='ask'){if(!has()){if(ON())keySheet();return}const q=await K().inSheet('Savolingiz','','Masalan: bu bobning asosiy gʻoyasi nima?',true,'Soʻrash');if(!q||!q.trim())return;busy();
        const t=await ask('Answer the reader\'s question using this excerpt of the book «'+title+'». Quote briefly when useful. Answer in the language of the question.',[txt.slice(0,80000),'\n\nSavol: '+q]);
        const n=Q().bookNote(r.b,'<div class="qtr"><b>💬 '+esc(q)+'</b><small> — '+esc(loc)+'</small>'+md(t)+'</div><p><br></p>');toast(T('Javob kitob qaydiga yozildi'),T('Ochish'),()=>Q().edit(n.id))}
      else if(k==='tr')pickSheet(T('Qaysi tilga?'),[['uz','Oʻzbekcha'],['ru','Русский'],['en','English']],null,async tg=>{busy(T('Tarjima qilinmoqda…'));
        try{let out;if(has())out=await ask('Translate into '+({uz:'Uzbek (Latin script)',ru:'Russian',en:'English'})[tg]+'. Keep paragraphs. Return only the translation.',txt.slice(0,40000),{max:8000});
          else out=await new Promise((ok,no)=>{try{tr(txt.slice(0,6000),docLang(txt),tg,(st,v)=>st==='ok'?ok(v):no(new Error(v)),true)}catch(e){no(e)}});
          const n=Q().bookNote(r.b,'<div class="qtr"><b>🌐 '+esc(loc)+'</b>'+md(out)+'</div><p><br></p>');toast(T('Tarjima kitob qaydiga yozildi'),T('Ochish'),()=>Q().edit(n.id))}catch(e){fail(e)}})}
    catch(e){fail(e)}})}
/* kitob qaydlari: belgilashlar, qaydlar, xatchoʻplar, qoʻlyozma va Qaydlar */
function bookNotes(){const r=K().R||{};if(!r.b)return;const all=(K().NOTES&&K().NOTES())||[];const L=all.filter(n=>n.bid===r.b.id).sort((a,b)=>(a.ch??a.pg??0)-(b.ch??b.pg??0)||a.si-b.si);
  let ink={};try{ink=JSON.parse(N.load('ink_'+r.b.id+'.json')||'{}')}catch(e){}const inkN=Object.values(ink).filter(v=>v&&v.length).length;
  const qn=Q().DB().notes.find(n=>n.book===r.b.id&&!n.trash);const hl=L.filter(n=>n.c!=='bm'&&!n.note).length,nt=L.filter(n=>n.note).length,bm=L.filter(n=>n.c==='bm').length;
  pickSheet('📒 '+T('Kitob qaydlari'),[['sum',T('Jami')+': '+hl+' '+T('belgilash')+' · '+nt+' '+T('qayd')+' · '+bm+' '+T('xatchoʻp')+' · '+inkN+' '+T('qoʻlyozmali sahifa'),T('Hammasini bitta qaydga yigʻish (bob/sahifa boʻyicha)')],
    ...(qn?[['open','📖 '+T('Qaydlardagi kitob qaydini ochish'),qn.title]]:[]),['txt','📄 '+T('Matn fayli sifatida eksport')],...L.slice(0,40).map((n,i)=>['g'+i,(n.c==='bm'?'🔖 ':n.note?'✎ ':'🖍 ')+(n.q||'').slice(0,90),(n.note?n.note.slice(0,80)+' · ':'')+(n.pg?T('sahifa')+' '+n.pg:(r.data&&r.data.chapters&&r.data.chapters[n.ch]||{}).t||'')])],null,k=>{
    if(k==='open')Q().edit(qn.id);
    else if(k==='sum'||k==='txt'){const by={};L.forEach(n=>{const g=n.pg?T('sahifa')+' '+n.pg:((r.data&&r.data.chapters&&r.data.chapters[n.ch]||{}).t||T('Bob')+' '+((n.ch||0)+1));(by[g]=by[g]||[]).push(n)});
      if(k==='txt'){const t='# '+(r.b.title||r.b.name)+'\n\n'+Object.entries(by).map(([g,a])=>'## '+g+'\n'+a.map(n=>'— «'+(n.q||'')+'»'+(n.note?'\n  ✎ '+n.note:'')).join('\n')).join('\n\n');try{N.exportFile((r.b.title||'kitob').replace(/[\\/:*?"<>|]+/g,'_')+' — qaydlar.txt',t)}catch(e){}return}
      const html='<h2>📒 '+T('Belgilashlar va qaydlar')+'</h2>'+Object.entries(by).map(([g,a])=>'<h3>'+esc(g)+'</h3>'+a.map(n=>'<blockquote class="qq" style="border-color:'+({y:'#F5C04A',g:'#3DDC97',b:'#7CC4FA',p:'#F28CB1',bm:'#9B4DFF'}[n.c]||'#F5C04A')+'">'+esc(n.q||'')+'</blockquote>'+(n.note?'<p>✎ '+esc(n.note)+'</p>':'')).join('')).join('')+'<p><br></p>';
      const n=Q().bookNote(r.b,html);Q().edit(n.id)}
    else{const n=L[+k.slice(1)];try{if(n.pg&&K().gotoPage)K().gotoPage(n.pg)}catch(e){}}})}
/* ---------- muharrirda belgilangan soʻz: lugʻatga / tarjima ---------- */
let chip=null;
document.addEventListener('selectionchange',()=>{const b=$('qeB');if(!b||!$('qe').classList.contains('on'))return;const s=getSelection(),t=String(s||'').trim();
  if(!t||t.length>80||!b.contains(s.anchorNode)){if(chip)chip.hidden=true;return}
  if(!chip){chip=document.createElement('div');chip.className='qsel';chip.innerHTML='<button data-k="lib">📘 '+T('Lugʻatga')+'</button><button data-k="tr">🌐 '+T('Tarjima')+'</button>'+(ON()?'<button data-k="ai">✨ '+T('Izoh')+'</button>':'');$('qe').appendChild(chip);
    chip.onmousedown=e=>e.preventDefault();chip.onclick=e=>{const k=e.target.closest('button');if(!k)return;const w=String(getSelection()).trim();chip.hidden=true;if(!w)return;const lg=docLang(w)||'en';
      if(k.dataset.k==='lib'){try{window.__libEdit(w,lg==='uz'?'uz':lg);setTimeout(()=>{document.querySelectorAll('.modal.on,section.on').forEach(x=>{if(x.id!=='qe'&&x.id!=='qd')x.style.zIndex=50})},60)}catch(err){toast(T('Lugʻat ochilmadi'))}}
      else if(k.dataset.k==='tr'){const tg=lg==='en'?'uz':'en';try{tr(w,lg,tg,(st,v)=>{if(st==='ok')toast(w+' → '+v,T('Lugʻatga'),()=>window.__libEdit(w,lg));else if(st!=='skip')toast(v)},true)}catch(err){}}
      else{if(!has()){keySheet();return}busy();ask('Explain the word or phrase briefly for a language learner: meaning, part of speech, 2 short examples, and translations into Uzbek and Russian. Answer in '+UIL()+'.',w,{max:500}).then(t=>Q().addHtml('<div class="qtr"><b>📘 '+esc(w)+'</b>'+md(t)+'</div>')).catch(fail)}}}
  const r=s.getRangeAt(0).getBoundingClientRect();chip.hidden=false;chip.style.top=Math.max(60,r.top-52)+'px';chip.style.left=Math.max(8,Math.min(innerWidth-260,r.left))+'px'});
/* ---------- ovozli qayd: diktovka audiosini qaydga bogʻlash (sinxron transkripsiya bilan) ---------- */
let waitAu=0;const _st=()=>Q()&&Q().stopDict;
setTimeout(()=>{const A=window.App;if(!A)return;const o=A.onAuSaved;A.onAuSaved=function(id,src){if(src==='dict'&&Date.now()-waitAu<15000&&$('qe')&&$('qe').classList.contains('on')){waitAu=0;let m={};try{m=JSON.parse(N.auMeta(id)||'{}')}catch(e){}
    Q().addHtml('<div class="qau qvn" contenteditable="false" data-au="'+esc(id)+'"><button type="button" aria-label="Ijro">▶</button><span class="noi18n">🎙 '+T('Ovozli yozuv')+' · '+fmtT(m.dur||0)+'</span><small>'+T('matn bilan sinxron')+'</small></div><p><br></p>');toast(T('Ovozli yozuv qaydga biriktirildi'));return}
  return o&&o.apply(this,arguments)}},400);
const hk1=()=>{const b=$('qeRecX');if(b&&!b.dataset.w){b.dataset.w=1;b.addEventListener('click',()=>{waitAu=Date.now()},true)}};onBodyChange(hk1);
document.addEventListener('click',e=>{const a=e.target.closest('#qeB .qvn');if(!a)return;e.preventDefault();e.stopPropagation();try{Q().saveNote();apOpen(a.dataset.au)}catch(err){toast(T('Audio topilmadi'))}},true);
/* ---------- oʻquvchi sarlavhasiga ✨ va 📒 ---------- */
const hk2=()=>{const k=$('kr');if(!k||k.dataset.ai)return;const aa=$('krInk')||$('krAa');if(!aa)return;k.dataset.ai=1;
  const b=document.createElement('button');b.className='ib';b.id='krAi';b.setAttribute('aria-label',T('AI yordamchi'));b.innerHTML=svg('spark');aa.before(b);b.onclick=rdAi};onBodyChange(()=>setTimeout(hk2,50));
/* ---------- sozlamalarda «Claude AI» ---------- */
try{const _sr=setRender;setRender=function(){const r=_sr.apply(this,arguments);try{if(ON()&&N.aiKeySet&&!$('aiSec')){const k=$('syncSec')||($('bkNow')&&$('bkNow').closest('.sec'));if(k){k.insertAdjacentHTML('afterend','<div class="sec" id="aiSec"><h4>'+svg('spark')+T('Claude AI')+'</h4><p class="muted">'+T('Qaydlar va kitoblar uchun haqiqiy AI: xulosa, savol-javob, tahrir, tarjima, skanerlangan matnni aniqlash. Oʻz Anthropic API kalitingiz bilan ishlaydi; kalit faqat telefonda saqlanadi, matn faqat soʻralganda yuboriladi.')+'</p><button class="tb" id="aiCfg">'+svg('gear')+'<span>'+(has()?T('Sozlash')+' · '+N.aiKeyInfo():T('Ulash'))+'</span></button></div>');$('aiCfg').onclick=keySheet}}}catch(e){}return r}}catch(e){}
const TR={'Claude oʻylayapti…':['Claude думает…','Claude is thinking…'],'AI xatosi':['Ошибка ИИ','AI error'],'API kaliti':['API-ключ','API key'],'API kalitini kiritish':['Ввести API-ключ','Enter API key'],
 'console.anthropic.com → API Keys. Kalit faqat shu telefonda saqlanadi':['console.anthropic.com → API Keys. Ключ хранится только на этом телефоне','console.anthropic.com → API Keys. The key stays on this phone'],'Model':['Модель','Model'],'Sifat va narx nisbati':['Баланс качества и цены','Quality vs price'],
 'Ulanishni tekshirish':['Проверить подключение','Test connection'],'Kalitni oʻchirish':['Удалить ключ','Remove key'],'Kalit «sk-» bilan boshlanishi kerak':['Ключ должен начинаться с «sk-»','The key must start with “sk-”'],'Kalit saqlandi':['Ключ сохранён','Key saved'],'Kalit oʻchirildi':['Ключ удалён','Key removed'],
 'Tekshirilmoqda…':['Проверяю…','Checking…'],'Tavsiya: tez va sifatli':['Рекомендуется: быстро и качественно','Recommended: fast and good'],'Eng tez va arzon':['Самая быстрая и дешёвая','Fastest and cheapest'],'Eng kuchli, qimmatroq':['Самая сильная, дороже','Most capable, costlier'],
 'Claude AI ni ulash':['Подключить Claude AI','Connect Claude AI'],'Haqiqiy AI: xulosa, savol-javob, tahrir, OCR':['Настоящий ИИ: изложение, вопросы, правка, OCR','Real AI: summaries, Q&A, editing, OCR'],'Claude: xulosa':['Claude: изложение','Claude: summary'],'Qisqa mazmun va asosiy fikrlar':['Суть и главные мысли','Gist and key points'],
 'Claude: savol berish':['Claude: задать вопрос','Claude: ask'],'Qayd boʻyicha istalgan savol':['Любой вопрос по заметке','Any question about the note'],'Claude: tahrir':['Claude: правка','Claude: edit'],'Imlo, grammatika va uslub (rasmiy yoki oddiy)':['Орфография, грамматика, стиль','Spelling, grammar and style'],
 'Claude: tarjima':['Claude: перевод','Claude: translate'],'Claude: vazifalar roʻyxati':['Claude: список задач','Claude: action items'],'Matndan qilinadigan ishlarni ajratadi':['Выделяет задачи из текста','Pulls tasks out of the text'],'Claude: rasmdagi matnni aniqlash':['Claude: распознать текст на фото','Claude: text from images'],
 'Qayddagi rasmlar va PDF sahifalaridan':['Из фото и страниц PDF в заметке','From photos and PDF pages in the note'],'Qayd boʻyicha savol':['Вопрос по заметке','Question about the note'],'Tahrir uslubi':['Стиль правки','Editing style'],'Faqat xatolarni tuzatish':['Только исправить ошибки','Fix errors only'],
 'Rasmiy (idoraviy) uslub':['Официально-деловой стиль','Formal official style'],'Soddaroq va ravon':['Проще и понятнее','Simpler and clearer'],'Tahrirlangan matn':['Отредактированный текст','Edited text'],'Tahrirlangan matn qoʻshildi':['Отредактированный текст добавлен','Edited text added'],
 'Vazifa topilmadi':['Задач не найдено','No tasks found'],'ta vazifa qoʻshildi':['задач добавлено','tasks added'],'Qaydda rasm yoki PDF sahifasi yoʻq':['В заметке нет фото или страниц PDF','No images or PDF pages in the note'],'Matn aniqlanmoqda…':['Распознаю текст…','Recognising text…'],'Aniqlangan matn':['Распознанный текст','Recognised text'],
 'Sahifa xulosasi':['Изложение страницы','Page summary'],'Bob xulosasi':['Изложение главы','Chapter summary'],'Matn boʻyicha savol':['Вопрос по тексту','Ask about the text'],'Sahifani tarjima qilish':['Перевести страницу','Translate page'],'Bobni tarjima qilish':['Перевести главу','Translate chapter'],
 'Sahifa matnini aniqlash (skanerlangan PDF)':['Распознать текст страницы (скан PDF)','Recognise page text (scanned PDF)'],'Kitob qaydlari':['Заметки к книге','Book notes'],'Usiz: xulosa qurilmada (asosiy gaplar)':['Без него: изложение на устройстве (ключевые предложения)','Without it: on-device summary (key sentences)'],
 'Matn Qaydlarga yozildi':['Текст записан в заметки','Text saved to notes'],'Bu sahifada matn yoʻq':['На этой странице нет текста','No text on this page'],'Xulosa kitob qaydiga yozildi':['Изложение записано в заметку книги','Summary saved to the book note'],'Savolingiz':['Ваш вопрос','Your question'],
 'Javob kitob qaydiga yozildi':['Ответ записан в заметку книги','Answer saved to the book note'],'Tarjima kitob qaydiga yozildi':['Перевод записан в заметку книги','Translation saved to the book note'],'Jami':['Всего','Total'],'belgilash':['выделений','highlights'],'qayd':['заметок','notes'],'xatchoʻp':['закладок','bookmarks'],
 'qoʻlyozmali sahifa':['стр. с рукописью','pages with ink'],'Hammasini bitta qaydga yigʻish (bob/sahifa boʻyicha)':['Собрать всё в одну заметку (по главам/страницам)','Collect everything into one note'],'Qaydlardagi kitob qaydini ochish':['Открыть заметку книги','Open the book note'],'Matn fayli sifatida eksport':['Экспорт в текстовый файл','Export as text file'],
 'Belgilashlar va qaydlar':['Выделения и заметки','Highlights and notes'],'Bob':['Глава','Chapter'],'Lugʻatga':['В словарь','To dictionary'],'Izoh':['Пояснение','Explain'],'Lugʻat ochilmadi':['Не удалось открыть словарь','Could not open the dictionary'],'Ovozli yozuv':['Голосовая запись','Voice recording'],
 'matn bilan sinxron':['синхронно с текстом','synced with text'],'Ovozli yozuv qaydga biriktirildi':['Голосовая запись прикреплена','Voice recording attached'],'Audio topilmadi':['Аудио не найдено','Audio not found'],'Claude AI':['Claude AI','Claude AI'],'Sozlash':['Настроить','Settings'],'Ulash':['Подключить','Connect'],
 'Qaydlar va kitoblar uchun haqiqiy AI: xulosa, savol-javob, tahrir, tarjima, skanerlangan matnni aniqlash. Oʻz Anthropic API kalitingiz bilan ishlaydi; kalit faqat telefonda saqlanadi, matn faqat soʻralganda yuboriladi.':['Настоящий ИИ для заметок и книг: изложение, вопросы, правка, перевод, распознавание сканов. Работает с вашим ключом Anthropic API; ключ хранится только на телефоне, текст отправляется только по запросу.','Real AI for notes and books: summaries, Q&A, editing, translation, scan recognition. Uses your own Anthropic API key; the key stays on the phone and text is sent only when you ask.'],
 'Bu sahifada matn qatlami yoʻq (skanerlangan). Matnni aniqlash keyingi versiyada':['На странице нет текстового слоя (скан). Распознавание — в следующей версии','This page has no text layer (scan). Recognition comes in a later version'],'Ilovaning yangi versiyasi kerak':['Нужна новая версия приложения','Needs the new app version'],'Claude API kaliti kiritilmagan':['API-ключ Claude не введён','No Claude API key set']};
try{for(const k in TR)I18.map.set(k,TR[k])}catch(e){}
window.__ai={has,ask,noteItems,noteAct,keySheet,rdAi,bookNotes};
})();
