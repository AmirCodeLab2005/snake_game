@echo off
cd /d "%~dp0"
title Classic Games - Snake and Dooz
echo Starting Classic Games...
echo.

where py >nul 2>nul
if not errorlevel 1 (
    py -3 main.py
    if errorlevel 1 goto error
    goto done
)

where python >nul 2>nul
if not errorlevel 1 (
    python main.py
    if errorlevel 1 goto error
    goto done
)

:error
echo.
echo The game could not start.
echo Check that Python 3 is installed and added to PATH.
echo Try this command in CMD: py --version
echo.
pause
:done
