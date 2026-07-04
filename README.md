# ESP32 Weather Station (MicroPython)

A small, ready-to-run MicroPython project for the ESP32: it reads
temperature/humidity from a DHT11 sensor, shows live readings on a 16x2 I2C
LCD, logs data to a CSV file on the device, and serves a live web dashboard
plus a JSON endpoint over WiFi.

It's a good example project on its own, but the real reason you might want
it: **it works as a tiny real-world IoT API.** Point any app, script, or
mobile client at `http://<device-ip>/latest` and you have a live sensor
feed to build and test against — no cloud account, no mock server, just a
$5 board on your desk.

## Features

- Temperature/humidity readings with a simple comfort classifier
  (`COMFORT`, `HOT`, `COLD`, `WET`, `DRY`, `NORMAL`)
- 16x2 I2C LCD that rotates between readings, status, and IP address
- CSV logging on a configurable interval
- Web server:
  - `/` — live HTML dashboard (auto-refreshes every 10s)
  - `/data` — download the CSV log
  - `/latest` — latest reading as JSON — **use this to test your own apps/devices**
- WiFi credentials kept out of source control via a `.env` file
- Everything needed is included — no external libraries to hunt down

## Project structure

```
esp32-weather-station/
├── main.py          # Entry point — sensor loop, CSV logging, LCD updates
├── config.py         # Loads .env + all settings in one place
├── wifi.py           # WiFi connect helper
├── web_server.py      # Threaded HTTP server + HTML dashboard
├── lcd_i2c.py         # Self-contained I2C LCD driver (no download needed)
├── .env.example       # Template for secrets — copy to .env
├── .gitignore         # Keeps .env and generated CSV out of git
└── README.md
```

Five small `.py` files, each with one job. That's it — no extra folders,
no external drivers to install, no build step.

## Hardware wiring (defaults — all configurable via `.env`)

| Component     | ESP32 Pin |
|----------------|-----------|
| DHT11 data      | GPIO 4    |
| I2C LCD SDA     | GPIO 22   |
| I2C LCD SCL     | GPIO 21   |
| I2C LCD address | `0x27`    |

The LCD driver (`lcd_i2c.py`) works with any standard HD44780 16x2 or 20x4
character LCD on the common PCF8574 I2C backpack — the blue "IIC/I2C
LCD1602" boards sold everywhere. No separate library needed.

## Setup with Thonny

1. **Flash MicroPython** on your ESP32 if you haven't already — see
   [micropython.org/download/ESP32_GENERIC](https://micropython.org/download/ESP32_GENERIC/).
   Thonny can also do this for you: `Run > Configure interpreter... >
   Install or update firmware`.

2. **Open this project folder in Thonny** (`File > Open...`).

3. **Create your `.env`:**
   ```bash
   cp .env.example .env
   ```
   Edit `.env` and set your real `WIFI_SSID` and `WIFI_PASSWORD`.

4. **Connect your ESP32** via USB, and select it as the interpreter:
   `Run > Select interpreter... > MicroPython (ESP32)`, then pick the
   right port.

5. **Upload every file to the device.** For each of `main.py`, `config.py`,
   `wifi.py`, `web_server.py`, `lcd_i2c.py`, and `.env`:
   - Open the file in Thonny
   - `File > Save copy...`
   - Choose **MicroPython device**
   - Save it with the *same filename*, at the device's root (`/`)

6. **Reset the board** (press the physical reset button, or
   `Run > Stop/Restart backend`). MicroPython runs `main.py` automatically
   on every power-up. Watch Thonny's Shell panel for the assigned IP
   address.

That's the whole process — no `mpremote`, no command-line tools required,
though those work too if you prefer them.

## Using it

- `http://<device-ip>/` — live dashboard in your browser
- `http://<device-ip>/data` — downloads the CSV log
- `http://<device-ip>/latest` — latest reading as JSON, e.g.:
  ```json
  {"temperature":24,"humidity":51,"status":"COMFORT","location":"Yerevan","timestamp":"2026-05-04 12:03:10"}
  ```
  Use this endpoint from a mobile app, a test script, Postman, or another
  device on the same network while you're building or testing something
  that needs a live sensor feed.

## Configuration reference

Set any of these in `.env` (see `.env.example`); anything omitted falls
back to the default shown:

| Variable          | Default           | Description                     |
|--------------------|-------------------|-----------------------------------|
| `WIFI_SSID`         | *(required)*       | WiFi network name                |
| `WIFI_PASSWORD`     | *(required)*       | WiFi password                    |
| `LOCATION`          | `Yerevan`           | Label shown on dashboard/CSV     |
| `CSV_FILENAME`      | `sensor_data.csv`  | Log file name on device          |
| `SAVE_INTERVAL`     | `60`               | Seconds between CSV writes       |
| `WEB_SERVER_PORT`   | `80`               | HTTP server port                 |
| `SDA_PIN` / `SCL_PIN` | `22` / `21`      | I2C pins for the LCD              |
| `DHT_PIN`           | `4`                | DHT11 data pin                   |
| `I2C_ADDR`          | `0x27`             | I2C address of the LCD backpack  |
| `LCD_COLS` / `LCD_ROWS` | `16` / `2`      | LCD dimensions                    |

## Sharing this on GitHub without leaking your WiFi password

`.env` is already listed in `.gitignore`, so it won't be committed — but
it's worth double-checking before your first push:

```bash
# 1. Make sure your real secrets are only in .env, never in config.py
cp .env.example .env      # if you haven't already
# edit .env with your real WiFi credentials

# 2. Initialize git and check what WILL be committed
git init
git status
# .env.example should be listed. .env must NOT appear anywhere here.

# 3. Double check .gitignore is actually catching it
git check-ignore -v .env
# should print a line pointing at .gitignore — if it prints nothing, stop and fix .gitignore first

# 4. Stage, commit, and push
git add .
git status                # one more look — confirm .env is still absent
git commit -m "Initial commit: ESP32 weather station"
git branch -M main
git remote add origin https://github.com/<your-username>/esp32-weather-station.git
git push -u origin main
```

**If you ever accidentally commit `.env`:** deleting it in a new commit is
not enough — the password stays in git history. Rotate your WiFi password
and remove the file from history with `git filter-repo` (or the BFG
Repo-Cleaner) before pushing anywhere public.

## Notes

- The onboard RTC has no battery backup, so the clock resets on every power
  cycle. `main.py` seeds it with a placeholder date so timestamps stay
  well-formed even without an NTP sync — for accurate real time, sync via
  NTP once WiFi is connected, or add a battery-backed RTC module (e.g.
  DS3231).
- The web server runs on its own thread (`_thread`), so the dashboard stays
  responsive while the main loop keeps reading and logging.

## License

MIT — see `LICENSE`.
