@echo off
chcp 65001 >nul
title Ovoza - Word qo'shimchasini o'chirish

reg delete "HKCU\Software\Microsoft\Office\16.0\WEF\Developer" /v Ovoza /f >nul 2>&1

if errorlevel 1 (
  echo.
  echo Qo'shimcha allaqachon ro'yxatda yo'q edi.
) else (
  echo.
  echo O'chirildi. Word ni yopib qayta oching.
)
echo.
pause
