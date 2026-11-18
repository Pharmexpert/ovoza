/* 10.5 · ext82: S3 «Yigʻilish yordamchisi» — Daftardagi diktovkadan rasmiy bayonnoma (31.10.2026, Akmal tasdiqlagan).
   Daftar matni ≥ 40 soʻz boʻlsa matn oynasi pastida «📋 Bayonnoma» tugmasi chiqadi.
   Bosilganda: mavzu va ishtirokchilar soʻraladi → bayonnoma tuziladi:
     • Claude ulangan boʻlsa (Sozlamalar → AI) — idoraviy uslubda toʻliq matn;
     • aks holda qurilmaning oʻzida: asosiy fikrlar (ekstraktiv xulosa), topshiriqlar va muddatlar (gaplardan ajratiladi).
   Natija Qaydlarga yoziladi (muharrirda ochiladi). Muddati aniqlangan topshiriqlar uchun — roziligingiz bilan — eslatma qoʻyiladi. */
(function(){
const safe=f=>{try{return f()}catch(e){}};
const T=s=>{try{return t18(s)}catch(e){return s}};
const TR={'Bayonnoma':['Протокол','Minutes'],'Yigʻilish mavzusi':['Тема совещания','Meeting topic'],'Ishtirokchilar':['Участники','Participants'],
 'Masalan: Choraklik hisobot muhokamasi':['Например: обсуждение квартального отчёта','For example: quarterly report review'],'Ism-familiyalar, vergul bilan':['ФИО через запятую','Names, separated by commas'],
 'Davom etish':['Далее','Continue'],'Bayonnoma tuzish':['Составить протокол','Create minutes'],'Bayonnoma tuzilmoqda…':['Составляю протокол…','Creating minutes…'],
 'Bayonnoma Qaydlarga yozildi':['Протокол сохранён в Заметки','Minutes saved to Notes'],'Muddatlar uchun eslatma qoʻyilsinmi?':['Поставить напоминания на сроки?','Set reminders for deadlines?'],
 'Eslatma qoʻyish':['Поставить','Set reminders'],'Muhokama qilindi':['Обсуждено','Discussed'],'Topshiriqlar':['Поручения','Action items'],'Muddat':['Срок','Deadline'],
 'Kun tartibi':['Повестка дня','Agenda'],'Rais':['Председатель','Chair'],'Kotib':['Секретарь','Secretary'],'Sana':['Дата','Date'],'Mavzu':['Тема','Topic'],
 'Topshiriq':['Поручение','Action'],'belgilanmagan':['не указан','not set']};
try{for(const k in TR)if(!I18.map.has(k))I18.map.set(k,TR[k])}catch(e){}
const MON=['yanvar','fevral','mart','aprel','may','iyun','iyul','avgust','sentabr','oktabr','noyabr','dekabr'];
const TASK=/(topshiril|kerak|lozim|zarur|taʼminla|ta'minla|bajaril|tayyorla|yuboril|koʻrib chiq|ko'rib chiq|nazorat|masʼul|mas'ul|qaror qilin|belgilansin|muddat|gacha\b|\bsin\b|sin\.|ilsin|lsin\b)/i;
const sents=t=>String(t).replace(/\s+/g,' ').split(/(?<=[.!?…])\s+/).map(s=>s.trim()).filter(s=>s.length>3);
const pad=n=>String(n).padStart(2,'0');
/* muddat: 05.11.2026 · 5.11 · 5-noyabr(gacha) · ertaga · bir haftada */
function due(s,now){now=now||new Date();let m=/\b(\d{1,2})\.(\d{1,2})(?:\.(\d{2,4}))?\b/.exec(s);
  if(m){let y=m[3]?+m[3]:now.getFullYear();if(y<100)y+=2000;const d=new Date(y,+m[2]-1,+m[1],9,0);if(!m[3]&&d<now)d.setFullYear(y+1);if(+m[2]>=1&&+m[2]<=12)return d}
  m=new RegExp('\\b(\\d{1,2})\\s*-?\\s*('+MON.join('|')+')','i').exec(s);
  if(m){const d=new Date(now.getFullYear(),MON.indexOf(m[2].toLowerCase()),+m[1],9,0);if(d<now)d.setFullYear(d.getFullYear()+1);return d}
  if(/\bertaga\b/i.test(s)){const d=new Date(now);d.setDate(d.getDate()+1);d.setHours(9,0,0,0);return d}
  if(/bir hafta|1 hafta|hafta ichida/i.test(s)){const d=new Date(now);d.setDate(d.getDate()+7);d.setHours(9,0,0,0);return d}
  return null}
const fmt=d=>pad(d.getDate())+'.'+pad(d.getMonth()+1)+'.'+d.getFullYear();
function offline(text,topic,people,now){now=now||new Date();const S=sents(text);
  const tasks=S.filter(s=>TASK.test(s)).slice(0,15).map(s=>({t:s,d:due(s,now)}));
  const rest=S.filter(s=>!TASK.test(s)).join(' ');
  let key=[];try{key=window.__o37&&__o37.summary?__o37.summary(rest||text,Math.max(3,Math.min(8,Math.round(S.length/3)))):[]}catch(e){}
  if(!key.length)key=S.filter(s=>!TASK.test(s)).slice(0,5);
  return {topic,people,date:now,key,tasks}}
function html(P){const e=s=>esc(String(s||''));
  let h='<h2 style="text-align:center">'+e(T('Bayonnoma'))+'</h2>'+
   '<p><b>'+e(T('Sana'))+':</b> '+e(fmt(P.date))+', '+pad(P.date.getHours())+':'+pad(P.date.getMinutes())+'</p>'+
   '<p><b>'+e(T('Mavzu'))+':</b> '+e(P.topic||'—')+'</p>'+
   '<p><b>'+e(T('Ishtirokchilar'))+':</b> '+e(P.people||'—')+'</p>';
  if(P.ai){return h+'<div>'+P.ai+'</div>'}
  h+='<h3>1. '+e(T('Muhokama qilindi'))+'</h3><ul>'+P.key.map(s=>'<li>'+e(s)+'</li>').join('')+'</ul>';
  h+='<h3>2. '+e(T('Topshiriqlar'))+'</h3>';
  if(P.tasks.length)h+='<table style="width:100%;border-collapse:collapse"><tr><th style="text-align:left">№</th><th style="text-align:left">'+e(T('Topshiriq'))+'</th><th style="text-align:left;white-space:nowrap">'+e(T('Muddat'))+'</th></tr>'+
    P.tasks.map((x,i)=>'<tr><td>'+(i+1)+'</td><td>'+e(x.t)+'</td><td style="white-space:nowrap">'+(x.d?e(fmt(x.d)):e(T('belgilanmagan')))+'</td></tr>').join('')+'</table>';
  else h+='<p>—</p>';
  return h+'<p style="margin-top:18px"><b>'+e(T('Rais'))+':</b> ____________ &nbsp;&nbsp; <b>'+e(T('Kotib'))+':</b> ____________</p>'}
const SYS='You are the secretary of an Uzbek state institution. From the meeting transcript, write official meeting minutes in Uzbek (Latin script), official administrative register (idoraviy uslub), third person. Structure exactly: "Kun tartibi" (numbered), "Muhokama qilindi" (concise paragraphs per agenda item), "Qaror qilindi" (numbered decisions), "Topshiriqlar" as an HTML table with columns №, Topshiriq, Ijrochi, Muddat (dd.mm.yyyy or "belgilanmagan"). Do not invent facts, names or dates that are not in the transcript. Output only HTML fragments (h3, p, ol, table).';
async function build(){const ta=$('text');const text=(ta&&ta.value||'').trim();if(text.split(/\s+/).length<20){toast(T('Bayonnoma uchun matn juda qisqa'));return}
  const I=window.__o34&&__o34.inSheet;if(!I)return;
  const topic=await I(T('Yigʻilish mavzusi'),'',T('Masalan: Choraklik hisobot muhokamasi'),false,T('Davom etish'));if(topic==null)return;
  const people=await I(T('Ishtirokchilar'),'',T('Ism-familiyalar, vergul bilan'),false,T('Bayonnoma tuzish'));if(people==null)return;
  const P=offline(text,topic.trim(),people.trim());
  const A=window.__ai;if(A&&A.has&&A.has()){toast(T('Bayonnoma tuzilmoqda…'));
    try{const out=await A.ask(SYS,'Mavzu: '+P.topic+'\nIshtirokchilar: '+P.people+'\nSana: '+fmt(P.date)+'\n\nYigʻilish yozuvi:\n'+text,{max:3000});
      P.ai=String(out||'').replace(/```html|```/g,'').replace(/<script[\s\S]*?<\/script>/gi,'').replace(/\son\w+="[^"]*"/gi,'')}catch(e){}}
  const Q=window.__o37;if(!Q||!Q.edit)return;
  Q.edit(null,{title:'📋 '+T('Bayonnoma')+(P.topic?' — '+P.topic:''),html:html(P)});safe(()=>Q.dirty());toast(T('Bayonnoma Qaydlarga yozildi'));safe(()=>vib(15));
  const withD=P.tasks.filter(x=>x.d&&x.d>new Date());
  if(withD.length&&N.noteRemind)setTimeout(()=>askSheet(T('Muddatlar uchun eslatma qoʻyilsinmi?'),withD.map(x=>fmt(x.d)+' — '+x.t.slice(0,80)).join('\n'),{ok:'Eslatma qoʻyish',cancel:'Keyinroq'}).then(y=>{
    if(!y)return;withD.forEach((x,i)=>safe(()=>N.noteRemind('bay_'+Date.now()+'_'+i,T('Topshiriq muddati'),x.t.slice(0,140),x.d.getTime())));toast(withD.length+' '+T('ta eslatma qoʻyildi'))}),900)}
/* Daftar: «📋 Bayonnoma» tugmasi (≥ 40 soʻz, oʻzbekcha oyna, yozish toʻxtagan) */
function paint(){const p=$('srcPane'),ta=$('text');if(!p||!ta)return;let b=$('bay82');
  if(!b){b=document.createElement('button');b.id='bay82';b.type='button';b.className='bay82';b.onclick=build;p.appendChild(b)}
  const n=(ta.value.trim().match(/\S+/g)||[]).length,hid=!(n>=40&&(typeof state==='undefined'||state==='idle'));
  if(b.hidden!==hid)b.hidden=hid;const t='📋 '+T('Bayonnoma');if(b.textContent!==t)b.textContent=t}
safe(()=>{const ta=$('text');if(ta)ta.addEventListener('input',()=>setTimeout(paint,0))});
setInterval(()=>{if(!document.hidden)safe(paint)},1500);setTimeout(()=>safe(paint),900);
try{for(const [k,v] of Object.entries({'Bayonnoma uchun matn juda qisqa':['Слишком короткий текст для протокола','Text is too short for minutes'],'Topshiriq muddati':['Срок поручения','Action deadline'],'ta eslatma qoʻyildi':['напоминаний поставлено','reminders set']}))if(!I18.map.has(k))I18.map.set(k,v)}catch(e){}
window.__o82={build,offline,html,due,paint};
})();
