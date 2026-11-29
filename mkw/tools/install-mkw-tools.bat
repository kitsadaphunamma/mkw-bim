@echo off
chcp 65001 >nul
setlocal
title ติดตั้ง MKW Tools (MKW BIM / Lapin)
set FOUND=
for %%D in ("%APPDATA%\com.mkwsolutionssale.bim" "%APPDATA%\ro.ciuntucbimstudio.lapin") do (
  if exist "%%~D" (
    set FOUND=1
    if not exist "%%~D\scripts" mkdir "%%~D\scripts"
    if not exist "%%~D\templates" mkdir "%%~D\templates"
    copy /Y "%~dp0MKW_Tools.py" "%%~D\scripts\MKW_Tools.py" >/dev/null && echo [OK] ปุ่ม MKW Tools ^> %%~D\scripts
    if exist "%%~D\templates\MKW Template*.lapin" (echo [OK] มีแม่แบบ MKW Template อยู่แล้วใน %%~D) else (copy /Y "%~dp0..\templates\MKW Template.lapin" "%%~D\templates\MKW Template.lapin" >/dev/null && echo [OK] แม่แบบ MKW Template ^> %%~D\templates)
  )
)
if not defined FOUND (
  echo ยังไม่พบ MKW BIM หรือ Lapin ในเครื่อง - ติดตั้งโปรแกรมแล้วเปิด 1 ครั้ง จากนั้นรันไฟล์นี้อีกครั้ง
  pause
  exit /b 1
)
echo.
echo ในโปรแกรม: File ^> Preferences ^> ติ๊ก Developer extras แล้ว Ctrl+K พิมพ์ Script ^> Mine ^> MKW_Tools ^> Run ครั้งเดียว
echo ปุ่มจะขึ้นใน My tools กลุ่ม MKW
pause
