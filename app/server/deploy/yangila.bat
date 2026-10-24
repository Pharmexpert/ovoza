@echo off
chcp 65001 >nul
rem Ovoza serverini yangilash: yangila.bat <skript.sh>   (masalan: yangila.bat ovoza-improve.sh)
rem Skript serverga yuklanadi va root sifatida ishga tushiriladi. Parolni o'zingiz kiritasiz.
set SRV=root@178.218.207.185
set SSH=ssh
where ssh >nul 2>nul || set SSH=C:\Windows\Sysnative\OpenSSH\ssh.exe
set SCP=scp
where scp >nul 2>nul || set SCP=C:\Windows\Sysnative\OpenSSH\scp.exe
if "%~1"=="" (echo Foydalanish: yangila.bat ovoza-improve.sh & exit /b 1)
cd /d "%~dp0"
%SCP% "%~1" %SRV%:/root/%~nx1 || (echo YUKLASH XATO & exit /b 1)
%SSH% %SRV% "bash /root/%~nx1"
echo.
echo Tugadi. Natijani skrinshot qilib Claude'ga yuboring.
pause
