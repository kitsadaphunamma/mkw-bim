@echo off
setlocal
title MKW Tools installer (MKW BIM / Lapin)
set "SRC=%~dp0"
set "TPL=%~dp0..\templates\MKW Template.lapin"
set FOUND=
call :one "%APPDATA%\com.mkwsolutionssale.bim"
call :one "%APPDATA%\ro.ciuntucbimstudio.lapin"
if not defined FOUND (
  echo MKW BIM or Lapin not found. Install it, open it once, then run this file again.
  pause
  exit /b 1
)
echo.
echo Done. In the program: File - Preferences - tick Developer extras,
echo then Ctrl+K - Script - Mine - MKW_Tools - Run once. Buttons appear in My tools - MKW.
pause
exit /b 0

:one
if not exist "%~1" exit /b 0
set FOUND=1
if not exist "%~1\scripts" mkdir "%~1\scripts"
if not exist "%~1\templates" mkdir "%~1\templates"
copy /Y "%SRC%MKW_Tools.py" "%~1\scripts\MKW_Tools.py" >nul
if exist "%~1\scripts\MKW_Tools.py" (echo [OK] MKW Tools - %~1\scripts) else (echo [FAILED] MKW Tools - %~1\scripts)
if exist "%~1\templates\MKW Template*.lapin" (echo [OK] MKW Template already there - %~1\templates& exit /b 0)
copy /Y "%TPL%" "%~1\templates\MKW Template.lapin" >nul
if exist "%~1\templates\MKW Template.lapin" (echo [OK] MKW Template - %~1\templates) else (echo [FAILED] MKW Template - %~1\templates)
exit /b 0
