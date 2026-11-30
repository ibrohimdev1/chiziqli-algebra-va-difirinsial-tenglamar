@echo off
title ImageBrake - SVD Image Compressor
cd /d "%~dp0"
echo ==========================================================
echo  TIU Chiziqli Algebra PBL 1-Loyiha: SVD Image Compression
echo  Dastur ishga tushirilmoqda...
echo ==========================================================
python main.py
if errorlevel 1 (
    echo.
    echo Xatolik yuz berdi. Iltimos quyidagi kutubxonalar borligini tekshiring:
    echo pip install numpy pillow matplotlib
    pause
)
