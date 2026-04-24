# dashboard_pusat.py
from flask import Flask, jsonify, render_template
import mysql.connector

app = Flask(__name__)

DB_CONFIG = {
    'host'    : 'monorail.proxy.rlwy.net',
    'port'    : 40661,
    'database': 'railway',
    'user'    : 'root',
    'password': 'hgNejQDVsmgXjTVJqTSTulYkbYqZaBuk'
}

@app.route('/')
def index():
    return render_template('dashboard.html')

@app.route('/api/semua')
def api_semua():
    conn = mysql.connector.connect(**DB_CONFIG)
    cur  = conn.cursor(dictionary=True)
    # Ambil data terakhir per lokasi
    cur.execute('''
        SELECT s.*
        FROM sensor_log s
        INNER JOIN (
            SELECT lokasi, MAX(waktu) as waktu_terakhir
            FROM sensor_log
            GROUP BY lokasi
        ) t ON s.lokasi = t.lokasi AND s.waktu = t.waktu_terakhir
    ''')
    rows = cur.fetchall()
    cur.close(); conn.close()
    for r in rows:
        r['waktu'] = str(r['waktu'])
    return jsonify(rows)

@app.route('/api/history/<lokasi>')
def api_history(lokasi):
    conn = mysql.connector.connect(**DB_CONFIG)
    cur  = conn.cursor(dictionary=True)
    cur.execute(
        'SELECT * FROM sensor_log WHERE lokasi=%s ORDER BY waktu DESC LIMIT 50',
        (lokasi,)
    )
    rows = cur.fetchall()
    cur.close(); conn.close()
    for r in rows: r['waktu'] = str(r['waktu'])
    return jsonify(rows)

if __name__ == '__main__':
    app.run(debug=False, host='0.0.0.0', port=8000)