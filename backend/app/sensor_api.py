import pytz
import requests
from fastapi import FastAPI
from pydantic import BaseModel
from backend.app.db_connection import dbconn_dev_iot
from datetime import datetime, timezone ,timedelta
from starlette.middleware.cors import CORSMiddleware

app = FastAPI( title="IVIS Sensors Application API's")

origins = ["*"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def timezonebysite(siteId,baseurl = "http://rsmgmt.ivisecurity.com:8943/sites/"):
    try:
        url = f"{baseurl}getSiteDetails_1_0/?site_id={siteId}"
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json()
            timeZone = data["siteDetails"]["timeZone"]
            return timeZone
    except :
        return None






class createZoneBody(BaseModel):
    zoneName: str
    createdBy: int = None
    remarks: str = None


@app.post(
    "/sensors/createZone_1_0",
    tags=["1. Create New Zone In ZoneMaster"]
)
def createZone(data: createZoneBody):
    conn = None
    cursor = None

    try:
        conn = dbconn_dev_iot()

        if isinstance(conn, dict):
            return conn

        cursor = conn.cursor()

        check_query = """
            SELECT id
            FROM iot_server.zonesmaster
            WHERE zoneName = %s
        """
        cursor.execute(check_query, (data.zoneName,))
        existing_zone = cursor.fetchone()

        if existing_zone:
            return {
                "status": "Failed",
                "statusCode": 502,
                "message": "Zone is already created"
            }

        insert_query = """
            INSERT INTO iot_server.zonesmaster
                (zoneName, createdBy, remarks)
            VALUES (%s, %s, %s)
        """

        cursor.execute(
            insert_query,
            (data.zoneName, data.createdBy, data.remarks)
        )

        zone_id = cursor.lastrowid
        conn.commit()

        return {
            "status": "Success",
            "statusCode": 200,
            "message": "Zone created Successfully",
            "zoneId": zone_id
        }

    except Exception as e:
        if conn is not None:
            conn.rollback()

        return {
            "status": "Failed",
            "statusCode": 500,
            "message": f"Error while creating zone: {str(e)}"
        }

    finally:
        if cursor is not None:
            cursor.close()

        if conn is not None and not isinstance(conn, dict):
            conn.close()





@app.get(
    "/sensors/listAvailableZones_1_0",
    tags=["2. List Available Zones In ZoneMaster"]
)
def listZones():
    conn = None
    cursor = None

    try:
        conn = dbconn_dev_iot()

        if isinstance(conn, dict):
            return conn

        cursor = conn.cursor()

        query = """
            SELECT
                zm.id,
                zm.zoneName,
                zm.createdBy,
                CONCAT(um.firstName, ' ', um.lastName) AS createdByName,
                zm.createdTime,
                zm.remarks
            FROM iot_server.zonesmaster zm
            JOIN common.users_master um
                ON um.id = zm.createdBy
        """

        cursor.execute(query)
        results = cursor.fetchall()

        zones_list = []

        for result in results:
            zone_id, zone_name, created_by_id, created_by_name, created_time, remarks = result

            zones_list.append({
                "zoneId": zone_id,
                "zoneName": zone_name,
                "createdById": created_by_id,
                "createdByName": created_by_name,
                "createdTime": str(created_time),
                "remarks": remarks
            })

        return {
            "status": "Success",
            "statusCode": 200,
            "message": "Zones Retrieved Successfully",
            "zonesList": zones_list
        }

    except Exception as e:
        return {
            "status": "Failed",
            "statusCode": 500,
            "message": f"Error while retrieving zones: {str(e)}"
        }

    finally:
        if cursor is not None:
            cursor.close()

        if conn is not None and not isinstance(conn, dict):
            conn.close()






class UpdateZoneNameBody(BaseModel):
    zoneId: int
    zoneName: str
    updatedBy: int = None
    remarks: str = None


@app.put(
    "/sensors/UpdateZoneName_1_0",
    tags=["3. Update ZoneName In ZoneMaster"]
)
def UpdateZoneName(data: UpdateZoneNameBody):
    conn = None
    cursor = None

    try:
        conn = dbconn_dev_iot()

        if isinstance(conn, dict):
            return conn

        cursor = conn.cursor()

        check_query = """
            SELECT zoneName, createdBy, remarks
            FROM iot_server.zonesmaster
            WHERE id = %s
        """
        cursor.execute(check_query, (data.zoneId,))
        existing_data = cursor.fetchone()

        if existing_data is None:
            return {
                "status": "Failed",
                "statusCode": 404,
                "message": f"No record found with zoneId {data.zoneId}"
            }

        if (
            existing_data[0] == data.zoneName
            and existing_data[1] == data.updatedBy
            and existing_data[2] == data.remarks
        ):
            return {
                "status": "Success",
                "statusCode": 200,
                "message": "No update performed"
            }

        update_query = """
            UPDATE iot_server.zonesmaster
            SET zoneName = %s,
                createdBy = %s,
                remarks = %s
            WHERE id = %s
        """

        cursor.execute(
            update_query,
            (data.zoneName, data.updatedBy, data.remarks, data.zoneId)
        )

        conn.commit()

        return {
            "status": "Success",
            "statusCode": 200,
            "message": f"Successfully Updated zoneName {data.zoneName}"
        }

    except Exception as e:
        if conn is not None:
            conn.rollback()

        return {
            "status": "Failed",
            "statusCode": 500,
            "message": f"Error while updating zoneName: {str(e)}"
        }

    finally:
        if cursor is not None:
            cursor.close()

        if conn is not None and not isinstance(conn, dict):
            conn.close()






class linkZoneIdToSiteIdBody(BaseModel):
    siteId: int
    zoneId: int
    createdBy: int = None
    remarks: str = None


@app.post(
    "/sensors/linkZoneIdToSiteId_1_0",
    tags=["4. Link ZoneId to SiteId"]
)
def linkZoneIdToSiteId(data: linkZoneIdToSiteIdBody):
    conn = None
    cursor = None

    try:
        conn = dbconn_dev_iot()

        if isinstance(conn, dict):
            return conn

        cursor = conn.cursor()

        check_query = """
            SELECT COUNT(*)
            FROM iot_server.sitezones
            WHERE siteId = %s AND zoneId = %s
        """
        cursor.execute(check_query, (data.siteId, data.zoneId))
        count = cursor.fetchone()[0]

        if count > 0:
            return {
                "status": "Failed",
                "statusCode": 502,
                "message": "ZoneId already mapped to siteId"
            }

        insert_query = """
            INSERT INTO iot_server.sitezones
                (siteId, zoneId, createdBy, remarks)
            VALUES (%s, %s, %s, %s)
        """

        cursor.execute(
            insert_query,
            (data.siteId, data.zoneId, data.createdBy, data.remarks)
        )

        conn.commit()

        return {
            "status": "Success",
            "statusCode": 200,
            "message": "Zone ID successfully linked to Site ID."
        }

    except Exception as e:
        if conn is not None:
            conn.rollback()

        return {
            "status": "Failed",
            "statusCode": 500,
            "message": f"Failed to link Zone ID to Site ID: {str(e)}"
        }

    finally:
        if cursor is not None:
            cursor.close()

        if conn is not None and not isinstance(conn, dict):
            conn.close()






@app.get(
    "/sensors/listZonesForSiteId_1_0",
    tags=["5. List Zones For SiteId"]
)
def listZonesForSiteId(siteId: int = None):
    conn = None
    cursor = None

    try:
        conn = dbconn_dev_iot()

        if isinstance(conn, dict):
            return conn

        cursor = conn.cursor()

        query = """
            SELECT
                z.siteId,
                zm.id,
                zm.zoneName,
                zm.createdBy,
                CONCAT(um.firstName, ' ', um.lastName) AS createdByName,
                zm.createdTime,
                zm.remarks
            FROM iot_server.zonesmaster zm
            JOIN common.users_master um
                ON um.id = zm.createdBy
            JOIN iot_server.sitezones z
                ON z.zoneId = zm.id
        """

        params = ()

        if siteId is not None:
            query += " WHERE z.siteId = %s"
            params = (siteId,)

        cursor.execute(query, params)
        results = cursor.fetchall()

        zones_list = []

        for result in results:
            (
                result_site_id,
                zone_id,
                zone_name,
                created_by_id,
                created_by_name,
                created_time,
                remarks
            ) = result

            zones_list.append({
                "siteId": result_site_id,
                "zoneId": zone_id,
                "zoneName": zone_name,
                "createdById": created_by_id,
                "createdByName": created_by_name,
                "createdTime": str(created_time),
                "remarks": remarks
            })

        return {
            "status": "Success",
            "statusCode": 200,
            "message": "Zones Retrieved Successfully",
            "zonesList": zones_list
        }

    except Exception as e:
        return {
            "status": "Failed",
            "statusCode": 500,
            "message": f"Error while retrieving zones: {str(e)}"
        }

    finally:
        if cursor is not None:
            cursor.close()

        if conn is not None and not isinstance(conn, dict):
            conn.close()






class linkSensorDeviceIdToSiteId(BaseModel):
    siteId: int
    sensorDeviceIdCount: int = None
    zoneId: int = 1
    sensorName: str = None
    createdBy: int
    remarks: str = None


@app.post(
    "/sensors/linkSensorDeviceIdToSiteId_1_0",
    tags=["6. Create(or)Link SensorDeviceId To SiteId"]
)
def linkSensorDeviceIdToSiteId(data: linkSensorDeviceIdToSiteId):

    conn = None
    cursor = None

    try:
        if data.sensorDeviceIdCount is None or data.sensorDeviceIdCount <= 0:
            return {
                "status": "Failed",
                "statusCode": 400,
                "message": "sensorDeviceIdCount must be greater than zero"
            }

        conn = dbconn_dev_iot()

        if isinstance(conn, dict):
            return conn

        cursor = conn.cursor()

        # Check available unassigned devices
        cursor.execute("""
            SELECT COUNT(*)
            FROM iot_server.sensor_devices
            WHERE siteId IS NULL
        """)

        available_count = cursor.fetchone()[0]

        # Generate additional devices in batches of 100
        while available_count < data.sensorDeviceIdCount:

            cursor.execute("""
                SELECT MAX(sensorDeviceId)
                FROM iot_server.sensor_devices
            """)

            last_id = cursor.fetchone()[0]

            if not last_id:
                raise ValueError(
                    "Cannot generate sensor device IDs because no existing device ID is available"
                )

            prefix = last_id[:4]

            try:
                last_number = int(last_id[4:])
            except ValueError:
                raise ValueError(
                    "Existing sensor device ID format is invalid"
                )

            insert_query = """
                INSERT INTO iot_server.sensor_devices
                (sensorDeviceId, zoneId, active, createdBy, createdTime, remarks)
                VALUES (%s, %s, %s, %s, NOW(), %s)
            """

            new_devices = []

            for i in range(1, 101):
                new_id = f"{prefix}{last_number + i:05}"

                new_devices.append((
                    new_id,
                    1,
                    'F',
                    1,
                    "device created by api"
                ))

            cursor.executemany(insert_query, new_devices)

            available_count += 100

        # Retrieve the required number of unassigned devices
        cursor.execute("""
            SELECT sensorDeviceId
            FROM iot_server.sensor_devices
            WHERE siteId IS NULL
            ORDER BY sensorDeviceId ASC
            LIMIT %s
        """, (data.sensorDeviceIdCount,))

        results = cursor.fetchall()

        if len(results) < data.sensorDeviceIdCount:
            raise ValueError("Insufficient unassigned sensor devices")

        device_id_list = [result[0] for result in results]

        # Get site timezone; use India timezone as fallback
        timezone_name = timezonebysite(data.siteId) or "Asia/Kolkata"
        local_timezone = pytz.timezone(timezone_name)

        created_datetime = (
            datetime.now(timezone.utc)
            .astimezone(local_timezone)
            .strftime('%Y-%m-%d %H:%M:%S')
        )

        # Map devices to the requested site
        for device_id in device_id_list:

            cursor.callproc(
                'updateSensorDevice',
                (
                    data.siteId,
                    device_id,
                    data.zoneId,
                    data.sensorName,
                    data.createdBy,
                    None,
                    created_datetime,
                    None,
                    data.remarks
                )
            )

            # Consume any stored procedure result sets
            for result in cursor.stored_results():
                result.fetchall()

        conn.commit()

        return {
            "status": "Success",
            "statusCode": 200,
            "message": "Sensor devices created successfully",
            "created Devices": device_id_list
        }

    except Exception as e:

        if conn is not None:
            conn.rollback()

        return {
            "status": "Failed",
            "statusCode": 500,
            "message": f"Error while creating sensorDevice: {str(e)}"
        }

    finally:

        if cursor is not None:
            cursor.close()

        if conn is not None and not isinstance(conn, dict):
            conn.close()






@app.get(
    "/sensors/ListSensorDevicesForSiteId_1_0",
    tags=["7. List sensor devices For SiteId"]
)
def ListSensorDevicesForSiteId_1_0(
    siteId: int,
    zoneId: int = None
):
    conn = None
    cursor = None

    try:
        conn = dbconn_dev_iot()

        if isinstance(conn, dict):
            return conn

        cursor = conn.cursor()

        query = """
            SELECT sensorDeviceId, sensorName
            FROM iot_server.sensor_devices
            WHERE siteId = %s
        """

        params = [siteId]

        if zoneId is not None:
            query += " AND zoneId = %s"
            params.append(zoneId)

        cursor.execute(query, tuple(params))
        results = cursor.fetchall()

        devices_list = []

        for device_id, sensor_name in results:
            if sensor_name:
                devices_list.append(f"{device_id}-{sensor_name}")
            else:
                devices_list.append(str(device_id))

        return {
            "status": "Success",
            "statusCode": 200,
            "message": "Successfully listed sensorDeviceIds",
            "sensorDeviceIds": devices_list
        }

    except Exception as e:
        return {
            "status": "Failed",
            "statusCode": 500,
            "message": f"Error while listing sensorDeviceIds: {str(e)}"
        }

    finally:
        if cursor is not None:
            cursor.close()

        if conn is not None and not isinstance(conn, dict):
            conn.close()






class updateSensorDeviceBody_1_0(BaseModel):
    siteId: int = None
    sensorDeviceId: str
    zoneId: int = 1
    sensorName: str = None
    updatedBy: int = None
    remarks: str = None


@app.put(
    "/sensors/updateSensorDevice_1_0",
    tags=["8. Update sensor device details"]
)
def updateSensorDevice(data: updateSensorDeviceBody_1_0):
    conn = None
    cursor = None

    try:
        conn = dbconn_dev_iot()

        if isinstance(conn, dict):
            return conn

        cursor = conn.cursor()

        timezone_name = None

        if data.siteId is not None:
            timezone_name = timezonebysite(data.siteId)

        local_timezone = pytz.timezone(
            timezone_name or "Asia/Kolkata"
        )

        updated_datetime = (
            datetime.now(timezone.utc)
            .astimezone(local_timezone)
            .strftime("%Y-%m-%d %H:%M:%S")
        )

        cursor.callproc(
            "updateSensorDevice",
            (
                data.siteId,
                data.sensorDeviceId,
                data.zoneId,
                data.sensorName,
                None,
                data.updatedBy,
                None,
                updated_datetime,
                data.remarks
            )
        )

        # Consume stored procedure result sets
        for result in cursor.stored_results():
            result.fetchall()

        conn.commit()

        return {
            "status": "Success",
            "statusCode": 200,
            "message": "Sensor devices updated successfully",
            "updatedDevice": data.sensorDeviceId
        }

    except Exception as e:
        if conn is not None:
            conn.rollback()

        return {
            "status": "Failed",
            "statusCode": 500,
            "message": (
                f"Error while updating sensorDevice Data "
                f"for {data.sensorDeviceId} and {data.siteId}: {str(e)}"
            )
        }

    finally:
        if cursor is not None:
            cursor.close()

        if conn is not None and not isinstance(conn, dict):
            conn.close()







class recordSensorData(BaseModel):
    sensorDeviceId: str
    tempValue: str = None
    lightValue: str = None
    batteryPercentage: int = None


@app.post(
    "/sensors/recordSensorData_1_0",
    tags=["9. Record sensor data"]
)
def insert_sensor_data(data: recordSensorData):
    conn = None
    cursor = None

    try:
        if not data.sensorDeviceId or len(data.sensorDeviceId) <= 4:
            return {
                "status": "Failed",
                "statusCode": 400,
                "message": "Invalid sensorDeviceId"
            }

        if data.tempValue is None and data.lightValue is None:
            return {
                "status": "Failed",
                "statusCode": 400,
                "message": "At least one sensor reading is required"
            }

        try:
            num = int(data.sensorDeviceId[4:])
        except ValueError:
            return {
                "status": "Failed",
                "statusCode": 400,
                "message": "Invalid sensorDeviceId format"
            }

        light_id = f"L{num}" if data.lightValue is not None else None
        temp_id = f"T{num}" if data.tempValue is not None else None

        current_utc_datetime = datetime.now(
            timezone.utc
        ).strftime("%Y-%m-%d %H:%M:%S")

        conn = dbconn_dev_iot()

        if isinstance(conn, dict):
            return conn

        cursor = conn.cursor()

        cursor.callproc(
            "recordSensorData",
            args=(
                data.sensorDeviceId,
                temp_id,
                light_id,
                data.tempValue,
                data.lightValue,
                data.batteryPercentage,
                current_utc_datetime
            )
        )

        # Consume stored procedure result sets
        for result in cursor.stored_results():
            result.fetchall()

        conn.commit()

        return {
            "status": "Success",
            "statusCode": 200,
            "message": "sensorData recorded successfully"
        }

    except Exception as e:
        if conn is not None:
            conn.rollback()

        return {
            "status": "Failed",
            "statusCode": 500,
            "message": f"Error while recording sensor data: {str(e)}"
        }

    finally:
        if cursor is not None:
            cursor.close()

        if conn is not None and not isinstance(conn, dict):
            conn.close()





@app.get(
    "/sensors/listSensorTypesForSiteId_1_0",
    tags=["10. List sensor types for site"]
)
def listSensorsForSiteId_1_0(siteId: int):
    conn = None
    cursor = None

    try:
        conn = dbconn_dev_iot()

        if isinstance(conn, dict):
            return conn

        cursor = conn.cursor()

        query = """
            SELECT DISTINCT
                mkv.key_id,
                mkv.value AS sensor_type_name,
                sdev.siteId
            FROM iot_server.sensor_data sd
            JOIN common.metadata_keyvalues mkv
                ON sd.sensorType = mkv.key_id
            JOIN common.metadata_types mt
                ON mkv.metadata_types_id = mt.id
            JOIN iot_server.sensor_devices sdev
                ON sd.sensorDeviceId = sdev.sensorDeviceId
            WHERE sdev.siteId = %s
              AND mt.type = %s
        """

        cursor.execute(query, (siteId, "Sensor_Type"))
        results = cursor.fetchall()

        sensors_types_list = []

        for sensor_type_id, sensor_type_name, result_site_id in results:
            sensors_types_list.append({
                "sensorTypeId": sensor_type_id,
                "sensorType": sensor_type_name
            })

        if not sensors_types_list:
            return {
                "status": "Success",
                "statusCode": 200,
                "message": "No data found"
            }

        return {
            "status": "Success",
            "statusCode": 200,
            "siteId": siteId,
            "sensorsTypesList": sensors_types_list
        }

    except Exception as e:
        return {
            "status": "Failed",
            "statusCode": 500,
            "message": f"Error while getting sensorTypes for {siteId}: {str(e)}"
        }

    finally:
        if cursor is not None:
            cursor.close()

        if conn is not None and not isinstance(conn, dict):
            conn.close()






@app.get(
    "/sensors/listSensorDataForSiteId_1_0",
    tags=["11. List sensor data for site"]
)
def listSensorDataForSiteId_1_0(
    siteId: int,
    zoneId: int = None,
    sensorDeviceId: str = None,
    sensortype: int = None
):
    conn = None
    cursor = None

    try:
        conn = dbconn_dev_iot()

        if isinstance(conn, dict):
            return conn

        cursor = conn.cursor()

        cursor.callproc(
            "listSensorData",
            (siteId, zoneId, sensorDeviceId, sensortype)
        )

        data_list = []

        for result in cursor.stored_results():
            data_list.extend(result.fetchall())

        if not data_list:
            return {
                "status": "Success",
                "statusCode": 200,
                "message": "No data found"
            }

        timezone_name = timezonebysite(siteId)
        local_timezone = pytz.timezone(
            timezone_name or "Asia/Kolkata"
        )

        sensor_data_list = []

        for data in data_list:
            sensor_id = data[0]
            sensor_value = data[1]
            received_time = data[2]

            if received_time is not None:
                if received_time.tzinfo is None:
                    received_time = received_time.replace(
                        tzinfo=timezone.utc
                    )

                received_time = received_time.astimezone(
                    local_timezone
                ).strftime("%Y-%m-%d %H:%M:%S")

            sensor_data_list.append({
                "sensorId": sensor_id,
                "sensorValue": sensor_value,
                "receivedTime": received_time
            })

        return {
            "status": "Success",
            "statusCode": 200,
            "siteId": siteId,
            "sensorDataList": sensor_data_list
        }

    except Exception as e:
        return {
            "status": "Failed",
            "statusCode": 500,
            "message": f"Error while getting sensor data: {str(e)}"
        }

    finally:
        if cursor is not None:
            cursor.close()

        if conn is not None and not isinstance(conn, dict):
            conn.close()






@app.get(
    "/sensors/sensorStatsForSiteId_1_0",
    tags=["12. List sensors stats for SiteId"]
)
def getGraphData_1_0(siteId: int, sensorDeviceId: str = None):
    conn = None
    cursor = None

    try:
        conn = dbconn_dev_iot()

        if isinstance(conn, dict):
            return conn

        cursor = conn.cursor()

        # Get site timezone with fallback
        time_zone = timezonebysite(siteId) or "Asia/Kolkata"
        local_tz = pytz.timezone(time_zone)

        # Last 24 hours in UTC
        start_time = datetime.now(timezone.utc) - timedelta(days=1)

        query = """
            SELECT
                sdata.sensorDeviceId,
                sdata.sensorId,
                sdata.value,
                sdata.receivedTime
            FROM iot_server.sensor_data sdata
            JOIN iot_server.sensor_devices sd
                ON sdata.sensorDeviceId = sd.sensorDeviceId
            WHERE sdata.sensorId LIKE 'T%'
              AND sd.siteId = %s
              AND sdata.receivedTime >= %s
        """

        params = [
            siteId,
            start_time.strftime("%Y-%m-%d %H:%M:%S")
        ]

        if sensorDeviceId:
            query += " AND sdata.sensorDeviceId = %s"
            params.append(sensorDeviceId)

        query += """
            ORDER BY
                sdata.sensorDeviceId,
                sdata.receivedTime ASC
        """

        cursor.execute(query, tuple(params))
        results = cursor.fetchall()

        hourly_data = {}

        for data in results:
            device_id = data[0]
            value = float(data[2])
            received_time_utc = data[3]

            if received_time_utc.tzinfo is None:
                received_time_utc = received_time_utc.replace(
                    tzinfo=timezone.utc
                )

            received_time_local = received_time_utc.astimezone(local_tz)

            hour = received_time_local.strftime(
                "%Y-%m-%d %H:00:00"
            )

            if device_id not in hourly_data:
                hourly_data[device_id] = {}

            if hour not in hourly_data[device_id]:
                hourly_data[device_id][hour] = {
                    "total": 0,
                    "count": 0
                }

            hourly_data[device_id][hour]["total"] += value
            hourly_data[device_id][hour]["count"] += 1

        # Generate the last 24 hourly timestamps
        current_time = datetime.now(timezone.utc).astimezone(local_tz)

        full_hours = [
            (current_time - timedelta(hours=i)).strftime(
                "%Y-%m-%d %H:00:00"
            )
            for i in range(24)
        ]

        averages = {}

        for device_id, device_data in hourly_data.items():
            averages[device_id] = {}

            for hour in full_hours:
                if hour in device_data:
                    total = device_data[hour]["total"]
                    count = device_data[hour]["count"]

                    avg_value = round(total / count, 2)
                else:
                    avg_value = 0

                averages[device_id][hour] = avg_value

        return {
            "status": "Success",
            "statusCode": 200,
            "averages": averages
        }

    except Exception as e:
        return {
            "status": "Failed",
            "statusCode": 500,
            "message": f"Error in getting sensors data: {str(e)}"
        }

    finally:
        if cursor is not None:
            cursor.close()

        if conn is not None and not isinstance(conn, dict):
            conn.close()




@app.post(
    "/sensors/unmapSensorDeviceFromSite_1_0",
    tags=["13. Unmap sensor device from site"]
)
def unmapSensorDevice_1_0(SensorDeviceId: str):
    conn = None
    cursor = None

    try:
        conn = dbconn_dev_iot()

        if isinstance(conn, dict):
            return conn

        cursor = conn.cursor()

        query = """
            UPDATE iot_server.sensor_devices
            SET
                siteId = NULL,
                zoneId = NULL,
                sensorName = NULL,
                active = 'F',
                battery_percentage = NULL,
                updatedTime = NOW()
            WHERE sensorDeviceId = %s
        """

        cursor.execute(query, (SensorDeviceId,))

        if cursor.rowcount == 0:
            return {
                "status": "Failed",
                "statusCode": 404,
                "message": "Sensor device not found"
            }

        conn.commit()

        return {
            "status": "Success",
            "statusCode": 200,
            "message": "Device unMaped successfully"
        }

    except Exception as e:
        if conn is not None:
            conn.rollback()

        return {
            "status": "Failed",
            "statusCode": 500,
            "message": f"Error in unMap sensorDevice: {str(e)}"
        }

    finally:
        if cursor is not None:
            cursor.close()

        if conn is not None and not isinstance(conn, dict):
            conn.close()





@app.get(
    "/sensors/listSensorDeviceDetails_1_0",
    tags=["14. List sensor device details"]
)
def listSensorDeviceDetails(
    userId: int,
    siteId: int = None,
    zoneId: int = None,
    sensorDeviceId: str = None
):
    conn = None
    cursor = None

    try:
        conn = dbconn_dev_iot()

        if isinstance(conn, dict):
            return conn

        cursor = conn.cursor()

        cursor.callproc(
            "GetSensorData",
            (userId, siteId, zoneId, sensorDeviceId)
        )

        results = []

        for result in cursor.stored_results():
            results.extend(result.fetchall())

        if not results:
            return {
                "status": "Failed",
                "statusCode": 404,
                "message": "No data found"
            }

        device_dict = {}

        utc_timezone = pytz.utc
        local_timezone = pytz.timezone("Asia/Kolkata")

        response_user_id = userId
        verification_id = None
        user_name = None

        for result in results:
            (
                result_user_id,
                result_verification_id,
                result_site_id,
                result_zone_id,
                zone_name,
                device_id,
                sensor_name,
                sensor_type_id,
                sensor_type,
                sensor_id,
                battery_percentage,
                status,
                sensor_value,
                created_by_name,
                received_time
            ) = result

            response_user_id = result_user_id
            verification_id = result_verification_id
            user_name = created_by_name

            if received_time is not None:
                if received_time.tzinfo is None:
                    received_time = utc_timezone.localize(
                        received_time
                    )

                local_time = received_time.astimezone(
                    local_timezone
                ).strftime("%Y-%m-%d %H:%M:%S")
            else:
                local_time = None

            if device_id not in device_dict:
                device_dict[device_id] = {
                    "siteId": result_site_id,
                    "zoneId": int(result_zone_id) if result_zone_id is not None else None,
                    "zoneName": zone_name,
                    "sensorDeviceId": device_id,
                    "sensorName": sensor_name,
                    "sensorTypeId": sensor_type_id,
                    "sensorsType": sensor_type,
                    "createdBy": created_by_name,
                    "battery_percentage": battery_percentage,
                    "status": status,
                    "latestTimeStamp": local_time,
                    "lightSensorId": None,
                    "lightStatus": None,
                    "tempSensorId": None,
                    "tempStatus": None
                }

            device = device_dict[device_id]

            if str(sensor_id).startswith("L"):
                device["lightSensorId"] = sensor_id
                device["lightStatus"] = (
                    1 if float(sensor_value) <= 1000 else 0
                )

            elif str(sensor_id).startswith("T"):
                device["tempSensorId"] = sensor_id
                device["tempStatus"] = float(sensor_value)

            # Keep the latest timestamp for each device
            if local_time is not None:
                existing_time = device["latestTimeStamp"]

                if existing_time is None or local_time > existing_time:
                    device["latestTimeStamp"] = local_time

        data = list(device_dict.values())
        data.sort(key=lambda x: x["sensorDeviceId"])

        return {
            "status": "Success",
            "statusCode": 200,
            "message": "Data Retrieved Successfully",
            "userId": response_user_id,
            "userVerificationId": verification_id,
            "userName": user_name,
            "data": data
        }

    except Exception as e:
        return {
            "status": "Failed",
            "statusCode": 500,
            "message": (
                f"Error while getting sensorsDevices data "
                f"for {siteId}: {str(e)}"
            )
        }

    finally:
        if cursor is not None:
            cursor.close()

        if conn is not None and not isinstance(conn, dict):
            conn.close()




if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=1234)