"""
WiFiManager: Combined WiFi connection and Access Point configuration.
- Attempts to connect to WiFi using credentials from config.json
- If connection fails, starts an Access Point for manual configuration
"""

import network
import time
import socket
import json
import machine


class WiFiManager:
    """Manage WiFi connection with AP fallback for configuration."""

    def __init__(
        self, config_file="config.json", ap_ssid="ESP32_CONFIG", ap_password="Heslo123"
    ):
        """
        Initialize WiFiManager.

        Args:
            config_file: Path to JSON file with WiFi credentials (ssid, password)
            ap_ssid: SSID for Access Point
            ap_password: Password for Access Point
        """
        self.config_file = config_file
        self.ap_ssid = ap_ssid
        self.ap_password = ap_password
        self.sta_if = network.WLAN(network.STA_IF)
        self.ap_if = network.WLAN(network.AP_IF)

    def load_credentials(self):
        """Load WiFi credentials from JSON file."""
        try:
            with open(self.config_file, "r") as f:
                config = json.load(f)
                return config.get("ssid"), config.get("password")
        except OSError:
            print(f"Error: File {self.config_file} not found.")
            return None, None
        except json.JSONDecodeError:
            print(f"Error: {self.config_file} contains invalid JSON.")
            return None, None

    def save_credentials(self, ssid, password):
        """Save WiFi credentials to JSON file."""
        config = {"ssid": ssid, "password": password}
        try:
            with open(self.config_file, "w") as f:
                json.dump(config, f)
            print("Credentials saved.")
            return True
        except Exception as e:
            print(f"Error saving credentials: {e}")
            return False

    def connect_wifi(self):
        """Attempt to connect to WiFi using stored credentials."""
        ssid, password = self.load_credentials()

        if not ssid or not password:
            print("Cannot connect: Credentials are missing.")
            return False

        self.sta_if.active(True)

        if self.sta_if.isconnected():
            print(f'Already connected to "{ssid}"')
            print("Network config:", self.sta_if.ifconfig())
            return True

        print(f'Connecting to "{ssid}"...')
        self.sta_if.connect(ssid, password)

        # Wait for connection (max 10 seconds)
        max_wait = 10
        while max_wait > 0:
            if self.sta_if.isconnected():
                print("\nConnected!")
                print("Network config:", self.sta_if.ifconfig())
                return True
            max_wait -= 1
            print(".", end="")
            time.sleep(1)

        print("\nFailed to connect to WiFi.")
        self.sta_if.active(False)
        return False

    def _url_decode(self, s):
        """Decode URL-encoded string (%XX and + for space)."""
        s = s.replace("+", " ")
        i = 0
        while i < len(s):
            if s[i] == "%":
                try:
                    hex_val = s[i + 1 : i + 3]
                    char_code = int(hex_val, 16)
                    decoded_char = chr(char_code)
                    s = s[:i] + decoded_char + s[i + 3 :]
                except (IndexError, ValueError):
                    i += 1
                    continue
            i += 1
        return s

    def start_ap(self, display=None):
        """
        Start Access Point with web server for WiFi configuration.

        Args:
            display: Optional DisplayManager instance to show AP info on OLED
        """
        # Disable station mode
        self.sta_if.active(False)

        # Enable and configure AP
        self.ap_if.active(True)
        self.ap_if.ifconfig(
            ("192.168.4.1", "255.255.255.0", "192.168.4.1", "192.168.4.1")
        )
        self.ap_if.config(essid=self.ap_ssid, password=self.ap_password)

        print(f"Access Point started: {self.ap_ssid} (Password: {self.ap_password})")
        print(f"Visit: http://{self.ap_if.ifconfig()[0]}")

        # Display AP info on OLED if display manager provided
        if display:
            display.draw(
                ["Config Mode", f"SSID: {self.ap_ssid}", f"PWD: {self.ap_password}", ""]
            )

        html_form = """
        <!DOCTYPE html>
        <html>
        <head><title>WiFi Configuration</title></head>
        <body>
            <h2>WiFi Setup for ESP32</h2>
            <form action="/save" method="get">
                SSID: <input type="text" name="ssid"><br><br>
                Password: <input type="password" name="password"><br><br>
                <input type="submit" value="Save and Restart">
            </form>
        </body>
        </html>
        """

        # Start web server
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.bind(("", 80))
        s.listen(5)

        while True:
            try:
                conn, addr = s.accept()
                conn.settimeout(3.0)
                print(f"Connected from: {addr[0]}")

                request = conn.recv(1024).decode()

                # Process configuration form submission
                if "GET /save" in request:
                    # Extract SSID and password from URL
                    # Example: GET /save?ssid=MyWifi&password=MyPass HTTP/1.1
                    params = request.split(" ")[1].split("?")[1].split(" ")[0]

                    ssid = ""
                    password = ""

                    for param in params.split("&"):
                        key, value = param.split("=")
                        if key == "ssid":
                            ssid = self._url_decode(value)
                        elif key == "password":
                            password = self._url_decode(value)

                    # Save credentials and restart
                    if self.save_credentials(ssid, password):
                        response = "HTTP/1.1 200 OK\r\nContent-Type: text/html\r\n\r\n<h1>Configuration saved!</h1><p>Device is restarting...</p>"
                        conn.send(response.encode())
                        conn.close()
                        time.sleep(1)
                        machine.reset()
                    else:
                        response = "HTTP/1.1 500 Internal Server Error\r\n\r\n<h1>Error saving configuration.</h1>"
                        conn.send(response.encode())
                        conn.close()
                else:
                    # Send configuration form
                    response = (
                        "HTTP/1.1 200 OK\r\nContent-Type: text/html\r\n\r\n" + html_form
                    )
                    conn.send(response.encode())
                    conn.close()

            except OSError:
                pass
            except Exception as e:
                print(f"Error: {e}")

    def begin(self, display=None):
        """
        Main entry point: Try WiFi connection, fallback to AP if failed.

        Args:
            display: Optional DisplayManager instance to show status on OLED

        Returns:
            True if connected to WiFi, False if started AP (configuration mode)
        """
        print("WiFi Manager: Attempting to connect to WiFi...")

        if self.connect_wifi():
            print("WiFi connection successful!")
            return True
        else:
            print("WiFi connection failed. Starting Access Point for configuration...")
            self.start_ap(display)
            return False


# Example usage in main.py:
# from wifi_manager import WiFiManager
#
# wifi = WiFiManager()
# connected = wifi.begin()
#
# if connected:
#     print("Proceeding with normal operation...")
# else:
#     print("In configuration mode...")
