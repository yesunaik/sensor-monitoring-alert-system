import os
import time
import json
import socket
import network
import machine

def read_device_data():
    try:
        with open('data.txt', 'r') as f:
            data = json.load(f)
            return data.get("deviceName", ""), data.get("wifiSSID", ""), data.get("wifiPassword", "")
    except :
        return "", "", ""

def start_ap(ssid):
    ap = network.WLAN(network.AP_IF)
    ap.active(True)
    ap.config(essid=ssid, password="12345678")
    print(f"Access point started with SSID: {ssid}")
    return ap

def scan_wifi():
    sta = network.WLAN(network.STA_IF)
    sta.active(True)
    networks = sta.scan()
    return [ssid.decode() for ssid, *_ in networks if ssid]

def url_decode(s):
    s = s.replace('+', ' ')
    hex_chars = s.split('%')
    result = hex_chars[0]
    for part in hex_chars[1:]:
        if len(part) >= 2:
            result += chr(int(part[:2], 16)) + part[2:]
        else:
            result += '%' + part
    return result

def connect_wifi(ssid, password):
    sta = network.WLAN(network.STA_IF)
    sta.active(True)
    sta.connect(ssid, password)
    timeout = 5
    start_time = time.time()
    while not sta.isconnected() and time.time() - start_time < timeout:
        time.sleep(0.5)
    return sta.isconnected()

def web_page(show_form=True, device_name='', wifi_ssid='', wifi_password='', message='', wifi_list=[]):
    if show_form:
        wifi_options = ''
        for ssid in wifi_list:
            if ssid:
                wifi_options += f'<label><input type="radio" name="wifi_ssid" value="{ssid}"> {ssid}</label><br>'
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Wi-Fi Setup</title>
            <style>
                body {{ font-family: Arial, sans-serif; background-color: #f4f4f4; text-align: center; padding: 20px; }}
                h1 {{ color: #333; }}
                form {{ background: #fff; padding: 20px; border-radius: 5px; box-shadow: 0 0 10px rgba(0, 0, 0, 0.1); margin: 0 auto; width: 400px; }}
                .form-group {{ margin: 10px 0; }}
                .form-group input[type="text"] {{ width: 100%; padding: 5px; border: 1px solid #ddd; border-radius: 4px; }}
                input[type="submit"] {{ background-color: #4CAF50; color: white; border: none; padding: 10px; border-radius: 4px; cursor: pointer; width: 100%; }}
                input[type="submit"]:hover {{ background-color: #45a049; }}
                .error {{ color: red; }}
            </style>
        </head>
        <body>
            <h1>Wi-Fi Setup</h1>
            <form action="/" method="POST">"""

        if device_name == "":
            html += """<div class="form-group">
                            <label for="device_name">Device Name:</label>
                            <input type="text" id="device_name" name="device_name" value="" required>
                       </div>"""
        html += f"""
            <div class="form-group">
                <label for="wifi_ssid">Wi-Fi SSID:</label>
                <div>{wifi_options}</div>
            </div>
            <div class="form-group">
                <label for="wifi_password">Wi-Fi Password:</label>
                <input type="text" id="wifi_password" name="wifi_password" value="" >
            </div>
            <input type="submit" value="Submit">
            <div class="error">{message}</div>
            </form>
        </body>
        </html>"""
    else:
        html = """	<!DOCTYPE html>
                    <html>
                    <head><title>Success</title></head>
                    <body><h1>Thank you!</h1><p>Details updated. Rebooting...</p></body></html>"""
    return html  

def save_details(device_name, wifi_ssid="", wifi_password=""):
    data = {"deviceName": device_name}
    if wifi_ssid:
        data["wifiSSID"] = wifi_ssid
    if wifi_password:
        data["wifiPassword"] = wifi_password
    with open('data.txt', 'w') as f:
        json.dump(data, f)

def stop_ap():
    ap = network.WLAN(network.AP_IF)
    ap.active(False)       

def disconnect_wifi():
    wlan = network.WLAN(network.STA_IF)
    if wlan.isconnected():
        print('disconnecting from network...')
        wlan.disconnect()
        print('disconnected')

def get_request_value(request, key):
    if f'{key}=' in request:
        return url_decode(request.split(f'{key}=')[1].split('&')[0])
    return ""

def handle_connection(device_name):
    addr = socket.getaddrinfo('0.0.0.0', 80)[0][-1]
    s = socket.socket()
    s.bind(addr)
    s.listen(1)
    print('Listening on', addr)
    
    try :
        while True:
            conn, addr = s.accept()
            print('Connection from', addr)
            request = conn.recv(1024).decode()

            show_form = True
            message = ''
            wifi_list = scan_wifi()
            
            if 'POST' in request:
                device_name = get_request_value(request, 'device_name') or device_name
                wifi_ssid = get_request_value(request, 'wifi_ssid')
                wifi_password = get_request_value(request, 'wifi_password')

                if device_name and wifi_ssid and wifi_password:
                    if connect_wifi(wifi_ssid, wifi_password):
                        print("Connected to Wi-Fi")
                        save_details(device_name, wifi_ssid, wifi_password)
                        show_form = False
                        response = web_page(show_form)
                        conn.send('HTTP/1.1 200 OK\nContent-Type: text/html\nConnection: close\n\n')
                        conn.sendall(response.encode())
                        conn.close()
                        print("All details saved, rebooting...")
                        time.sleep(3)
                        stop_ap()
                        disconnect_wifi()
                        time.sleep(1)
                        machine.reset()
                    else:
                        message = "Invalid Wi-Fi SSID or password. Please try again."
                        print(message)
                        
                elif device_name and not wifi_ssid:
                    save_details(device_name)
                    show_form = False
                    response = web_page(show_form)
                    conn.send('HTTP/1.1 200 OK\nContent-Type: text/html\nConnection: close\n\n')
                    conn.sendall(response.encode())
                    conn.close()
                    print("Device name saved, rebooting...")
                    time.sleep(3)
                    stop_ap()
                    time.sleep(1)
                    machine.reset()
                    
                elif wifi_ssid and wifi_password:
                    if connect_wifi(wifi_ssid, wifi_password):
                        print("Connected to Wi-Fi")
                        save_details(device_name, wifi_ssid, wifi_password)
                        show_form = False
                        response = web_page(show_form)
                        conn.send('HTTP/1.1 200 OK\nContent-Type: text/html\nConnection: close\n\n')
                        conn.sendall(response.encode())
                        conn.close()
                        print("Wi-Fi details saved, rebooting...")
                        time.sleep(3)
                        stop_ap()
                        disconnect_wifi()
                        time.sleep(1)
                        machine.reset()
                    else:
                        message = "Invalid Wi-Fi SSID or password. Please try again."
                        print(message)
                
            if show_form:
                response = web_page(show_form, device_name, '', '', message, wifi_list)
                conn.send('HTTP/1.1 200 OK\nContent-Type: text/html\nConnection: close\n\n')
                conn.sendall(response.encode())
                conn.close()
    finally:
        s.close()    
            
device_name, wifi_ssid, wifi_password = read_device_data()

if device_name == "":
    ap = start_ap("IVIS IOT Device")
else:
    ap = start_ap(device_name)

handle_connection(device_name)


