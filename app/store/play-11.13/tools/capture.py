"""Capture real app UI (412x892 css @2x) for Play 11.13 screenshots.  python3 capture.py [pid ...] [--loc en,ru] [--only o1,o2]"""
import sys, os, time, json, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import *; from content import *
from playwright.sync_api import sync_playwright

ap = argparse.ArgumentParser(); ap.add_argument('pids', nargs='*'); ap.add_argument('--loc', default='en,ru'); ap.add_argument('--only', default='')
A = ap.parse_args() if __name__ == '__main__' else None
RAW = os.path.join(HERE, 'raw')
covers = write_books(); METAS, LIBJS = lib_js(covers)
NOW = int(time.time() * 1000); DAY = 86400000

# ---------------- locale content ----------------
UZ_DICT = ('Assalomu alaykum! Ertaga soat 10:30 da jamoa yigʻilishi boʻladi. Unda yangi loyiha rejasi, muddatlar va masʼul xodimlarni muhokama qilamiz.\n\n'
           'Iltimos, hisobotni 25-noyabrgacha tayyorlab qoʻying. Savollar boʻlsa, menga yozing.')
C = {
 'en': dict(
   conv=('Assalomu alaykum! Bozorga qanday borsam boʻladi?', 'Hello! How can I get to the market?', 'Go straight and turn left after the bridge.', 'Toʻgʻriga yuring va koʻprikdan keyin chapga buriling.'),
   notes=[('Shopping list', '<p>Bread, milk, apples, green tea.</p>', 'Personal', 0), ('Meeting notes', '<p>Agenda: project plan and the December release. Decision: testing starts on Monday.</p>', 'Work', 1),
          ('Book quotes', '<p>“A journey of a thousand miles begins with a single step.”</p>', 'Personal', 2), ('Ideas for the weekend', '<p>Visit the museum, call grandparents, try a new recipe.</p>', 'Personal', 3),
          ('Report outline', '<p>1. Results of the year. 2. Plans. 3. Budget.</p>', 'Work', 4)],
   folders=['Work', 'Personal'],
   diary_title='Saturday, 21 November',
   diary_html='<p>This morning I finished the project plan, and after lunch we had a short team meeting. The new version passed all the tests.</p><p>In the evening I went for a walk in the park — the weather was cold but sunny.</p><p>Tomorrow: send the report and read the third chapter. #work #walk</p>',
   seed=[(0, 9, 4, 'Productive Monday', 'Finished the project plan. #work'), (1, 20, 5, 'Dinner with family', 'A long walk after dinner. #family'), (2, 21, 4, 'Team meeting', 'The new version passed testing. #work'),
         (4, 8, 3, 'Morning run', '5 km before breakfast. #sport'), (6, 12, 5, 'Weekend', 'Read two chapters of a new book. #reading #family'), (8, 21, 4, 'Evening notes', 'Planned the next week. #work'), (10, 19, 5, 'Concert', 'Great music with friends. #family')],
   say='Tomorrow at 10 am dentist', pron=('I think we were here', 'i think we were here'),
 ),
 'ru': dict(
   conv=('Assalomu alaykum! Bozorga qanday borsam boʻladi?', 'Здравствуйте! Как пройти на рынок?', 'Идите прямо и после моста поверните налево.', 'Toʻgʻriga yuring va koʻprikdan keyin chapga buriling.'),
   notes=[('Список покупок', '<p>Хлеб, молоко, яблоки, зелёный чай.</p>', 'Личное', 0), ('Заметки со встречи', '<p>Повестка: план проекта и декабрьский релиз. Решение: тестирование с понедельника.</p>', 'Работа', 1),
          ('Цитаты из книг', '<p>«Дорога в тысячу ли начинается с первого шага».</p>', 'Личное', 2), ('Идеи на выходные', '<p>Сходить в музей, позвонить бабушке, попробовать новый рецепт.</p>', 'Личное', 3),
          ('План отчёта', '<p>1. Итоги года. 2. Планы. 3. Бюджет.</p>', 'Работа', 4)],
   folders=['Работа', 'Личное'],
   diary_title='Суббота, 21 ноября',
   diary_html='<p>Утром закончил план проекта, а после обеда у нас была короткая встреча команды. Новая версия прошла все тесты.</p><p>Вечером гулял в парке — было холодно, но солнечно.</p><p>Завтра: отправить отчёт и прочитать третью главу. #работа #прогулка</p>',
   seed=[(0, 9, 4, 'Продуктивный понедельник', 'Закончил план проекта. #работа'), (1, 20, 5, 'Ужин с семьёй', 'Долгая прогулка после ужина. #семья'), (2, 21, 4, 'Встреча команды', 'Новая версия прошла тесты. #работа'),
         (4, 8, 3, 'Утренняя пробежка', '5 км до завтрака. #спорт'), (6, 12, 5, 'Выходной', 'Прочитал две главы новой книги. #чтение #семья'), (8, 21, 4, 'Вечерние заметки', 'Спланировал неделю. #работа'), (10, 19, 5, 'Концерт', 'Отличная музыка с друзьями. #семья')],
   say='Завтра в 10 утра стоматолог', pron=('I think we were here', 'i think we were here'),
 ),
 'uz': dict(
   conv=('Assalomu alaykum! Bozorga qanday borsam boʻladi?', 'Здравствуйте! Как пройти на рынок?', 'Идите прямо и после моста поверните налево.', 'Toʻgʻriga yuring va koʻprikdan keyin chapga buriling.'),
   notes=[('Xarid roʻyxati', '<p>Non, sut, olma, koʻk choy.</p>', 'Shaxsiy', 0), ('Yigʻilish qaydlari', '<p>Kun tartibi: loyiha rejasi va dekabr relizi. Qaror: sinov dushanbadan boshlanadi.</p>', 'Ish', 1),
          ('Kitobdan iqtiboslar', '<p>«Ming chaqirimlik yoʻl bir qadamdan boshlanadi».</p>', 'Shaxsiy', 2), ('Dam olish kuni uchun gʻoyalar', '<p>Muzeyga borish, buvimga qoʻngʻiroq qilish, yangi taom pishirish.</p>', 'Shaxsiy', 3),
          ('Hisobot rejasi', '<p>1. Yil natijalari. 2. Rejalar. 3. Byudjet.</p>', 'Ish', 4)],
   folders=['Ish', 'Shaxsiy'],
   diary_title='21-noyabr, shanba',
   diary_html='<p>Ertalab loyiha rejasini yakunladim, tushdan keyin esa jamoa bilan qisqa yigʻilish boʻldi. Yangi versiya barcha sinovlardan oʻtdi.</p><p>Kechqurun bogʻda sayr qildim — havo sovuq, lekin quyoshli edi.</p><p>Ertaga: hisobotni yuborish va kitobning 3-bobini oʻqish. #ish #sayr</p>',
   seed=[(0, 9, 4, 'Samarali dushanba', 'Loyiha rejasini yakunladim. #ish'), (1, 20, 5, 'Oila bilan kechki ovqat', 'Kechki ovqatdan keyin uzoq sayr. #oila'), (2, 21, 4, 'Jamoa yigʻilishi', 'Yangi versiya sinovdan oʻtdi. #ish'),
         (4, 8, 3, 'Ertalabki yugurish', 'Nonushtagacha 5 km. #sport'), (6, 12, 5, 'Dam olish kuni', 'Yangi kitobning ikki bobini oʻqidim. #kitob #oila'), (8, 21, 4, 'Kechki qaydlar', 'Haftani rejalashtirdim. #ish'), (10, 19, 5, 'Konsert', 'Doʻstlar bilan ajoyib musiqa. #oila')],
   say='Ertaga soat 10 da tish shifokori', pron=('I think we were here', 'i think we were here'),
 ),
}
WNB = lambda: {'colls': {'c1': {'name': 'Words', 'words': [{'w': w, 'l': 'en', 'tr': t, 'ctx': c, 'at': NOW - 3 * DAY} for w, t, c in [
  ('journey', 'safar · путешествие', 'Every summer she planned a journey.'), ('village', 'qishloq · деревня', 'She would write about every village on the way.'),
  ('quiet', 'jim, sokin · тихий', 'The morning was quiet.'), ('decide', 'qaror qilmoq · решать', 'This year, she decided, would be different.'), ('map', 'xarita · карта', 'an old map of the mountains')]]}}}

