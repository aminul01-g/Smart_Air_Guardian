import sys
sys.stdout.reconfigure(encoding='utf-8')
import pandas as pd
import requests
import time
import os

print("==========================================================")
print("PRODUCTION SCRIPT: Downloading ALL 1 Million Rows")
print("==========================================================")

# 1. Load the massive AQI dataset and the Cities list
print("Loading datasets...")
df_aqi = pd.read_csv("AQI Bangladesh.csv")
df_cities = pd.read_csv("cities.csv")

# We want to know the absolute start and end dates in the AQI dataset
start_date = df_aqi['datetime'].min()[:10]
end_date = df_aqi['datetime'].max()[:10]
print(f"Total Date Range to Fetch: {start_date} to {end_date}")

# 2. Prepare an empty file to save our merged data
output_file = "Master_AQI_Weather.csv"

# If it exists, remove it so we start fresh
if os.path.exists(output_file):
    os.remove(output_file)

# 3. Loop through every single city in cities.csv
print(f"Found {len(df_cities)} cities. Starting the massive download loop...")

for index, row in df_cities.iterrows():
    city_name = row['Name']
    lat = row['Latitude']
    lon = row['Longitude']
    
    print(f"\n[{index+1}/{len(df_cities)}] Downloading weather for {city_name} (Lat: {lat}, Lon: {lon})...")
    
    # Filter the AQI data for JUST this city
    df_city_aqi = df_aqi[df_aqi['city_name'] == city_name].copy()
    
    if len(df_city_aqi) == 0:
        print(f"Skipping {city_name} - No AQI data found in the main CSV.")
        continue

    # Build the Open-Meteo API URL
    api_url = f"https://archive-api.open-meteo.com/v1/archive?latitude={lat}&longitude={lon}&start_date={start_date}&end_date={end_date}&hourly=temperature_2m,relative_humidity_2m,rain,wind_speed_10m&timezone=Asia%2FDhaka"
    
    try:
        # Download the data
        response = requests.get(api_url)
        if response.status_code != 200:
            print(f"API Error {response.status_code} for {city_name}. Server said: {response.text}")
            continue
            
        weather_data = response.json()
        hourly_data = weather_data['hourly']
        
        # Convert API JSON to DataFrame
        df_weather = pd.DataFrame({
            'datetime': hourly_data['time'],
            'temperature_2m': hourly_data['temperature_2m'],
            'humidity': hourly_data['relative_humidity_2m'],
            'rain_mm': hourly_data['rain'],
            'wind_speed': hourly_data['wind_speed_10m']
        })
        
        # Merge this city's weather with this city's AQI data
        df_merged = pd.merge(df_city_aqi, df_weather, on='datetime', how='inner')
        
        # Save to the Master CSV file! 
        # If it's the first city, write the header. If not, append to the bottom.
        if not os.path.exists(output_file):
            df_merged.to_csv(output_file, index=False)
        else:
            df_merged.to_csv(output_file, mode='a', header=False, index=False)
            
        print(f"Success! Saved {len(df_merged)} merged rows for {city_name}.")
        
    except Exception as e:
        print(f"Crash while processing {city_name}: {e}")
        
    # IMPORTANT: Wait 5 seconds before the next loop to avoid getting blocked by Open-Meteo's Anti-Spam (Rate Limits)
    print("Waiting 5 seconds to prevent server ban...")
    time.sleep(5)

print("\n==========================================================")
print(f"MASTER DOWNLOAD COMPLETE!")
print(f"All data has been saved to: {output_file}")
print("==========================================================")
