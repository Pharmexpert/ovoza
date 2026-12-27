@echo off
chcp 65001 >nul
title Ovoza - Word qo'shimchasini o'rnatish

rem Office qo'shimchalarni HKCU\Software\Microsoft\Office\16.0\WEF\Developer
rem kalitidan o'qiydi. Kalit faqat joriy foydalanuvchiga tegishli, shuning uchun
rem administrator huquqi kerak emas.

if not exist "%~dp0manifest.xml" (
  echo.
  echo XATO: manifest.xml shu papkada topilmadi.
  echo.
  echo Arxivni AVVAL chiqarib oling ^(o'ng tugma - "Chiqarib olish" / "Extract All"^),
  echo keyin chiqqan papkadagi shu faylni ishga tushiring.
  echo Arxiv ichidan to'g'ridan-to'g'ri ishga tushirsangiz ishlamaydi.
  echo.
  pause
  exit /b 1
)

reg add "HKCU\Software\Microsoft\Office\16.0\WEF\Developer" /v Ovoza /t REG_SZ /d "%~dp0manifest.xml" /f >nul

if errorlevel 1 (
  echo.
  echo XATO: ro'yxatga olib bo'lmadi.
) else (
  echo.
  echo Tayyor. Qo'shimcha ro'yxatga olindi:
  echo    %~dp0manifest.xml
  echo.
  echo MUHIM: bu papkani o'chirmang va boshqa joyga ko'chirmang.
  echo.
  echo Endi Word ni butunlay yoping va qayta oching, so'ng:
  echo    Vstavka / Insert  ^>  Nadstroyki / Add-ins  ^>  Moi nadstroyki
  echo    ^>  RAZRABOTCHIK / DEVELOPER  ^>  Ovoza
)
echo.
pause
