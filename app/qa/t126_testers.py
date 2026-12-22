"""11.14 · Yopiq test 4 ilova boʻyicha: server sof funksiyalari (server/ovoza_admin/closedtest.py — fastapi siz) va
ilova faollik belgisida (/ping) mahsulot belgisi `app` (ext49 kunlik ping, ext64 qayta ping).
Ishga tushirish: python3 qa/t126_testers.py  (QA_PORT — ixtiyoriy port)"""
import datetime as dt, importlib.util, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h118 import Server, checker

fails, ok = checker()
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('closedtest', os.path.join(HERE, '..', 'server', 'ovoza_admin', 'closedtest.py'))
CT = importlib.util.module_from_spec(spec); spec.loader.exec_module(CT)

# --- ilova belgisi ---
ok([CT.norm_app(x) for x in ('reader', 'uz.ovoza.diary', 'UZ.OVOZA.ENGLISH', 'uz.ovoza', 'uz.ovoza.test', '', None, 'evil<x>', 'uz.ovoza.reader.test')]
   == ['reader', 'diary', 'english', 'ovoza', 'ovoza', '', '', '', 'reader'], 'norm_app: id, paket, .test, nomaʼlum → ""')
ok(CT.parse_src('instagram_reader') == ('instagram', 'reader') and CT.parse_src('tehnikum') == ('tehnikum', '') and CT.parse_src('instruktorai_diary') == ('instruktorai', 'diary'),
   'parse_src: <manba>_<ilova>')
ok(CT.parse_src('my_src') == ('my_src', '') and CT.parse_src('_reader') == ('_reader', '') and CT.parse_src('a b') == ('', '') and CT.parse_src(None) == ('', '')
   and CT.parse_src('x' * 40 + '_reader')[0] == 'x' * 24, 'parse_src: notoʻgʻri qoʻshimcha/boʻsh/uzun — xavfsiz')
names = {'instagram': '📸 Instagram', '—': 'Toʻgʻridan-toʻgʻri'}
ok(CT.src_label('instagram_english', names) == '📸 Instagram · English' and CT.src_label('', names) == 'Toʻgʻridan-toʻgʻri', 'src_label')
ok(CT.optin_url('diary') == 'https://play.google.com/apps/testing/uz.ovoza.diary' and CT.optin_url('?') == 'https://play.google.com/apps/testing/uz.ovoza', 'opt-in havolalari')

# --- progress: 13 tester Reader'da 5 kun ketma-ket faol, bugun 12 ---
today = dt.date(2026, 11, 21)
D = lambda k: (today - dt.timedelta(days=k)).isoformat()
testers = ['t%02d@gmail.com' % i for i in range(14)]
acc = {e: ['r-%02d' % i, 'o-%02d' % i] for i, e in enumerate(testers)}
acc['stranger@gmail.com'] = ['r-99']  # tester emas — hisoblanmaydi
dev_app = {('r-%02d' % i): 'reader' for i in range(14)}
dev_app.update({('o-%02d' % i): '' for i in range(14)})  # eski mijoz → uz.ovoza
dev_app['r-99'] = 'reader'
daily = []
for k in range(1, 5):  # 4 kun oldin…kecha: 13 tester
    daily += [(D(k), 'r-%02d' % i, '') for i in range(13)]
daily += [(D(0), 'r-%02d' % i, 'reader') for i in range(12)]  # bugun 12
daily += [(D(6), 'r-%02d' % i, '') for i in range(12)]  # 6 kun oldin — uzilish (5 kun oldin 0)
daily += [(D(0), 'r-99', 'reader'), (D(20), 'r-00', 'reader')]  # begona va 14 kundan eski
daily += [(D(0), 'o-%02d' % i, '') for i in range(3)]
daily += [(D(1), 'zz', 'diary')]  # pingi yoʻq, hisobi yoʻq qurilma
P = {p['id']: p for p in CT.progress(testers, acc, dev_app, daily, today, starts={'reader': '2026-11-13'})}
r = P['reader']
ok(r['users'] == 14 and r['today'] == 12 and [x['n'] for x in r['days']][-7:] == [12, 0, 13, 13, 13, 13, 12], 'Reader: 14 tester, kunlik faollar (%s)' % [x['n'] for x in r['days']][-7:])
ok(r['streak'] == 5 and r['ok_days'] == 6 and r['earliest'] == (today - dt.timedelta(days=4) + dt.timedelta(days=14)).isoformat() and not r['ready'],
   'Reader: uzluksiz 5 kun, ≥12 kunlar 6, eng erta sana %s' % r['earliest'])
