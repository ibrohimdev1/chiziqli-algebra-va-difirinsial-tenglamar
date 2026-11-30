@echo off
title GitHub Avtomatik Sinxronizatsiya (Auto-Sync)
cd /d "%~dp0"
echo ==========================================================
echo  GitHub Avtomatik Sinxronizatsiya (Auto-Sync) Ishga Tushmoqda...
echo  Har 5 soniyada papkani kuzatadi va o'zgarishlarni GitHub ga yuklaydi.
echo ==========================================================
echo.
python auto_git_sync.py
pause
