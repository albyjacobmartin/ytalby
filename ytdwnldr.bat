@echo off
cd /d "C:\Users\alby4\Documents\github\ytalby"
set "YTALBY_OUTPUT=%USERPROFILE%\Desktop"
rem skip global pip.ini: its extra NVIDIA index is dead and slows every start
set "PIP_CONFIG_FILE=nul"
python -m pip install -U "yt-dlp[default]" -q
python main.py
pause
