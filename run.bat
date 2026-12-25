@echo off
REM Kamal AI - run locally (Windows)
cd /d %~dp0
python -m pip install -r requirements.txt
python app.py
