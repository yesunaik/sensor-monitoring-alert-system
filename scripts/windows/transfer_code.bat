
@echo off
setlocal enabledelayedexpansion

echo ==================================
echo       ESP32 Code Transfer
echo ==================================

REM Move to project root directory
cd /d "%~dp0..\.."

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

REM Upload MicroPython application files
for %%F in (boot.py battery_monitor.py initialization.py sensor_readings.py) do (
    echo.
    echo Uploading %%F...

    ampy --port !latest_port! put "device_firmware\main\%%F"

    if errorlevel 1 (
        echo Failed to upload %%F.
        pause
        exit /b 1
    )

    echo Successfully uploaded %%F
    timeout /t 2 /nobreak >nul
)

echo.
echo ==================================
echo All Python files uploaded successfully!
echo COM Port: !latest_port!
echo ==================================

pause
