/* ===================== 11.11 · ext102: «Majlis bayonnomasi» — diktovka matnidan, internetsiz =====================
   Akmal tasdiqlagan burilishli taklif (21.11.2026). Daftar yoki qayddagi «Eksport» menyusiga «Majlis bayonnomasi» qoʻshiladi:
   matn gaplarga ajratiladi va telefonda (serverga yuborilmaydi) qoidalar asosida tahlil qilinadi:
   • Qarorlar — «qaror qilindi», «kelishildi», «maʼqullandi», «tasdiqlandi», «belgilandi»…
   • Topshiriqlar — «topshirilsin», «yuklatilsin», «zimmasiga», «-ilsin/-sin», «kerak/zarur/lozim» (masʼul yoki muddat bilan);
     masʼul («Karimovga», «… boʻlimiga», «… zimmasiga») va muddat («15-dekabrgacha», «2 hafta ichida», «dushanbagacha», «doimiy»).
   • Ishtirokchilar — familiyalar (-ov, -ev, -ova, -eva…), «X: …» shaklidagi soʻzlovchi belgilari.
   Natija: Word (DOCX, topshiriqlar jadvali bilan) yoki yangi qayd. Soʻzlovchini ovozdan ajratish yoʻq — uni «Familiya: …» deb aytish mumkin. */
