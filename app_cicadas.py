from flask import Flask, jsonify, render_template
import serial, json, threading, mysql.connector
from datetime import datetime

app = Flask(__name__)

# ── UBAH INI sesuai PC lokasi ──────────────────
LOKASI_ID   = 'cicadas'   # Dago, Cicadas, Braga, dll
PORT_SERIAL = 'COM7'     # sesuai port Arduino
# ──────────────────────────────────────────────

# ── Konfigurasi MySQL Railway ──────────────────
DB_CONFIG = {
    'host'    : 'monorail.proxy.rlwy.net',
    'port'    : 40661,
    'database': 'railway',
    'user'    : 'root',
    'password': 'hgNejQDVsmgXjTVJqTSTulYkbYqZaBuk'
}
# ──────────────────────────────────────────────

data_terakhir = {'lokasi': LOKASI_ID, 'itensitas': 0, 'status': 'KERING', 'waktu': '-'}

def init_db():
    conn = mysql.connector.connect(**DB_CONFIG)
    cur  = conn.cursor()
    cur.execute('''
        CREATE TABLE IF NOT EXISTS sensor_log (
            id        INT AUTO_INCREMENT PRIMARY KEY,
            lokasi    VARCHAR(50)  NOT NULL,
            itensitas INT          NOT NULL,
            status    VARCHAR(30)  NOT NULL,
            waktu     DATETIME     DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    cur.close(); conn.close()

def simpan_data(itensitas, status):
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cur  = conn.cursor()
        cur.execute(
            'INSERT INTO sensor_log (lokasi, itensitas, status) VALUES (%s, %s, %s)',
            (LOKASI_ID, itensitas, status)
        )
        conn.commit()
        cur.close(); conn.close()
    except Exception as e:
        print(f"DB error: {e}")

def baca_serial():
    global data_terakhir
    while True:
        try:
            ser = serial.Serial(PORT_SERIAL, 9600, timeout=2)
            print(f"[{LOKASI_ID}] Serial terhubung!")
            while True:
                try:
                    line = ser.readline().decode('utf-8').strip()
                    if line.startswith('{'):
                        d = json.loads(line)
                        data_terakhir = {
                            'lokasi'   : LOKASI_ID,
                            'itensitas': d.get('itensitas', 0),
                            'status'   : d.get('status', 'KERING'),
                            'waktu'    : datetime.now().strftime('%H:%M:%S')
                        }
                        simpan_data(data_terakhir['itensitas'], data_terakhir['status'])
                except:
                    pass
        except Exception as e:
            print(f"Serial error: {e} — retry...")
            import time; time.sleep(5)

threading.Thread(target=baca_serial, daemon=True).start()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/live')
def api_live():
    return jsonify(data_terakhir)

if __name__ == '__main__':
    init_db()
    app.run(debug=False, host='0.0.0.0', port=5000)