import ujson
import battery_monitor as battery

source = battery.detect_power_source()
print(f"Power source: {source}")

if source == 'USB':
    try:
        file_path = "data.txt"
        with open(file_path, 'r') as file:
            content = file.read()
        data = ujson.loads(content)
        data["hourlyInsrter"] = "0"
        with open(file_path, 'w') as file:
            file.write(ujson.dumps(data)) 
        print("Updated file content successfully.")
    except OSError:
        print(f"{file_path} does not exist.")
        
    print("Power source is USB. Running 'initial'...")
    import initialization

else:
    print("Power source is not USB. Running 'readings'...")
    import sensor_readings
