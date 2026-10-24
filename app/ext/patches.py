# Base (8.4) interfeysiga nuqtali tuzatishlar — build.py tomonidan ext*.js qoʻshilishidan OLDIN qoʻllanadi.
PATCHES = [
 # --- confirm() → askSheet (ilova uslubida), prompt() → askInput ---
 ("""  if(!confirm('Tiklansinmi?\\n'+bkSummary(o)+'\\nSana: '+String(o.date||'').slice(0,10)+'\\nHozirgi maʼlumotlar shu nusxa bilan almashtiriladi.'))return;
  N.save('snap_before_restore.json',bkData());""",
  """  askSheet('Zaxiradan tiklansinmi?',bkSummary(o)+'\\nSana: '+String(o.date||'').slice(0,10)+'\\nHozirgi maʼlumotlar shu nusxa bilan almashtiriladi.',{ok:'Tiklash',danger:true}).then(y=>{if(!y)return;bkApply2(o)})}
function bkApply2(o){
  N.save('snap_before_restore.json',bkData());"""),
 ("""$('apDel').onclick=()=>{if(confirm('Audio oʻchirilsinmi?')){N.auDelete(id);scr('ap',false);auRender();toast('Oʻchirildi')}};""",
  """$('apDel').onclick=()=>{scr('ap',false);auDelOne({id:id,title:m.title})};"""),
 ("""$('apRen').onclick=()=>{const t=prompt('Yangi nom',m.title||'');if(t&&t.trim()){N.auRename(id,t.trim());m.title=t.trim();$('apH').textContent=m.title}};""",
  """$('apRen').onclick=()=>{askInput('Yangi nom',m.title||'').then(t=>{if(t){N.auRename(id,t);m.title=t;$('apH').textContent=m.title;toast('Nom saqlandi')}})};"""),
 ("""  else{const t=prompt(t18('Yangi nom'),o.title||'');if(t&&t.trim()){try{N.auRename(o.id,t.trim())}catch(e){}auRender()}}})}""",
  """  else{askInput(t18('Yangi nom'),o.title||'').then(t=>{if(t){try{N.auRename(o.id,t)}catch(e){}auRender();toast('Nom saqlandi')}})}})}"""),
 ("""    else if(k==='del'&&confirm('Oʻzbekcha ovoz modeli oʻchirilsinmi?')){try{N.uzTtsDelete()}catch(e){}uzRow()}})}""",
  """    else if(k==='del')askSheet('Oʻzbekcha ovoz modeli oʻchirilsinmi?','114 MB joy boʻshaydi. Kerak boʻlganda qayta yuklab olinadi.',{ok:'Oʻchirish',danger:true}).then(y=>{if(!y)return;try{N.uzTtsDelete()}catch(e){}uzRow();toast('Model oʻchirildi')})})}"""),
 ("""  if(confirm(t18('Telefonda oʻzbekcha ovoz yoʻq. Ovoza oʻzbekcha ovoz modelini yuklab olsinmi? (114 MB, bir marta, keyin internetsiz ishlaydi)')))uzDownload();return}""",
  """  askSheet(t18('Telefonda oʻzbekcha ovoz yoʻq'),t18('Ovoza oʻzbekcha ovoz modelini yuklab olsinmi? (114 MB, bir marta, keyin internetsiz ishlaydi)'),{ok:'Yuklab olish'}).then(y=>{if(y)uzDownload()});return}"""),
 ("""  $('stoBody').querySelectorAll('[data-del]').forEach(b=>b.onclick=()=>{if(!confirm(t18('Model oʻchirilsinmi? Kerak boʻlganda qayta yuklab olinadi.')))return;
    const ok=N.deleteModel?N.deleteModel(b.dataset.del):false;""",
  """  $('stoBody').querySelectorAll('[data-del]').forEach(b=>b.onclick=()=>askSheet(t18('Model oʻchirilsinmi?'),t18('Kerak boʻlganda qayta yuklab olinadi.'),{ok:'Oʻchirish',danger:true}).then(y=>{if(!y)return;
    const ok=N.deleteModel?N.deleteModel(b.dataset.del):false;"""),
 ("""toast(ok?'Oʻchirildi':'Hozir oʻchirib boʻlmaydi (model ishlatilmoqda yoki yuklanmoqda)');stoRender();try{paint()}catch(e){}});""",
  """toast(ok?'Oʻchirildi':'Hozir oʻchirib boʻlmaydi (model ishlatilmoqda yoki yuklanmoqda)');stoRender();try{paint()}catch(e){}}));"""),
 ("""  if($('whClr'))$('whClr').onclick=()=>{if(confirm(t18('Soʻzlar tarixi tozalansinmi?'))){WH=[];LS.set('wordHist',WH);whOpen()}};""",
  """  if($('whClr'))$('whClr').onclick=()=>{const old=WH.slice();WH=[];LS.set('wordHist',WH);whOpen();toast('Soʻzlar tarixi tozalandi','Bekor qilish',()=>{WH=old;LS.set('wordHist',WH);whOpen()})};"""),

 ("""function auDelOne(o){if(!confirm(t18('Audio oʻchirilsinmi?')+'\\n«'+(o.title||'Audio')+'»'))return;let ok=false;try{ok=N.auDelete(o.id)}catch(e){}toast(ok?'Audio oʻchirildi':'Oʻchirib boʻlmadi');auRender()}""",
  """function auDelOne(o){let ok=false;try{ok=N.auDelete(o.id)}catch(e){}auRender();if(!ok){toast('Oʻchirib boʻlmadi');return}
  toast('Audio oʻchirildi · «'+(o.title||'Audio')+'»','Bekor qilish',()=>{let r=false;try{r=N.auUndelete&&N.auUndelete(o.id)}catch(e){}auRender();toast(r?'Qaytarildi':'Qaytarib boʻlmadi')})}
window.auDelOne=auDelOne;"""),

 # --- Audiolar va Profil — asosiy (tab) ekranlar: ochilganda boshqa ochiq ekranlar yopiladi (ilgari ular ustma-ust qolib, ichki ekranlar koʻrinmas edi) ---
 ("""function auOpen(){scr('au');auRender()}""",
  """function auOpen(){document.querySelectorAll('section.on,.modal.on,#pkSheet.on').forEach(s=>{if(s.id!=='au')s.classList.remove('on')});scr('au');auRender();try{tabSync()}catch(e){}}"""),
 ("""function pfOpen(){scr('pf');pfRender()}""",
  """function pfOpen(){document.querySelectorAll('section.on,.modal.on,#pkSheet.on').forEach(s=>{if(s.id!=='pf')s.classList.remove('on')});scr('pf');pfRender();try{tabSync()}catch(e){}}"""),

 # --- Reja: «Vaqt» bandi hech narsa qilmasdi → Natijalar (tracker) ekranini ochadi ---
 ("""{id:'min',n:'Vaqt',ok:(s.t||0)>=goals.min*60,t:'Vaqt: '+fmtMin(s.t)+' / '+goals.min+' daq',go:null}""",
  """{id:'min',n:'Vaqt',ok:(s.t||0)>=goals.min*60,t:'Vaqt: '+fmtMin(s.t)+' / '+goals.min+' daq',go:()=>trkOpen()}"""),

 # --- Kunlik reja: grammatika nomida «…» boʻlsa, ikkinchi marta qoʻshtirnoqqa olinmaydi («««To be» feʼli…»» xatosi) ---
 ("""t:'Grammatika'+(g?': «'+g.uz+'»':' — barcha mavzular tugagan')""",
  """t:'Grammatika'+(g?': '+(gt=>/[«»"]/.test(gt)?gt:'«'+gt+'»')(uiLang==='ru'&&g.ru?g.ru:uiLang==='en'?g.en:g.uz):' — barcha mavzular tugagan')"""),

 # --- i18n: toʻliq gap shablonlari (I18PRE) lugʻatdagi alohida soʻzlar almashtirilishidan OLDIN qoʻllanadi ---
 ("""  let r=s.replace(I18.re,(m,p,k)=>p+I18.map.get(k)[L]);for(const [a,b] of I18R[uiLang])r=r.replace(a,b);""",
  """  let r=s;if(window.I18PRE)for(const [a,b] of (I18PRE[uiLang]||[]))r=r.replace(a,b);r=r.replace(I18.re,(m,p,k)=>p+I18.map.get(k)[L]);for(const [a,b] of I18R[uiLang])r=r.replace(a,b);"""),

 # --- Zaxira: matn oʻlchami, bilim oʻsishi tarixi, yutuqlar va soʻzlar tarixi ham zaxiraga kiritiladi (ilgari tiklashda yoʻqolardi) ---
 ("""BK_KEYS=['auRep',""","""BK_KEYS=['fontScale','growth','msDone','wordHist','auRep',"""),
 # --- Tezlik: xrBuild — normallashtirilgan gap bir marta saqlanadi; koʻp soʻzli iboralar eng kam uchraydigan soʻzi orqali qidiriladi ---
 (r"""    (e.x||[]).forEach(s=>{const si=S.length,p=s.replace(/\*/g,'');S.push({s,p,e});e._xi.push(si);
      (norm(p).match(""",
  r"""    (e.x||[]).forEach(s=>{const si=S.length,p=s.replace(/\*/g,''),np=norm(p);S.push({s,p,e,np});e._xi.push(si);
      (np.match("""),
 (r"""const c=tok.get(k.split(' ')[0]);if(!c)return;
    const re=new RegExp('(^|[^a-z])'+k.replace(/[-']/g,'\\$&')+'([^a-z]|$)');c.forEach(si=>{if(re.test(norm(S[si].p)))add(k,si)})});""",
  r"""let c=null;for(const w of k.split(' ')){const t=tok.get(w);if(!t){c=null;break}if(!c||t.size<c.size)c=t}if(!c)return;
    const re=new RegExp('(^|[^a-z])'+k.replace(/[-']/g,'\\$&')+'([^a-z]|$)');c.forEach(si=>{if(re.test(S[si].np))add(k,si)})});"""),

 # --- IELTS Writing: toʻliq namuna insho (Band 8) + ekspert izohi ---
 (r"""(t.model?'<button class="tb" id="ieMod">'+svg('eye')+'<span>Namuna javob rejasini koʻrish</span></button><div id="ieModT" style="display:none" class="rule"></div>':'')""",
  """(t.model?'<button class="tb" id="ieMod">'+svg('eye')+'<span>Namuna javob rejasini koʻrish</span></button><div id="ieModT" style="display:none" class="rule"></div>':'')+(t.essay?'<button class="tb" id="ieEss" style="margin-top:8px">'+svg('award')+'<span>Namuna insho (Band 8)</span></button><div id="ieEssT" style="display:none" class="rule ess"></div>':'')"""),
 ("""if(t.model)$('ieMod').onclick=()=>{const m=$('ieModT');m.style.display=m.style.display==='none'?'':'none';m.innerHTML=t.model};""",
  """if(t.model)$('ieMod').onclick=()=>{const m=$('ieModT');m.style.display=m.style.display==='none'?'':'none';m.innerHTML=t.model};
  if(t.essay)$('ieEss').onclick=()=>{const m=$('ieEssT');const show=m.style.display==='none';
    const go=()=>{m.style.display='';const nt=uiLang==='ru'?(t.note_ru||t.note_uz):t.note_uz;const wc=(t.essay.replace(/<[^>]+>/g,' ').match(/[A-Za-z0-9'%-]+/g)||[]).length;
      m.innerHTML='<div class="essw noi18n">'+t.essay+'</div><p class="muted" style="margin-top:6px">'+wc+' soʻz</p>'+(nt?'<div class="essn"><b>'+(uiLang==='ru'?'Почему это высокий балл':'Nega bu yuqori ball')+'</b><p class="noi18n">'+esc(nt)+'</p></div>':'');i18Tree(m)};
    if(!show){m.style.display='none';return}
    if(words(ta.value||'')<40)askSheet('Avval oʻzingiz yozib koʻring','Namunani oʻz javobingizni yozgandan keyin koʻrish koʻproq foyda beradi. Baribir hozir ochilsinmi?',{ok:'Ochish',cancel:'Avval yozaman'}).then(y=>{if(y)go()});else go()};"""),

 # --- Zaxira: audio bilan birga (ZIP) ---
 ("""  <button class="tb" id="bkImp" data-i="upload"><span>Fayldan tiklash</span></button>""",
  """  <button class="tb" id="bkZip" data-i="headset"><span>Audio bilan birga saqlash (ZIP)</span></button>
  <button class="tb" id="bkImp" data-i="upload"><span>Fayldan tiklash (JSON yoki ZIP)</span></button>"""),
 ("""$('bkImp').onclick=()=>{try{N.importFile()}catch(e){toast('Fayl ochib boʻlmadi')}};""",
  """$('bkImp').onclick=()=>{try{N.importFile()}catch(e){toast('Fayl ochib boʻlmadi')}};
$('bkZip').onclick=()=>{if(!N.exportZip){toast('Bu funksiya ilovaning yangi versiyasida ishlaydi');return}try{N.exportZip('Ovoza-zaxira-audio-'+bkStamp()+'.zip',bkData());toast('Audio fayllar bilan zaxira tayyorlanmoqda…')}catch(e){toast('Saqlab boʻlmadi')}};"""),

 # ---- v8.6: «Oʻquv markazi» → «Bosh menyu»; ikkinchi tab — «Kutubxona» ----
 ("""<button class="ib" id="openHub" data-i="grid" aria-label="Oʻquv markazi"></button>""","""<button class="ib" id="openHub" data-i="grid" aria-label="Bosh menyu"></button>"""),
 ("""<h2>Oʻquv markazi</h2>""","""<h2>Bosh menyu</h2>"""),
 (""""Oʻquv markazi": ["Учебный центр", "Learning hub"]""",""""Oʻquv markazi": ["Главное меню", "Main menu"], "Bosh menyu": ["Главное меню", "Main menu"], "Kutubxona": ["Библиотека", "Library"]"""),
 ("""hub:'Oʻquv markazi'""","""hub:'Bosh menyu'"""),
 ("""hub:'Учебный центр'""","""hub:'Главное меню'"""),
 ("""hub:'Learning hub'""","""hub:'Main menu'"""),
 ("""const TABS=[['hub','grid','Oʻquv markazi'],['lib','book','Lugʻat'],""","""Object.assign(IC,{home:'<path d="M3 11 12 4l9 7"/><path d="M5 10v10h14V10"/><path d="M10 20v-5h4v5"/>',library:'<path d="M4 4h4v16H4zM10 4h4v16h-4zM16.3 4.6l3.6 1-3.9 14.8-3.6-1z"/>'});
const TABS=[['hub','home','Bosh menyu'],['kt','library','Kutubxona'],['lib','book','Lugʻat'],"""),
 ("""const ROOTS=new Set(['hub','lib','au','pf']);""","""const ROOTS=new Set(['hub','kt','lib','au','pf']);"""),
 ("""  if(t==='hub')hubOpen();else if(t==='lib')""","""  if(t==='hub')hubOpen();else if(t==='kt'){if(window.ktOpen)window.ktOpen()}else if(t==='lib')"""),
 ("""(e.t?' · '+esc(e.t)+(ftp?' № '+tpNo(e):''):'')""","""(e.t?' · '+esc(tpName(e.t))+(ftp?' № '+tpNo(e):''):'')"""),
 ("""try{const st=N.startScreen&&N.startScreen();if(st==='hub')setTimeout(hubOpen,300);""","""try{const st=N.startScreen&&N.startScreen();window.__st0=st||'';if(st&&st.indexOf('note:')===0)setTimeout(()=>{try{window.qdOpen();window.__o37.edit(st.slice(5))}catch(e){}},900);else if(st==='hub')setTimeout(hubOpen,300);"""),
 ("""$('bkExp').onclick=()=>{try{N.exportFile('Ovoza-zaxira-'+bkStamp()+'.json',bkData())}catch(e){toast('Saqlab boʻlmadi')}};""","""$('bkExp').onclick=()=>{try{window.__bkFull=1;N.exportFile('Ovoza-zaxira-'+bkStamp()+'.json',bkData())}catch(e){toast('Saqlab boʻlmadi')}finally{window.__bkFull=0}};"""),
 ("""$('bkNow').onclick=()=>{snapLatest(true);try{N.exportFile('Ovoza-zaxira-'+bkStamp()+'.json',bkData())}catch(e){toast('Saqlab boʻlmadi')}};""","""$('bkNow').onclick=()=>{snapLatest(true);try{window.__bkFull=1;N.exportFile('Ovoza-zaxira-'+bkStamp()+'.json',bkData())}catch(e){toast('Saqlab boʻlmadi')}finally{window.__bkFull=0}};"""),
]

# a11y: pfTrk nomi toʻgʻridan-toʻgʻri belgilanadi (ext30 dagi subtree MutationObserver oʻrniga)
PATCHES.append(("""<button id="pfTrk">'+svg('chart')+'</button>""","""<button id="pfTrk" aria-label="'+t18('Natijalar va maqsadlar')+'">'+svg('chart')+'</button>"""))
