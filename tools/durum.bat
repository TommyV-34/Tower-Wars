@echo off
chcp 65001 >nul
title Kale Duellosu - durum
cd /d "%USERPROFILE%\Desktop\Element Wars"
echo.
echo  KALE DUELLOSU - DURUM
echo  ---------------------
git fetch -q origin 2>nul
for /f %%i in ('git rev-list --count origin/main..HEAD 2^>nul') do set AHEAD=%%i
if "%AHEAD%"=="" set AHEAD=?
echo  Gonderilmemis commit: %AHEAD%
set DIRTY=yok
for /f %%i in ('git status --porcelain 2^>nul') do set DIRTY=var
echo  Kaydedilmemis degisiklik: %DIRTY%
echo.
if exist docs\DURUM.md type docs\DURUM.md
echo.
echo  Ayrinti icin Claude'da /durum yaz. Bu pencereyi kapatabilirsin.
echo.
pause >nul
