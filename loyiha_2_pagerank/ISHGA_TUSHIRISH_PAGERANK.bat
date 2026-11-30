@echo off
title Google PageRank Simulyatori (TIU PBL 2-Loyiha)
cd /d "%~dp0"
echo ==========================================================
echo  TIU Chiziqli Algebra PBL 2-Loyiha: Google PageRank
echo  Dastur ishga tushirilmoqda...
echo ==========================================================
echo.
python main_pagerank.py
if errorlevel 1 (
    echo.
    echo Xatolik yuz berdi. Iltimos kutubxonalar borligini tekshiring:
    echo pip install numpy matplotlib flask
    pause
)
