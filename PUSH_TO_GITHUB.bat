@echo off
title GitHub ga yuklash (Push to GitHub)
cd /d "%~dp0"
echo ==========================================================
echo  ImageBrake loyihasini GitHub repositoryga yuklash...
echo  Repository: https://github.com/ibrohimdev1/chiziqli-algebra-va-difirinsial-tenglamar.git
echo ==========================================================
echo.
git push -u origin main
echo.
if errorlevel 1 (
    echo.
    echo Xatolik yuz berdi. Iltimos GitHub hisobingizga kirishni tasdiqlang.
) else (
    echo.
    echo Muvaffaqiyatli yuklandi!
)
pause
