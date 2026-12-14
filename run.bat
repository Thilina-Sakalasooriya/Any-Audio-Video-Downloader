@echo off
setlocal EnableExtensions EnableDelayedExpansion
title Any Audio/Video Downloader - Thilina Sakalasooriya
color 0B

rem ------------------------------------------------------------
rem  Any Audio/Video Downloader
rem  Created by Thilina Sakalasooriya
rem  https://github.com/Thilina-Sakalasooriya/Any-Audio-Video-Downloader
rem ------------------------------------------------------------

cd /d "%~dp0"

echo.
echo  ==========================================================
echo   ANY AUDIO / VIDEO DOWNLOADER
echo   Created by Thilina Sakalasooriya
echo  ==========================================================
echo.

rem Find Python (prefer py launcher on Windows)
set "PY_EXE="
where py >nul 2>nul && set "PY_EXE=py -3"
if not defined PY_EXE where python >nul 2>nul && set "PY_EXE=python"
if not defined PY_EXE where python3 >nul 2>nul && set "PY_EXE=python3"

if not defined PY_EXE (
  color 0C
  echo  [ERROR] Python was not found on this system.
  echo.
  echo  Please install Python 3.9+ and make sure "Add Python to PATH" is checked.
  echo  Download: https://www.python.org/downloads/
  echo.
  pause
  exit /b 1
)

echo  [INFO] Python detected. Starting downloader...
echo.

%PY_EXE% "%~dp0downloader.py" %*
set "EXIT_CODE=%ERRORLEVEL%"

echo.
if not "%EXIT_CODE%"=="0" (
  color 0E
  echo  [INFO] Program exited with code %EXIT_CODE%.
) else (
  echo  [INFO] Done.
)
echo.
pause
endlocal & exit /b %EXIT_CODE%
