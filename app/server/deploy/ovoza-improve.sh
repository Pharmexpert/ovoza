#!/bin/bash
# Ovoza — server barqarorligi (17.10.2026). Ishga tushirish: bash /root/ovoza-improve.sh   Jurnal: /root/ovoza-improve.log
# 1) ffmpeg diagnostikasi (kim, qachon, nima uchun) — hisobot /root/ffmpeg-report.txt
# 2) ffmpeg yumshatgichi: past ustuvorlik + xotira toʻlsa birinchi u toʻxtatiladi (boshqa xizmatlar omon qoladi)
# 3) 2 GB swap (agar yoʻq boʻlsa), swappiness=10
# 4) Muhim xizmatlarni OOM'dan himoya (ovoza, apache2, mysql/mariadb/postgresql)
# 5) Har kecha /var/lib/ovoza mahalliy zaxirasi (7 kun aylanma)
# 6) Monitoring: har 10 daqiqada sayt/disk/xotira; muammo boʻlsa ovoza qayta ishga tushadi va emailga xabar ketadi
# 7) fail2ban (SSH parol terishdan himoya)
# Takror ishga tushirish xavfsiz (idempotent).
if [ -f "$0" ] && grep -q $'\r' "$0" 2>/dev/null; then sed -i 's/\r$//' "$0"; exec bash "$0" "$@"; fi
[ -d /opt/ovoza ] && command -v systemctl >/dev/null || { echo "XATO: bu skript faqat ovoza.cloud serverida ishlaydi (yangila.bat orqali). Kompyuterda hech narsa o'zgarmadi."; exit 1; }
exec > >(tee -a /root/ovoza-improve.log) 2>&1
echo "== Ovoza improve $(date -Is)"
export DEBIAN_FRONTEND=noninteractive

# ---------- 1) ffmpeg diagnostikasi ----------
R=/root/ffmpeg-report.txt
{
echo "=== ffmpeg hisoboti $(date -Is) ==="
echo "--- fayl va paket:"; command -v ffmpeg; ls -la /usr/bin/ffmpeg 2>/dev/null; dpkg -S /usr/bin/ffmpeg 2>/dev/null; ffmpeg -version 2>/dev/null | head -1
echo "--- qachon oʻrnatilgan (dpkg.log):"; zgrep -h " install ffmpeg\| install libavcodec" /var/log/dpkg.log* 2>/dev/null | sort | head -5
echo "--- qaysi apt buyrugʻi bilan:"; zgrep -h -B1 -A3 "ffmpeg" /var/log/apt/history.log* 2>/dev/null | grep -E "Start-Date|Commandline|Requested-By" | head -12
echo "--- ffmpeg'ga bogʻliq oʻrnatilgan paketlar:"; apt-cache rdepends --installed ffmpeg 2>/dev/null | tail -n +3 | head -20
echo "--- hozir ishlayotgan ffmpeg jarayonlari (PID, ota-jarayon, foydalanuvchi, RSS MB, buyruq):"
for p in $(pgrep -x ffmpeg); do
  pp=$(ps -o ppid= -p $p | tr -d ' ')
  echo "PID $p user=$(ps -o user= -p $p) rss=$(( $(ps -o rss= -p $p) / 1024 ))MB ota=$pp ($(ps -o args= -p $pp | cut -c1-120))"
  echo "  buyruq: $(tr '\0' ' ' < /proc/$p/cmdline | cut -c1-300)"
  echo "  systemd birligi: $(grep -o '[^/]*\.service' /proc/$p/cgroup | head -1)"
done
echo "--- oxirgi 14 kundagi OOM (xotira toʻlishi) hodisalari:"
journalctl -k --since "14 days ago" --no-pager 2>/dev/null | grep -iE "out of memory|oom-kill|Killed process" | tail -20
echo "--- ffmpeg'ni chaqiruvchi cron/systemd/kod (qidiruv):"
grep -rl "ffmpeg" /etc/cron* /var/spool/cron /etc/systemd/system 2>/dev/null | head
grep -rIl --exclude-dir={node_modules,venv,.git,vendor} "ffmpeg" /var/www /opt /srv /home 2>/dev/null | head -20
echo "--- xotira:"; free -m
} > $R 2>&1
echo "ffmpeg hisoboti: $R"; cat $R

