"""wifi.py — connects the board to WiFi in station mode."""

import time
import network


def connect(ssid, password, timeout=30):
    """Connect to WiFi. Returns the assigned IP string, or None on failure."""
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)

    if not wlan.isconnected():
        print("Connecting to WiFi:", ssid)
        wlan.connect(ssid, password)

        while not wlan.isconnected() and timeout > 0:
            time.sleep(1)
            timeout -= 1
            print(".", end="")
        print()

    if wlan.isconnected():
        ip = wlan.ifconfig()[0]
        print("WiFi connected. IP:", ip)
        return ip

    print("WiFi connection failed.")
    return None
