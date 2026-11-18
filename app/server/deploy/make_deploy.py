"""ovoza-deploy.sh ni yigʻadi: server kodi (kalitsiz) base64 ichida.
Ishlatish:  python3 make_deploy.py <chiqish.sh>              — toʻliq oʻrnatish retsepti (install.sh)
            python3 make_deploy.py --secure <chiqish.txt>    — 10.0 xavfsizlik retsepti (deploy/ovoza-secure.sh + kod yangilash)"""
import base64, io, os, sys, tarfile, lzma
HERE = os.path.dirname(os.path.abspath(__file__)); SRV = os.path.dirname(HERE)
buf = io.BytesIO()
with tarfile.open(fileobj=buf, mode="w:xz") as t:
    for sub in ("ovoza_admin", "deploy", "requirements.txt"):
        t.add(os.path.join(SRV, sub), arcname="ovoza-server/" + sub,
              filter=lambda ti: None if ("__pycache__" in ti.name or ti.name.endswith((".pem", "ovoza-deploy.sh", "ovoza-secure.txt"))) else ti)
b64 = base64.encodebytes(buf.getvalue()).decode().replace("\n", "\n")
HEAD = r'''#!/bin/bash
# Ovoza boshqaruv markazi: oʻrnatish/yangilash (vm1298, Ubuntu 22.04). Jurnal: /root/ovoza-deploy.log
set -e
exec > >(tee -a /root/ovoza-deploy.log) 2>&1
echo "== Ovoza deploy $(date -Is)"
KEYF=/root/grant_ec.pem
# Imzo kaliti serverning oʻzida yaratiladi (bir marta) va hech qayerga koʻchirilmaydi; ochiq kalit pastda chiqariladi
if [ ! -f /var/lib/ovoza/grant_ec.pem ]; then
  mkdir -p /var/lib/ovoza; umask 077; openssl ecparam -name prime256v1 -genkey -noout -out $KEYF; umask 022
  echo "Yangi imzo kaliti yaratildi"
fi
D=/root/ovoza-deploy; rm -rf $D; mkdir -p $D; chmod 700 $D; cd $D
base64 -d > p.tar.xz <<'B64'
'''
TAIL = r'''B64
tar xJf p.tar.xz && rm -f p.tar.xz
export DEBIAN_FRONTEND=noninteractive
bash $D/ovoza-server/deploy/install.sh $D/ovoza-server $KEYF
[ -f $KEYF ] && [ -f /var/lib/ovoza/grant_ec.pem ] && shred -u $KEYF || true
echo "--- OCHIQ KALIT (ilovaga joylanadi):"; openssl ec -in /var/lib/ovoza/grant_ec.pem -pubout 2>/dev/null
# Bosh administrator paroli (faqat birinchi marta): /root/ovoza-admin-parol.txt (600), ekranga chiqarilmaydi
if [ ! -f /root/ovoza-admin-parol.txt ]; then
  PW=$(head -c 24 /dev/urandom | base64 | tr -d '/+=' | head -c 20)
  umask 077; echo "Panel: https://ovoza.cloud/ovoza/  (zaxira: https://davlatfarmakopeyasi.uz/ovoza/)  login: texnopharm@gmail.com  parol: $PW" > /root/ovoza-admin-parol.txt; umask 022
  cd /opt/ovoza && sudo -u ovoza env OVOZA_DATA=/var/lib/ovoza PW="$PW" venv/bin/python -c "import os,time;from ovoza_admin.app import db,hash_pw,audit
with db() as c: c.execute('INSERT INTO admins(user,pw,created) VALUES(?,?,?) ON CONFLICT(user) DO UPDATE SET pw=excluded.pw',('texnopharm@gmail.com',hash_pw(os.environ['PW']),int(time.time())))
audit('deploy','bosh administrator yaratildi')"
  unset PW; echo "Bosh administrator yaratildi; parol /root/ovoza-admin-parol.txt da"
fi
# 1) davlatfarmakopeyasi.uz HTTPS blokiga /ovoza/ (zaxira manzil)
F=$(grep -lE "server_name[^;]*davlatfarmakopeyasi\.uz" /etc/nginx/sites-enabled/* /etc/nginx/conf.d/*.conf 2>/dev/null | head -1 || true)
echo "nginx fayli: ${F:-topilmadi}"
if [ -n "$F" ] && ! grep -q "snippets/ovoza.conf" "$F"; then
  cp "$F" $D/nginx-backup.conf
  python3 - "$F" <<'PY'
import re,sys
p=sys.argv[1];s=open(p).read()
def block_end(i):
    d=0
    for j in range(i,len(s)):
        if s[j]=='{': d+=1
        elif s[j]=='}':
            d-=1
            if d==0: return j
    return -1
target=None
for pref443 in (True,False):
    for m in re.finditer(r'server\s*\{',s):
        e=block_end(m.end()-1); b=s[m.start():e]
        if 'davlatfarmakopeyasi.uz' in b and (not pref443 or re.search(r'listen[^;]*443',b)): target=e;break
    if target: break
if target is None: print('server bloki topilmadi'); sys.exit(0)
s=s[:target]+'    include snippets/ovoza.conf;  # Ovoza boshqaruv markazi\n'+s[target:]
open(p,'w').write(s); print('include qoʻshildi')
PY
  if nginx -t; then systemctl reload nginx; echo "nginx qayta yuklandi"; else cp $D/nginx-backup.conf "$F"; nginx -t && systemctl reload nginx; echo "XATO: nginx tekshiruvi oʻtmadi — eski holat tiklandi"; fi
fi
# 2) ovoza.cloud — asosiy domen (HTTP darhol, HTTPS sertifikati DNS tayyor boʻlgach avtomatik)
ln -sf /etc/nginx/sites-available/ovoza.cloud /etc/nginx/sites-enabled/ovoza.cloud
if nginx -t; then systemctl reload nginx; else rm -f /etc/nginx/sites-enabled/ovoza.cloud; echo "XATO: ovoza.cloud sayti yoqilmadi"; fi
apt-get install -yq certbot python3-certbot-nginx >/dev/null || true
cat > /usr/local/sbin/ovoza-cert <<'C'
#!/bin/bash
# ovoza.cloud DNS shu serverga koʻrsatsa — Let's Encrypt sertifikatini oladi (bir marta)
[ -d /etc/letsencrypt/live/ovoza.cloud ] && exit 0
IP=$(curl -s -4 --max-time 10 https://api.ipify.org || true); [ -z "$IP" ] && IP=178.218.207.185
R=$(getent ahostsv4 ovoza.cloud | awk '{print $1; exit}')
if [ "$R" = "$IP" ]; then certbot --nginx -n --agree-tos --register-unsafely-without-email --redirect -d ovoza.cloud -d www.ovoza.cloud && systemctl reload nginx && echo "ovoza.cloud: HTTPS tayyor"; else echo "ovoza.cloud DNS hali bu serverga koʻrsatmaydi (${R:-yoʻq} ≠ $IP) — soatiga tekshiriladi"; fi
C
chmod 755 /usr/local/sbin/ovoza-cert
echo '17 * * * * root /usr/local/sbin/ovoza-cert >> /var/log/ovoza-cert.log 2>&1' > /etc/cron.d/ovoza-cert
/usr/local/sbin/ovoza-cert || true
sleep 2
echo "--- holat"; systemctl is-active ovoza; curl -s http://127.0.0.1:8090/healthz; echo
curl -sk -o /dev/null -w "davlatfarmakopeyasi.uz/ovoza/healthz: %{http_code}\n" https://davlatfarmakopeyasi.uz/ovoza/healthz --resolve davlatfarmakopeyasi.uz:443:127.0.0.1 || true
curl -s -o /dev/null -w "ovoza.cloud/api/config (http): %{http_code}\n" http://ovoza.cloud/api/config --resolve ovoza.cloud:80:127.0.0.1 || true
echo "== TAYYOR"
'''
if sys.argv[1] == "--secure":
    sec = open(os.path.join(HERE, "ovoza-secure.sh"), encoding="utf-8").read().replace("\r\n", "\n")
    assert "__PAYLOAD__" in sec, "ovoza-secure.sh da __PAYLOAD__ belgisi yoʻq"
    out = sys.argv[2]; os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    open(out, "w", encoding="utf-8", newline="\n").write(sec.replace("__PAYLOAD__", b64.rstrip("\n")))
    print("ok", os.path.getsize(out))
else:
    open(sys.argv[1], "w").write(HEAD + b64 + TAIL)
    print("ok", os.path.getsize(sys.argv[1]))
