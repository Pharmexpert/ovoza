/* ===================== 11.12 · ext108: Profil — Sozlamalar kabi roʻyxat =====================
   Akmal (21.11.2026): «Barcha dasturlarni profil qismini sozlamalardagi kabi roʻyxat koʻrinishida ber».
   Profil kartalar oʻrniga ixcham sarlavha (rasm, ism, hisob) va guruhlangan qatorlar roʻyxati (#pf108).
   Har bir qator mavjud elementni bosadi — xatti-harakat oʻzgarmaydi, faqat koʻrinish soddalashadi.
   Ilovaga tegishli boʻlmagan qatorlar (masalan, oʻrganmaydigan foydalanuvchida «Bilim oʻsishi») koʻrsatilmaydi. */
(function(){
const T=s=>{try{return t18(s)}catch(e){return s}};
const S=f=>{try{return f()}catch(e){return null}};
const E=s=>{try{return esc(s)}catch(e){return String(s)}};
const FLAT=(()=>{try{return !!LS.get('set97flat',0)}catch(e){return false}})();
const WI={qd:'notes',kt:'library',au:'speaker',dic:'book'};
const live=el=>!!el&&!el.closest('.hid84,.hid84l');
const txt=el=>el?String(el.textContent||'').replace(/\s+/g,' ').trim():'';
function row(id,ic,title,sub,val){return '<button type="button" class="n97 pf108r" data-p="'+id+'"><span class="ri" aria-hidden="true">'+(S(()=>svg(ic))||'')+'</span><b>'+E(title)+(sub?'<small>'+E(sub)+'</small>':'')+'</b>'+(val?'<span class="val">'+E(val)+'</span>':'')+'<span class="chev" aria-hidden="true">›</span></button>'}
function group(t,rows){rows=rows.filter(Boolean);return rows.length?'<h4 class="pf108h">'+E(T(t))+'</h4><div class="nav97 pf108g">'+rows.join('')+'</div>':''}
let MAP={};
function build(){const B=document.getElementById('pfBody');if(!B||FLAT)return;if(document.getElementById('pf108')&&B.dataset.k108===B.dataset.k108n)return;
  MAP={};let n=0;const reg=el=>{const k='p'+(n++);MAP[k]=el;return k};
  const td=B.querySelector('.pftd');let todayRow='';
  if(td){const ring=txt(td.querySelector('.pfring text')),sub=txt(td.querySelector('.pftdh p'));const k=reg(td);todayRow=row(k,'flame',T('Bugungi reja')+(ring?' · '+ring:''),sub||'',null)}
  const work=[...B.querySelectorAll('.pfw')].filter(live).map(w=>row(reg(w),WI[w.dataset.w]||'grid',txt(w.querySelector('span:not(.pfwi)')),txt(w.querySelector('small')),txt(w.querySelector('b'))));
  const pick=(sel,ic,title)=>{const el=B.querySelector(sel);if(!live(el))return null;const t=title||txt(el.querySelector('b')&&el.querySelector('b').firstChild||el);const s=txt(el.querySelector('small'));return row(reg(el),ic,t,s,null)};
  const learn=[pick('#pfGw','chart',T('Bilim oʻsishi')),pick('#pfPlanNew','target',T('Mening dasturim')),pick('#pfRes','chart'),pick('#pfSes','clock'),pick('#pfLb','trophy'),
    pick('#pfAllB','award',T('Nishonlar')),pick('#pfCert','cert',T('Sertifikat olish')),pick('#pfFree','timer')];
  const safe=B.querySelector('.pfsafe'),bk=B.querySelector('#pfBk');
  const data=bk?[row(reg(bk),'backup',T('Zaxira va sinxron'),txt(safe&&safe.querySelector('p')),null)]:[];
  const help=[...B.querySelectorAll('.pfqr')].filter(x=>live(x)&&!['pfRes','pfSes','pfLb'].includes(x.id)).map(x=>{const ic={pfAllSet:'gear',pfMode:'user',pfGuide:'bookOpen',pfFam75:'grid'}[x.id]||'headset';
    const b=x.querySelector('b');const title=b?txt(b.firstChild):txt(x);const sm=txt(x.querySelector('small'));const val=x.id==='pfMode'?txt(x).replace(/^.*Rejim\s*/,''):'';return row(reg(x),ic,title,x.id==='pfMode'?'':sm,val)});
  let L=document.getElementById('pf108');if(!L){L=document.createElement('div');L.id='pf108';const h=B.querySelector('.pfh');if(h)h.after(L);else B.prepend(L)}
  L.innerHTML=group('Bugun',[todayRow])+group('Mening ishlarim',work)+group('Oʻqish va natijalar',learn)+group('Maʼlumotlar',data)+group('Sozlamalar va yordam',help);
  L.querySelectorAll('[data-p]').forEach(b=>b.onclick=()=>{const el=MAP[b.dataset.p];if(!el)return;S(()=>vib(8));
    if(el.classList.contains('pftd')){el.classList.toggle('show108');b.classList.toggle('open108');return}el.click()});
  B.classList.add('l108');S(()=>i18Tree(L))}
let q=0;S(()=>new MutationObserver(ms=>{if(ms.every(m=>m.target.closest&&m.target.closest('#pf108')))return;clearTimeout(q);q=setTimeout(()=>{const B=document.getElementById('pfBody');if(B&&!document.getElementById('pf108'))S(build);else if(B&&B.querySelector(':scope>.card2:not(.pf108seen)')){B.querySelectorAll(':scope>.card2').forEach(c=>c.classList.add('pf108seen'));const L=document.getElementById('pf108');if(L)L.remove();S(build)}},60)}).observe(document.body,{childList:true,subtree:true}));
const TR={'Bugun':['Сегодня','Today'],'Bugungi reja':['План на сегодня','Today’s plan'],'Mening ishlarim':['Мои материалы','My work'],'Oʻqish va natijalar':['Обучение и результаты','Learning and results'],
 'Maʼlumotlar':['Данные','Data'],'Sozlamalar va yordam':['Настройки и помощь','Settings and help'],'Bilim oʻsishi':['Рост знаний','Knowledge growth'],'Mening dasturim':['Моя программа','My programme'],
 'Nishonlar':['Награды','Badges'],'Sertifikat olish':['Получить сертификат','Get a certificate'],'Zaxira va sinxron':['Резервная копия и синхронизация','Backup and sync']};
try{for(const k in TR)if(!I18.map.has(k))I18.map.set(k,TR[k])}catch(e){}
window.__o108={build};
})();
