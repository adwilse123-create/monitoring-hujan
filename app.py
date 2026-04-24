from flask import Flask, jsonify, render_template
import serial
import json
import threading

app = Flask(__name__)

data_sensor = {"itensitas": 0, "status": "KERING"}

def baca_serial():
    global data_sensor
    try:
        ser = serial.Serial('COM7', 9600, timeout=1)
        print("Serial terhubung!")
        while True:
            try:
                line = ser.readline().decode('utf-8').strip()
                if line.startswith('{'):
                    data_sensor = json.loads(line)
            except:
                pass
    except Exception as e:
        print(f"Error serial: {e}")

threading.Thread(target=baca_serial, daemon=True).start()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/data')
def api_data():
    return jsonify(data_sensor)

if __name__ == '__main__':
    app.run(debug=False, host='0.0.0.0', port=5000)