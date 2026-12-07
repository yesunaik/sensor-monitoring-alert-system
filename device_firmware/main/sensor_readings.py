import dht
import time
import json
import network
import machine
import urequests
import battery_monitor as btr
from machine import Pin, ADC

def connect_wifi(ssid, password):
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    wlan.connect(ssid, password)
    max_attempts = 10
    attempt = 0
    while not wlan.isconnected() and attempt < max_attempts:
        attempt += 1
        time.sleep(1)
        print(f"Attempt {attempt}: Connecting to Wi-Fi...")
    if wlan.isconnected():
        print("Connected to Wi-Fi")
        print("IP Address:", wlan.ifconfig()[0])
        return True
    else:
        print("Failed to connect to Wi-Fi")
        return False

def disconnect_wifi():
    wlan = network.WLAN(network.STA_IF)
    if wlan.isconnected():
        print('disconnecting from network...')
        wlan.disconnect()
        wlan.active(False)
        print('disconnected')

ldr_pin = 13      
dht22_pin = 18
blue_led = machine.Pin(9, machine.Pin.OUT)
power_pin = machine.Pin(32, machine.Pin.OUT)
print("assigned pins")
        
try:
    filePath = 'data.txt'

    with open(filePath,'r') as file:
        loaded_dict = json.load(file)
        deviceName = loaded_dict['deviceName']
        wifiSSID = loaded_dict['wifiSSID']
        wifiPassword =  loaded_dict['wifiPassword']
        lightStatus = int(loaded_dict.get('lightStatus', 0))
        hourlyInsrter = int(loaded_dict.get('hourlyInsrter', 0))
        previousTemperature = round(float(loaded_dict.get('previousTemperature', 0)),2)
        
        print(deviceName, wifiSSID, wifiPassword, lightStatus,hourlyInsrter,previousTemperature)

    power_pin.on()
    time.sleep(0.5)
    print("power on")

    blue_led.on()
    print("blue led on")

    light = machine.ADC(machine.Pin(ldr_pin))
    light.atten(machine.ADC.ATTN_11DB)
    ldrValue = light.read()
    print(ldrValue)

    dht_values = dht.DHT22(machine.Pin(dht22_pin))
    time.sleep(1)
    dht_values.measure()
    temperature = dht_values.temperature()
    humidity = dht_values.humidity()
    print(temperature)

    batteryPercentage = btr.calculate_battery_percentage()
    print(batteryPercentage)

    off = lightStatus < 2000 <= ldrValue
    on = lightStatus > 2000 >= ldrValue
    print(lightStatus,ldrValue)

    hourly  = hourlyInsrter in [0, 6]
    print("hourly :",hourlyInsrter)

    temp = float(temperature)
    tempComparition = abs(previousTemperature - temp) >= 1
    print("temperatureComparsion :",previousTemperature,temp)

    print(off,on,hourly,tempComparition)

    if off or on or hourly or tempComparition :
        print("condition satisfied")
        if connect_wifi(wifiSSID, wifiPassword):
            try:
                api_url = 'http://usstaging.ivisecurity.com:947/sensors/recordSensorData_1_0'
                token = 'YOUR_HARDCODED_TOKEN'
                
                headers = {
                    'Authorization': 'Bearer ' + token,
                    'Content-Type': 'application/json'
                }
                json_data = {
                                "sesnorDeviceId" : deviceName,
                                "tempValue" : str(temperature),
                                "lightValue" : str(ldrValue),
                                "batteryPercentage" : int(batteryPercentage)
                            }
                print(json_data)
                response = urequests.post(api_url, json=json_data, headers=headers)
                if response.status_code == 200:
                    print(response.json())
                else:
                    print(response.text)

                loaded_dict['lightStatus'] = str(ldrValue)
                loaded_dict['previousTemperature'] = str(temperature)
                loaded_dict['hourlyInsrter'] = str(1)
                print("ldrValue:",ldrValue,"temperature:",temperature,"hourlyInsrter:",1)

            except Exception as e:
                print(f"Failed to send data to API: {e}")
            finally:
                response.close()
                disconnect_wifi()
                print("Disconnected from network")
    else :
        if hourlyInsrter == 6:
            hourlyInsrter = 0
        hourlyInsrter += 1
        loaded_dict['hourlyInsrter'] = str(hourlyInsrter)
        print("hourlyInsrter:",hourlyInsrter)

    with open(filePath, 'w') as file:
        json.dump(loaded_dict,file)
        print("saved items")

finally:
    blue_led.off()
    power_pin.off()
    print("blueled and power off")
    machine.deepsleep(600000)