ok(r['since'] == 8 and r['start'] == '2026-11-13' and not r['prod'] and r['optin'].endswith('uz.ovoza.reader'), 'Reader: test boshlanishi va opt-in')
o = P['ovoza']
ok(o['users'] == 14 and o['today'] == 3 and o['streak'] == 0 and o['prod'] and o['earliest'] == (today + dt.timedelta(days=14)).isoformat(), 'Ovoza: eski mijozlar uz.ovoza, Production belgisi')
ok(P['english']['users'] == 0 and P['diary']['users'] == 0 and P['diary']['today'] == 0, 'English/Diary: hali tester yoʻq')
# bugun hali 12 ga yetmagan — seriya kechadan hisoblanadi
d2 = [x for x in daily if x[0] != D(0)] + [(D(0), 'r-%02d' % i, 'reader') for i in range(3)]
r2 = {p['id']: p for p in CT.progress(testers, acc, dev_app, d2, today)}['reader']
ok(r2['streak'] == 4 and r2['earliest'] == (today - dt.timedelta(days=4) + dt.timedelta(days=14)).isoformat(), 'bugun tugamagan: seriya kechadan (%d)' % r2['streak'])
# 14 kun toʻliq
d3 = [(D(k), 'r-%02d' % i, 'reader') for k in range(14) for i in range(12)]
r3 = {p['id']: p for p in CT.progress(testers, acc, dev_app, d3, today)}['reader']
ok(r3['ready'] and r3['streak'] == 14 and r3['pct_d'] == 100, '14 kun bajarildi — ariza berish mumkin')
# yangilangan mijoz: dev → reader, eski kunlar ham Reader'ga
dv = dict(dev_app); dv['o-00'] = 'reader'
r4 = {p['id']: p for p in CT.progress(testers, acc, dv, [(D(3), 'o-00', '')], today)}
ok(r4['reader']['days'][-4]['n'] == 1 and r4['ovoza']['days'][-4]['n'] == 0, 'qurilma yangilangach oldingi kunlari ham toʻgʻri ilovaga')
ok(CT.tester_apps(['o-01', 'r-01', 'x'], dev_app) == ['ovoza', 'reader'] and CT.tester_apps([], dev_app) == [], 'tester_apps: tester foydalanayotgan ilovalar')

# --- SVG va ochiq sahifa ---
svg = CT.bars_svg(r)
ok(svg.startswith('<svg') and svg.count('<rect') == 14 and '#1f9d55' in svg and '<script' not in svg, 'bars_svg: 14 ustun, yashil ≥12')
pub = CT.public_stats(list(P.values()))
ok(all(set(x) <= {'id', 'name', 'icon', 'optin', 'prod', 'n', 'today', 'd', 'need', 'window', 'pct', 'pct_d', 'earliest', 'ready'} for x in pub), 'public_stats: faqat sonlar')
h = CT.render_public(pub, dt.datetime(2026, 11, 21, 10, 0))
ok('@gmail' not in h and 't01' not in h and 'r-0' not in h, 'ochiq sahifada shaxsiy maʼlumot yoʻq')
ok('14 / 12' in re.sub(r'<[^>]+>', '', h) and '5 / 14' in re.sub(r'<[^>]+>', '', h) and 'https://t.me/Ovoza1_bot?start=site' in h, 'ochiq sahifa: «N / 12 tester · D / 14 kun» va bot havolasi')
ok('data-l="ru"' in h and '"ru": {' in h and 'Статус закрытого теста' in h and 'closed test status' in h, 'ochiq sahifa: UZ/RU/EN almashtirgich')
ok('Yana kerak testerlar</span>: <b>12</b>' in h and 'Ещё нужно' in h, 'ochiq sahifa: tester yetmasa — yana nechta kerakligi (sana emas)')
ok(h.count('class="card"') == 4 and 'uz.ovoza.diary' in h and 'Production' not in h and 'Google Play’da hamma uchun ochiq' in h, 'ochiq sahifa: 4 ilova kartasi')