SCAN = 'm=>{window.__folders=["content://tree/primary%3ABooks"];App.onLibScan("content://tree/primary%3ABooks",JSON.stringify(m))}'
POS = """(w)=>{const sp=[...document.querySelectorAll('#krText .snt')];for(const s of sp){const walk=document.createTreeWalker(s,NodeFilter.SHOW_TEXT);let t;while(t=walk.nextNode()){const i=t.nodeValue.indexOf(w);if(i>=0){
  const r=document.createRange();r.setStart(t,i);r.setEnd(t,i+w.length);const rc=r.getBoundingClientRect();return {x:rc.left+rc.width/2,y:rc.top+rc.height/2}}}}return null}"""
SCR = """([sel,txt,y])=>{let e=null;if(txt){e=[...document.querySelectorAll(sel)].filter(x=>x.offsetParent&&x.textContent.trim()===txt).pop()}else e=document.querySelector(sel);if(!e)return 'no el';
 let p=e.parentElement;while(p&&!(p.scrollHeight>p.clientHeight+4&&/(auto|scroll)/.test(getComputedStyle(p).overflowY)))p=p.parentElement;if(!p)p=document.scrollingElement;p.scrollTop+=e.getBoundingClientRect().top-y;return p.id||p.className}"""
FIXTXT = """([sel,re,to])=>{const R=new RegExp(re);document.querySelectorAll(sel).forEach(b=>{const w=document.createTreeWalker(b,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode())if(R.test(n.nodeValue.trim()))n.nodeValue=n.nodeValue.replace(R,to)})}"""
HIDE = "s=>{document.querySelectorAll(s).forEach(e=>e.style.display='none')}"

