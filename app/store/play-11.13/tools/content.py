"""Neutral demo content (original texts written for the store screenshots) + generated book covers."""
import os, json, base64, io
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); BOOKS = os.path.join(HERE, 'books'); os.makedirs(BOOKS, exist_ok=True)
FD = '/usr/share/fonts/truetype'
def font(sz, bold=True):
    for p in ['/usr/share/fonts/opentype/inter/Inter-Bold.otf' if bold else '/usr/share/fonts/opentype/inter/Inter-Medium.otf', FD + '/dejavu/DejaVuSans-Bold.ttf']:
        if os.path.exists(p): return ImageFont.truetype(p, sz)
    return ImageFont.load_default()

UZ_BOOK = dict(title='Ipak yoʻli shaharlari', author='Ovoza kutubxonasi', lang='uz', chapters=[
 ('1-bob. Karvon yoʻli', ['Qadim zamonlarda Sharq va Gʻarbni bogʻlagan buyuk savdo yoʻli Oʻrta Osiyo orqali oʻtgan. Karvonlar ipak, ziravor va qogʻoz olib, oylab yoʻl yurgan. Har bir shahar karvonlar uchun dam olish, savdo qilish va yangiliklarni bilish joyi boʻlgan.',
   'Samarqand, Buxoro va Xiva bu yoʻlning eng mashhur bekatlari edi. Bozorlarda turli tillarda gaplashilar, olimlar esa kitob va gʻoyalar almashardi. Shu tariqa savdo bilan birga ilm ham uzoq yurtlarga tarqalgan.',
   'Bugun bu shaharlarning koʻchalarida yurib, oʻsha davr nafasini his qilish mumkin. Koshinlar, gumbazlar va karvonsaroylar oʻtmish haqida jimgina hikoya qiladi.']),
 ('2-bob. Bozor', ['Ertalab bozor ochilganda birinchi boʻlib non va choy hidi taraladi.']),
])
EN_BOOK = dict(title='A Quiet Morning', author='Ovoza Library', lang='en', chapters=[
 ('Chapter 1', ['The morning was quiet and the garden was still wet after the rain. Anna opened the window and listened to the birds. She liked to read before the city woke up.',
   'On the table there was a cup of tea, a notebook and an old map of the mountains. Every summer she planned a journey, and every summer something changed her plans.',
   'This year, she decided, would be different. She would leave early, travel light and write about every village on the way.']),
 ('Chapter 2', ['The train left the station at seven.']),
])
RU_BOOK = dict(title='Тихое утро', author='Библиотека Ovoza', lang='ru', chapters=[
 ('Глава 1', ['Утро было тихим, а сад ещё не высох после дождя. Анна открыла окно и прислушалась к птицам. Она любила читать, пока город не проснулся.']),
])
LIB = [  # (file name, title, author, cover colours)
 ('ipak-yoli-shaharlari.epub', UZ_BOOK['title'], UZ_BOOK['author'], ('#0B7A5F', '#F2C14E')),
 ('a-quiet-morning.epub', EN_BOOK['title'], EN_BOOK['author'], ('#2F6BD8', '#FFFFFF')),
 ('ekologiya-asoslari.pdf', 'Ekologiya asoslari', 'Oʻquv qoʻllanma', ('#3E8E41', '#FFFFFF')),
 ('kimyo-10-sinf.djvu', 'Kimyo. 10-sinf', 'Darslik', ('#8A4FD8', '#FFFFFF')),
 ('tixoe-utro.fb2', RU_BOOK['title'], RU_BOOK['author'], ('#D9572B', '#FFFFFF')),
 ('yillik-hisobot.docx', 'Yillik hisobot 2026', 'Hujjat', ('#455A64', '#FFFFFF')),
]

def cover(title, author, bg, fg, w=480, h=680):
    im = Image.new('RGB', (w, h), bg); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 18, h], fill=tuple(max(0, int(bg[i:i+2], 16) - 40) for i in (1, 3, 5)))
    d.ellipse([w - 260, h - 300, w + 120, h + 80], outline=fg, width=6)
    f = font(62); words = title.split(); lines = []; cur = ''
    for wd in words:
        t = (cur + ' ' + wd).strip()
        if d.textlength(t, font=f) > w - 90: lines.append(cur); cur = wd
        else: cur = t
    lines.append(cur); y = 120
    for ln in lines: d.text((50, y), ln, font=f, fill=fg); y += 74
    d.text((50, y + 24), author, font=font(32, False), fill=fg)
    b = io.BytesIO(); im.save(b, 'PNG'); return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()

def chap_html(paras): return ''.join('<p>%s</p>' % p for p in paras)

def write_books():
    covers = {}
    for name, title, author, (bg, fg) in LIB:
        covers[name] = cover(title, author, bg, fg)
        src = {'ipak-yoli-shaharlari.epub': UZ_BOOK, 'a-quiet-morning.epub': EN_BOOK, 'tixoe-utro.fb2': RU_BOOK}.get(name, dict(title=title, author=author, lang='uz', chapters=[('1', ['Matn.'])]))
        d = {'cover': 'cover.png', 'chapters': [{'t': t, 'h': '<h2>%s</h2>' % t + chap_html(ps)} for t, ps in src['chapters']], 'author': author, 'title': title, 'lang': src['lang']}
        json.dump(d, open(os.path.join(BOOKS, name + '.json'), 'w'), ensure_ascii=False)
        open(os.path.join(BOOKS, name), 'w').write(' '.join(' '.join(ps) for _, ps in src['chapters']))
    return covers

def lib_js(covers):
    metas = [{'id': 'b%d' % i, 'uri': 'content://demo/' + n, 'name': n, 'ext': n.rsplit('.', 1)[1], 'size': 240000 + i * 91000, 'mod': 1763700000000 - i * 86400000, 'folder': 'Books', 'tree': 'content://tree/primary%3ABooks', 'title': t, 'author': a} for i, (n, t, a, _) in enumerate(LIB)]
    cv = {'b%d' % i: covers[n] for i, (n, *_r) in enumerate(LIB)}
    js = ("(function(){const CV=%s;const BYN=%s;Native.libCoverGet=id=>CV[id]||'';Native.libRes=(u,n,p)=>BYN[decodeURIComponent(String(u).split('/').pop())]||'';})();" % (json.dumps(cv), json.dumps(covers)))
    return metas, js

if __name__ == '__main__':
    c = write_books(); print(len(c), os.listdir(BOOKS))
