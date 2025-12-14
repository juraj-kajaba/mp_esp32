import network
import time
import socket
import json

# Setup AP
AP_SSID = "ESP32_CONFIG"
AP_PASSWORD = "Heslo123" # Some password must be defined

CONFIG_FILE = "config.json"

def url_decode(s):
    """
    Decoding URL string.
    Replace + for apece and %XX coding.
    """
    s = s.replace('+', ' ') 
    
    i = 0
    while i < len(s):
        if s[i] == '%':
            try:
                hex_val = s[i+1:i+3] 
                char_code = int(hex_val, 16) 
                decoded_char = chr(char_code)
                s = s[:i] + decoded_char + s[i+3:]
            except (IndexError, ValueError):
                # Skip and try to decode next
                i += 1 
                continue
        i += 1
    return s

def save_credentials(ssid, password):
    """Store credentials into config file"""
    config = {"ssid": ssid, "password": password}
    try:
        with open(CONFIG_FILE, 'w') as f:
            json.dump(config, f)
        print("Credentials saved.")
        return True
    except Exception as e:
        print(f"Problem during file saving: {e}")
        return False

def start_ap():
    """Initialize ESP32 as Access Point and start simple web server."""
    #Switch off Station IF and start config AP
    sta_if = network.WLAN(network.STA_IF)
    sta_if.active(False)
    
    # 1. AP configuration
    ap = network.WLAN(network.AP_IF)
    ap.active(True)
    # IP address for AP - 192.168.4.1
    ap.ifconfig(('192.168.4.1', '255.255.255.0', '192.168.4.1', '192.168.4.1')) 
    ap.config(essid=AP_SSID, password=AP_PASSWORD)
    
    print(f"AP startes. Connect to network: {AP_SSID} (Heslo: {AP_PASSWORD})")
    print(f"Visit: http://{ap.ifconfig()[0]}")

    # 2. Spustenie web servera (na porte 80)
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.bind(('', 80))
    s.listen(5)    

    html_form = """
    <!DOCTYPE html>
    <html>
    <head><title>WiFi configuration</title></head>
    <body>
        <h2>WiFi Setup for ESP32</h2>
        <form action="/save" method="get">
            SSID: <input type="text" name="ssid"><br><br>
            Heslo: <input type="password" name="password"><br><br>
            <input type="submit" value="Save and Restart">
        </form>
    </body>
    </html>
    """

    while True:
        try:       
            conn, addr = s.accept()
            conn.settimeout(3.0) # Timeout setup
            print(f'Connected from: {addr[0]}')    
            
            request = conn.recv(1024).decode()
            
            # HTTP formular processing
            if "GET /save" in request:
                # Extraction of SSID and password from URL
                # Example: GET /save?ssid=MyWifi&password=MyPass HTTP/1.1
                
                params = request.split(' ')[1].split('?')[1].split(' ')[0]
                
                ssid = ""
                password = ""
                
                for param in params.split('&'):
                    key, value = param.split('=')
                    if key == "ssid":
                        ssid = url_decode(value)
                    elif key == "password":
                        password = url_decode(value)
                
                # Remove URL coding (ie. %20 -> space)
                ssid = ssid.replace('%20', ' ')
                password = password.replace('%20', ' ')
                
                # Save and response
                if save_credentials(ssid, password):
                    response = "HTTP/1.1 200 OK\r\nContent-Type: text/html\r\n\r\n<h1>Configuration successful!</h1><p>Device is restarting.</p>"
                    conn.send(response.encode())
                    conn.close()
                    # Restart device
                    import machine
                    machine.reset() 
                else:
                    response = "HTTP/1.1 500 Internal Server Error\r\n\r\n<h1>Error during configuration saving.</h1>"
                    conn.send(response.encode())
                    conn.close()

            else:
                response = "HTTP/1.1 200 OK\r\nContent-Type: text/html\r\n\r\n" + html_form
                conn.send(response.encode())
                conn.close()
                
        except OSError as e:
            pass
        except Exception as e:
            print(f"Unexpected error: {e}")
            

