"""11.13 · ext119: Ovoza Diary — ovoz bilan voqea. 16 ta namunaviy gap (uz/ru/en) tahlili (talab: ≥ 8/10),
🎙 → tinglash oynasi → toʻldirilgan voqea muharriri; «Saqlash» bosilmaguncha hech narsa saqlanmaydi; «Orqaga» oynani yopadi.
Ishga tushirish: python3 qa/t119.py"""
import os, sys, json, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h118 import Server, checker
from playwright.sync_api import sync_playwright

fails, ok = checker()
S = Server(int(os.environ.get('QA_PORT', '8919')))
NOW = dt.datetime(2026, 11, 21, 14, 0)  # shanba
def nxt(wd):  # Python: Mon=0
    a = (wd - NOW.weekday()) % 7 or 7
    return (NOW + dt.timedelta(days=a)).date().isoformat()
d = lambda n: (NOW + dt.timedelta(days=n)).date().isoformat()
CASES = [
    ('Ertaga soat 10 da shifokor', d(1), '10:00', 'Shifokor'),
    ('Bugun kechqurun soat 7 da Akmal bilan uchrashuv', d(0), '19:00', 'Akmal bilan uchrashuv'),
    ('Indinga 15:30 da majlis', d(2), '15:30', 'Majlis'),
    ('Juma kuni soat 9 da hisobot topshirish', nxt(4), '09:00', 'Hisobot topshirish'),
    ('Dushanba ertalab yugurish', nxt(0), '09:00', 'Yugurish'),
    ('Ertaga soat besh yarimda futbol', d(1), '17:30', 'Futbol'),
    ('25-noyabr soat 14 da konferensiya', '2026-11-25', '14:00', 'Konferensiya'),
    ('Shanba kuni bozor', nxt(5), None, 'Bozor'),
    ('Эртага соат 10 да шифокор', d(1), '10:00', 'Shifokor'),
    ('Завтра в 9 утра стоматолог', d(1), '09:00', 'Стоматолог'),
    ('В пятницу в 18:00 день рождения Саши', nxt(4), '18:00', 'День рождения Саши'),
    ('Послезавтра вечером театр', d(2), '19:00', 'Театр'),
    ('Через 3 дня в 10 часов отчёт', d(3), '10:00', 'Отчёт'),
    ('Tomorrow at 3 pm dentist appointment', d(1), '15:00', 'Dentist appointment'),
    ('Meeting with John on Monday at 10:30', nxt(0), '10:30', 'Meeting with John'),
    ('Day after tomorrow in the evening cinema', d(2), '19:00', 'Cinema'),
]
REC = r"""(function(){window.__say='Ertaga soat 10 da shifokor';Native.start=function(l){(window.__nat.start=window.__nat.start||[]).push([l]);
  setTimeout(()=>App.onState('listening','g'),30);setTimeout(()=>App.onPartial(JSON.stringify({partial:'ertaga soat'})),80);
  setTimeout(()=>App.onResult(JSON.stringify({text:window.__say})),160);setTimeout(()=>App.onState('idle',''),220)};
  Native.stop=function(){(window.__nat.stop=window.__nat.stop||[]).push([])};})();"""