def tr_js(L):
    a, b, c, d = C[L]['conv']; dst = 'en' if L == 'en' else 'ru'
    M = {a: {dst: b}, c: {'uz': d}}
    return "(function(){const M=%s;Native.translate=function(id,t,s,d){setTimeout(()=>App.onTr(id,'ok',(M[t]&&M[t][d])||t),40)};})();" % json.dumps(M, ensure_ascii=False)

def rec_js(text):
    return r"""(function(){window.__say=%s;Native.start=function(l){setTimeout(()=>App.onState('listening','g'),30);setTimeout(()=>App.onResult(JSON.stringify({text:window.__say})),160);setTimeout(()=>App.onState('idle',''),220)};Native.stop=function(){};})();""" % json.dumps(text, ensure_ascii=False)

def seed_notes_js(L, weekly=False):
    if weekly:
        rows = C[L]['seed']
        return r"""(()=>{const q=__o37;try{q.load()}catch(e){}const D=q.DB();const now=new Date();const mon=new Date(now.getFullYear(),now.getMonth(),now.getDate());mon.setDate(mon.getDate()-((mon.getDay()+6)%%7)-7);
 const R=%s;R.forEach(([d,h,mood,title,txt],i)=>{const t=new Date(mon.getTime());t.setDate(t.getDate()+d);t.setHours(h);D.notes.push({id:'w'+i,title,created:t.getTime(),updated:t.getTime(),mood,folder:'',prev:txt,html:'<p>'+txt+'</p>'})});
 try{q.saveDB()}catch(e){}return D.notes.length})()""" % json.dumps(rows, ensure_ascii=False)
    rows = C[L]['notes']
    return r"""(()=>{const q=__o37;try{q.load()}catch(e){}const D=q.DB();const now=Date.now();const R=%s;const F=%s;D.folders=D.folders||[];
 const fid=n=>{let f=D.folders.find(x=>x.name===n);if(!f){f={id:'f_'+n,name:n,color:'#7AA7FF',parent:null};D.folders.push(f)}return f.id};
 R.forEach(([title,html,folder,i])=>{const t=now-i*7200000-3600000;D.notes.push({id:'n'+i,title,created:t,updated:t,folder:fid(folder),prev:html.replace(/<[^>]+>/g,''),html})});
 try{q.saveDB()}catch(e){}return D.notes.length})()""" % (json.dumps(rows, ensure_ascii=False), json.dumps(C[L]['folders'], ensure_ascii=False))

