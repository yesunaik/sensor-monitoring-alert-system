
@echo off
setlocal enabledelayedexpansion

REM Move to project root directory
cd /d "%~dp0..\.."

echo ==================================
echo    ESP32 MicroPython Firmware
echo ==================================

REM Firmware file path
set "FIRMWARE=device_firmware\firmware\esp32_micropython_firmware.bin"

if not exist "%FIRMWARE%" (
    echo ERROR: Firmware file not found!
    echo Expected: %FIRMWARE%
    pause
    exit /b 1
)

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

echo WARNING: This process erases existing ESP32 flash data.
set /p "confirm=Continue with firmware installation? (Y/N): "

if /i not "!confirm!"=="Y" (
    echo Firmware installation cancelled.
    pause
    exit /b 0
)

REM Erase ESP32 flash memory
echo.
echo Erasing ESP32 flash memory...

esptool --chip esp32 --port !latest_port! erase_flash

if errorlevel 1 (
    echo ERROR: Failed to erase flash memory.
    pause
    exit /b 1
)

REM Flash MicroPython firmware
echo.
echo Installing MicroPython firmware...

esptool --chip esp32 --port !latest_port! write_flash -z 0x1000 "%FIRMWARE%"

if errorlevel 1 (
    echo ERROR: Firmware installation failed.
    pause
    exit /b 1
)

echo.
echo ==================================
echo MicroPython firmware installed!
echo COM Port: !latest_port!
echo ==================================

pause
