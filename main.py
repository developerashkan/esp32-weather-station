"""
main.py — ESP32 Weather Station

Reads a DHT11 sensor, shows readings on a 16x2 I2C LCD, logs to a CSV file,
and serves a live web dashboard + JSON/CSV endpoints over WiFi.

Works directly from Thonny: open every .py file in this folder, use
"File > Save copy... > MicroPython device" to copy each one onto the board,
then press the board's reset button. MicroPython runs main.py automatically
on every power-up.
"""

import os
import time
import dht
from machine import Pin, SoftI2C, RTC

import config
import wifi
import web_server
from lcd_i2c import LCD

# ===== Hardware setup =====
i2c = SoftI2C(sda=Pin(config.SDA_PIN), scl=Pin(config.SCL_PIN), freq=100000)
lcd = LCD(i2c, addr=config.I2C_ADDR, cols=config.LCD_COLS, rows=config.LCD_ROWS)
lcd.begin()

sensor = dht.DHT11(Pin(config.DHT_PIN))
rtc = RTC()

# ===== Shared state — the web server thread reads these =====
temp = 0
hum = 0
status = "NORMAL"
last_reading_time = "N/A"


# ===== LCD helpers =====
def _center(text):
    text = str(text)
    if len(text) >= config.LCD_COLS:
        return text[: config.LCD_COLS]
    pad = (config.LCD_COLS - len(text)) // 2
    return " " * pad + text


def show_line(text):
    lcd.clear()
    lcd.set_cursor(0, 0)
    lcd.print(_center(text))


def show_two_lines(line1, line2):
    lcd.clear()
    lcd.set_cursor(0, 0)
    lcd.print(_center(line1))
    lcd.set_cursor(0, 1)
    lcd.print(_center(line2))


# ===== RTC helpers =====
def timestamp():
    y, mo, d, _wd, h, mi, s, _us = rtc.datetime()
    return "{:04d}-{:02d}-{:02d} {:02d}:{:02d}:{:02d}".format(y, mo, d, h, mi, s)


def date_str():
    y, mo, d, *_ = rtc.datetime()
    return "{:04d}-{:02d}-{:02d}".format(y, mo, d)


def time_str():
    _y, _mo, _d, _wd, h, mi, s, _us = rtc.datetime()
    return "{:02d}:{:02d}:{:02d}".format(h, mi, s)


def set_clock_if_unset():
    """The onboard RTC has no battery, so it resets on every power cycle.
    Seed it with a placeholder date so timestamps stay well-formed."""
    if rtc.datetime()[0] < 2026:
        rtc.datetime((2026, 5, 4, 0, 12, 2, 0, 0))


# ===== Sensor =====
def classify(t, h):
    if 20 <= t <= 25 and 40 <= h <= 60:
        return "COMFORT"
    if t > 28:
        return "HOT"
    if t < 18:
        return "COLD"
    if h > 70:
        return "WET"
    if h < 35:
        return "DRY"
    return "NORMAL"


def read_sensor():
    global temp, hum, status, last_reading_time
    try:
        sensor.measure()
        temp = sensor.temperature()
        hum = sensor.humidity()
        status = classify(temp, hum)
        last_reading_time = timestamp()
        return True
    except Exception as e:
        print("Sensor error:", e)
        return False


# ===== CSV storage =====
def init_csv():
    try:
        os.stat(config.CSV_FILENAME)
    except OSError:
        with open(config.CSV_FILENAME, "w") as f:
            f.write("Date,Time,DateTime,Temperature_C,Humidity_%,Status,Location\n")


def save_csv():
    try:
        with open(config.CSV_FILENAME, "a") as f:
            f.write("{},{},{},{},{},{},{}\n".format(
                date_str(), time_str(), timestamp(), temp, hum, status, config.LOCATION))
        return True
    except Exception as e:
        print("Error saving CSV:", e)
        return False


def read_csv():
    try:
        with open(config.CSV_FILENAME) as f:
            return f.read()
    except OSError:
        return "No data available"


def get_state():
    """Used by web_server.py to read the latest reading."""
    return temp, hum, status, last_reading_time


# ===== Main program =====
def main():
    print("Starting weather station...")
    show_line("Starting...")
    time.sleep(1)

    init_csv()
    set_clock_if_unset()

    show_line("WiFi Connect...")
    ip = wifi.connect(config.WIFI_SSID, config.WIFI_PASSWORD)

    if not ip:
        show_line("No WiFi!")
        print("Cannot start web server without WiFi.")
        while True:
            time.sleep(1)

    show_two_lines("IP Address:", ip)
    time.sleep(2)

    web_server.start(get_state, read_csv, config.LOCATION, port=config.WEB_SERVER_PORT)

    print("=" * 40)
    print("Ready! Dashboard:  http://{}/".format(ip))
    print("        CSV data:  http://{}/data".format(ip))
    print("        JSON:      http://{}/latest".format(ip))
    print("=" * 40)

    show_two_lines("Server ready", ip)
    time.sleep(2)

    last_save = time.time() - config.SAVE_INTERVAL
    last_display = time.time()
    read_sensor()

    while True:
        if read_sensor():
            now = time.time()

            if now - last_save >= config.SAVE_INTERVAL:
                if save_csv():
                    last_save = now

            if now - last_display >= 3:
                show_two_lines("Temp: {}C".format(temp), "Hum: {}%".format(hum))
                time.sleep(2)
                show_two_lines("Status:", status)
                time.sleep(2)
                show_two_lines("IP:", ip)
                time.sleep(2)
                last_display = now

        time.sleep(0.1)


if __name__ == "__main__":
    main()