def lib_open(pg, book, idx=None, play=False):
    pg.evaluate(SCAN, METAS); pg.wait_for_timeout(1500)
    pg.evaluate('id=>__o34.openBook(id)', book); pg.wait_for_timeout(1800)
    if idx is not None:
        pg.evaluate("i=>{App.onRead('engine','offline');__o34.R.playing=%s;App.onRead('idx',String(i));__o34.rdBar&&__o34.rdBar()}" % ('true' if play else 'false'), idx)
        pg.wait_for_timeout(500)

# ---------------- shot functions: f(pg, L) ----------------
HARN_EV = {k: v['ev'][5] for k, v in CALN.items()}
def s_dict(pg, L):
    pg.evaluate("__o75.nav('main')"); pg.wait_for_timeout(600)
    pg.evaluate("(t)=>{const e=document.getElementById('text');e.value=t;e.dispatchEvent(new Event('input',{bubbles:true}))}", UZ_DICT); pg.wait_for_timeout(500)

def s_read(pg, L): lib_open(pg, 'b0', 4, True)
def s_tap(pg, L):
    lib_open(pg, 'b1', 0, False)
    xy = pg.evaluate(POS, 'garden'); pg.mouse.click(xy['x'], xy['y']); pg.wait_for_timeout(800)
def s_big(word):
    def f(pg, L):
        pg.evaluate("w=>__o97.bigOpen(w)", word); pg.wait_for_timeout(1600)
    return f
def s_conv(pg, L):
    a, b, c, d = C[L]['conv']
    pg.evaluate("__o81.open()"); pg.wait_for_timeout(500)
    pg.evaluate("t=>__o81.deliver('a',t)", a); pg.wait_for_timeout(700)
    pg.evaluate("t=>__o81.deliver('b',t)", c); pg.wait_for_timeout(700)
def s_study(pg, L):
    pg.evaluate("__o75.nav('lib')"); pg.wait_for_timeout(500)
    pg.evaluate("document.getElementById('libStudy').click()"); pg.wait_for_timeout(700)
    pg.evaluate("document.getElementById('stCard').click()"); pg.wait_for_timeout(700)
def s_notes(pg, L):
    pg.evaluate(seed_notes_js(L)); pg.wait_for_timeout(300)
    pg.evaluate("__o75.nav('qd')"); pg.wait_for_timeout(500); pg.evaluate("__o37.render&&__o37.render()"); pg.wait_for_timeout(700)
def s_home(pg, L):
    pg.evaluate("__o75.nav('hub')"); pg.wait_for_timeout(800)
def s_lib(pg, L):
    pg.evaluate(SCAN, METAS); pg.wait_for_timeout(2500)
def s_add(pg, L):
    pg.evaluate(SCAN, METAS); pg.wait_for_timeout(1200); pg.evaluate("__o34.addMenu()"); pg.wait_for_timeout(700)
def s_sleep(pg, L):
    lib_open(pg, 'b0', 2, True)
    pg.click('#krSlp87'); pg.wait_for_timeout(400); pg.click('#pkSheet [data-k="30"]'); pg.wait_for_timeout(1300)
    pg.click('#krSlp87'); pg.wait_for_timeout(600)
    pg.evaluate("t=>{const b=[...document.querySelectorAll('#pkSheet.on [data-k]')].pop();if(b&&/^(Delete|Удалить)$/.test(b.firstChild&&b.firstChild.textContent||b.textContent.trim())){const w=document.createTreeWalker(b,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode())if(/Delete|Удалить/.test(n.nodeValue))n.nodeValue=n.nodeValue.replace(/Delete|Удалить/,t)}}", {'en': 'Turn off', 'ru': 'Выключить', 'uz': 'Oʻchirish'}[L])
def s_plan(pg, L):
    pg.evaluate("__o75.nav('hub')"); pg.wait_for_timeout(700)
    pg.evaluate("(()=>{const c=document.getElementById('pl123');if(!c)return;const sc=c.closest('.scroll')||document.scrollingElement;sc.scrollTop+=c.getBoundingClientRect().top-330})()"); pg.wait_for_timeout(400)
