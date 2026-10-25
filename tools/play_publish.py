"""Google Play Developer API orqali reliz (brauzersiz).
  python tools/play_publish.py tracks                                   # treklar va joriy relizlar
  python tools/play_publish.py upload Ovoza-10.3.0.aab --track <trek> --notes notes.json [--status draft|completed] [--name "10.3.0 (150)"]
notes.json: {"uz-UZ": "...", "ru-RU": "...", "en-US": "..."}
Kalit: ~/.play_sa.json (xizmat hisobi JSON) — tools/setup_env.sh secrets.tar.gz.enc dan tiklaydi.
ESLATMA: --status completed (nashr) faqat Akmalning aniq tasdig'idan keyin ishlatiladi; odatiy holat — draft."""
import sys, json, argparse, os
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
PKG = 'uz.ovoza'
cred = service_account.Credentials.from_service_account_file(os.path.expanduser('~/.play_sa.json'), scopes=['https://www.googleapis.com/auth/androidpublisher'])
svc = build('androidpublisher', 'v3', credentials=cred, cache_discovery=False)
E = svc.edits()

def tracks(a):
    e = E.insert(packageName=PKG, body={}).execute()['id']
    for t in E.tracks().list(packageName=PKG, editId=e).execute().get('tracks', []):
        print(t['track'], [(r.get('name'), r.get('status'), r.get('versionCodes')) for r in t.get('releases', [])])
    E.delete(packageName=PKG, editId=e).execute()

def upload(a):
    notes = json.load(open(a.notes)) if a.notes else {}
    e = E.insert(packageName=PKG, body={}).execute()['id']
    b = E.bundles().upload(packageName=PKG, editId=e, media_body=MediaFileUpload(a.aab, mimetype='application/octet-stream', resumable=True)).execute()
    vc = str(b['versionCode']); print('yuklandi, versionCode', vc)
    rel = {'name': a.name or vc, 'versionCodes': [vc], 'status': a.status,
           'releaseNotes': [{'language': k, 'text': v[:500]} for k, v in notes.items()]}
    E.tracks().update(packageName=PKG, editId=e, track=a.track, body={'track': a.track, 'releases': [rel]}).execute()
    r = E.commit(packageName=PKG, editId=e).execute(); print('commit', r.get('id'), 'trek', a.track, 'holat', a.status)

ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest='cmd', required=True)
sp.add_parser('tracks').set_defaults(f=tracks)
u = sp.add_parser('upload'); u.add_argument('aab'); u.add_argument('--track', required=True); u.add_argument('--notes', default='')
u.add_argument('--status', default='draft', choices=['draft', 'completed']); u.add_argument('--name', default=''); u.set_defaults(f=upload)
a = ap.parse_args(); a.f(a)
