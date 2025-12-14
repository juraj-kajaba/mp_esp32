import network
import time
import json

def load_credentials(filename="config.json"):
    """Load credentials from JSON."""
    try:
        with open(filename, 'r') as f:
            config = json.load(f)
            return config.get("ssid"), config.get("password")
    except OSError:
        print(f"Error: File {filename} not found or other problem with reading the file.")
        return None, None
    except json.JSONDecodeError:
        print(f"Error: File {filename} contains unknown format JSON.")
        return None, None

def connect():
    """Connect ESP32 to Wi-Fi network."""
    ssid, password = load_credentials()

    if not ssid or not password:
        print("Cannot connect: Credentials are missing.")
        return False

    # STA (Station) mode
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)

    if not wlan.isconnected():
        print(f'Connecting to network "{ssid}"...')
        wlan.connect(ssid, password)
        
        # Wait for connection
        max_wait = 10
        while max_wait > 0:
            if wlan.isconnected():
                break
            max_wait -= 1
            print('.', end='')
            time.sleep(1)

        if wlan.isconnected():
            print('\Connected!')
            print('Network configuration:', wlan.ifconfig())
            return True
        else:
            print('\nFailed to connect to network.')
            # Turn off IF in order to save power
            wlan.active(False) 
            return False
    else:
        print('Already connected', wlan.ifconfig())
        return True


if __name__ == "__main__":
    if connect():
        # Place for main code
        pass
    else:
        # Access Point configuration
        pass