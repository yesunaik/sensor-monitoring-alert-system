# Sensor Monitoring & Alert System

An IoT-based sensor monitoring system built using **ESP32, MicroPython, Python, FastAPI, and MySQL**. The system collects environmental sensor readings, monitors battery levels, detects power sources, and sends sensor data to backend REST APIs over Wi-Fi.

## Project Overview

The Sensor Monitoring & Alert System is designed to monitor environmental conditions using ESP32-based IoT devices.

The device collects temperature, humidity, light intensity, and battery information. It communicates with a FastAPI backend to store and manage sensor readings, device information, and site-level configurations.

The backend provides REST APIs for managing sensor devices, zones, site mappings, and sensor data.

## Key Features

### Device Firmware
- ESP32-based MicroPython firmware.
- USB and GPIO power source detection.
- Battery voltage monitoring and percentage calculation.
- DHT22 temperature and humidity monitoring.
- LDR-based light intensity monitoring.
- Wi-Fi configuration through an access point.
- Automatic sensor data transmission over Wi-Fi.
- Conditional data transmission based on sensor changes and periodic intervals.
- Deep sleep functionality to reduce power consumption.

### Backend API
- Sensor zone creation and management.
- Site and zone mapping.
- Sensor device registration and management.
- Automatic sensor device ID allocation in batches.
- Sensor data recording and retrieval.
- Temperature statistics.
- Sensor type and device information retrieval.
- Sensor device unmapping.

## Technology Stack

| Component | Technologies |
|---|---|
| Programming Language | Python, MicroPython |
| Backend Framework | FastAPI |
| API Server | Uvicorn |
| Database | MySQL |
| Data Validation | Pydantic |
| Database Connector | MySQL Connector/Python |
| HTTP Communication | Requests, urequests |
| IoT Hardware | ESP32 |
| Sensors | DHT22, LDR |
| Firmware Tools | esptool, ampy |
| Version Control | Git, GitHub |

## Hardware Requirements

- ESP32 development board.
- DHT22 temperature and humidity sensor.
- LDR light sensor.
- Battery and voltage sensing circuit.
- USB power supply or supported external GPIO power source.
- Connecting wires and required electronic components.

**Note:** Actual GPIO connections depend on the ESP32 board and hardware circuit. Verify pin compatibility before deploying the firmware.

## Project Structure

```text
sensor-monitoring-alert-system/
│
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── db_connection.py
│   │   └── sensor_api.py
│   │
│   └── requirements.txt
│
├── device_firmware/
│   ├── main/
│   │   ├── boot.py
│   │   ├── battery_monitor.py
│   │   ├── initialization.py
│   │   └── sensor_readings.py
│   │
│   └── firmware/
│       └── esp32_micropython_firmware.bin
│
├── scripts/
│   └── windows/
│       ├── transfer_code.bat
│       ├── erase_flash_memory.bat
│       └── flash_micropython_firmware.bat
│
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/yesunaik/sensor-monitoring-alert-system.git
```

```bash
cd sensor-monitoring-alert-system
```

### 2. Backend Setup

Create a Python virtual environment:

```bash
python -m venv venv
```

Activate the environment on Windows:

```powershell
venv\Scripts\activate
```

Install dependencies:

```bash
python -m pip install -r backend/requirements.txt
```

### 3. Database Configuration

Configure the MySQL database connection in:

```text
backend/app/db_connection.py
```

Update the database host, username, password, and database name according to your environment.

The backend also depends on database stored procedures and supporting database objects that must be configured separately.

### 4. Start the Backend Server

From the project root:

```bash
uvicorn backend.app.sensor_api:app --reload --port 8000
```

Access the API documentation:

```text
http://127.0.0.1:8000/docs
```

### 5. ESP32 Firmware Setup

The repository contains the MicroPython firmware binary:

```text
device_firmware/firmware/esp32_micropython_firmware.bin
```

Install the required ESP32 flashing tools:

```bash
pip install esptool adafruit-ampy
```

The Windows batch scripts are provided for:

- Flashing MicroPython firmware.
- Erasing ESP32 flash memory.
- Transferring Python firmware files to the ESP32.

Before running the scripts, connect the ESP32 and verify its COM port.

### 6. Device Configuration

The device uses a runtime `data.txt` configuration file to store information such as:

- Device name.
- Wi-Fi SSID.
- Wi-Fi password.
- Sensor configuration.
- Previous sensor readings.
- Periodic data transmission counter.

The configuration file is generated and maintained on the device. It is intentionally excluded from the public repository.

## API Documentation

The backend exposes 14 sensor management REST API endpoints.

| Method | Endpoint | Description |
|---|---|---|
| POST | `/sensors/createZone_1_0` | Create a sensor zone |
| GET | `/sensors/listAvailableZones_1_0` | Retrieve available zones |
| PUT | `/sensors/UpdateZoneName_1_0` | Update zone name |
| POST | `/sensors/linkZoneIdToSiteId_1_0` | Map zone to site |
| GET | `/sensors/listZonesForSiteId_1_0` | Retrieve site zones |
| POST | `/sensors/linkSensorDeviceIdToSiteId_1_0` | Register and map sensor devices |
| GET | `/sensors/ListSensorDevicesForSiteId_1_0` | Retrieve site sensor devices |
| PUT | `/sensors/updateSensorDevice_1_0` | Update sensor device details |
| POST | `/sensors/recordSensorData_1_0` | Record sensor readings |
| GET | `/sensors/listSensorTypesForSiteId_1_0` | Retrieve sensor types |
| GET | `/sensors/listSensorDataForSiteId_1_0` | Retrieve sensor readings |
| GET | `/sensors/sensorStatsForSiteId_1_0` | Retrieve temperature statistics |
| POST | `/sensors/unmapSensorDeviceFromSite_1_0` | Unmap sensor device |
| GET | `/sensors/listSensorDeviceDetails_1_0` | Retrieve sensor device details |

Interactive API documentation is available through FastAPI Swagger UI at `/docs`.

## Device Communication Flow

```text
ESP32 Device
    |
    ├── Read Temperature and Humidity
    |
    ├── Read Light Intensity
    |
    ├── Calculate Battery Percentage
    |
    └── Connect to Wi-Fi
             |
             v
       FastAPI REST API
             |
             v
          MySQL
             |
             v
     Sensor Data Management
```

## Security and Configuration Notes

- Do not commit actual database credentials or access tokens.
- Device-specific Wi-Fi credentials are excluded from Git tracking.
- Configure database credentials securely for your deployment environment.
- Review access control and CORS settings before production deployment.
- The device Wi-Fi setup access point currently uses a default password; change it before production use.
- Some backend operations depend on private database stored procedures and supporting services that are not included in this repository.

## Project Validation

The following checks have been completed:

- Python syntax compilation.
- Backend application import verification.
- FastAPI route registration verification.
- All 14 project API routes registered successfully.
- Python dependency consistency check.
- Firmware and batch script path verification.

Database integration and physical hardware testing require the corresponding hardware and backend dependencies.

## Author

**Mudavath Yesu Naik**

Python Backend Developer | FastAPI | REST APIs | MySQL | IoT

GitHub: [yesunaik](https://github.com/yesunaik)