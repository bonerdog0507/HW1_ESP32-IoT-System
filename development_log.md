# AIoT Simulation Project - Development Log

## Project Overview
A complete AIoT pipeline built for demonstrating sensor data ingestion, storage, and visualization. The system is designed to support real ESP32 devices while utilizing a software simulator for streamlined testing and development. 

## Technology Stack
- **Backend:** Flask API (Python)
- **Database:** SQLite3 (`aiotdb.db`)
- **Frontend / Dashboard:** Streamlit (Python) and Pandas
- **Edge Device / Client:** Python `requests` (Simulator) & Arduino C++ (Real ESP32)

---

## Component Details
1. **app.py (Flask API & Database Manager)**
   - Local environment bound to port `5005`.
   - Exposed endpoint `POST /sensor` receiving JSON payloads `{"device_id", "temperature", "humidity", "timestamp"}`.
   - Provides a system health endpoint `GET /health` responding with `{"status": "ok"}`.
   - Automatically initializes and inserts rows into `sensors` table inside SQLite db.

2. **esp32_sim.py (Simulator)**
   - Uses `random.uniform` to generate artificial temperature (20-35°C) and humidity (40-80%).
   - Posts data over HTTP to localhost every 5 seconds.

3. **dashboard.py (Streamlit Dashboard)**
   - Continuously monitors time-series data out of `aiotdb.db`.
   - Showcases Key Performance Indicators (Avg Temperature & Avg Humidity).
   - Generates responsive line charts and displays historical tables.
   - Includes automatic data refreshes to visualize IoT telemetry interactively.

4. **esp32_dht11.ino (Real Hardware Sketch)**
   - Uses `<WiFi.h>` and `<HTTPClient.h>` mapping physical DHT11 pins directly to HTTP POST strings mimicking the identical JSON schema as the simulator.

---

## Development Timeline & Technical Decisions

### Phase 1: Core System Architecture
- Configured local directory layouts spanning server scripts, database persistence, and documentation tracking (`log.md`).
- Separated frontend and backend contexts deliberately to emulate modular architectures in real-world IoT cloud configurations.

### Phase 2: Execution & Debugging Constraints
- **Environment Initialization:** Bootstrapped via standard `venv` to guarantee isolated dependencies (`flask`, `streamlit`, `pandas`, `requests`).
- **Mac OS Localhost Port Collision:** Discovered Flask standard port (`5000`) collided with macOS native `AirPlay Receiver` process.
  - *Resolution:* Hot-swapped backend port listeners globally to bind onto `5005` (refactored across `app.py`, `esp32_sim.py`, and `esp32_dht11.ino`).
- **Streamlit Boot-up Telemetry Freeze:** Observed background process locking when deploying `dashboard.py` asynchronously due to an interactive input terminal prompt requesting user emails.
  - *Resolution:* Overrided standard input pipes to pass a standard `\n` sequence, successfully releasing the server threads to render the UI on `http://localhost:8501`.

### Phase 3: Enhancements
- **Auto-Refresh Loop System:** To remove friction from manual user dashboard refreshing, implemented a combined continuous `time.sleep(5)` coupled with the aggressive `st.rerun()` method directly embedding reactive features.
- **Dynamic Device Dropdowns:** The user intended to bridge physical and simulated nodes concurrently. Integrated simple query filters utilizing Pandas `df['device_id'].unique()` to allow multi-device filtering gracefully scaling to actual hardware deployments.

## Future Recommendations
- Secure Flask endpoints via lightweight API tokens.
- Add external time-series optimizations (e.g., InfluxDB over SQLite for larger ingestion rates).
- Expand physical nodes with deeper hardware configurations parsing multi-metric configurations.
