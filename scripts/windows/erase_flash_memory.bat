
@echo off
setlocal enabledelayedexpansion

REM Move to project root directory
cd /d "%~dp0..\.."

echo ==================================
echo       ESP32 Flash Erase
echo ==================================

REM Detect available COM ports
echo Available COM Ports:
echo =====================

set "latest_port="
set "found=0"

for /f "tokens=2*" %%i in ('reg query HKLM\HARDWARE\DEVICEMAP\SERIALCOMM 2^>nul') do (
    echo %%j
    set "latest_port=%%j"
    set "found=1"
)

if "!found!"=="0" (
    echo No COM ports found. Exiting...
    pause
    exit /b 1
)

echo Detected COM Port: !latest_port!
echo =====================

echo WARNING: This will erase ALL data from ESP32 flash memory.
set /p "confirm=Are you sure you want to continue? (Y/N): "

if /i not "!confirm!"=="Y" (
    echo Flash erase cancelled.
    pause
    exit /b 0
)

REM Erase ESP32 flash memory
echo.
echo Erasing ESP32 flash memory...

esptool --chip esp32 --port !latest_port! erase_flash

if errorlevel 1 (
    echo Failed to erase flash memory.
    echo Check ESP32 connection and try again.
    pause
    exit /b 1
)

echo.
echo ESP32 flash memory erased successfully!
echo COM Port: !latest_port!

pause
