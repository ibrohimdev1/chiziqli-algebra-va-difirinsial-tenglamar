@echo off
title ODE Simulyatsiya Lab (TIU PBL 4-Loyiha)
cd /d "%~dp0"
echo ==========================================================
echo  TIU Differensial Tenglamalar PBL 4-Loyiha: SIR & Logistik
echo  Dastur ishga tushirilmoqda...
echo ==========================================================
echo.
python main_simulation.py
if errorlevel 1 (
    echo.
    echo Xatolik yuz berdi. Kutubxonalarni tekshiring:
    echo pip install numpy matplotlib flask
    pause
)
