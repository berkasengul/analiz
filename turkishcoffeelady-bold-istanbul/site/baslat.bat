@echo off
cd /d "%~dp0"
if not exist index.html (
  echo index.html bu klasorde yok. Bu dosyayi index.html ile ayni klasore koyun.
  pause
  exit /b
)
python sunucu.py
if errorlevel 1 py sunucu.py
pause