# ---------- 2) ffmpeg yumshatgichi (/usr/local/bin/ffmpeg PATH'da /usr/bin dan oldin) ----------
if [ -x /usr/bin/ffmpeg ] && ! grep -q OVOZA_FFWRAP /usr/local/bin/ffmpeg 2>/dev/null; then
cat > /usr/local/bin/ffmpeg <<'W'
#!/bin/sh
# OVOZA_FFWRAP: past CPU/disk ustuvorligi; xotira toʻlsa kernel birinchi ffmpeg'ni toʻxtatadi (sayt va bazalar omon qoladi)
echo 900 > /proc/self/oom_score_adj 2>/dev/null
exec nice -n 10 ionice -c3 /usr/bin/ffmpeg "$@"
W
chmod 755 /usr/local/bin/ffmpeg; echo "ffmpeg yumshatgichi oʻrnatildi"
fi

# ---------- 3) swap ----------
if [ "$(swapon --noheadings | wc -l)" = "0" ]; then
  fallocate -l 2G /swapfile && chmod 600 /swapfile && mkswap /swapfile >/dev/null && swapon /swapfile && \
  { grep -q '^/swapfile' /etc/fstab || echo '/swapfile none swap sw 0 0' >> /etc/fstab; } && echo "2 GB swap yoqildi"
else echo "swap bor: $(swapon --noheadings --show=NAME,SIZE | tr '\n' ' ')"; fi
echo 'vm.swappiness=10' > /etc/sysctl.d/90-ovoza.conf; sysctl -q -p /etc/sysctl.d/90-ovoza.conf

# ---------- 4) muhim xizmatlarni OOM'dan himoya ----------
for u in ovoza apache2 mysql mariadb postgresql; do
  systemctl list-unit-files "$u.service" --no-legend 2>/dev/null | grep -q "$u" || continue
  mkdir -p /etc/systemd/system/$u.service.d
  printf '[Service]\nOOMScoreAdjust=-500\n' > /etc/systemd/system/$u.service.d/oom.conf
  echo "OOM himoyasi: $u"
done
systemctl daemon-reload

# ---------- 5) kechki mahalliy zaxira ----------
mkdir -p /var/backups/ovoza/daily
cat > /etc/cron.daily/ovoza-backup <<'C'
#!/bin/sh
# /var/lib/ovoza → /var/backups/ovoza/daily (o'qitish fayllarisiz), 7 kun saqlanadi
D=/var/backups/ovoza/daily; mkdir -p $D
tar --exclude=/var/lib/ovoza/train -czf $D/ovoza-$(date +%F).tgz /var/lib/ovoza 2>/dev/null
chmod 600 $D/*.tgz; find $D -name 'ovoza-*.tgz' -mtime +7 -delete
C
chmod 755 /etc/cron.daily/ovoza-backup; /etc/cron.daily/ovoza-backup && ls -la /var/backups/ovoza/daily | tail -2

# ---------- 6) monitoring ----------
cat > /usr/local/bin/ovoza-watch <<'P'
#!/usr/bin/env python3
# Har 10 daqiqada: sayt javobi, disk, xotira. Muammo → ovoza qayta ishga tushadi + email (soatiga 1 marta)
import os, subprocess, time, json, shutil, smtplib, ssl, urllib.request, glob, re
from email.message import EmailMessage
ST = '/var/lib/ovoza-watch.json'
try: st = json.load(open(ST))
except Exception: st = {}
prob = []
def ok(url):
    try: return urllib.request.urlopen(url, timeout=15).status == 200
    except Exception: return False
if not ok('http://127.0.0.1:8090/api/models.json'):
    time.sleep(20)
    if not ok('http://127.0.0.1:8090/api/models.json'):
        subprocess.run(['systemctl', 'restart', 'ovoza']); time.sleep(8)
        prob.append('Ovoza API javob bermadi — xizmat qayta ishga tushirildi (' + ('endi ishlayapti' if ok('http://127.0.0.1:8090/api/models.json') else 'HALI ISHLAMAYAPTI') + ')')
du = shutil.disk_usage('/'); pct = du.used * 100 // du.total
if pct >= 85: prob.append(f'Disk {pct}% toʻlgan (boʻsh {du.free // 2**30} GB)')
mem = dict(re.findall(r'(\w+):\s+(\d+)', open('/proc/meminfo').read()))
avail = int(mem['MemAvailable']) // 1024
if avail < 300: prob.append(f'Boʻsh xotira kam: {avail} MB')
oom = subprocess.run(['journalctl', '-k', '--since', '-10min', '--no-pager'], capture_output=True, text=True).stdout
k = [l for l in oom.splitlines() if 'Killed process' in l]
if k: prob.append('Xotira toʻlib jarayon toʻxtatildi: ' + k[-1][-160:])
now = time.time()
if prob and now - st.get('last', 0) > 3600:
    env = {}
    for f in glob.glob('/etc/systemd/system/ovoza.service.d/*.conf') + ['/etc/systemd/system/ovoza.service']:
        for m in re.finditer(r'^Environment="?(\w+)=([^"\n]*)"?', open(f).read(), re.M): env[m.group(1)] = m.group(2)
    to = env.get('OVOZA_SUPERADMIN', 'texnopharm@gmail.com')
    if env.get('OVOZA_SMTP_HOST') and env.get('OVOZA_SMTP_USER'):
        msg = EmailMessage(); msg['Subject'] = 'Ovoza server ogohlantirishi'; msg['From'] = env.get('OVOZA_SMTP_FROM', env['OVOZA_SMTP_USER']); msg['To'] = to
        msg.set_content('ovoza.cloud — ' + time.strftime('%Y-%m-%d %H:%M') + '\n\n' + '\n'.join('• ' + p for p in prob))
        try:
            with smtplib.SMTP_SSL(env['OVOZA_SMTP_HOST'], int(env.get('OVOZA_SMTP_PORT', 465)), context=ssl.create_default_context(), timeout=30) as s:
                s.login(env['OVOZA_SMTP_USER'], env['OVOZA_SMTP_PASS']); s.send_message(msg)
            st['last'] = now
        except Exception as e: prob.append('email xato: ' + str(e)[:100])
with open('/var/log/ovoza-watch.log', 'a') as L:
    for p in prob: L.write(time.strftime('%F %T ') + p + '\n')
json.dump(st, open(ST, 'w'))
P
chmod 755 /usr/local/bin/ovoza-watch
echo '*/10 * * * * root /usr/local/bin/ovoza-watch' > /etc/cron.d/ovoza-watch; chmod 644 /etc/cron.d/ovoza-watch
/usr/local/bin/ovoza-watch && echo "monitoring yoqildi (jurnal: /var/log/ovoza-watch.log)"

