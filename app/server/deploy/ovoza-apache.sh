#!/bin/bash
# Ovoza: Apache (80/443 ni egallagan) orqali ulash — ovoza.cloud va davlatfarmakopeyasi.uz/ovoza/. Jurnal: /root/ovoza-apache.log
exec >> /root/ovoza-apache.log 2>&1
echo "== $(date -Is)"
# nginx biz oʻrnatgan, lekin portlar Apache'da — toʻxtatamiz, xalaqit bermasin
systemctl disable --now nginx 2>/dev/null || true
a2enmod proxy proxy_http headers rewrite ssl >/dev/null
mkdir -p /var/lib/ovoza/pub
openssl ec -in /var/lib/ovoza/grant_ec.pem -pubout -out /var/lib/ovoza/pub/grant_pub.pem 2>/dev/null; chmod 755 /var/lib/ovoza /var/lib/ovoza/pub; chmod 644 /var/lib/ovoza/pub/grant_pub.pem
chmod 600 /var/lib/ovoza/grant_ec.pem; chown ovoza:ovoza /var/lib/ovoza/grant_ec.pem; chmod 640 /var/lib/ovoza/*.db /var/lib/ovoza/session.key 2>/dev/null; chmod 750 /var/lib/ovoza/content /var/lib/ovoza/apk 2>/dev/null
cat > /etc/apache2/conf-available/ovoza-proxy.conf <<'C'
# Ovoza boshqaruv markazi (127.0.0.1:8090) — har bir vhost ichida Include qilinadi
ProxyPass /ovoza/ http://127.0.0.1:8090/ timeout=300
ProxyPassReverse /ovoza/ http://127.0.0.1:8090/
C
cat > /etc/apache2/sites-available/ovoza.cloud.conf <<'C'
<VirtualHost *:80>
    ServerName ovoza.cloud
    ServerAlias www.ovoza.cloud
    ProxyPreserveHost On
    ProxyTimeout 300
    Alias /grant-pub.pem /var/lib/ovoza/pub/grant_pub.pem
    <Directory /var/lib/ovoza/pub>
        Require all granted
    </Directory>
    ProxyPass /grant-pub.pem !
    ProxyPass /.well-known/ !
    ProxyPass /api/ http://127.0.0.1:8090/api/
    ProxyPass /privacy http://127.0.0.1:8090/privacy
    ProxyPass /terms http://127.0.0.1:8090/terms
    ProxyPass /healthz http://127.0.0.1:8090/healthz
    ProxyPass /ovoza/ http://127.0.0.1:8090/
    ProxyPassReverse /ovoza/ http://127.0.0.1:8090/
    RedirectMatch 302 ^/$ /privacy
    ErrorLog ${APACHE_LOG_DIR}/ovoza-error.log
    CustomLog ${APACHE_LOG_DIR}/ovoza-access.log combined
</VirtualHost>
C
a2ensite ovoza.cloud >/dev/null
# davlatfarmakopeyasi.uz vhost(lar)iga /ovoza/ ni qoʻshish (zaxira nusxa bilan)
B=/root/ovoza-apache-backup-$(date +%s); mkdir -p $B
for F in $(grep -lE "Server(Name|Alias)[^#]*davlatfarmakopeyasi\.uz" /etc/apache2/sites-enabled/* 2>/dev/null); do
  R=$(readlink -f "$F"); cp "$R" $B/
  grep -q "ovoza-proxy.conf" "$R" || sed -i '/^[[:space:]]*ServerName[[:space:]]/a\    Include /etc/apache2/conf-available/ovoza-proxy.conf' "$R"
  echo "ulandi: $R"
done
if apachectl configtest; then systemctl reload apache2; echo "apache qayta yuklandi"
else echo "XATO: apache tekshiruvi — eski holat tiklanmoqda"; for f in $B/*; do cp "$f" /etc/apache2/sites-available/; done; a2dissite ovoza.cloud >/dev/null; apachectl configtest && systemctl reload apache2; fi
# HTTPS: certbot (apache)
DEBIAN_FRONTEND=noninteractive apt-get install -yq python3-certbot-apache >/dev/null 2>&1 || true
cat > /usr/local/sbin/ovoza-cert <<'C'
#!/bin/bash
[ -d /etc/letsencrypt/live/ovoza.cloud ] && exit 0
R=$(getent ahostsv4 ovoza.cloud | awk '{print $1; exit}')
if [ "$R" = "178.218.207.185" ]; then certbot --apache -n --agree-tos --register-unsafely-without-email --redirect -d ovoza.cloud -d www.ovoza.cloud && echo "ovoza.cloud: HTTPS tayyor"; else echo "DNS hali tayyor emas (${R:-yoʻq})"; fi
C
chmod 755 /usr/local/sbin/ovoza-cert
echo '17 * * * * root /usr/local/sbin/ovoza-cert >> /var/log/ovoza-cert.log 2>&1' > /etc/cron.d/ovoza-cert
/usr/local/sbin/ovoza-cert || true
echo "--- tekshiruv"; systemctl is-active ovoza apache2
curl -s -o /dev/null -w "ovoza.cloud/api/config: %{http_code}\n" http://127.0.0.1/api/config -H "Host: ovoza.cloud"
curl -sk -o /dev/null -w "davlatfarmakopeyasi.uz/ovoza/healthz: %{http_code}\n" https://127.0.0.1/ovoza/healthz -H "Host: davlatfarmakopeyasi.uz"
echo "== TAYYOR"