def s_pron(pg, L):
    t, h = C[L]['pron']
    pg.evaluate("t=>__o100.start([{t,kind:'sent',tr:''}],'')", t); pg.wait_for_timeout(500)
    pg.evaluate("Native.hasModel=()=>true;document.getElementById('prMic').click()"); pg.wait_for_timeout(200)
    pg.evaluate("""App.onResult(JSON.stringify({text:'i think we were here',result:[{word:'i',conf:1},{word:'think',conf:0.42},{word:'we',conf:0.98},{word:'were',conf:0.95},{word:'here',conf:1}]}))"""); pg.wait_for_timeout(700)
    pg.evaluate(HIDE, '#prFb .sub')  # «Eshitildi: …» — untranslated label in index.base.html (reported)
def s_review(pg, L):
    pg.evaluate("__o121.open()"); pg.wait_for_timeout(700)
    pg.evaluate("document.getElementById('srShow')&&document.getElementById('srShow').click()"); pg.wait_for_timeout(600)
    pg.evaluate(FIXTXT, ['#srAgain', '^(More|Ещё)$', {'en': 'Again', 'ru': 'Ещё раз', 'uz': 'Yana'}[L]])
def s_hist(pg, L):
    pg.evaluate("""(()=>{const v=[68,72,0,75,79,0,81,78,84,0,86,83,88,90];const t=new Date();v.forEach((x,i)=>{if(!x)return;const d=new Date(t.getFullYear(),t.getMonth(),t.getDate()-(13-i));
      const k=d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0');__o123.record(x,k);__o123.record(x+2,k)})})()""")
    pg.evaluate("__o75.nav('hub')"); pg.wait_for_timeout(600); pg.click('#pl123h'); pg.wait_for_timeout(800)
def s_dentry(pg, L):
    pg.evaluate("__o75.nav('qd')"); pg.wait_for_timeout(400)
    pg.evaluate("([t,h])=>__o37.edit(null,{title:t,html:h})", [{'en': '21 Nov', 'ru': '21 нояб.', 'uz': '21-noyabr'}[L], C[L]['diary_html']]); pg.wait_for_timeout(900)
    pg.evaluate("document.querySelector('#md101 [data-m=\"5\"]')&&document.querySelector('#md101 [data-m=\"5\"]').click()"); pg.wait_for_timeout(400)
def s_cal(pg, L):
    pg.evaluate(seed_notes_js(L, True)); pg.wait_for_timeout(300)
    pg.evaluate("__o75.nav('qd')"); pg.wait_for_timeout(1000)
    pg.evaluate(HIDE, '#wk120c')
def s_vevent(pg, L):
    pg.evaluate("__o75.nav('qd')"); pg.wait_for_timeout(800)
    pg.click('#c119mic'); pg.wait_for_timeout(1600)
    pg.evaluate("t=>{const s=document.getElementById('evP');const e=s&&s.closest('label')&&s.closest('label').querySelector('span');if(e)e.textContent=t}", {'en': 'Repeat', 'ru': 'Повтор', 'uz': 'Takrorlash'}[L])
def s_week(pg, L):
    pg.evaluate(seed_notes_js(L, True)); pg.wait_for_timeout(300)
    pg.evaluate("__o75.nav('qd')"); pg.wait_for_timeout(800); pg.evaluate("__o120.open()"); pg.wait_for_timeout(900)
def s_day(pg, L):
    pg.evaluate(seed_notes_js(L, True)); pg.wait_for_timeout(300)
    pg.evaluate("__o75.nav('qd')"); pg.wait_for_timeout(900)
    pg.evaluate("(()=>{const d=new Date();const k=d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0');const b=document.querySelector('.c110d[data-d=\"'+k+'\"]');b&&b.click()})()"); pg.wait_for_timeout(900)
    pg.evaluate(HIDE, '#wk120c')
    print('   scr', pg.evaluate(SCR, ['#qd *', HARN_EV[L], 330])); pg.wait_for_timeout(500)
    print('   mic', pg.evaluate("(()=>{const b=document.getElementById('c119mic');if(!b)return null;const s=b.querySelector('svg');return [b.innerHTML.length,getComputedStyle(b).color,getComputedStyle(b).backgroundColor,s&&getComputedStyle(s).stroke]})()"))
    pg.evaluate("(()=>{const b=document.getElementById('c119mic');if(b)b.style.color='#fff'})()")  # icon blue-on-blue in ext119 (reported)
    pg.evaluate("t=>{const i=document.getElementById('c110qi');if(i)i.placeholder=t}", {'en': 'Add to 21 Nov', 'ru': 'Добавить на 21 нояб.', 'uz': '21-noyabrga qoʻshish'}[L])
