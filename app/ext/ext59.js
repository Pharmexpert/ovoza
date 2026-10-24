/* ===================== 10.1.2 · ext59: Sozlamalar → «Hisob» boʻlimi va hisobni ilova ichidan oʻchirish (Google Play talabi) ===================== */
(function(){
const T=s=>{try{return t18(s)}catch(e){return s}};
const O49=()=>window.__o49||{};
const esc2=s=>String(s||'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const acct=()=>{try{return (O49().acct||(()=>null))()}catch(e){return null}};
const PAGE='https://ovoza.cloud/delete-account';
async function delAcct(){const a=acct();
  if(!a){toast(T('Hisob ulanmagan'));return false}
  const y=await askSheet(T('Hisobni oʻchirish'),
    T('Hisobingiz va serverdagi unga bogʻliq maʼlumotlar butunlay oʻchiriladi: email, profil (ism, jins, tugʻilgan yil, maqsadlar), qurilma bogʻlanishi, statistika, murojaatlar.')+'\n\n'+
    T('Telefondagi kitoblar, lugʻat va qaydlar oʻchirilmaydi. Premium obuna Google Play’da alohida bekor qilinadi.')+'\n\n'+T('Bu amalni qaytarib boʻlmaydi.'),
    {ok:'Oʻchirish',danger:true});
  if(!y)return false;
  const o=O49();if(!o.api){toast(T('Server bilan aloqa yoʻq'));return false}
  let r=await o.api('/account/delete',{dev:o.dev(),token:a.token});
  if(typeof r==='string'){try{r=JSON.parse(r)}catch(e){r=null}}
  if(r&&r.ok){try{o.setAcct(null)}catch(e){}
    toast(T('Hisob oʻchirildi'));refresh();return true}
  if(r&&r.err==='auth'){try{o.setAcct(null)}catch(e){}toast(T('Hisob serverda topilmadi — ilovadan chiqarildi'));refresh();return false}
  toast(T('Oʻchirib boʻlmadi — internetni tekshiring'));return false}
function sec(){const a=acct();
  return '<div class="sec" id="accSec"><h4>'+T('Hisob')+'</h4>'+
   (a?'<p>'+T('Ulangan')+': <b class="noi18n">'+esc2(a.email)+'</b></p><div class="rowb wrap"><button class="tb" id="accOut">'+T('Chiqish')+'</button><button class="tb dng" id="accDel">'+T('Hisobni oʻchirish')+'</button></div>':
       '<p class="muted">'+T('Hisob ulanmagan. Ilova hisobsiz ham toʻliq ishlaydi.')+'</p>')+
   '<p class="muted"><button class="lnk" id="accInfo">'+T('Hisob va maʼlumotlarni oʻchirish tartibi')+'</button></p></div>'}
function bind(){
  if($('accOut'))$('accOut').onclick=()=>{try{O49().setAcct(null)}catch(e){}toast(T('Hisobdan chiqildi'));refresh()};
  if($('accDel'))$('accDel').onclick=async()=>{$('accDel').disabled=true;await delAcct();if($('accDel'))$('accDel').disabled=false};
  if($('accInfo'))$('accInfo').onclick=()=>{try{N.openUrl(PAGE)}catch(e){try{window.open(PAGE)}catch(x){}}}}
function refresh(){const s=$('accSec');if(s){s.outerHTML=sec();bind();try{i18Tree($('accSec'))}catch(e){}}}
function inject(){if($('accSec'))return;const set=$('set');if(!set)return;
  const after=$('proSec'),first=set.querySelector('.sec');
  if(after)after.insertAdjacentHTML('afterend',sec());else if(first)first.insertAdjacentHTML('beforebegin',sec());else return;
  bind();try{i18Tree($('accSec'))}catch(e){}}
try{const _sr=setRender;setRender=function(){const r=_sr.apply(this,arguments);try{inject()}catch(e){}return r}}catch(e){}
/* Hisob kartalari (onboarding va murojaat oynasi) yoniga ham «Hisobni oʻchirish» havolasi */
new MutationObserver(()=>{for(const id of ['onbOut','supOut']){const b=$(id);if(!b||b.nextElementSibling&&b.nextElementSibling.classList.contains('accDelL'))continue;
  const l=document.createElement('button');l.className='lnk accDelL';l.textContent=' · '+T('Hisobni oʻchirish');l.onclick=async()=>{if(await delAcct()){try{b.click()}catch(e){}}};b.after(l)}}).observe(document.body,{childList:true,subtree:true});
const TR={'Hisob':['Аккаунт','Account'],'Hisobni oʻchirish':['Удалить аккаунт','Delete account'],'Oʻchirish':['Удалить','Delete'],'Ulangan':['Подключён','Signed in as'],'Chiqish':['Выйти','Sign out'],
 'Hisob ulanmagan':['Аккаунт не подключён','No account connected'],'Hisob ulanmagan. Ilova hisobsiz ham toʻliq ishlaydi.':['Аккаунт не подключён. Приложение полностью работает и без него.','No account connected. The app works fully without one.'],
 'Hisob va maʼlumotlarni oʻchirish tartibi':['Как удалить аккаунт и данные','How account and data deletion works'],'Hisobdan chiqildi':['Вы вышли из аккаунта','Signed out'],'Hisob oʻchirildi':['Аккаунт удалён','Account deleted'],
 'Hisob serverda topilmadi — ilovadan chiqarildi':['Аккаунт не найден на сервере — выполнен выход','Account not found on the server — signed out'],'Oʻchirib boʻlmadi — internetni tekshiring':['Не удалось удалить — проверьте интернет','Could not delete — check your internet connection'],
 'Hisobingiz va serverdagi unga bogʻliq maʼlumotlar butunlay oʻchiriladi: email, profil (ism, jins, tugʻilgan yil, maqsadlar), qurilma bogʻlanishi, statistika, murojaatlar.':['Аккаунт и связанные с ним данные на сервере будут удалены полностью: email, профиль (имя, пол, год рождения, цели), привязка устройства, статистика, обращения.','Your account and its server data will be permanently deleted: email, profile (name, gender, birth year, goals), device link, statistics and support messages.'],
 'Telefondagi kitoblar, lugʻat va qaydlar oʻchirilmaydi. Premium obuna Google Play’da alohida bekor qilinadi.':['Книги, словарь и заметки на телефоне не удаляются. Подписка Premium отменяется отдельно в Google Play.','Books, vocabulary and notes on the phone are not deleted. A Premium subscription is cancelled separately in Google Play.'],
 'Bu amalni qaytarib boʻlmaydi.':['Это действие нельзя отменить.','This cannot be undone.']};
try{for(const k in TR)I18.map.set(k,TR[k])}catch(e){}
window.__o59={delAcct,inject,refresh};
})();
