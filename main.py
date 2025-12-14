import wifi_connect 
import config_ap 

#Try to connect to wifi
if not wifi_connect.connect():
    print("Connection failed. Starting configuration AP.")
    
    config_ap.start_ap()

print("Connected to WiFi...")
