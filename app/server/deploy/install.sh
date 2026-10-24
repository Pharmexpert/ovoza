#!/bin/bash
# Ovoza panelini Ubuntu 22.04 serverga oʻrnatish. Ishlatish (server ichida, root sifatida):
#   bash install.sh /root/ovoza-server /root/grant_ec.pem
set -e
SRC=${1:?server papkasi}; KEY=${2:?grant_ec.pem}
apt-get update -q && apt-get install -yq python3-venv nginx sqlite3 djvulibre-bin
id ovoza >/dev/null 2>&1 || useradd --system --home /opt/ovoza --shell /usr/sbin/nologin ovoza
mkdir -p /opt/ovoza /var/lib/ovoza /var/backups/ovoza
cp -r "$SRC"/ovoza_admin "$SRC"/requirements.txt /opt/ovoza/
python3 -m venv /opt/ovoza/venv && /opt/ovoza/venv/bin/pip install -q -r /opt/ovoza/requirements.txt
[ -f /var/lib/ovoza/grant_ec.pem ] || install -m 600 -o ovoza "$KEY" /var/lib/ovoza/grant_ec.pem
chown -R ovoza:ovoza /opt/ovoza /var/lib/ovoza /var/backups/ovoza
# mavjud sozlamalar (SMTP, Azure, Google kalitlari) saqlanadi — yangi namuna .new boʻlib qoladi
if [ -f /etc/systemd/system/ovoza.service ]; then cp "$SRC"/deploy/ovoza.service /etc/systemd/system/ovoza.service.new; else cp "$SRC"/deploy/ovoza.service /etc/systemd/system/ovoza.service; fi
systemctl daemon-reload && systemctl enable ovoza && systemctl restart ovoza
cp "$SRC"/deploy/nginx-ovoza.conf /etc/nginx/snippets/ovoza.conf
cp "$SRC"/deploy/ovoza-proxy.conf /etc/nginx/snippets/ovoza-proxy.conf
cp "$SRC"/deploy/nginx-ovoza.cloud.conf /etc/nginx/sites-available/ovoza.cloud
# server nomi
hostnamectl set-hostname ovoza && sed -i "s/^127.0.1.1.*/127.0.1.1 ovoza/" /etc/hosts || true
echo '0 3 * * * ovoza sqlite3 /var/lib/ovoza/ovoza.db ".backup /var/backups/ovoza/ovoza-$(date +\%F).db" && find /var/backups/ovoza -mtime +30 -delete' > /etc/cron.d/ovoza-backup
echo; echo "Tayyor. Endi:"
echo " 1) nginx'dagi davlatfarmakopeyasi.uz server blokiga (HTTPS) qoʻshing:  include snippets/ovoza.conf;"
echo " 2) nginx -t && systemctl reload nginx"
echo " 3) Administrator:  cd /opt/ovoza && sudo -u ovoza OVOZA_DATA=/var/lib/ovoza venv/bin/python -m ovoza_admin.manage add-admin texnopharm@gmail.com"
echo " 4) Brauzerda: https://davlatfarmakopeyasi.uz/ovoza/"
