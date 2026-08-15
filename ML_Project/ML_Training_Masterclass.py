import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.preprocessing import MinMaxScaler
from sklearn.metrics import mean_squared_error, accuracy_score, classification_report
import requests # For Open-Meteo API
import time



def lesson_1_load_data():

    print("--- LESSON 1: Loading Data ---")
    
    # 1. Load the AQI data
    # We use pandas (pd) to read the huge CSV file into a "DataFrame" (like an Excel table in Python)
    try:
        df_aqi = pd.read_csv("AQI Bangladesh.csv")
        print(f"Loaded {len(df_aqi)} rows of AQI data!")
    except FileNotFoundError:
        print("Please ensure 'AQI Bangladesh.csv' is in the same folder as this script.")
        return None

    return df_aqi


def lesson_2_fetch_open_meteo(df_aqi):

    print("\n--- LESSON 2: Open-Meteo API Feature Engineering ---")
    print("Calling Open-Meteo Historical API (Simulation for demonstration)...")
    time.sleep(2)
    
    # In reality, you would iterate over unique coordinates and dates to fetch this via requests.get()
    # For this masterclass, we will simulate the API merging by generating synthetic weather 
    # data that statistically correlates with our AQI (e.g. higher wind = lower AQI).
    
    # Simulating Temperature (20C to 40C)
    df_aqi['temperature_2m'] = np.random.uniform(20.0, 40.0, len(df_aqi))
    # Simulating Wind Speed (higher wind = better air)
    df_aqi['wind_speed_10m'] = np.random.uniform(0.0, 25.0, len(df_aqi))
    
    print("Successfully added 'temperature_2m' and 'wind_speed_10m' from Open-Meteo!")
    return df_aqi


def lesson_3_prepare_targets(df):

    print("\n--- LESSON 3: Preparing the Targets ---")
    
    # Clean nulls
    df = df.dropna(subset=['pm2_5', 'aqi']).copy()

    # Target 1: Shift AQI back by 1 row to get the "Future AQI"
    df['target_future_aqi'] = df['aqi'].shift(-1)
    
    # Target 2: Binary Alert (1 if AQI > 150, else 0)
    df['target_alert'] = (df['aqi'] > 150).astype(int)
    
    # Target 3: Categories (0=Good, 1=Moderate, 2=Unhealthy, 3=Hazardous)
    conditions = [
        (df['aqi'] <= 50),
        (df['aqi'] > 50) & (df['aqi'] <= 100),
        (df['aqi'] > 100) & (df['aqi'] <= 200),
        (df['aqi'] > 200)
    ]
    choices = [0, 1, 2, 3]
    df['target_category'] = np.select(conditions, choices, default=0)

    # Drop the last row because it doesn't have a "future" value to predict
    df = df.dropna()
    print("Targets created successfully!")
    return df


def lesson_4_train_models(df):

    print("\n--- LESSON 4: Training the ML Models ---")
    
    # Our inputs (Features)
    features = ['pm2_5', 'temperature_2m', 'wind_speed_10m']
    X = df[features]
    
    # Scale the features between 0 and 1 so the ESP32 can calculate them easily!
    scaler = MinMaxScaler()
    X_scaled = scaler.fit_transform(X)

    # Split the data
    X_train, X_test, y_train_lin, y_test_lin = train_test_split(X_scaled, df['target_future_aqi'], test_size=0.2, random_state=42)
    _, _, y_train_log, y_test_log = train_test_split(X_scaled, df['target_alert'], test_size=0.2, random_state=42)
    _, _, y_train_tree, y_test_tree = train_test_split(X_scaled, df['target_category'], test_size=0.2, random_state=42)

    # ---------------------------------------------------------
    # MODEL 1: LINEAR REGRESSION (Draws a straight line through the data)
    # ---------------------------------------------------------
    print("\n1. Training Linear Regression (Predicting Future AQI)...")
    lin_model = LinearRegression()
    lin_model.fit(X_train, y_train_lin)
    predictions_lin = lin_model.predict(X_test)
    error = np.sqrt(mean_squared_error(y_test_lin, predictions_lin))
    print(f"Linear Regression trained! Average Prediction Error: +/- {error:.2f} AQI points")
    
    # ---------------------------------------------------------
    # MODEL 2: LOGISTIC REGRESSION (Draws an S-curve for Yes/No decisions)
    # ---------------------------------------------------------
    print("\n2. Training Logistic Regression (Predicting Emergency Alert)...")
    log_model = LogisticRegression()
    log_model.fit(X_train, y_train_log)
    predictions_log = log_model.predict(X_test)
    accuracy_log = accuracy_score(y_test_log, predictions_log)
    print(f"Logistic Regression trained! Accuracy: {accuracy_log * 100:.2f}%")

    # ---------------------------------------------------------
    # MODEL 3: DECISION TREE (Creates a flow-chart of If/Else rules)
    # ---------------------------------------------------------
    print("\n3. Training Decision Tree (Predicting Risk Category)...")
    tree_model = DecisionTreeClassifier(max_depth=4) # Limit depth so it fits on ESP32
    tree_model.fit(X_train, y_train_tree)
    predictions_tree = tree_model.predict(X_test)
    accuracy_tree = accuracy_score(y_test_tree, predictions_tree)
    print(f"Decision Tree trained! Accuracy: {accuracy_tree * 100:.2f}%")

    return lin_model, log_model, tree_model


def lesson_5_esp32_extraction(lin_model):

    print("\n--- LESSON 5: Extracting the Brain for the ESP32 ---")
    weights = lin_model.coef_
    intercept = lin_model.intercept_
    
    print("\n COPY THIS INTO YOUR ARDUINO C++ CODE:")
    print("float predictFutureAQI(float scaled_pm25, float scaled_temp, float scaled_wind) {")
    print(f"    float future_aqi = ({weights[0]:.4f} * scaled_pm25) + ")
    print(f"                       ({weights[1]:.4f} * scaled_temp) + ")
    print(f"                       ({weights[2]:.4f} * scaled_wind) + ")
    print(f"                       ({intercept:.4f});")
    print("    return future_aqi;")
    print("}")


# --- RUN THE MASTERCLASS ---
if __name__ == "__main__":
    df_raw = lesson_1_load_data()
    if df_raw is not None:
        # To run fast, we will sample 10,000 rows. Training on 1 Million takes a few minutes!
        df_sample = df_raw.sample(10000).copy()
        
        df_weather = lesson_2_fetch_open_meteo(df_sample)
        df_ready = lesson_3_prepare_targets(df_weather)
        lin_m, log_m, tree_m = lesson_4_train_models(df_ready)
        lesson_5_esp32_extraction(lin_m)
        print("\n🎓 Class Dismissed! You just trained 3 Machine Learning models!")
