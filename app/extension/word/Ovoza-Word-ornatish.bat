@echo off
chcp 65001 >nul
rem Ovoza - Microsoft Word qoʻshimchasini roʻyxatga oladi.
rem Office qoʻshimchalarni HKCU\Software\Microsoft\Office\16.0\WEF\Developer
rem kalitidan oʻqiydi. Bu kalit faqat joriy foydalanuvchiga tegishli,
rem shuning uchun administrator huquqi kerak emas.

reg add "HKCU\Software\Microsoft\Office\16.0\WEF\Developer" /v Ovoza /t REG_SZ /d "%~dp0manifest.xml" /f

if errorlevel 1 (
  echo XATO: roʻyxatga olib boʻlmadi.
) else (
  echo.
  echo Tayyor. Endi Word ni yopib qayta oching:
  echo    Vstavka / Insert  -  Nadstroyki / Add-ins  -  Moi nadstroyki  -  RAZRABOTCHIK  -  Ovoza
)
echo.
pause
