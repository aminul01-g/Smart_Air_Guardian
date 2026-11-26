# Smart Air Guardian

> **AI-Powered Edge Computing Air Quality Monitoring & Health Risk Prediction System for Bangladesh**

[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![ESP32](https://img.shields.io/badge/MCU-ESP32%20Dual--Core%20240MHz-blue)](https://www.espressif.com/en/products/socs/esp32)
[![Python](https://img.shields.io/badge/python-3.14-blue.svg)](https://python.org)
[![PWA](https://img.shields.io/badge/PWA-Ready-purple.svg)](manifest.json)

---

## Overview

**Smart Air Guardian** is a comprehensive, end-to-end IoT system for real-time air quality monitoring, edge-based machine learning inference, and health risk prediction. Designed for urban environments in Bangladesh, the system integrates a multi-sensor ESP32 hardware node, an on-device C++ ML inference pipeline, Firebase cloud synchronization, and a Progressive Web App (PWA) dashboard with 11 operational panes for live telemetry, hardware diagnostics, AI clinical assessment, and mitigation verification.

The system monitors **PM2.5**, **carbon monoxide (CO)**, **CO₂**, **temperature**, and **humidity** in real time, computes the US EPA Air Quality Index (AQI), and runs three trained machine learning models directly on the ESP32 microcontroller — predicting future AQI, hazard probability, and health risk category — all without cloud dependency.

---

## Problem Statement

Urban air pollution is a critical public health crisis in Bangladesh. Dhaka consistently ranks among the world's most polluted cities, with PM2.5 concentrations frequently exceeding WHO guidelines by 10–15×. Existing monitoring infrastructure is sparse, expensive, and provides no predictive capability. Citizens lack accessible, real-time, personalized health guidance based on their immediate air quality exposure.

Smart Air Guardian addresses this gap by providing:
- **Affordable, localized** air quality sensing
- **On-device ML prediction** that works without internet
- **Real-time health risk assessment** via visual and audible alerts
- **Cloud-connected dashboard** accessible from any device

---

## Key Features

| Category | Feature |
|:---|:---|
| **Sensing** | PM2.5 (optical), CO (electrochemical), CO₂/VOCs (metal oxide), Temperature, Humidity |
| **Edge ML Inference** | 3 models running in C++ on ESP32 — Linear Regression, Logistic Regression, Decision Tree |
| **EPA AQI** | Real-time US EPA AQI computation with linear interpolation breakpoints |
| **Actuators** | RGB LED status indicator (color-coded), active piezo buzzer alarm |
| **Local Display** | 1.3" OLED multi-page carousel (AQI, ML forecast, detailed metrics) |
| **Cloud Sync** | Firebase Realtime Database — telemetry push every 3s, command polling every 1.5s |
| **Web Dashboard** | 11-pane PWA with Chart.js, Leaflet.js, Web Serial API, and Groq LLM integration |
| **Mobile** | Responsive PWA with service worker offline caching, installable on iOS/Android |
| **Hardware Control** | Bidirectional C2 (Command & Control) — reboot, OLED lock, buzzer, LED override, tare calibration |
| **AI Clinical** | LLM-powered health diagnostic reports via Groq API |
| **Mitigation Engine** | Closed-loop baseline/retest verification for air purifier efficacy |

---

## System Architecture

```mermaid
graph TD
    subgraph "Sensing Layer"
        GP2Y1010[Sharp GP2Y1010<br/>Optical Dust PM2.5]
        MQ135[MQ-135<br/>CO₂ / VOCs]
        MQ7[MQ-7<br/>Carbon Monoxide]
        DHT22[DHT22<br/>Temp & Humidity]
    end

    subgraph "Edge Compute — ESP32 Dual-Core 240MHz"
        ADC[12-bit ADC<br/>8-pulse / 24-sample<br/>Oversampling]
        FILTER[Exponential Moving<br/>Average Filter]
        AQI_CALC[US EPA AQI<br/>Breakpoint Engine]
        ML[Edge ML Inference<br/>C++ Native]
        ACT[Actuator Control<br/>RGB LED + Buzzer]
        OLED[OLED Display<br/>3-Page Carousel]
        REST[HTTP REST API<br/>Port 80]
        SERIAL[Web Serial API<br/>115200 Baud]
    end

    subgraph "Cloud Layer"
        FB[(Firebase<br/>Realtime DB)]
        LLM[Groq LLM API<br/>Llama-3.3-70B]
    end

    subgraph "Application Layer"
        PWA[Progressive Web App<br/>HTML/CSS/JS]
        SW[Service Worker<br/>Offline Cache]
        CHARTS[Chart.js Visualizations]
        MAP[Leaflet.js Geo Map]
    end

    GP2Y1010 --> ADC
    MQ135 --> ADC
    MQ7 --> ADC
    DHT22 --> ADC

    ADC --> FILTER --> AQI_CALC --> ML
    ML --> ACT
    ML --> OLED
    ML --> REST
    ML --> SERIAL

    REST -.->|WiFi| FB
    SERIAL -->|USB| PWA
    FB --> PWA
    PWA --> LLM
    SW --> PWA
    CHARTS --> PWA
    MAP --> PWA
```

### Data Flow

```
Sensor Raw ADC → Oversampling & Filtering → Engineering Unit Conversion
    → EPA AQI Calculation → Min-Max Normalization → Edge ML Inference
    → Actuator Update + OLED Refresh + Serial JSON Stream + Firebase PUT
```

---

## Project Structure

```
Smart_Air_Guardian/
├── ESP32_Air_Quality/
│   └── ESP32_Air_Quality.ino          # ESP32 firmware (C++/Arduino)
├── ML_Project/
│   ├── AQI Bangladesh.csv              # Source dataset (~1M rows, 30 cities)
│   ├── cities.csv                      # 102 cities with lat/lon coordinates
│   ├── Master_AQI_Weather.csv          # Merged dataset with weather features
│   ├── download_all_data.py            # Open-Meteo API batch download script
│   ├── generate_synthetic_master.py    # Synthetic weather data generator
│   ├── real_open_meteo_pipeline.py     # Demo: 500-row API integration
│   ├── train_final_models.py           # ML training + C++ code extraction
│   ├── ML_Training_Masterclass.py      # Educational walkthrough script
│   ├── main.py                         # Placeholder entry point
│   ├── pyproject.toml                  # Python project config (uv)
│   ├── uv.lock                         # Dependency lock file
│   ├── .python-version                 # Python 3.14
│   ├── .gitignore
│   ├── wiring_guide.md                 # Internal wiring diagram (Mermaid)
│   └── README.md                       # (empty placeholder)
├── frontend_dashboard.html             # Main PWA dashboard (~4000 lines)
├── app_mobile.css                      # Mobile-responsive CSS (~800 lines)
├── manifest.json                       # PWA manifest
├── sw.js                               # Service Worker (offline cache)
├── app_icon.png                        # PWA icon (1024×1024)
├── HARDWARE_SETUP_AND_WIRING_GUIDE.md  # Complete hardware assembly guide
├── Smart_Air_Guardian_Manual.md        # Engineering & operations manual
└── grfzhhncsfqn.pdf                    # IEEE conference paper template
```

---

## Technology Stack

| Layer | Technology | Purpose |
|:---|:---|:---|
| **Microcontroller** | ESP32 DevKit V1 (Xtensa LX6, 240 MHz) | Sensor acquisition, Edge ML, WiFi, HTTP server |
| **Sensors** | Sharp GP2Y1010AU0F, MQ-135, MQ-7, DHT22 | PM2.5, CO₂/VOCs, CO, Temp/Humidity |
| **Display** | 1.3" SH1106/SSD1306 I2C OLED | Local 3-page status carousel |
| **Firmware** | C++ (Arduino framework) | Sensor drivers, ML inference, WiFi, REST API |
| **ML Training** | Python 3.14, scikit-learn 1.9, pandas 3.0, numpy 2.5 | Model training, feature engineering, scaling |
| **ML Models** | Linear Regression, Logistic Regression, Decision Tree | Future AQI, Hazard probability, Risk classification |
| **Cloud** | Firebase Realtime Database | Telemetry sync, remote C2 commands |
| **Frontend** | Vanilla HTML/CSS/JS, Chart.js 4.x, Leaflet.js 1.9 | PWA dashboard with 11 panes |
| **AI Clinical** | Groq API (Llama-3.3-70B) | LLM-powered health diagnostic reports |
| **Caching** | Service Worker API | Offline PWA support |
| **External API** | Open-Meteo Archive API | Historical weather data retrieval |
| **Package Manager** | uv (Python), Arduino Library Manager | Dependency management |

---

## Hardware Requirements

### Bill of Materials

| Component | Quantity | Specifications |
|:---|:---:|:---|
| ESP32 DevKit V1 | 1 | 30-pin or 38-pin, Dual-Core Xtensa LX6, 240 MHz, 520 KB SRAM |
| Sharp GP2Y1010AU0F | 1 | Optical dust sensor, 0–0.5 mg/m³, analog output |
| MQ-135 Gas Sensor | 1 | CO₂, NH₃, Benzene, Smoke, 5V heater |
| MQ-7 Gas Sensor | 1 | Carbon Monoxide, 5V heater, dual-temperature cycle |
| DHT22 (AM2302) | 1 | ±0.5°C accuracy, ±2% RH, 0.5 Hz sampling |
| 1.3" I2C OLED | 1 | SH1106 or SSD1306, 128×64, address 0x3C |
| Active Buzzer | 1 | 3.3V/5V piezo, NPN transistor driver |
| RGB LED (Common Cathode) | 1 | 3-channel, 220Ω current-limiting resistors |
| 220Ω Resistors | 3 | For RGB LED current limiting |
| 150Ω Resistor + 220µF Capacitor | 1 each | GP2Y1010 wiring harness |
| Breadboard + Jumper Wires | 1 set | Prototyping |
| Micro-USB Data Cable | 1 | Power + Serial communication |

### Pin Mapping

| Component | ESP32 Pin | Signal Type | Notes |
|:---|:---|:---|:---|
| MQ-135 A0 | GPIO 34 | ADC1_CH6 | 12-bit, 24-sample oversampling |
| MQ-7 A0 | GPIO 35 | ADC1_CH7 | 12-bit, 24-sample oversampling |
| GP2Y1010 Vo | GPIO 32 | ADC1_CH4 | 8-pulse IR LED oversampling |
| GP2Y1010 ILED | GPIO 14 | Digital Out | 280µs trigger pulse |
| DHT22 DATA | GPIO 4 | 1-Wire Digital | DHT11 auto-fallback |
| OLED SDA | GPIO 21 | I2C Data | |
| OLED SCL | GPIO 22 | I2C Clock | |
| Buzzer (+) | GPIO 26 | Digital Out | NPN transistor-driven |
| RGB LED Red | GPIO 25 + 18 | Digital Out | Mirrored output pair |
| RGB LED Green | GPIO 27 + 19 | Digital Out | Mirrored output pair |
| RGB LED Blue | GPIO 12 + 23 | Digital Out | Mirrored output pair |

---

## Software Dependencies

### Python (ML Training)

| Package | Version | Purpose |
|:---|:---|:---|
| numpy | ≥2.5.1 | Numerical computing |
| pandas | ≥3.0.5 | Data manipulation |
| scikit-learn | ≥1.9.0 | ML models, preprocessing, metrics |
| requests | ≥2.34.2 | HTTP API calls (Open-Meteo) |

### Arduino (ESP32 Firmware)

| Library | Purpose |
|:---|:---|
| WiFi.h | WiFi station mode connectivity |
| WebServer.h | Local HTTP REST API server |
| WiFiClientSecure.h | HTTPS for Firebase |
| HTTPClient.h | HTTP PUT/GET for Firebase |
| Wire.h | I2C communication |
| Adafruit GFX Library | Graphics primitives for OLED |
| Adafruit SH110X | SH1106 OLED driver |
| DHT sensor library | DHT22/DHT11 digital sensor |

### Frontend (CDN-loaded)

| Library | Version | Purpose |
|:---|:---|:---|
| Chart.js | 4.x | Time-series and analytics charts |
| Leaflet.js | 1.9.4 | GPS map visualization |
| Font Awesome | 6.4.0 | UI icons |
| Google Fonts | — | Inter, Outfit, JetBrains Mono |
| marked.js | Latest | Markdown rendering for AI reports |

---

## Dataset

### Source

The primary dataset (`AQI Bangladesh.csv`) contains **1,048,551 hourly records** of air quality measurements from **30 cities across Bangladesh**, spanning January 2000 to November 2025.

### Schema

| Column | Type | Description |
|:---|:---|:---|
| `city_id` | int | Unique city identifier |
| `city_name` | string | City name (e.g., Azimpur, Mirpur, Sylhet) |
| `lat` | float | Latitude |
| `lon` | float | Longitude |
| `datetime` | datetime | Hourly timestamp (YYYY-MM-DDTHH:00) |
| `pm10` | float | PM10 concentration (µg/m³) |
| `pm2_5` | float | PM2.5 concentration (µg/m³) — **primary feature** |
| `carbon_monoxide` | float | CO concentration (µg/m³) |
| `carbon_dioxide` | float | CO₂ concentration (µg/m³) — **74% missing** |
| `nitrogen_dioxide` | float | NO₂ concentration (µg/m³) |
| `sulphur_dioxide` | float | SO₂ concentration (µg/m³) |
| `ozone` | float | O₃ concentration (µg/m³) |
| `aqi` | float | Air Quality Index value — **target variable** |

### Weather Features (Appended)

The `Master_AQI_Weather.csv` augments the AQI data with weather features:

| Column | Range | Notes |
|:---|:---|:---|
| `temperature_2m` | 15.0 – 35.0 °C | Synthetic (uniform random) |
| `humidity` | 40.0 – 95.0 % | Synthetic (uniform random) |
| `rain_mm` | 0.0 – 20.0 mm | Synthetic (uniform random) |
| `wind_speed` | 0.0 – 15.0 m/s | Synthetic (uniform random) |

> **Note:** Weather features are generated synthetically by `generate_synthetic_master.py` due to Open-Meteo API rate limiting. The `download_all_data.py` script provides the production-grade pipeline for fetching real weather data when API access is available.

### Training Statistics

After cleaning (dropping rows with nulls in critical features), the dataset contains **274,224 training vectors** (after `shift(-1)` consumes the last row per city).

| Statistic | PM2.5 (µg/m³) | CO (µg/m³) | Temp (°C) | Humidity (%) | AQI |
|:---|:---|:---|:---|:---|:---|
| Mean | 50.68 | 323.52 | 25.00 | 67.50 | 115.1 |
| Std Dev | 41.86 | 280.41 | 5.77 | 15.86 | 52.6 |
| Min | 0.10 | 0.10 | 15.00 | 40.00 | 9.0 |
| Max | 551.30 | 5084.00 | 35.00 | 95.00 | 299.6 |

---

## AI/ML Methodology

### Problem Formulation

The system addresses three supervised learning tasks:

1. **Regression** — Predict the AQI value 1 hour into the future given current sensor readings
2. **Binary Classification** — Determine whether air quality will become hazardous (AQI > 150)
3. **Multi-class Classification** — Categorize air quality into 4 health risk tiers

### Input Features

| Feature | Source Sensor | ESP32 Normalization |
|:---|:---|:---|
| PM2.5 (µg/m³) | Sharp GP2Y1010 | Min-Max [0.4, 302.7] → [0, 1] |
| CO (raw ADC) | MQ-7 | Min-Max [104, 3650] → [0, 1] |
| Temperature (°C) | DHT22 | Min-Max [15, 35] → [0, 1] |
| Humidity (%) | DHT22 | Min-Max [40, 95] → [0, 1] |

### Target Variables

| Target | Type | Definition |
|:---|:---|:---|
| `target_future_aqi` | Continuous | `aqi.shift(-1)` — AQI 1 hour later |
| `target_alert` | Binary | 1 if `aqi > 150`, else 0 |
| `target_category` | Categorical (4-class) | 0: Good (≤50), 1: Moderate (51–100), 2: Unhealthy (101–200), 3: Hazardous (>200) |

---

## Model Architecture

### Model 1: Linear Regression (1-Hour AQI Forecaster)

- **Algorithm:** Ordinary Least Squares (OLS) Linear Regression
- **Purpose:** Predict future AQI as a continuous value
- **Training:** 274,224 samples, fitted via `sklearn.linear_model.LinearRegression`
- **Deployment:** Hardcoded weight vector in C++ on ESP32
- **Inference:** Single dot product — `O(4)` floating-point operations

**Deployed C++ Equation:**
```
Future_AQI = 284.2261 × s_pm + 82.0077 × s_co + 0.0337 × s_temp − 0.0661 × s_humid + 59.7454
```

### Model 2: Logistic Regression (Hazard Probability Engine)

- **Algorithm:** Logistic Regression with Sigmoid activation
- **Purpose:** Binary classification — probability of hazardous AQI (>150)
- **Training:** 274,224 samples, `max_iter=1000`, fitted via `sklearn.linear_model.LogisticRegression`
- **Deployment:** Z-score + Sigmoid in C++

**Deployed C++ Equation:**
```
z = 23.5640 × s_pm − 0.3901 × s_co − 0.0083 × s_temp − 0.0110 × s_humid − 4.4767
P(Hazard) = 1 / (1 + exp(−z))
```

### Model 3: Decision Tree Classifier (Health Risk Triage)

- **Algorithm:** CART Decision Tree, `max_depth=3`
- **Purpose:** 4-class health risk categorization
- **Training:** 274,224 samples, fitted via `sklearn.tree.DecisionTreeClassifier`
- **Deployment:** Hardcoded if-else branch tree in C++

**Branch Logic:**
```
if s_pm ≤ 0.11:
    if s_pm ≤ 0.03 → Class 0 (Good)
    else → Class 1 (Moderate)
else:
    if s_pm ≤ 0.15:
        if s_co ≤ 0.05 → Class 1 (Moderate)
        else → Class 2 (Unhealthy)
    else:
        if s_pm ≤ 0.62 → Class 2 (Unhealthy)
        else → Class 3 (Hazardous)
```

### Training Configuration

| Parameter | Value |
|:---|:---|
| Preprocessing | MinMaxScaler (0–1 range) |
| Train/Test Split | Not explicitly split (full dataset training) |
| Cross-validation | Not used |
| Regularization | None (vanilla Linear/Logistic Regression) |
| Decision Tree max_depth | 3 |

---

## Data Processing Pipeline

```
┌─────────────────────────────────────────────────────────────────┐
│                    PYTHON TRAINING PIPELINE                       │
│                                                                   │
│  AQI Bangladesh.csv ──→ Merge with weather data ──→ Drop NaN     │
│         │                    (synthetic)                          │
│         ▼                                                         │
│  Feature Selection: [pm2_5, carbon_monoxide, temp, humidity]      │
│         │                                                         │
│         ▼                                                         │
│  Target Creation:                                                 │
│    • target_future_aqi = aqi.shift(-1)                            │
│    • target_alert = (aqi > 150).astype(int)                       │
│    • target_category = bin(aqi) → [0,1,2,3]                       │
│         │                                                         │
│         ▼                                                         │
│  MinMaxScaler.fit_transform(X) → [0, 1] range                     │
│         │                                                         │
│         ▼                                                         │
│  Train Models → Extract Weights → Print C++ Constants             │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                     ESP32 INFERENCE PIPELINE                      │
│                                                                   │
│  Raw Sensors ──→ Oversampling ──→ EMA Filter ──→ Engineering     │
│  (every 1.5s)     (8-24 samples)    (α=0.15)       Units         │
│         │                                                         │
│         ▼                                                         │
│  EPA AQI Calculation (linear interpolation breakpoints)           │
│         │                                                         │
│         ▼                                                         │
│  Min-Max Normalize → 3× ML Inference → Actuator Update            │
│         │                                                         │
│         ▼                                                         │
│  OLED Refresh + Serial JSON + Firebase PUT (every 3s)             │
└─────────────────────────────────────────────────────────────────┘
```

---

## Installation

### Prerequisites

- **Arduino IDE** (2.x recommended) with ESP32 board support
- **Python 3.14+** with `uv` package manager
- **Google Chrome / Microsoft Edge** (for Web Serial API)
- **Micro-USB data cable**
- Node.js (optional, for local development server)

### 1. Clone the Repository

```bash
git clone https://github.com/aminul01-g/Smart_Air_Guardian.git
cd Smart_Air_Guardian
```

### 2. Set Up Arduino IDE

1. Install Arduino IDE from [arduino.cc](https://www.arduino.cc/en/software)
2. Add ESP32 board URL in **File → Preferences → Additional Board Manager URLs**:
   ```
   https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json
   ```
3. Install ESP32 board: **Tools → Board → Boards Manager →** search "esp32" → Install
4. Install libraries via **Tools → Manage Libraries**:
   - `Adafruit SSD1306` (by Adafruit)
   - `Adafruit GFX` (auto-installed with SSD1306)
   - `DHT sensor library` (by Adafruit)
   - `Adafruit Unified Sensor` (auto-installed with DHT)

### 3. Install USB Driver

- **CP210x**: [Silicon Labs CP210x Driver](https://www.silabs.com/developers/usb-to-uart-bridge-vcp-drivers)
- **CH340**: [WCH CH340 Driver](http://www.wch-ic.com/downloads/CH341SER_ZIP.html)

### 4. Flash the ESP32 Firmware

1. Open `ESP32_Air_Quality/ESP32_Air_Quality.ino` in Arduino IDE
2. Update WiFi credentials (lines 44–45):
   ```cpp
   const char* ssid     = "YOUR_WIFI_SSID";
   const char* password = "YOUR_WIFI_PASSWORD";
   ```
3. Update Firebase host (line 50):
   ```cpp
   const String firebaseHost = "YOUR-PROJECT-default-rtdb.REGION.firebasedatabase.app";
   ```
4. Select board: **Tools → Board → ESP32 Arduino → DOIT ESP32 DEVKIT V1**
5. Select port and click **Upload** (→)

### 5. Set Up the ML Training Environment

```bash
cd ML_Project
uv sync                          # Install dependencies
uv run python train_final_models.py  # Train models and extract C++ weights
```

---

## Configuration

### Firebase Realtime Database Setup

1. Create a Firebase project at [console.firebase.google.com](https://console.firebase.google.com)
2. Enable **Realtime Database** (not Firestore)
3. Set database rules to **test mode** (or configure appropriate rules):
   ```json
   {
     "rules": {
       ".read": true,
       ".write": true
     }
   }
   ```
4. Copy your database URL (format: `PROJECT-ID-default-rtdb.REGION.firebasedatabase.app`)
5. Update `firebaseHost` in `ESP32_Air_Quality.ino`

### Data Structure

```
air-guardian-xxxxx-default-rtdb/
├── telemetry/          # ESP32 pushes sensor + ML data here
│   ├── aqi
│   ├── pm25
│   ├── co
│   ├── co2
│   ├── temp
│   ├── humidity
│   └── future_aqi
├── status/
│   └── online          # Presence heartbeat (true/false)
└── commands/
    └── lastCommand     # C2 instructions from dashboard to ESP32
```

---

## Running the Project

### Running the Hardware Node

1. Assemble the circuit according to the [Hardware Setup Guide](HARDWARE_SETUP_AND_WIRING_GUIDE.md)
2. Connect ESP32 to PC via USB
3. Power on — the OLED displays "Smart Air Node / Edge AI Online"
4. The system runs autonomously: 1.5s sensor polling, 3.0s OLED rotation, 3.0s Firebase sync

### Running the ML Pipeline

```bash
cd ML_Project

# Option 1: Train with existing Master dataset
uv run python train_final_models.py

# Option 2: Generate synthetic weather data then train
uv run python generate_synthetic_master.py
uv run python train_final_models.py

# Option 3: Download real weather data from Open-Meteo (requires API access)
uv run python download_all_data.py
uv run python train_final_models.py

# Option 4: Educational walkthrough
uv run python ML_Training_Masterclass.py
```

### Running the Frontend Dashboard

**Option A: Direct file open (simplest)**
Open `frontend_dashboard.html` in Chrome/Edge.

**Option B: Local HTTP server (recommended for PWA features)**
```bash
python3 -m http.server 8080
# Navigate to http://localhost:8080/frontend_dashboard.html
```

**Option C: Deploy to Netlify/Vercel**
Drag-and-drop the project folder to [Netlify](https://netlify.com) for production hosting.

---

## API Documentation

### ESP32 Local REST API

The ESP32 runs an HTTP server on port 80 (accessible only on the local WiFi network).

#### `GET /api/data`

Returns current telemetry and ML inference results as JSON.

**Response:**
```json
{
  "aqi": 165,
  "pm25": 82.40,
  "co_ppm": 2.10,
  "co2_ppm": 1245,
  "temp_c": 31.2,
  "humidity": 72.0,
  "future_aqi": 172.40,
  "hazard_prob": 84.2,
  "risk_class": 2,
  "oled_power": true,
  "buzzer": false,
  "led_mode": "auto"
}
```

#### `GET /api/cmd?action={action}&val={value}`

Sends a command to the ESP32 hardware.

**Parameters:**

| Parameter | Description | Example |
|:---|:---|:---|
| `action` | Command action | `buzzer`, `oled_power`, `tare_pm25`, `reboot` |
| `val` | Optional value | `1` (on), `0` (off) |

### Web Serial API (USB)

The dashboard communicates with the ESP32 via the Web Serial API at 115200 baud. The ESP32 streams JSON telemetry every 1.5 seconds and accepts text commands.

**Supported Serial Commands:**

| Command | Effect |
|:---|:---|
| `buzzer_on`, `buzzer_off`, `buzzer_auto` | Buzzer control |
| `oled_on`, `oled_off` | OLED power |
| `set_page_0`–`set_page_3` | OLED page lock / auto |
| `led_red`, `led_green`, `led_blue`, `led_off`, `led_auto` | LED mode |
| `led_anode`, `led_cathode` | LED polarity |
| `tare_pm25` | Zero dust calibration |
| `reboot` | Soft MCU restart |
| `test_red_on`, `test_green_on`, `test_blue_on` | Individual LED test |
| `test_all_on` | All LEDs white |
| `test_buzzer` | Buzzer pulse test |

### Firebase C2 Commands

The ESP32 polls `/commands/lastCommand.json` every 1.5 seconds. The dashboard writes commands to this path. Commands are deduplicated by timestamp.

---

## Database

The system uses **Firebase Realtime Database** as the cloud data layer:

- **Telemetry sync:** ESP32 `PUT`s sensor + ML inference data every 3 seconds
- **Command polling:** ESP32 `GET`s `/commands/lastCommand.json` every 1.5 seconds
- **Presence:** ESP32 `PUT`s `true` to `/status/online.json` to indicate liveness
- **Frontend client:** Dashboard listens to Firebase RTDB for real-time updates via the Firebase JS SDK (when configured)

In the browser, a `localStorage`-based vault stores historical telemetry for offline analysis, CSV export, and JSON export.

---

## Deployment

### PWA Deployment

The application is a fully functional Progressive Web App:

1. **Service Worker** (`sw.js`) caches `frontend_dashboard.html`, `app_mobile.css`, and `app_icon.png`
2. **Web App Manifest** (`manifest.json`) enables "Add to Home Screen" on iOS/Android
3. **Offline support:** Cached UI assets load even without network
4. Deploy to any static hosting (Netlify, Vercel, GitHub Pages, Firebase Hosting)

### Firebase Deployment

```bash
npm install -g firebase-tools
firebase init hosting
firebase deploy
```

---

## Example Usage

### Scenario 1: Real-Time Air Quality Monitoring

1. Power on the ESP32 — it boots and begins sensor polling
2. Open the dashboard on any device
3. The **Live Telemetry** pane shows:
   - EPA AQI dial with color-coded status
   - PM2.5, CO, CO₂, temperature, humidity readings
   - 3D particle dispersion simulator
   - Rolling AQI trend chart
   - Edge ML forecast (1h prediction, hazard probability, risk class)

### Scenario 2: Hazard Alert

When AQI exceeds 150 or ML hazard probability exceeds 85%:
1. RGB LED turns **Red** (Unhealthy) or **Magenta** (Hazardous)
2. Active buzzer sounds alarm
3. OLED Page 3 displays "ACTION: PURIFIER ON" or "CLOSE WINDOW"
4. Dashboard hero banner updates with clinical advisory

### Scenario 3: Mitigation Verification

1. Navigate to **Mitigation Engine** pane
2. Click **Lock Baseline** to capture current polluted AQI
3. Activate air purifier
4. Click **Run 30s Live Scan** to retest
5. System calculates: `Improvement (%) = ((Baseline − Retest) / Baseline) × 100`

### Scenario 4: AI Clinical Report

1. Navigate to **AI Clinical Studio** pane
2. Configure Groq API key, clinical persona, and patient profile
3. Click **Generate AI Diagnostic Report**
4. LLM synthesizes a medical-grade report considering PM2.5, CO, humidity, and temperature

---

## Performance

### Inference Performance (ESP32 Edge)

| Model | Latency | RAM | Operations |
|:---|:---|:---|:---|
| Linear Regression | ~0.10 ms | 40 B | 4 MUL + 4 ADD |
| Logistic Regression | ~0.12 ms | 44 B | 4 MUL + 5 ADD + 1 EXP |
| Decision Tree | ~0.04 ms | 24 B | 4–6 comparisons |
| **Total** | **~0.26 ms** | **~108 B** | Simple scalar ops |

### System Performance

| Metric | Value |
|:---|:---|
| Sensor polling interval | 1.5 seconds |
| OLED page rotation | 3.0 seconds |
| Firebase sync interval | 3.0 seconds |
| Firebase C2 poll interval | 1.5 seconds |
| Serial baud rate | 115,200 |
| Free SRAM (typical) | ~294 KB |
| CPU frequency | 240 MHz |
| WiFi connection attempts | 15 × 500 ms |

---

## Limitations

1. **Synthetic Weather Data:** The current `Master_AQI_Weather.csv` uses synthetic (uniform random) temperature, humidity, wind, and rain values. The production-grade `download_all_data.py` pipeline exists but requires Open-Meteo API access without rate limiting.
2. **No Train/Test Split:** The `train_final_models.py` script trains on the full dataset without a holdout test set, so reported accuracy metrics in the dashboard are illustrative rather than validated.
3. **MQ Sensor Calibration:** MQ-135 and MQ-7 gas sensors provide approximate readings using linear mapping from ADC values. Factory calibration with known gas concentrations would improve accuracy.
4. **Single-Point Sensing:** The system measures air quality at a single location. Spatial coverage is limited without multiple nodes.
5. **WiFi Dependency:** Firebase cloud sync requires WiFi connectivity. The system falls back to standalone USB Serial mode but loses cloud features.
6. **CO₂ Measurement:** The `carbon_dioxide` column in the source dataset is 74% missing. The MQ-135 provides approximate CO₂ via linear ADC mapping.
7. **No Authentication:** Firebase Realtime Database rules are set to public read/write. Production deployment should implement proper authentication.
8. **Power:** The system requires continuous USB power. Battery operation is not currently supported.

---

## Future Improvements

- [ ] **Real Weather Data:** Run `download_all_data.py` to replace synthetic weather with actual Open-Meteo historical data
- [ ] **Proper Train/Test Split:** Implement cross-validation and holdout evaluation
- [ ] **Advanced Models:** Evaluate Random Forest, XGBoost, or LSTM for improved accuracy
- [ ] **Multi-Node Mesh:** Deploy multiple ESP32 nodes with inter-node communication
- [ ] **Sensor Calibration:** Factory calibration against reference instruments
- [ ] **Battery Operation:** Deep sleep mode with periodic wake for low-power operation
- [ ] **OTA Updates:** Over-the-air firmware updates via WiFi
- [ ] **Firebase Security:** Implement authentication and security rules
- [ ] **Data Export:** Persistent cloud storage for historical trend analysis
- [ ] **Mobile App:** Native iOS/Android app using the same PWA backend
- [ ] **Multi-Pollutant AQI:** Incorporate CO, NO₂, SO₂, O₃ into a composite AQI
- [ ] **External Sensor Support:** Add wind speed/direction, rain gauge, UV sensor

---

## Research Contribution

Smart Air Guardian demonstrates a practical, end-to-end implementation of **TinyML on resource-constrained microcontrollers** for public health applications. Key contributions include:

1. **Edge-native ML deployment** — Three scikit-learn models extracted and embedded as C++ functions on ESP32, achieving sub-millisecond inference without cloud dependency
2. **Multi-model sensor fusion** — Combining optical (PM2.5), electrochemical (CO), and digital (temp/humidity) sensors with ML for predictive health risk assessment
3. **Bidirectional IoT architecture** — A novel C2 (Command & Control) system allowing remote actuator control via Firebase commands and Web Serial API
4. **Integrated clinical AI** — LLM-powered health diagnostic reports that synthesize real-time sensor telemetry with medical knowledge
5. **Accessible design** — Single-file PWA dashboard requires no build tools, making the system reproducible and deployable by non-experts

---

## Reproducibility

To reproduce the full system:

1. Assemble the hardware per the [wiring guide](HARDWARE_SETUP_AND_WIRING_GUIDE.md)
2. Clone the repository and install dependencies
3. Run the ML training pipeline to generate model weights
4. Flash the ESP32 firmware with the trained weights
5. Open the dashboard in a Web Serial-compatible browser

All training code, model extraction, and firmware are self-contained with no external paid services required (Firebase offers a free tier).

---

## Troubleshooting

| Issue | Solution |
|:---|:---|
| **ESP32 not detected by PC** | Install CP210x/CH340 USB driver; try a different USB cable (data-capable, not charge-only) |
| **Upload fails "Connecting..."** | Hold BOOT button on ESP32 for 2 seconds during upload |
| **OLED shows nothing** | Check I2C connections (SDA→21, SCL→22); verify 3.3V power |
| **DHT reads NaN** | Check 1-Wire connection (GPIO 4); verify 10kΩ pullup; try DHT11 fallback |
| **WiFi won't connect** | Verify SSID/password; check 2.4 GHz band (ESP32 doesn't support 5 GHz) |
| **Firebase sync fails** | Verify `firebaseHost` string (no `https://`, no trailing slash); check database rules |
| **Web Serial not available** | Use Chrome/Edge; ensure the page is served over HTTPS or localhost |
| **Dashboard shows simulation** | Connect ESP32 via USB and click "USB Serial Sync" |
| **ML predictions seem off** | Retrain models with `train_final_models.py`; verify min-max range constants match training data |

---

## Citation

If you use Smart Air Guardian in your research, please cite:

```bibtex
@software{smart_air_guardian,
  author = {Md Aminul Islam Bhuiyan Amin},
  title = {Smart Air Guardian: AI-Powered Edge Computing Air Quality Monitoring System},
  year = {2026},
  url = {https://github.com/aminul01-g/Smart_Air_Guardian}
}
```

---

## License

MIT License. See [LICENSE](LICENSE) for details.

---

*Built with ❤️ for cleaner air in Bangladesh and beyond.*