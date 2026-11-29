@echo off
chcp 65001 >nul
title ติดตั้ง MKW Tools สำหรับ Lapin
set "U=%APPDATA%\ro.ciuntucbimstudio.lapin"
if not exist "%U%" (
  echo ยังไม่พบ Lapin เดสก์ท็อป - ติดตั้งจาก https://lapinbim.com/download/ แล้วเปิด Lapin 1 ครั้ง จากนั้นรันไฟล์นี้อีกครั้ง
  start "" "https://lapinbim.com/download/"
  pause
  exit /b 1
)
if not exist "%U%\scripts" mkdir "%U%\scripts"
if not exist "%U%\templates" mkdir "%U%\templates"
copy /Y "%~dp0MKW_Tools.py" "%U%\scripts\MKW_Tools.py" >nul && echo [OK] ปุ่ม MKW Tools ^> %U%\scripts
if exist "%U%\templates\MKW Template*.lapin" (echo [OK] มีแม่แบบ MKW Template อยู่แล้ว) else (copy /Y "%~dp0..\templates\MKW Template.lapin" "%U%\templates\MKW Template.lapin" >nul && echo [OK] แม่แบบ MKW Template ^> %U%\templates)
echo.
echo ใน Lapin: File ^> Preferences ^> Developer extras (ติ๊ก) แล้ว Ctrl+K พิมพ์ Script ^> Mine ^> MKW_Tools ^> Run ครั้งเดียว
echo ปุ่มจะขึ้นใน My tools กลุ่ม MKW
pause
