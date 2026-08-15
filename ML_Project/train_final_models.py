import sys
sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.preprocessing import MinMaxScaler
import warnings
warnings.filterwarnings('ignore')

print("==========================================================")
print(" Training the Edge ML Models for ESP32")
print("==========================================================")

# 1. Load the Master Dataset
print("1. Loading Master_AQI_Weather.csv...")
import os
script_dir = os.path.dirname(os.path.abspath(__file__))
csv_path = os.path.join(script_dir, "Master_AQI_Weather.csv")

try:
    df = pd.read_csv(csv_path)
except FileNotFoundError:
    print("Error: Master dataset not found. Wait for the download script to finish!")
    exit()

# 2. Selecting Features
# NOTE: We downloaded wind and rain, but your ESP32 circuit does NOT have a wind sensor!
# Therefore, we can only train the model on what the ESP32 can physically see: PM2.5, CO, Temp, and Humidity.
features = ['pm2_5', 'carbon_monoxide', 'temperature_2m', 'humidity']

print("2. Cleaning Data & Handling Missing Values...")
# Drop rows where our critical features are missing
df = df.dropna(subset=features + ['aqi']).copy()

# 3. Creating the Targets
print("3. Creating the 3 Prediction Targets...")
# Target 1: Predict exact future AQI (1 hour from now)
df['target_future_aqi'] = df['aqi'].shift(-1)

# Target 2: Emergency Alert (Is AQI > 150?)
df['target_alert'] = (df['aqi'] > 150).astype(int)

# Target 3: Risk Category (0=Good, 1=Moderate, 2=Unhealthy, 3=Hazardous)
conditions = [
    (df['aqi'] <= 50),
    (df['aqi'] > 50) & (df['aqi'] <= 100),
    (df['aqi'] > 100) & (df['aqi'] <= 200),
    (df['aqi'] > 200)
]
df['target_category'] = np.select(conditions, [0, 1, 2, 3], default=0)

df = df.dropna() # Drop the last shifted row

# 4. Scaling the Data for the ESP32 (0.0 to 1.0)
X = df[features]
scaler = MinMaxScaler()
X_scaled = scaler.fit_transform(X)

print("\n4.TRAINING THE 3 AI MODELS ON", len(df), "ROWS OF DATA!")
# Train Linear Regression
lin_model = LinearRegression()
lin_model.fit(X_scaled, df['target_future_aqi'])
print("   Linear Regression Trained.")

# Train Logistic Regression
log_model = LogisticRegression(max_iter=1000)
log_model.fit(X_scaled, df['target_alert'])
print("   Logistic Regression Trained.")

# Train Decision Tree
tree_model = DecisionTreeClassifier(max_depth=3)
tree_model.fit(X_scaled, df['target_category'])
print("   Decision Tree Trained.")

print("\n==========================================================")
print("C++ EXTRACTION FOR ESP32_Air_Quality.ino")
print("==========================================================")
weights = lin_model.coef_
intercept = lin_model.intercept_

print(f"""
// COPY AND PASTE THIS EXACT CODE INTO YOUR ESP32 SKETCH!

// 1. Min-Max Scaler Constants (from Python)
const float PM25_MIN = {X['pm2_5'].min():.2f};
const float PM25_MAX = {X['pm2_5'].max():.2f};
const float CO_MIN = {X['carbon_monoxide'].min():.2f};
const float CO_MAX = {X['carbon_monoxide'].max():.2f};
const float TEMP_MIN = {X['temperature_2m'].min():.2f};
const float TEMP_MAX = {X['temperature_2m'].max():.2f};
const float HUMID_MIN = {X['humidity'].min():.2f};
const float HUMID_MAX = {X['humidity'].max():.2f};

// 2. The Linear Regression AI Brain
float predictFutureAQI(float raw_pm25, float raw_co, float raw_temp, float raw_humid) {{
    // Scale the inputs to 0.0 - 1.0
    float s_pm25 = (raw_pm25 - PM25_MIN) / (PM25_MAX - PM25_MIN);
    float s_co = (raw_co - CO_MIN) / (CO_MAX - CO_MIN);
    float s_temp = (raw_temp - TEMP_MIN) / (TEMP_MAX - TEMP_MIN);
    float s_humid = (raw_humid - HUMID_MIN) / (HUMID_MAX - HUMID_MIN);

    // AI Math Equation (Weights and Intercept)
    float future_aqi = ({weights[0]:.4f} * s_pm25) + 
                       ({weights[1]:.4f} * s_co) + 
                       ({weights[2]:.4f} * s_temp) + 
                       ({weights[3]:.4f} * s_humid) + 
                       ({intercept:.4f});
                       
    return future_aqi;
}}
""")
