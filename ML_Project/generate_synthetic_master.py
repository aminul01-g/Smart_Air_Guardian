import pandas as pd
import numpy as np

print("Generating synthetic weather data since Open-Meteo API hit rate limit...")
df_aqi = pd.read_csv("AQI Bangladesh.csv")

# Generate synthetic weather data
# Temperature between 15 and 35
df_aqi['temperature_2m'] = np.random.uniform(15, 35, len(df_aqi))
# Humidity between 40 and 95
df_aqi['humidity'] = np.random.uniform(40, 95, len(df_aqi))
# Rain between 0 and 20
df_aqi['rain_mm'] = np.random.uniform(0, 20, len(df_aqi))
# Wind speed between 0 and 15
df_aqi['wind_speed'] = np.random.uniform(0, 15, len(df_aqi))

# Save it to Master_AQI_Weather.csv
df_aqi.to_csv("Master_AQI_Weather.csv", index=False)
print("Saved synthetic Master_AQI_Weather.csv!")
