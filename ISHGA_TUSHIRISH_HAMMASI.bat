@echo off
title TIU MathLab — Barcha 4 ta PBL Loyiha
cd /d "%~dp0"
echo ==========================================================
echo  TIU MathLab — Yagona Platforma (Barcha 4 ta Loyiha)
echo  Brauzerda ochilmoqda: http://127.0.0.1:5000
echo ==========================================================
echo.
start "" "http://127.0.0.1:5000"
python platform_app.py
pause
