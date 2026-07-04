"""
config.py — settings for the weather station.

WiFi credentials are loaded from a local ".env" file (never hardcoded, never
committed) so they can't leak onto GitHub. Everything else has a sane
default and can optionally be overridden the same way.

If you're new to this: copy .env.example to .env and put your real WiFi
name/password in there.
"""


def _load_dotenv(path=".env"):
    """Read simple KEY=VALUE lines from a text file. No file? Return {}."""
    values = {}
    try:
        with open(path) as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                key, _, value = line.partition("=")
                values[key.strip()] = value.strip().strip('"').strip("'")
    except OSError:
        pass
    return values


_env = _load_dotenv()


def getenv(key, default=None):
    return _env.get(key, default)


# ----- WiFi (required — comes from .env, not hardcoded) -----
WIFI_SSID = getenv("WIFI_SSID")
WIFI_PASSWORD = getenv("WIFI_PASSWORD")

if not WIFI_SSID or not WIFI_PASSWORD:
    raise RuntimeError(
        "Missing WIFI_SSID / WIFI_PASSWORD.\n"
        "Copy .env.example to .env and fill in your WiFi credentials."
    )

# ----- Hardware pins (edit if you wired it differently) -----
SDA_PIN = int(getenv("SDA_PIN", 22))
SCL_PIN = int(getenv("SCL_PIN", 21))
DHT_PIN = int(getenv("DHT_PIN", 4))
I2C_ADDR = int(getenv("I2C_ADDR", "0x27"), 0)
LCD_COLS = int(getenv("LCD_COLS", 16))
LCD_ROWS = int(getenv("LCD_ROWS", 2))

# ----- App settings -----
LOCATION = getenv("LOCATION", "Yerevan")
CSV_FILENAME = getenv("CSV_FILENAME", "sensor_data.csv")
SAVE_INTERVAL = int(getenv("SAVE_INTERVAL", 60))   # seconds between CSV writes
WEB_SERVER_PORT = int(getenv("WEB_SERVER_PORT", 80))
