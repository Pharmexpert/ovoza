@echo off
chcp 65001 >nul
rem 1) SSH kalit yaratadi (bo'lmasa), 2) serverga qo'shadi (parol so'raladi), 3) kalit bilan kirishni sinaydi,
rem 4) faqat sinov muvaffaqiyatli bo'lsa — serverda parol bilan kirishni o'chiradi.
set SRV=root@178.218.207.185
set SSH=ssh& set KG=ssh-keygen& set SCP=scp
where ssh >nul 2>nul || (set SSH=C:\Windows\Sysnative\OpenSSH\ssh.exe& set KG=C:\Windows\Sysnative\OpenSSH\ssh-keygen.exe& set SCP=C:\Windows\Sysnative\OpenSSH\scp.exe)
cd /d "%~dp0"
if not exist "%USERPROFILE%\.ssh\id_ed25519" (%KG% -t ed25519 -N "" -f "%USERPROFILE%\.ssh\id_ed25519" -C ovoza-pc || (echo KALIT YARATILMADI & pause & exit /b 1))
echo [1/3] Kalit serverga qo'shilmoqda — server parolini kiriting:
type "%USERPROFILE%\.ssh\id_ed25519.pub" | %SSH% %SRV% "mkdir -p ~/.ssh && chmod 700 ~/.ssh && cat >> ~/.ssh/authorized_keys && chmod 600 ~/.ssh/authorized_keys && sort -u -o ~/.ssh/authorized_keys ~/.ssh/authorized_keys && echo KALIT_QOSHILDI"
echo [2/3] Kalit bilan kirish sinovi (parol so'ralmasligi kerak):
%SSH% -o BatchMode=yes -o PasswordAuthentication=no -i "%USERPROFILE%\.ssh\id_ed25519" %SRV% "echo KALIT_ISHLAYAPTI" | findstr KALIT_ISHLAYAPTI >nul || (echo SINOV O'TMADI — parol o'chirilmadi, xavfsiz. Claude'ga xabar bering. & pause & exit /b 1)
echo [3/3] Parol bilan kirish o'chirilmoqda...
%SCP% -i "%USERPROFILE%\.ssh\id_ed25519" ssh-faqat-kalit.sh %SRV%:/root/ssh-faqat-kalit.sh
%SSH% -i "%USERPROFILE%\.ssh\id_ed25519" %SRV% "bash /root/ssh-faqat-kalit.sh"
echo.
echo MUHIM: %USERPROFILE%\.ssh\id_ed25519 faylining zaxira nusxasini xavfsiz joyda saqlang (fleshka). Usiz serverga faqat VMmanager VNC orqali kirish mumkin.
pause