# --- bot matni ---
t = CT.optin_text('uz', False, 'english')
ok(t.index('Ovoza English') < t.index('Ovoza Reader') and all(CT.optin_url(a) in t for a in CT.APP_IDS) and 'administrator' in t, 'bot: 4 havola, manba ilovasi birinchi, tasdiqdan keyin ishlashi aytiladi')
ok('одобр' not in CT.optin_text('ru', True) and 'в списке' in CT.optin_text('ru', True) and 'Become a tester' in CT.optin_text('en', True) and len(CT.optin_text('uz')) < 1500, 'bot: RU/EN, uzunlik')

# --- server kodi: migratsiya va ping (fastapi sizda — matn boʻyicha) ---
SRV = os.path.join(HERE, '..', 'server', 'ovoza_admin')
ctl = open(os.path.join(SRV, 'control.py'), encoding='utf-8').read()
ok('ALTER TABLE {tb} ADD COLUMN app' in ctl and 'INTO daily(day,dev,ver,app)' in ctl and re.search(r"app=CASE WHEN excluded\.app\s*(!=|<>)\s*''", ctl), 'control.py: pings/daily.app migratsiyasi va ping')
tsr = open(os.path.join(SRV, 'testers.py'), encoding='utf-8').read()
ok('@app.get("/testlar"' in tsr and 'max-age=60' in tsr and '"instruktorai"' in tsr and '"instagram"' in tsr and '"bot"' in tsr, 'testers.py: /testlar, yangi manbalar')
tg = open(os.path.join(SRV, 'tgbot.py'), encoding='utf-8').read()
ok('CT.optin_text(u["lang"], True' in tg and 'optin_msg(chat, lang, u)' in tg and 'set_u(chat, appr=' in tg and tg.count('approve(chat, "avto")') == 1, 'tgbot.py: tasdiq xabarida havolalar, avto-tasdiq faqat roʻyxatdagi Gmail')

# --- ilova: /ping da app maydoni ---
from playwright.sync_api import sync_playwright
S = Server(int(os.environ.get('QA_PORT', '8926')))
try:
    names = {p: S.build(p, '126') for p in ('ovoza', 'reader')}
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        for p, n in names.items():
            if not n:
                ok(False, 'build %s' % p); continue
            errs = []
            pg = S.page(b, n, errs=errs, ls="localStorage.setItem('authOpt','1');")
            pg.evaluate("localStorage.removeItem('pingDay');window.__nat.api=[];__o49.ping()"); pg.wait_for_timeout(300)
            calls = [c for c in pg.evaluate("window.__nat.api||[]") if c[1] == '/ping']
            body = json.loads(calls[0][2]) if calls else {}
            ok(body.get('app') == p and body.get('dev') and 'ver' in body, '%s: kunlik ping app=%s (%s)' % (p, body.get('app'), sorted(body)))
            pg.evaluate("window.__nat.api=[];document.dispatchEvent(new Event('visibilitychange'))"); pg.wait_for_timeout(300)
            c2 = [c for c in pg.evaluate("window.__nat.api||[]") if c[1] == '/ping']
            ok(bool(c2) and json.loads(c2[0][2]).get('app') == p, '%s: qayta ping (ext64) ham app bilan' % p)
            ok(not errs, '%s: JS xatosiz %s' % (p, errs[:2]))
            pg.context.close()
        b.close()
finally:
    S.close()
print('\nNATIJA:', 'OK' if not fails else 'XATO %d' % len(fails))
sys.exit(1 if fails else 0)
