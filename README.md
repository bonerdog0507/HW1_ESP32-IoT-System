# HW1 ESP32 IoT System

![Dashboard Demo Mockup](assets/dashboard_demo.png)

A complete AIoT pipeline designed to ingest, store, and visualize sensor data from both a real ESP32 device and a software simulator over HTTP.

## 🚀 Features
- **Flask REST API:** Receives end-to-end telemetry data dynamically.
- **SQLite Storage:** Local `aiotdb.db` database integration for zero-config persistence.
- **ESP32 Simulator:** Generates random temperature (20-35°C) & humidity (40-80%) dynamically to test integrations before deploying hardware.
- **Streamlit Dashboard:** Features responsive line-charts, real-time KPIs, background auto-refresh loops, and dynamic SQL query filtering dropdowns.
- **Arduino Interface (`.ino`):** Extensible physical node script designed for direct DHT11 module interactions over Wi-Fi.

## 📁 Project Structure
```text
.
├── log.md               # Continuous conversation logs
├── development_log.md   # Architectural & Development logs
├── README.md            # Primary documentation
├── .gitignore           # Ignored binaries/environments
└── project/
    ├── app.py           # Core Backend (Flask on Port 5005)
    ├── esp32_sim.py     # Python API Simulator
    ├── dashboard.py     # Streamlit Real-Time Dashboard (Port 8501)
    ├── requirements.txt # Python Dependencies
    └── esp32_real/
        └── esp32_dht11.ino  # Source file for actual ESP32 Arduino compilation
```

## 🛠️ Setup & Installation

**1. Create & Activate Virtual Environment:**
```bash
cd project
python3 -m venv venv
source venv/bin/activate
```

**2. Install Dependencies:**
```bash
pip install -r requirements.txt
```

**3. Run the Backend API (Flask):**
```bash
python app.py
```

**4. Run the ESP32 Hardware Simulator:**
*(Open a new Terminal at the `project/` directory)*
```bash
source venv/bin/activate
python esp32_sim.py
```

**5. Launch Dashboard UI:**
*(Open a new Terminal at the `project/` directory)*
```bash
source venv/bin/activate
streamlit run dashboard.py
```
> The dashboard will automatically launch and be accessible at http://localhost:8501

## 🔌 Hardware Setup (Real ESP32)
1. Configure your Local `WIFI_SSID` and `WIFI_PASSWORD` inside `project/esp32_real/esp32_dht11.ino`.
2. Update the variable `serverName` to reflect the raw IP address running your Flask application on Port `5005` (e.g. `http://192.168.x.x:5005/sensor`).
3. Wire the DHT11's data pin to GPIO 4.
4. Compile and upload utilizing Arduino IDE.