# ---------- 7) fail2ban ----------
if ! command -v fail2ban-client >/dev/null; then apt-get -qq update && apt-get -qq install -y fail2ban >/dev/null && echo "fail2ban oʻrnatildi"; fi
printf '[sshd]\nenabled = true\nmaxretry = 5\nfindtime = 10m\nbantime = 1h\n' > /etc/fail2ban/jail.d/ovoza-sshd.conf
systemctl enable --now fail2ban >/dev/null 2>&1; systemctl restart fail2ban; fail2ban-client status sshd 2>/dev/null | head -3

# ---------- 8) xato hisobotlarini dasturchi oʻqishi uchun API (/api/train/tickets, train.token bilan) ----------
F=/opt/ovoza/ovoza_admin/api2.py
if [ -f $F ] && ! grep -q '/api/train/tickets' $F; then cp $F /root/api2.bak2; cat >> $F <<'PY'


@app.get("/api/train/tickets")
def train_tickets(req: Request, cat: str = "bug", n: int = 30):
    """Dasturchi uchun: oxirgi xato hisobotlari (diag bilan). Faqat train.token egasi."""
    if not _train_ok(req):
        raise HTTPException(403, "ruxsat yo'q")
    with db() as c:
        rows = [dict(r) for r in c.execute("SELECT id, cat, text, ver, lang, ch, diag, at, status FROM tickets WHERE cat=? ORDER BY id DESC LIMIT ?", (cat, max(1, min(n, 100))))]
    return {"ok": True, "tickets": rows}
PY
  /opt/ovoza/venv/bin/python -c "import ast;ast.parse(open('$F').read())" && echo "tickets API qoʻshildi" || cp /root/api2.bak2 $F
fi

# ---------- yakun ----------
systemctl restart ovoza; sleep 4
echo "ovoza: $(systemctl is-active ovoza)  apache2: $(systemctl is-active apache2)  swap: $(free -m | awk '/Swap/{print $2}') MB"
curl -s -o /dev/null -w "api:%{http_code}\n" http://127.0.0.1:8090/api/models.json
curl -s -o /dev/null -w "tickets:%{http_code}\n" -H "X-Train-Token: $(cat /var/lib/ovoza/train.token)" http://127.0.0.1:8090/api/train/tickets
echo "== TAYYOR"
