# AIoT Simulation Project — Development Log

> **Project Repository:** [bonerdog0507/HW1_ESP32-IoT-System](https://github.com/bonerdog0507/HW1_ESP32-IoT-System)  
> **Author:** He Cheng-You  
> **Date:** 2026-03-28

---

## 1. Project Overview

本專案建構了一套完整的 **AIoT（人工智慧物聯網）資料管線**，涵蓋從邊緣裝置的感測數據擷取、後端 API 資料接收與儲存，到前端即時視覺化儀表板的全流程。系統設計上同時支援 **真實 ESP32 硬體** 與 **軟體模擬器**，方便在無硬體環境下進行開發測試與功能展示。

### 核心目標
1. 建立 REST API 伺服器，接收來自 IoT 裝置的溫濕度 JSON 資料
2. 將接收資料持久化儲存至 SQLite 資料庫
3. 提供即時更新的 Web 儀表板，具備 KPI 指標、走勢圖、歷史資料表與裝置篩選功能
4. 提供可直接燒錄至 ESP32 的 Arduino 程式碼，支援無縫切換至真實硬體

---

## 2. Technology Stack

| Layer | Technology | Version / Note |
|-------|-----------|---------------|
| **Backend API** | Flask (Python) | 綁定 port `5005`，提供 RESTful 端點 |
| **Database** | SQLite3 | 零設定、檔案型資料庫 `aiotdb.db` |
| **Frontend Dashboard** | Streamlit + Pandas | port `8501`，自動刷新 |
| **Edge Device (模擬)** | Python `requests` | 每 5 秒發送一筆模擬資料 |
| **Edge Device (實體)** | Arduino C++ (ESP-IDF) | 使用 `WiFi.h`、`HTTPClient.h`、`DHT.h`、`ArduinoJson.h` |
| **Version Control** | Git + GitHub | Remote: `git@github.com:bonerdog0507/HW1_ESP32-IoT-System.git` |

---

## 3. System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        User Browser                             │
│                  http://localhost:8501                           │
│              ┌──────────────────────────┐                       │
│              │   Streamlit Dashboard    │                       │
│              │  (dashboard.py :8501)    │                       │
│              └────────────┬─────────────┘                       │
│                           │ SQLite read                         │
│                           ▼                                     │
│              ┌──────────────────────────┐                       │
│              │   SQLite3 (aiotdb.db)    │                       │
│              │   Table: sensors         │                       │
│              └────────────▲─────────────┘                       │
│                           │ INSERT                              │
│              ┌──────────────────────────┐                       │
│              │   Flask API Server       │                       │
│              │   (app.py :5005)         │                       │
│              └──────▲───────────▲───────┘                       │
│                     │           │                                │
│          HTTP POST /sensor   HTTP POST /sensor                  │
│                     │           │                                │
│  ┌──────────────────┴──┐  ┌────┴──────────────────┐            │
│  │  ESP32 Simulator    │  │  Real ESP32 + DHT11   │            │
│  │  (esp32_sim.py)     │  │  (esp32_dht11.ino)    │            │
│  │  device_id:         │  │  device_id:           │            │
│  │   esp32_sim_01      │  │   esp32_real_01       │            │
│  └─────────────────────┘  └───────────────────────┘            │
└─────────────────────────────────────────────────────────────────┘
```

### 資料流程（Data Flow）

1. **感測** — 模擬器以 `random.uniform` 產生溫度 (20–35°C) 與濕度 (40–80%)；實體裝置則由 DHT11 感測器讀取真實環境數值。
2. **傳輸** — 兩端皆透過 HTTP `POST /sensor` 發送 JSON payload 至 Flask 伺服器。
3. **儲存** — Flask 解析 JSON 欄位後，以參數化 SQL 語句寫入 SQLite `sensors` 資料表。
4. **視覺化** — Streamlit 每 5 秒自動透過 `pd.read_sql_query` 重新讀取 SQLite，即時更新圖表與數據。

---

## 4. Project Structure

```text
AIOT/
├── README.md                  # 專案說明文件（含 Demo 截圖）
├── development_log.md         # 本開發日誌
├── log.md                     # 完整對話紀錄
├── .gitignore                 # Git 忽略規則
├── assets/
│   └── dashboard_demo.png     # Dashboard 網頁實際截圖
└── project/
    ├── app.py                 # Flask 後端 API（核心伺服器）
    ├── esp32_sim.py           # ESP32 虛擬模擬器
    ├── dashboard.py           # Streamlit 即時儀表板
    ├── requirements.txt       # Python 依賴套件清單
    ├── aiotdb.db              # SQLite 資料庫（runtime 自動建立）
    ├── venv/                  # Python 虛擬環境（已 gitignore）
    └── esp32_real/
        └── esp32_dht11.ino    # 真實 ESP32 Arduino 程式碼
```

---

## 5. Component Deep Dive

### 5.1 Flask API Server — `app.py`

**職責：** 作為整個系統的中樞，接收所有 IoT 裝置的感測資料並寫入資料庫。

#### 資料庫初始化
```python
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
```
- 使用 `CREATE TABLE IF NOT EXISTS` 確保程式在首次啟動時自動建立 `sensors` 資料表，後續重啟不會重複建立。
- `id` 為自動遞增主鍵；`timestamp` 以 Unix epoch (整數秒) 儲存。

#### API 端點

| Method | Path | 功能 | 回應碼 |
|--------|------|------|--------|
| `GET` | `/health` | 系統健康檢查 | `200 {"status": "ok"}` |
| `POST` | `/sensor` | 接收感測器 JSON 資料並存入 SQLite | `201` 成功 / `400` 缺欄位 / `500` 伺服器錯誤 |

#### JSON Payload 格式
```json
{
  "device_id": "esp32_sim_01",
  "temperature": 27.34,
  "humidity": 62.15,
  "timestamp": 1711612800
}
```

#### 啟動設定
```python
app.run(host='0.0.0.0', port=5005, debug=True)
```
- `host='0.0.0.0'`：綁定所有網路介面，允許區域網路內真實 ESP32 存取。
- `port=5005`：避開 macOS AirPlay Receiver 佔用的 5000 port（詳見 Debug 紀錄）。
- `debug=True`：開發階段啟用自動重載與詳細錯誤頁面。

---

### 5.2 ESP32 Simulator — `esp32_sim.py`

**職責：** 模擬真實 ESP32 裝置的行為，在無硬體環境下產生虛擬感測資料供系統測試。

#### 核心邏輯
```python
def simulate():
    while True:
        temp = round(random.uniform(20.0, 35.0), 2)  # 模擬溫度範圍
        hum  = round(random.uniform(40.0, 80.0), 2)  # 模擬濕度範圍
        ts   = int(time.time())                       # 當前 Unix timestamp

        payload = {
            "device_id": DEVICE_ID,  # "esp32_sim_01"
            "temperature": temp,
            "humidity": hum,
            "timestamp": ts
        }

        response = requests.post(URL, json=payload, timeout=2)
        time.sleep(5)  # 每 5 秒發送一筆
```

#### 設計細節
- **裝置識別碼**：硬編碼為 `esp32_sim_01`，與真實裝置 `esp32_real_01` 透過不同 `device_id` 區隔，儀表板可據此篩選。
- **HTTP timeout 設定**：`timeout=2` 秒，避免 Flask 未啟動時模擬器無止盡等待。
- **錯誤處理**：捕捉 `requests.exceptions.RequestException`，連線失敗時輸出錯誤訊息但不中斷迴圈，確保模擬器具備重連容錯能力。

---

### 5.3 Streamlit Dashboard — `dashboard.py`

**職責：** 提供即時更新的 Web 視覺化介面，供使用者監控感測器狀態與歷史趨勢。

#### 功能模組

| 功能 | 實作方式 |
|------|----------|
| **資料讀取** | `pd.read_sql_query("SELECT * FROM sensors ORDER BY timestamp DESC", conn)` |
| **時間轉換** | `pd.to_datetime(df['timestamp'], unit='s')` 將 Unix epoch 轉為可讀時間 |
| **KPI 指標** | `st.metric()` 顯示平均溫度、平均濕度 |
| **走勢圖** | `st.line_chart()` 分別繪製溫度與濕度的時序折線圖 |
| **歷史資料表** | `st.dataframe()` 顯示最新 50 筆感測記錄 |
| **裝置篩選** | `st.sidebar.selectbox()` 動態產生下拉選單，支援 "All" 與各 `device_id` |
| **自動刷新** | `time.sleep(5)` + `st.rerun()` 每 5 秒重新渲染整個頁面 |

#### 動態裝置篩選（Dynamic Device Filter）
```python
device_list = df['device_id'].unique().tolist()
device_list.insert(0, "All")
selected_device = st.sidebar.selectbox("Select Device ID", device_list)
```
這段程式碼的關鍵在於：下拉選單的選項是從資料庫中**動態讀取**的，因此當真實 ESP32 開始傳送資料（帶有不同的 `device_id`），儀表板會在下一次刷新時**自動**在篩選器中顯示新裝置，無需任何程式碼修改。

---

### 5.4 Real ESP32 Sketch — `esp32_dht11.ino`

**職責：** 真實硬體端程式，從 DHT11 感測器讀取溫濕度並透過 Wi-Fi 傳送至 Flask 伺服器。

#### 硬體需求
- ESP32 開發板
- DHT11 溫濕度感測器
- 連接線（DATA pin → GPIO 4）

#### 程式流程

```
setup()
  ├── Serial.begin(115200)     // 初始化序列埠監控
  ├── dht.begin()              // 初始化 DHT11 感測器
  ├── WiFi.begin(SSID, PASS)   // 連接 Wi-Fi
  └── configTime(NTP)          // 同步 NTP 網路時間

loop() [每 5 秒執行]
  ├── dht.readTemperature()    // 讀取溫度
  ├── dht.readHumidity()       // 讀取濕度
  ├── getTime()                // 取得 Unix timestamp
  ├── 組裝 JSON payload        // 使用 ArduinoJson 函式庫
  └── http.POST(requestBody)   // 發送 HTTP POST 至 Flask
```

#### 依賴函式庫
| Library | 用途 |
|---------|------|
| `WiFi.h` | ESP32 Wi-Fi 連線管理 |
| `HTTPClient.h` | 發送 HTTP 請求 |
| `DHT.h` | 驅動 DHT11/DHT22 感測器 |
| `ArduinoJson.h` | 組裝符合 API 規格的 JSON 字串 |
| `time.h` | 透過 NTP 取得精確 Unix timestamp |

#### 切換至真實硬體步驟
1. 修改 `WIFI_SSID` 和 `WIFI_PASSWORD` 為你的 Wi-Fi 帳密
2. 用 `ifconfig` (macOS) 或 `ipconfig` (Windows) 查詢 Flask 伺服器 IP，更新 `serverName`
3. 確認 DHT11 DATA pin 接到 GPIO 4（或修改 `DHTPIN`）
4. 透過 Arduino IDE 編譯並燒錄至 ESP32

---

## 6. Development Timeline & Technical Decisions

### Phase 1：專案架構設計與初始化

**目標：** 建立模組化的專案目錄結構，分離前端、後端、邊緣裝置程式碼。

- 建立 `project/` 目錄集中所有可執行程式碼
- 將 Arduino `.ino` 檔案獨立放於 `project/esp32_real/` 子目錄
- 建立 `requirements.txt` 列出 Python 依賴：`flask`、`streamlit`、`pandas`、`requests`
- 建立 `log.md` 追蹤開發過程中的完整對話紀錄

**設計決策：**
- 選用 **SQLite** 而非 MySQL/PostgreSQL，因為：零設定、不需額外安裝服務、單一 `.db` 檔案便於攜帶與展示。
- 選用 **Streamlit** 而非傳統前端框架（React/Vue），因為：純 Python 開發、內建圖表元件、數行程式碼即可完成互動式儀表板。

---

### Phase 2：環境建置與除錯

#### 🐛 Bug #1：macOS Port 5000 衝突

**問題描述：**  
Flask 預設綁定 port `5000`，但 macOS Monterey 及以上版本的 **AirPlay Receiver** 服務會自動佔用此 port，導致 Flask 啟動失敗。

**錯誤訊息：**
```
OSError: [Errno 48] Address already in use
```

**解決方案：**  
將 Flask 綁定 port 全域更改為 `5005`，並同步修改以下檔案：
| 檔案 | 修改內容 |
|------|----------|
| `app.py` | `app.run(port=5005)` |
| `esp32_sim.py` | `URL = "http://localhost:5005/sensor"` |
| `esp32_dht11.ino` | `serverName = "http://192.168.1.100:5005/sensor"` |

---

#### 🐛 Bug #2：Streamlit 首次啟動卡在歡迎畫面

**問題描述：**  
Streamlit 首次執行時會在終端機顯示互動式提示，詢問使用者是否輸入 Email 以接收更新通知。當以背景方式（或未連結到 TTY 的方式）啟動時，此提示會造成程式**阻塞**，Dashboard 服務無法正常啟動。

**症狀：**
```
Welcome to Streamlit!
If you'd like to receive helpful onboarding emails, news, and more, 
please enter your email address below. Otherwise, leave this field blank.
Email:
```
瀏覽器開啟 `http://localhost:8501` 會顯示連線失敗。

**解決方案：**  
透過管線傳送換行字元 (`\n`) 跳過 Email 輸入提示：
```bash
echo "" | streamlit run dashboard.py
```
或在程式內部透過 stdin pipe 自動發送空行，使 Streamlit 跳過歡迎畫面並正常啟動 Web 伺服器。

---

### Phase 3：功能強化

#### Enhancement #1：自動刷新機制

**需求：** 使用者不希望每次都要手動重整瀏覽器才能看到最新數據。

**實作：** 在 `dashboard.py` 末端加入自動重新執行迴圈：
```python
import time
time.sleep(5)
st.rerun()
```
Streamlit 的 `st.rerun()` 會觸發整個腳本重新從頭執行，從而重新讀取資料庫並刷新所有圖表。使用 `time.sleep(5)` 控制刷新頻率為每 5 秒一次。

**注意事項：**  
此方法雖然簡單有效，但每次 rerun 會重新建立資料庫連線。對於目前的小規模系統影響不大；若資料量增長，應考慮改用 Streamlit 的 `st.cache_data` 搭配 TTL 參數或 WebSocket 方案。

---

#### Enhancement #2：動態裝置篩選下拉選單

**需求：** 系統需同時支援模擬器與真實 ESP32 裝置，使用者希望能篩選檢視特定裝置的資料。

**實作：** 利用 Pandas 從資料庫結果集擷取所有不重複的 `device_id`：
```python
device_list = df['device_id'].unique().tolist()
device_list.insert(0, "All")
selected_device = st.sidebar.selectbox("Select Device ID", device_list)
```

**效果：**
- 預設顯示 "All"，呈現所有裝置資料
- 當真實 ESP32 傳送第一筆資料後，下拉選單在下次自動刷新時會自動出現 `esp32_real_01` 選項
- 不需修改任何程式碼即可擴充新裝置

---

### Phase 4：版本控制與部署

- 撰寫完整 `README.md`，包含功能介紹、專案結構、安裝步驟與硬體設定指南
- 建立 `.gitignore` 排除 `venv/`、`aiotdb.db`、`__pycache__/`、`.DS_Store` 等非必要檔案
- 擷取 Dashboard 實際運行截圖 (`assets/dashboard_demo.png`) 嵌入 README
- 初始化 Git 並推送至 GitHub: `git@github.com:bonerdog0507/HW1_ESP32-IoT-System.git`

---

## 7. Database Schema

```sql
CREATE TABLE sensors (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    device_id   TEXT,       -- 裝置識別碼 (e.g., "esp32_sim_01", "esp32_real_01")
    temperature REAL,       -- 溫度 (°C)
    humidity    REAL,       -- 濕度 (%)
    timestamp   INTEGER     -- Unix epoch seconds
);
```

| Column | Type | Description |
|--------|------|-------------|
| `id` | INTEGER | 自動遞增主鍵 |
| `device_id` | TEXT | 裝置來源識別碼，用以區分模擬與真實裝置 |
| `temperature` | REAL | 溫度數值，單位 °C |
| `humidity` | REAL | 相對濕度，單位 % |
| `timestamp` | INTEGER | 資料產生時的 Unix timestamp (秒) |

---

## 8. API Reference

### `GET /health`

健康檢查端點，用於確認 Flask 伺服器是否存活。

**Request:**
```bash
curl http://localhost:5005/health
```

**Response (200):**
```json
{"status": "ok"}
```

---

### `POST /sensor`

接收 IoT 感測器資料並寫入資料庫。

**Request:**
```bash
curl -X POST http://localhost:5005/sensor \
  -H "Content-Type: application/json" \
  -d '{"device_id":"esp32_sim_01","temperature":27.5,"humidity":65.3,"timestamp":1711612800}'
```

**Response (201):**
```json
{"message": "Data saved successfully"}
```

**Error Responses:**

| Status | Body | Trigger |
|--------|------|---------|
| `400` | `{"error": "No JSON data provided"}` | 未提供 JSON body |
| `400` | `{"error": "Missing required fields"}` | 缺少必要欄位 |
| `500` | `{"error": "<exception message>"}` | 伺服器內部錯誤 |

---

## 9. How to Run

### 前置需求
- Python 3.8+
- pip
- (Optional) Arduino IDE（若要燒錄至真實 ESP32）

### Step-by-Step

```bash
# 1. Clone repository
git clone git@github.com:bonerdog0507/HW1_ESP32-IoT-System.git
cd HW1_ESP32-IoT-System/project

# 2. 建立並啟動虛擬環境
python3 -m venv venv
source venv/bin/activate

# 3. 安裝依賴套件
pip install -r requirements.txt

# 4. 啟動 Flask API 伺服器 (Terminal 1)
python app.py
# → Running on http://0.0.0.0:5005

# 5. 啟動 ESP32 模擬器 (Terminal 2)
source venv/bin/activate
python esp32_sim.py
# → Starting ESP32 Simulator [esp32_sim_01]...

# 6. 啟動 Streamlit Dashboard (Terminal 3)
source venv/bin/activate
streamlit run dashboard.py
# → Local URL: http://localhost:8501
```

### 驗證系統正常運作
```bash
# 測試 Health endpoint
curl http://localhost:5005/health
# 預期回應: {"status":"ok"}

# 手動發送測試資料
curl -X POST http://localhost:5005/sensor \
  -H "Content-Type: application/json" \
  -d '{"device_id":"test","temperature":25.0,"humidity":50.0,"timestamp":1711612800}'
# 預期回應: {"message":"Data saved successfully"}
```

---

## 10. Future Recommendations

| 方向 | 建議 | 說明 |
|------|------|------|
| **安全性** | 加入 API Token 驗證 | 目前 `/sensor` 端點無任何身份驗證，任何人都能寫入資料 |
| **資料庫** | 改用 InfluxDB 或 TimescaleDB | SQLite 不適合高頻寫入與大量時序查詢，生產環境應改用專用時序資料庫 |
| **部署** | 使用 Render / Railway 部署雲端 | 目前僅能在本地端運作，部署至雲端可實現外部存取 |
| **擴展性** | 支援多種感測器類型 | 目前僅支援溫度與濕度，可擴充至氣壓、光照、PM2.5 等 |
| **告警機制** | 閾值告警通知 | 當溫度或濕度超過設定閾值時，發送 Email/LINE 通知 |
| **OTA 更新** | ESP32 遠端韌體更新 | 避免每次修改都需手動燒錄 |
