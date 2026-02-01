@echo off
REM: Running web app from python 

REM: Change to the directory where this batch file is located
cd /d "%~dp0"

python "Web_app\emotion_dashboard\app.py"