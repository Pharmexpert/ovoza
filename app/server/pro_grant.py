"""Ovoza testerlariga Instruktor.ai PRO kanaliga doimiy bepul kirish (30.10.2026).
Har 30 daqiqada (cron): tasdiqlangan testerlarga (tgbot.tester_chats) @instruktorai_bot nomidan
bir martalik taklif havolasi yaratiladi va @Ovoza1_bot orqali yuboriladi. Bir chatga bir marta."""
import sys, os, json, time, urllib.request, urllib.parse
sys.path.insert(0, '/opt/ovoza')
from ovoza_admin import tgbot
PRO = -1004297735174
ST = '/var/lib/ovoza/pro_granted.json'
DRY = '--dry' in sys.argv
def itoken():
    for l in open('/opt/instruktorai-bot/.env', encoding='utf-8'):
        if l.startswith('TG_TOKEN='):
            return l.split('=', 1)[1].strip().strip('"\'')
def iapi(m, **p):
    d = urllib.parse.urlencode(p).encode()
    try:
        return json.load(urllib.request.urlopen(f'https://api.telegram.org/bot{itoken()}/{m}', d, timeout=30))
    except Exception as e:
        return {'ok': False, 'description': str(e)[:200]}
st = json.load(open(ST)) if os.path.exists(ST) else {}
chats = [r['chat'] for r in tgbot.tester_chats()]
new = [c for c in chats if str(c) not in st]
print(time.strftime('%F %T'), f'testerlar {len(chats)}, yangi {len(new)}')
if '--check' in sys.argv:
    me = iapi('getMe'); mid = (me.get('result') or {}).get('id')
    print('instruktorai bot:', (me.get('result') or {}).get('username'), '| kanal huquqi:', (iapi('getChatMember', chat_id=PRO, user_id=mid).get('result') or {}).get('can_invite_users'))
for c in new:
    if DRY:
        print('  dry', c); continue
    r = iapi('createChatInviteLink', chat_id=PRO, name=f'ovoza-{c}'[:32], member_limit=1, expire_date=int(time.time()) + 14 * 86400)
    if not r.get('ok'):
        print('  havola xato', c, r.get('description')); continue
    link = r['result']['invite_link']
    txt = ("🎁 <b>Ovoza testeri sifatida sovg'angiz!</b>\n\n"
           "Siz Ovoza testerlari ro'yxatidasiz — va'da qilinganidek, <b>Instruktor.ai PRO</b> kanaliga doimiy bepul kirish beriladi.\n\n"
           f"👉 Kanalga qo'shilish: {link}\n\n"
           "Havola faqat siz uchun, bir martalik va 14 kun amal qiladi. Kanalda: 46+ chuqur AI qo'llanma, haftalik darslar va amaliy keyslar.\n\n"
           "⚠️ Iltimos, Ovoza'ni 14 kun o'chirmang — Play Market'ga chiqishimiz shunga bog'liq. Rahmat! 👴")
    s = tgbot.call('sendMessage', chat_id=c, text=txt, parse_mode='HTML', disable_web_page_preview=True)
    if s.get('ok'):
        st[str(c)] = int(time.time()); print('  yuborildi', c)
    else:
        print('  yuborish xato', c, s.get('description'))
    time.sleep(0.2)
json.dump(st, open(ST, 'w'))