try:
    with sync_playwright() as p:
        b = p.chromium.launch(); errs = []
        name = S.build('diary', '119'); ok(bool(name), 'diary yigʻildi')
        pg = S.page(b, name, extra=REC, errs=errs, cal=True)
        good = 0
        for txt, date, tm, title in CASES:
            r = pg.evaluate("([t,n])=>{const r=__o119.parse(t,new Date(n));return {d:__o119.ymd(r.date),t:r.h==null?null:String(r.h).padStart(2,'0')+':'+String(r.m).padStart(2,'0'),title:r.title}}",
                            [txt, NOW.isoformat()])
            hit = r['d'] == date and r['t'] == tm and r['title'] == title
            good += hit
            print(('    ✓ ' if hit else '    ✗ ') + txt + ' → ' + json.dumps(r, ensure_ascii=False) + ('' if hit else '  (kutilgan %s %s %s)' % (date, tm, title)))
        ok(good >= len(CASES) * 0.8, 'tahlil: %d/%d toʻgʻri (talab ≥ 80%%)' % (good, len(CASES)))
        ok(good == len(CASES), 'tahlil: barcha namunalar toʻgʻri')
        # UI: Kundalik → kalendar
        pg.evaluate("document.querySelector('#tabbar [data-t=qd]').click()"); pg.wait_for_timeout(700)
        ok(pg.locator('#c119mic').count() == 1, 'kalendar tez qoʻshish qatorida 🎙 tugmasi')
        ok(bool(pg.get_attribute('#c119mic', 'aria-label')), '🎙 tugmasi nomlangan (aria-label)')
        pg.click('#c119mic'); pg.wait_for_timeout(120)
        ok(pg.is_visible('#vo119'), 'tinglash oynasi ochildi')
        pg.wait_for_timeout(1200)
        # ruxsat yoʻq → soʻraldi → keyin muharrir
        ok(pg.locator('#ev110').count() == 1, 'tanilgandan soʻng voqea muharriri ochildi (ruxsat soʻralib)')
        if pg.locator('#ev110').count():
            v = pg.evaluate("({t:evT.value,sd:evSd.value,st:evSt.value,et:evEt.value,a:evA.checked,h:!!document.getElementById('ev119h')})")
            ok(v['t'] == 'Shifokor' and v['sd'] == (dt.date.today() + dt.timedelta(days=1)).isoformat() and v['st'] == '10:00' and v['et'] == '11:00' and not v['a'],
               'muharrir toʻldirildi: «Shifokor», ertaga 10:00–11:00 (%s)' % v)
            ok(v['h'], 'muharrirda «Ovozdan: …» tasdiqlash izohi')
            ok(pg.evaluate("__calDB.saved.length") == 0, '«Saqlash» bosilmaguncha hech narsa saqlanmadi')
            pg.click('#evS'); pg.wait_for_timeout(300)
            sv = pg.evaluate("__calDB.saved")
            ok(len(sv) == 1 and sv[0]['title'] == 'Shifokor', 'foydalanuvchi «Saqlash» ni bosdi — voqea saqlandi')
        # yozilgan matn (+) ham tahlil qilinadi
        pg.wait_for_timeout(400)
        pg.fill('#c110qi', 'indinga 15:30 da majlis'); pg.click('#c110qa'); pg.wait_for_timeout(300)
        v = pg.evaluate("document.getElementById('ev110')?{t:evT.value,st:evSt.value,sd:evSd.value}:null")
        ok(v and v['t'] == 'Majlis' and v['st'] == '15:30' and v['sd'] == (dt.date.today() + dt.timedelta(days=2)).isoformat(), 'yozilgan «indinga 15:30 da majlis» ham toʻldirildi (%s)' % v)
        pg.evaluate("App.back()"); pg.wait_for_timeout(300)
        # «Orqaga» tinglash oynasini yopadi; oflayn holat — tushunarli matn
        pg.evaluate("Native.isOnline=()=>false;Native.hasModel=()=>false"); pg.click('#c119mic'); pg.wait_for_timeout(200)
        ok('Internet' in pg.inner_text('#voSt') or 'internet' in pg.inner_text('#voSt'), 'oflayn va modelsiz: «Internet yoʻq … yozib kiriting» xabari')
        pg.fill('#voIn', 'Tomorrow at 3 pm dentist'); pg.click('#voOk'); pg.wait_for_timeout(300)
        v = pg.evaluate("document.getElementById('ev110')?{t:evT.value,st:evSt.value}:null")
        ok(v and v['t'] == 'Dentist' and v['st'] == '15:00', 'yozib kiritish orqali ham ishlaydi (%s)' % v)
        pg.evaluate("App.back()"); pg.wait_for_timeout(250)
        pg.click('#c119mic'); pg.wait_for_timeout(150); pg.evaluate("App.back()"); pg.wait_for_timeout(300)
        ok(pg.locator('#vo119').count() == 0, '«Orqaga» tinglash oynasini yopdi')
        ok(not errs, 'JS xatosi yoʻq (%s)' % errs[:2])
        b.close()
except Exception as e:
    ok(False, 'sinov bajarilmadi: %s' % e)
finally:
    S.close()
print('t119:', '✓ hammasi joyida' if not fails else '✗ %d kamchilik: %s' % (len(fails), fails))
print('FAILS:', len(fails))
raise SystemExit(1 if fails else 0)
