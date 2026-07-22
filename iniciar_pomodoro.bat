@echo off
cd /d "%~dp0"
title Instalando Pomodoro...

echo.
echo  ================================
echo   POMODORO APP - Primer arranque
echo  ================================
echo.
echo  [1/2] Instalando dependencias...
echo.

python -m pip install --upgrade pip --quiet
python -m pip install customtkinter matplotlib pystray pillow --quiet

echo  [2/2] Lanzando app...
echo.

python pomodoro.py

if errorlevel 1 (
    echo.
    echo  ================================
    echo   ERROR - La app no pudo abrir
    echo  ================================
    echo.
    pause
)
