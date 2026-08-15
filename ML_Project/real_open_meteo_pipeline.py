import pandas as pd
import requests
import json

print("==========================================================")
print("REAL WORLD DATA ENGINEERING: Open-Meteo API Integration")
print("==========================================================")
print("In the real world, you cannot just invent weather data.")
print("We must connect to an external server (Open-Meteo) to download the exact")
print("temperature and wind speed for Dhaka on the dates our sensors were running.\n")

# 1. Load a small chunk of our real data (First 500 rows for Azimpur, Dhaka)
print("1. Loading our local AQI dataset...")
try:
    df_aqi = pd.read_csv("AQI Bangladesh.csv", nrows=500)
    print(f"Loaded {len(df_aqi)} rows of data successfully.")
except Exception as e:
    print("Error loading CSV:", e)
    exit()

# Extract the Start and End dates from our dataset so we know what to ask the API for
start_date = df_aqi['datetime'].iloc[0][:10]  # Gets "2022-08-05"
end_date = df_aqi['datetime'].iloc[-1][:10]   # Gets the last date in the chunk
lat = 23.7298
lon = 90.3854

print(f"\n2. Our AQI data is for Dhaka (Lat: {lat}, Lon: {lon})")
print(f"   Date Range: {start_date} to {end_date}")

# 2. Build the API URL for Open-Meteo
print("\n3. Building the Request to the Open-Meteo Server...")
# We are asking for: Temperature, Relative Humidity, Wind Speed, and Rain
api_url = f"https://archive-api.open-meteo.com/v1/archive?latitude={lat}&longitude={lon}&start_date={start_date}&end_date={end_date}&hourly=temperature_2m,relative_humidity_2m,rain,wind_speed_10m&timezone=Asia%2FDhaka"

print(f"API Endpoint URL: {api_url}")

# 3. Download the Data
print("\n4. Downloading Historical Weather Data from Germany (Open-Meteo)...")
try:
    response = requests.get(api_url)
    weather_data = response.json()
    print("Download Complete!")
except Exception as e:
    print("Failed to download data. Ensure you have internet connection.")
    exit()

# 4. Convert the JSON API response into a Pandas DataFrame
print("\n5. Converting JSON Data into a Pandas DataFrame...")
hourly_data = weather_data['hourly']
df_weather = pd.DataFrame({
    'datetime': hourly_data['time'],
    'temperature_2m': hourly_data['temperature_2m'],
    'humidity': hourly_data['relative_humidity_2m'],
    'rain_mm': hourly_data['rain'],
    'wind_speed': hourly_data['wind_speed_10m']
})

print("Weather Data Preview:")
print(df_weather.head(3))

# 5. The Magic: Merging the Datasets together!
print("\n6. THE MERGE (Joining Chemical Data with Weather Data)...")
# We join them based on the exact same hour and date!
df_final = pd.merge(df_aqi, df_weather, on='datetime', how='inner')

print("\nSUCCESS! Look at our new Master Dataset:")
# Display the columns: pm2.5 and AQI (from our CSV) combined with Temp and Wind (from the API)
print(df_final[['datetime', 'pm2_5', 'aqi', 'temperature_2m', 'wind_speed']].head(5))

print("\n==========================================================")
print("successfully built a Data Pipeline!")
print("This master dataset is now ready to be fed into the Machine Learning algorithms.")
print("==========================================================")
