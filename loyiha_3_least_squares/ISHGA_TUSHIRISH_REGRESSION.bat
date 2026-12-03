@echo off
title Least Squares ML Studio (TIU PBL 3-Loyiha)
cd /d "%~dp0"
echo ==========================================================
echo  TIU Chiziqli Algebra PBL 3-Loyiha: Eng kichik kvadratlar
echo  Dastur ishga tushirilmoqda...
echo ==========================================================
echo.
python main_regression.py
if errorlevel 1 (
    echo.
    echo Xatolik yuz berdi. Kutubxonalarni tekshiring:
    echo pip install numpy matplotlib flask
    pause
)
