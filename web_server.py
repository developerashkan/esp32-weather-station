"""
web_server.py — small threaded HTTP server for the weather station.

Routes:
    GET /        -> live HTML dashboard
    GET /data    -> download the CSV log
    GET /latest  -> latest reading as JSON (handy for testing other apps/devices)
"""

import socket
import _thread


def render_page(location, temp, hum, status, timestamp):
    return f"""<!DOCTYPE html>
<html>
<head>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <meta http-equiv="refresh" content="10">
    <title>ESP32 Weather Station - {location}</title>
    <style>
        body {{
            font-family: Arial, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            margin: 0;
            padding: 20px;
            min-height: 100vh;
        }}
        .container {{ max-width: 600px; margin: 0 auto; }}
        .header {{
            background: white;
            padding: 20px;
            border-radius: 15px;
            text-align: center;
            margin-bottom: 20px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }}
        .header h1 {{ margin: 0; color: #333; font-size: 28px; }}
        .header p {{ color: #666; margin: 5px 0 0 0; }}
        .card {{
            background: white;
            padding: 25px;
            border-radius: 15px;
            margin-bottom: 20px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }}
        .reading-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 15px; }}
        .reading-box {{
            background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
            padding: 20px;
            border-radius: 10px;
            text-align: center;
        }}
        .reading-value {{ font-size: 48px; font-weight: bold; color: #333; margin: 10px 0; }}
        .reading-label {{ font-size: 16px; color: #666; text-transform: uppercase; letter-spacing: 1px; }}
        .status-box {{ text-align: center; padding: 20px; border-radius: 10px; margin-top: 15px; }}
        .status-COMFORT {{ background: #4CAF50; color: white; }}
        .status-HOT {{ background: #ff4444; color: white; }}
        .status-COLD {{ background: #2196F3; color: white; }}
        .status-WET {{ background: #9C27B0; color: white; }}
        .status-DRY {{ background: #FF9800; color: white; }}
        .status-NORMAL {{ background: #607D8B; color: white; }}
        .button {{
            display: inline-block;
            padding: 15px 30px;
            background: #4CAF50;
            color: white;
            text-decoration: none;
            border-radius: 10px;
            font-size: 18px;
            margin: 10px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }}
        .button-container {{ text-align: center; margin-top: 20px; }}
        .info {{ display: flex; justify-content: space-between; margin-top: 15px; color: #666; font-size: 14px; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>Weather Station</h1>
            <p>{location}</p>
        </div>

        <div class="card">
            <div class="reading-grid">
                <div class="reading-box">
                    <div class="reading-label">Temperature</div>
                    <div class="reading-value">{temp}C</div>
                </div>
                <div class="reading-box">
                    <div class="reading-label">Humidity</div>
                    <div class="reading-value">{hum}%</div>
                </div>
            </div>

            <div class="status-box status-{status}">
                <div style="font-size: 24px; font-weight: bold;">{status}</div>
            </div>

            <div class="info">
                <span>Last Reading: {timestamp}</span>
                <span>Updates every 10s</span>
            </div>
        </div>

        <div class="button-container">
            <a href="/data" class="button">Download CSV Data</a>
            <a href="/latest" class="button">Latest Reading (JSON)</a>
        </div>
    </div>
</body>
</html>"""


def _handle_client(conn, get_state, read_csv, location):
    try:
        request = conn.recv(1024).decode()
        temp, hum, status, timestamp = get_state()

        if "GET /data" in request:
            response = (
                "HTTP/1.1 200 OK\r\n"
                "Content-Type: text/csv\r\n"
                "Content-Disposition: attachment; filename=sensor_data.csv\r\n"
                "Connection: close\r\n\r\n" + read_csv()
            )
        elif "GET /latest" in request:
            json_data = (
                '{{"temperature":{},"humidity":{},"status":"{}","location":"{}","timestamp":"{}"}}'
                .format(temp, hum, status, location, timestamp)
            )
            response = (
                "HTTP/1.1 200 OK\r\n"
                "Content-Type: application/json\r\n"
                "Connection: close\r\n\r\n" + json_data
            )
        else:
            response = (
                "HTTP/1.1 200 OK\r\n"
                "Content-Type: text/html\r\n"
                "Connection: close\r\n\r\n" + render_page(location, temp, hum, status, timestamp)
            )

        conn.send(response.encode())
    except Exception as e:
        print("Client error:", e)
    finally:
        try:
            conn.close()
        except Exception:
            pass


def start(get_state, read_csv, location, port=80):
    """Start the HTTP server on its own thread (so the main loop keeps running).

    get_state() must return (temp, hum, status, timestamp).
    read_csv() must return the CSV log file content as a string.
    """

    def _serve():
        addr = socket.getaddrinfo("0.0.0.0", port)[0][-1]
        s = socket.socket()
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind(addr)
        s.listen(5)
        print("Web server listening on port", port)
        while True:
            try:
                conn, _addr = s.accept()
                _thread.start_new_thread(_handle_client, (conn, get_state, read_csv, location))
            except Exception as e:
                print("Accept error:", e)

    _thread.start_new_thread(_serve, ())
