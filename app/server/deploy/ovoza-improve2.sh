#!/bin/bash
# Ovoza — server 2-bosqich (17.10.2026): tickets API, uniq-bot (video render) xotira chegarasi, fail2ban tekshiruvi, render.py ffmpeg tahlili
if [ -f "$0" ] && grep -q $'\r' "$0" 2>/dev/null; then sed -i 's/\r$//' "$0"; exec bash "$0" "$@"; fi
[ -d /opt/ovoza ] && command -v systemctl >/dev/null || { echo "XATO: bu skript faqat ovoza.cloud serverida ishlaydi (yangila.bat orqali). Kompyuterda hech narsa o'zgarmadi."; exit 1; }
exec > >(tee -a /root/ovoza-improve.log) 2>&1
echo "== Ovoza improve2 $(date -Is)"
# 1) xato hisobotlari API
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
  /opt/ovoza/venv/bin/python -c "import ast;ast.parse(open('$F').read())" && echo "tickets API qoʻshildi" || { cp /root/api2.bak2 $F; echo "tickets: sintaksis xato, qaytarildi"; }
  systemctl restart ovoza; sleep 4
fi
curl -s -o /dev/null -w "tickets:%{http_code}\n" -H "X-Train-Token: $(cat /var/lib/ovoza/train.token)" http://127.0.0.1:8090/api/train/tickets
# 2) uniq-bot.service: video render (ffmpeg ~3 GB) butun serverni toʻldirmasin — xotira faqat shu xizmat ichida cheklanadi
if systemctl list-unit-files uniq-bot.service --no-legend | grep -q uniq-bot; then
  mkdir -p /etc/systemd/system/uniq-bot.service.d
  printf '[Service]\nMemoryHigh=1800M\nMemoryMax=2600M\nMemorySwapMax=1G\n' > /etc/systemd/system/uniq-bot.service.d/memory.conf
  systemctl daemon-reload; systemctl set-property --runtime uniq-bot.service MemoryHigh=1800M MemoryMax=2600M 2>/dev/null
  echo "uniq-bot xotira chegarasi: $(systemctl show uniq-bot -p MemoryHigh -p MemoryMax | tr '\n' ' ') holat: $(systemctl is-active uniq-bot)"
  echo "--- uniq-bot: ffmpeg chaqiruvlari (render.py, bot.py):"
  grep -n -B1 -A3 "ffmpeg" /opt/uniq-bot/render.py 2>/dev/null | head -60
  grep -n "ffmpeg" /opt/uniq-bot/bot.py 2>/dev/null | head -10
  echo "--- uniq-bot xizmat fayli:"; systemctl cat uniq-bot 2>/dev/null | grep -vE "^#|^$" | grep -viE "token|key|secret|pass" | head -20
fi
# 3) Hermes / Vosk (ovozli xabarlar): ffmpeg qayerdan chaqiriladi
grep -n "ffmpeg" /opt/stt_vosk.py 2>/dev/null | head -3
# 4) fail2ban va monitoring holati
systemctl is-active fail2ban; fail2ban-client status sshd 2>&1 | grep -E "Currently|Total" | head -4
tail -3 /var/log/ovoza-watch.log 2>/dev/null; grep -c . /etc/cron.d/ovoza-watch
free -m | head -3
echo "== TAYYOR"
