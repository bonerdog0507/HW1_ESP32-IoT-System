from flask import Flask, request, jsonify
import sqlite3

app = Flask(__name__)
DB_FILE = 'aiotdb.db'

def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS sensors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            device_id TEXT,
            temperature REAL,
            humidity REAL,
            timestamp INTEGER
        )
    ''')
    conn.commit()
    conn.close()

@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "ok"})

@app.route('/sensor', methods=['POST'])
def receive_sensor_data():
    try:
        data = request.json
        if not data:
            return jsonify({"error": "No JSON data provided"}), 400
        
        device_id = data.get('device_id')
        temperature = data.get('temperature')
        humidity = data.get('humidity')
        timestamp = data.get('timestamp')
        
        if not all([device_id, temperature is not None, humidity is not None, timestamp is not None]):
            return jsonify({"error": "Missing required fields"}), 400
            
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        c.execute('''
            INSERT INTO sensors (device_id, temperature, humidity, timestamp)
            VALUES (?, ?, ?, ?)
        ''', (device_id, float(temperature), float(humidity), int(timestamp)))
        conn.commit()
        conn.close()
        
        return jsonify({"message": "Data saved successfully"}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5005, debug=True)
