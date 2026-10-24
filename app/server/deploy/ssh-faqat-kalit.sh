#!/bin/bash
# SSH: parol bilan kirishni oʻchirish (faqat kalit). Xavfsizlik: authorized_keys boʻsh boʻlsa hech narsa qilmaydi; sshd -t oʻtmasa zaxiradan tiklaydi.
if [ -f "$0" ] && grep -q $'\r' "$0" 2>/dev/null; then sed -i 's/\r$//' "$0"; exec bash "$0" "$@"; fi
[ -d /opt/ovoza ] && command -v systemctl >/dev/null || { echo "XATO: bu skript faqat ovoza.cloud serverida ishlaydi (yangila.bat orqali). Kompyuterda hech narsa o'zgarmadi."; exit 1; }
K=/root/.ssh/authorized_keys
[ -s $K ] && grep -qE "^(ssh-ed25519|ssh-rsa|ecdsa)" $K || { echo "XATO: $K da kalit yoʻq — parol oʻchirilmadi"; exit 1; }
cp /etc/ssh/sshd_config /root/sshd_config.bak.$(date +%s)
printf 'PasswordAuthentication no\nKbdInteractiveAuthentication no\nPermitRootLogin prohibit-password\nPubkeyAuthentication yes\n' > /etc/ssh/sshd_config.d/00-ovoza-kalit.conf
if sshd -t; then systemctl reload ssh 2>/dev/null || systemctl reload sshd; echo "TAYYOR: endi faqat kalit bilan kirish mumkin"; sshd -T | grep -E "^passwordauthentication|^permitrootlogin"
else rm -f /etc/ssh/sshd_config.d/00-ovoza-kalit.conf; echo "XATO: sshd sozlamasi oʻtmadi — oʻzgarish bekor qilindi"; fi
