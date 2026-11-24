@echo off
cd /d "%~dp0"
echo ========================================================
echo   KHOI DONG HE THONG DUYET GIONG HANG - KIEN VAN LUC (KVL)
echo   Reviewer: BackiWa
echo   Port: 8768
echo   Truy cap: http://127.0.0.1:8768/#2.12
echo ========================================================
start "" "http://127.0.0.1:8768/#2.12"
ocr-zh\.venv\Scripts\python.exe -m human_labelling.cli serve --book kien-van-luc --work auto-aligner/work/kien-van-luc --review human-labelling/review/kien-van-luc --reviewer BackiWa --port 8768 --no-fit --no-browser
pause
