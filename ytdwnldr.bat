@echo off
cd /d "C:\Users\alby4\Documents\github\ytalby"
set "YTALBY_OUTPUT=%USERPROFILE%\Desktop"
python -m pip install -U yt-dlp -q
python main.py
pause