def s_priv(pg, L):
    pg.evaluate("__o75.nav('pf')"); pg.wait_for_timeout(500)
    pg.evaluate("(document.querySelector('#pfSet')||document.querySelector('#hubSet')).click()"); pg.wait_for_timeout(700)
    pg.click('#nav97 .n97[data-k=priv]'); pg.wait_for_timeout(600)
    pg.evaluate("()=>{const e=[...document.querySelectorAll('#set *')].find(x=>x.offsetParent&&!x.closest('button')&&x.children.length<=3&&/Google Drive/.test(x.textContent)&&x.textContent.trim().length<45);if(e)e.id='__bkh'}")
    print('   scr', pg.evaluate(SCR, ['#__bkh', '', 84])); pg.wait_for_timeout(400)

SHOTS = {
 'ovoza': [('01-dictation', s_dict, {'lang': '"uz"'}), ('02-read-aloud', s_read, {'krAud': 'true'}), ('03-dictionary', s_big('remember'), {}), ('04-conversation', s_conv, 'CONV'),
           ('05-tap-translate', s_tap, {'krAud': 'true'}), ('06-learn-words', s_study, {}), ('07-notes', s_notes, {}), ('08-home', s_home, {})],
 'reader': [('01-read-aloud', s_read, {'krAud': 'true'}), ('02-tap-translate', s_tap, {'krAud': 'true'}), ('03-library', s_lib, {}), ('04-import', s_add, {}),
            ('05-dictionary', s_big('journey'), {}), ('06-sleep-timer', s_sleep, {'krAud': 'true'})],
 'english': [('01-daily-plan', s_plan, None), ('02-pronunciation', s_pron, None), ('03-dictionary', s_big('improve'), {}), ('04-review', s_review, None),
             ('05-progress', s_hist, None), ('06-learn-words', s_study, {})],
 'diary': [('01-voice-entry', s_dentry, {}), ('02-calendar', s_cal, {}), ('03-voice-event', s_vevent, {}), ('04-weekly-summary', s_week, {}),
           ('05-day-agenda', s_day, {}), ('06-encrypted-backup', s_priv, {'bkEnc': 'true', 'use125on': 'false'})],
}

def main():
    S = Server(int(os.environ.get('PORT', '8962'))); only = set(x for x in A.only.split(',') if x)
    try:
        with sync_playwright() as p:
            BR = {L: p.chromium.launch(args=['--lang=' + {'en': 'en-US', 'ru': 'ru-RU', 'uz': 'ru-RU'}[L]], env=dict(os.environ, LANG={'en': 'en_US.UTF-8', 'ru': 'ru_RU.UTF-8', 'uz': 'ru_RU.UTF-8'}[L], LANGUAGE={'en': 'en_US', 'ru': 'ru_RU', 'uz': 'ru_RU'}[L])) for L in A.loc.split(',')}
            for pid in (A.pids or list(SHOTS)):
                for L in A.loc.split(','):
                    b = BR[L]
                    d = os.path.join(RAW, pid, L); os.makedirs(d, exist_ok=True)
                    for name, fn, ls in SHOTS[pid]:
                        if only and name not in only and name[:2] not in only: continue
                        errs = []; ls = dict(cv81a='"uz"', cv81b=json.dumps('en' if L == 'en' else 'ru')) if ls == 'CONV' else dict(ls or {})
                        if pid in ('english', 'ovoza'): ls.setdefault('wnb', json.dumps(WNB()))
                        extra = LIBJS + tr_js(L) + ('' if pid == 'english' else rec_js(C[L]['say']))
                        pg = S.page(b, pid, L, extra=extra, w=412, h=892, scale=2, ls=ls, errs=errs)
                        try:
                            fn(pg, L)
                        except Exception as e:
                            print('  !! %s/%s/%s: %s' % (pid, L, name, str(e).split('\n')[0]))
                        pg.evaluate(CLEAN); pg.wait_for_timeout(250)
                        pg.screenshot(path=os.path.join(d, name + '.png'))
                        print('ok', pid, L, name, errs[:2]); pg.context.close()
            for x in BR.values(): x.close()
    finally:
        S.close()

if __name__ == '__main__':
    main()