(function(){
const T=s=>{try{return t18(s)}catch(e){return s}};
const S=f=>{try{return f()}catch(e){return null}};
const AP="ʻʼ'’`‘";
const MON='yanvar|fevral|mart|aprel|may|iyun|iyul|avgust|sentabr|oktabr|noyabr|dekabr';
const DEC=/qaror (qilindi|qabul qilindi|qildi|qilinsin)|kelishildi|ma[ʼ'’]?qullandi|tasdiqlandi|tasdiqlansin|belgilandi|qabul qilindi|rozilik bildirildi|ma[ʼ'’]?lumot uchun qabul/i;
const TASK=/topshiril(sin|di)|yuklatil(sin|di)|zimmasiga|ta[ʼ'’]?minlasin|ta[ʼ'’]?minlansin|tayyorla(sin|nsin)|ishlab chiqilsin|amalga oshirilsin|kiritilsin|yuborilsin|o[ʻ'’]rganib chiqilsin|nazorat qilinsin|bajarilsin|ijro etilsin|[a-zʻʼ']+(il|in|l)sin\b/i;
const NEED=/\b(kerak|zarur|lozim|shart)\b/i;
const DUE=new RegExp('(\\d{1,2}[-\\s](?:'+MON+')(?:gacha|ga qadar)?|\\d{1,2}\\.\\d{1,2}(?:\\.\\d{2,4})?(?:\\s*(?:gacha|ga qadar))?|\\d+\\s*(?:kun|hafta|oy)\\s*(?:ichida|davomida|muddatda)|(?:dushanba|seshanba|chorshanba|payshanba|juma|shanba|yakshanba)(?:\\s*kuni)?(?:gacha|ga qadar)|(?:hafta|oy|yil|chorak)\\s*oxirigacha|muntazam(?:\\s*ravishda)?|doimiy(?:\\s*ravishda)?|zudlik bilan|bugun(?:gacha)?|ertaga(?:cha)?)','i');
const SUR=/\b([A-ZʻЁА-Я][a-zʻʼ'’а-яё]+(?:ov|ev|yev|ova|eva|yeva|iy|skiy|skaya|xoʻjayev|xodjayev))(?:ga|ning|ni|dan|da|lar)?\b/g;
const RESP=new RegExp('(?:^|[\\s,(])((?:[A-Z][a-z'+AP+']+\\s){0,3}[A-Z][a-z'+AP+']+?)(?:ning)?\\s*(?:ga|ka|qa|zimmasiga)\\b|((?:[A-Za-z'+AP+']+\\s){0,2}(?:bo[ʻ\'’]lim|boshqarma|departament|markaz|xizmat|laboratoriya|sektor|guruh|vazirlik|agentlik)(?:i|lari)?)(?:ga|lariga|iga)\\b');
const SPK=new RegExp('^([A-Z][a-z'+AP+']+(?:\\s[A-Z][a-z'+AP+']*\\.?){0,2})\\s*:\\s*(.+)$');
function sentences(t){return String(t).replace(/\r/g,'').split(/(?<=[.!?…])\s+|\n+/).map(s=>s.trim()).filter(s=>s.length>2)}
function cap(s){return s?s[0].toUpperCase()+s.slice(1):s}
function analyze(text){const lat=/[Ѐ-ӿ]/.test(text)&&window.__o94?S(()=>__o94.uzLatin(text))||text:text;
  const ss=sentences(lat),dec=[],task=[],talk=[],agenda=[],who=new Set();
  ss.forEach(s=>{const sp=s.match(SPK);if(sp)who.add(sp[1].trim());
    let m;SUR.lastIndex=0;while((m=SUR.exec(s)))who.add(m[1]);
    if(/kun tartib/i.test(s)){agenda.push(s.replace(/^.*kun tartib[a-z]*\s*[:\-–—]?\s*/i,'')||s);return}
    const d=s.match(DUE),r=s.match(RESP);
    if(TASK.test(s)||(NEED.test(s)&&(d||r))){let resp=r?(r[2]||'').trim():'';if(r&&r[1]){const c=r[1].trim();if(/(ov|ev|yev|ova|eva|yeva|iy|skiy|skaya)$/.test(c)||who.has(c))resp=c}resp=resp.replace(/^(shu|ushbu|bu)\s+/i,'');
      task.push({t:s,who:cap(resp),due:d?d[1]:''});return}
    if(DEC.test(s)){dec.push(s);return}
    talk.push(s)});
  return {ss,dec,task,talk,agenda,who:[...who].filter(w=>w.length>2).slice(0,30),src:lat}}
function dateUz(d){return String(d.getDate()).padStart(2,'0')+'.'+String(d.getMonth()+1).padStart(2,'0')+'.'+d.getFullYear()}
const xe=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
function wp(t,o){o=o||{};return '<w:p>'+(o.c||o.sp?'<w:pPr>'+(o.c?'<w:jc w:val="center"/>':'')+(o.sp?'<w:spacing w:before="240"/>':'')+'</w:pPr>':'')+'<w:r>'+(o.b?'<w:rPr><w:b/>'+(o.sz?'<w:sz w:val="'+o.sz+'"/>':'')+'</w:rPr>':'')+'<w:t xml:space="preserve">'+xe(t)+'</w:t></w:r></w:p>'}
function wtc(t,w,b){return '<w:tc><w:tcPr><w:tcW w:w="'+w+'" w:type="dxa"/></w:tcPr>'+wp(t,{b})+'</w:tc>'}
function docXml(A,title){const d=new Date();const B=['<w:tblBorders>',...['top','left','bottom','right','insideH','insideV'].map(k=>'<w:'+k+' w:val="single" w:sz="4" w:space="0" w:color="808080"/>'),'</w:tblBorders>'].join('');
  let x=wp(T('MAJLIS BAYONNOMASI'),{c:1,b:1,sz:28})+(title?wp(title,{c:1}):'')+wp(T('Sana')+': '+dateUz(d))+
    wp(T('Ishtirokchilar')+': '+(A.who.length?A.who.join(', '):'________________'));
  if(A.agenda.length){x+=wp(T('Kun tartibi')+':',{b:1,sp:1});A.agenda.forEach((s,i)=>x+=wp((i+1)+'. '+s))}
  x+=wp('I. '+T('Muhokama'),{b:1,sp:1});(A.talk.length?A.talk:[T('(alohida qayd etilmagan)')]).forEach(s=>x+=wp(s));
  x+=wp('II. '+T('Qarorlar'),{b:1,sp:1});(A.dec.length?A.dec:[T('(qaror topilmadi)')]).forEach((s,i)=>x+=wp((A.dec.length?(i+1)+'. ':'')+s));
  x+=wp('III. '+T('Topshiriqlar'),{b:1,sp:1});
  if(A.task.length){x+='<w:tbl><w:tblPr><w:tblW w:w="9355" w:type="dxa"/>'+B+'</w:tblPr><w:tblGrid><w:gridCol w:w="567"/><w:gridCol w:w="5245"/><w:gridCol w:w="1984"/><w:gridCol w:w="1559"/></w:tblGrid>'+
    '<w:tr>'+wtc('№',567,1)+wtc(T('Topshiriq'),5245,1)+wtc(T('Masʼul'),1984,1)+wtc(T('Muddat'),1559,1)+'</w:tr>'+
    A.task.map((k,i)=>'<w:tr>'+wtc(String(i+1),567)+wtc(k.t,5245)+wtc(k.who||'—',1984)+wtc(k.due||'—',1559)+'</w:tr>').join('')+'</w:tbl>'}
  else x+=wp(T('(topshiriq topilmadi)'));
  x+=wp(T('Rais')+': ____________________',{sp:1})+wp(T('Kotib')+': ____________________');
  x+=wp(T('Bayonnoma Ovoza tomonidan diktovka matnidan telefonda avtomatik tuzildi — imzolashdan oldin tekshiring.'),{sp:1});
  return '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>'+x+
    '<w:sectPr><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1134" w:right="850" w:bottom="1134" w:left="1701" w:header="709" w:footer="709" w:gutter="0"/></w:sectPr></w:body></w:document>'}
function docx(A,title){const z=window.__o94&&__o94.zip;if(!z)return null;
  return z([['[Content_Types].xml','<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>'],
    ['_rels/.rels','<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>'],
    ['word/document.xml',docXml(A,title)]])}
function noteHtml(A,title){const E=s=>esc(s);let h='<h3>'+E(T('Majlis bayonnomasi'))+'</h3><p>'+E(T('Sana'))+': '+dateUz(new Date())+'</p><p><b>'+E(T('Ishtirokchilar'))+':</b> '+E(A.who.join(', ')||'—')+'</p>';
  if(A.agenda.length)h+='<p><b>'+E(T('Kun tartibi'))+':</b></p><ol>'+A.agenda.map(s=>'<li>'+E(s)+'</li>').join('')+'</ol>';
  h+='<p><b>'+E(T('Qarorlar'))+'</b></p>'+(A.dec.length?'<ol>'+A.dec.map(s=>'<li>'+E(s)+'</li>').join('')+'</ol>':'<p>—</p>');
  h+='<p><b>'+E(T('Topshiriqlar'))+'</b></p>'+(A.task.length?'<ol>'+A.task.map(k=>'<li>'+E(k.t)+(k.who||k.due?' <i>('+E([k.who&&T('Masʼul')+': '+k.who,k.due&&T('Muddat')+': '+k.due].filter(Boolean).join('; '))+')</i>':'')+'</li>').join('')+'</ol>':'<p>—</p>');
  h+='<p><b>'+E(T('Muhokama'))+'</b></p>'+A.talk.map(s=>'<p>'+E(s)+'</p>').join('');return h}
function saveB(name,mime,u8){if(!N.saveB64){toast(T('Ilovaning yangi versiyasi kerak'));return}let s='';for(let i=0;i<u8.length;i+=0x8000)s+=String.fromCharCode.apply(null,u8.subarray(i,i+0x8000));N.saveB64(name,mime,btoa(s))}
function source(){const qe=document.getElementById('qe');if(qe&&qe.classList.contains('on')){const b=document.getElementById('qeB');return {text:b?b.innerText:'',title:(document.getElementById('qeT')||{}).value||''}}
  return {text:(typeof text!=='undefined'&&text)?text.value:'',title:''}}
function run(){const src=source(),t=String(src.text||'').trim();if(sentences(t).length<2){toast(T('Bayonnoma uchun matn juda qisqa'));return}
  const A=analyze(t),title=src.title||'';
  pickSheet(T('Majlis bayonnomasi'),[['docx','Word (DOCX)',A.dec.length+' '+T('ta qaror')+', '+A.task.length+' '+T('ta topshiriq')+', '+A.who.length+' '+T('ta ishtirokchi')],
    ['note',T('Yangi qayd sifatida ochish'),T('Tahrirlab, keyin yuborish mumkin')]],'',k=>{
    if(k==='docx'){const u=docx(A,title);if(u)saveB('Bayonnoma-'+dateUz(new Date()).replace(/\./g,'-')+'.docx','application/vnd.openxmlformats-officedocument.wordprocessingml.document',u)}
    else if(k==='note'){S(()=>{navTo('qd');window.__o37.edit(null,{title:T('Majlis bayonnomasi')+' '+dateUz(new Date()),html:noteHtml(A,title)})})}})}
/* «Eksport» menyusiga band */
try{const _ps=pickSheet;pickSheet=function(ttl,items,cur,cb){if(ttl===T('Eksport')&&Array.isArray(items)&&!items.some(x=>x[0]==='min')){
    items=items.concat([['min',T('Majlis bayonnomasi'),T('Qarorlar, topshiriqlar, masʼul va muddat — internetsiz, Word')]]);const f=cb;cb=k=>{if(k==='min'){setTimeout(run,180);return}return f&&f(k)}}
  return _ps.call(this,ttl,items,cur,cb)}}catch(e){}
const TR={'Majlis bayonnomasi':['Протокол совещания','Meeting minutes'],'MAJLIS BAYONNOMASI':['ПРОТОКОЛ СОВЕЩАНИЯ','MEETING MINUTES'],'Sana':['Дата','Date'],'Ishtirokchilar':['Участники','Participants'],
 'Kun tartibi':['Повестка дня','Agenda'],'Muhokama':['Обсуждение','Discussion'],'Qarorlar':['Решения','Decisions'],'Topshiriqlar':['Поручения','Action items'],'Topshiriq':['Поручение','Action item'],
 'Masʼul':['Ответственный','Responsible'],'Muddat':['Срок','Deadline'],'Rais':['Председатель','Chair'],'Kotib':['Секретарь','Secretary'],
 '(alohida qayd etilmagan)':['(отдельно не отмечено)','(not recorded separately)'],'(qaror topilmadi)':['(решения не найдены)','(no decisions found)'],'(topshiriq topilmadi)':['(поручения не найдены)','(no action items found)'],
 'Bayonnoma Ovoza tomonidan diktovka matnidan telefonda avtomatik tuzildi — imzolashdan oldin tekshiring.':['Протокол автоматически составлен Ovoza из текста диктовки на телефоне — проверьте перед подписанием.','These minutes were drafted automatically by Ovoza on the phone from dictated text — check before signing.'],
 'Bayonnoma uchun matn juda qisqa':['Текст слишком короткий для протокола','The text is too short for minutes'],'ta qaror':['решений','decisions'],'ta topshiriq':['поручений','action items'],'ta ishtirokchi':['участников','participants'],
 'Yangi qayd sifatida ochish':['Открыть как новую заметку','Open as a new note'],'Tahrirlab, keyin yuborish mumkin':['Можно отредактировать и отправить','Edit it, then send'],
 'Qarorlar, topshiriqlar, masʼul va muddat — internetsiz, Word':['Решения, поручения, ответственные и сроки — без интернета, Word','Decisions, action items, owners and deadlines — offline, Word']};
try{for(const k in TR)if(!I18.map.has(k))I18.map.set(k,TR[k])}catch(e){}
window.__o102={analyze,docXml,docx,noteHtml,run,sentences};
})();
