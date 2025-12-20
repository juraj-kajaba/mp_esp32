from wifi_manager import WiFiManager
from display_manager import DisplayManager
import time

# Initialize Display Manager (handles SPI and pin configuration)
display = DisplayManager()

# Initialize WiFi Manager and attempt connection
# Pass display manager so WiFi can show AP config on OLED if needed
wifi = WiFiManager()
connected = wifi.begin(display)

# Display WiFi status
if connected:
    display.draw(
        [
            "WiFi Connected",
            str(wifi.sta_if.ifconfig()[0]),
            "Ready for Motors",
            "B:75%  U:12.62V",
        ]
    )
else:
    display.draw(["Config Mode", "SSID: ESP32_CONFIG", "PWD: Heslo123", ""])

print("Display initialized and updated.")
