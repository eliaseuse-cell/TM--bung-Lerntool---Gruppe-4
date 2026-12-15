@echo off
rem Startet das TM-Lerntool per Doppelklick und oeffnet es im Browser.
rem Zum Beenden einfach dieses schwarze Fenster schliessen.
title TM-Lerntool
cd /d "%~dp0"

if not exist "venv\Scripts\python.exe" (
  echo Erster Start: Python-Umgebung wird eingerichtet, das dauert etwa eine Minute ...
  python -m venv venv
  "venv\Scripts\python.exe" -m pip install -q -r requirements.txt
)

echo TM-Lerntool laeuft. Der Browser oeffnet sich gleich.
echo Zum Beenden dieses Fenster schliessen.
start "" cmd /c "timeout /t 3 /nobreak >nul & start http://127.0.0.1:5000"
"venv\Scripts\python.exe" app.py
pause
