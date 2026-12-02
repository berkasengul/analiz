@echo off
cd /d "%~dp0"
if not exist index.html (
  echo index.html bu klasorde yok. Bu dosyayi index.html ile ayni klasore koyun.
  pause
  exit /b
)
start "" http://localhost:8000
python -m http.server 8000
pause
