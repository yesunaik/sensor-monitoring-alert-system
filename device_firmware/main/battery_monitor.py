from machine import ADC, Pin

adc = ADC(Pin(36))
battery_status = 4
adc.atten(ADC.ATTN_11DB)

def read_voltage():
    adc_value = adc.read()
    voltage = adc_value / 4095 * 3.3 * 2
    Pin(36, Pin.IN)
    return voltage

def detect_power_source():
    voltage = read_voltage()
    if voltage > 2.5:
        return "USB"
    else :
        return "GPIO"

def calculate_battery_percentage():
    battery_store = 0
    battery = ADC(Pin(battery_status))
    battery.atten(ADC.ATTN_11DB)

    for i in range(10):
        battery_level = battery.read()
        battery_store += battery_level

    battery_indicator = battery_store / 10
    battery_percentage = ((battery_indicator - 1550) / 900) * 100
    if battery_percentage <= 0:
        battery_percentage = 0
    if battery_percentage >= 100:
        battery_percentage = 100
        
    Pin(battery_status, Pin.IN)
    return int(battery_percentage)

