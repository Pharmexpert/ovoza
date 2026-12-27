@echo off
chcp 65001 >nul
reg delete "HKCU\Software\Microsoft\Office\16.0\WEF\Developer" /v Ovoza /f
echo Ovoza qoʻshimchasi olib tashlandi. Word ni qayta oching.
pause
