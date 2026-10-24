@echo off
chcp 65001 >nul
rem Server holatini ko'rish (o'zgartirish kiritmaydi): xizmatlar, o'qitish, xotira, disk
set SRV=root@178.218.207.185
set SSH=ssh
where ssh >nul 2>nul || set SSH=C:\Windows\Sysnative\OpenSSH\ssh.exe
%SSH% %SRV% "echo '--- xizmatlar:'; for s in ovoza apache2 mariadb uniq-bot ovoza-train fail2ban; do printf '%%-12s %%s\n' $s $(systemctl is-active $s 2>/dev/null); done; echo '--- o''qitish (oxirgi 6 qator):'; journalctl -u ovoza-train -n 30 --no-pager 2>/dev/null | grep -viE 'warn' | tail -6; echo '--- xotira:'; free -m | head -3; echo '--- disk:'; df -h / | tail -1; echo '--- monitoring:'; tail -3 /var/log/ovoza-watch.log 2>/dev/null"
pause
