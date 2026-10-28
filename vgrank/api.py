
import requests
import pandas as pd
from pathlib import Path

url = "https://archive-api.open-meteo.com/v1/archive"

params = {
    "latitude": 45.4642,
    "longitude": 9.1900,
    "start_date": "2024-01-01",
    "end_date": "2024-01-07",
    "daily": "temperature_2m_max,temperature_2m_min",
    "timezone": "Europe/Rome"
}

response = requests.get(url, params=params, timeout=30)
response.raise_for_status()

data = response.json()

df = pd.DataFrame({
    "date": data["daily"]["time"],
    "temperature_max": data["daily"]["temperature_2m_max"],
    "temperature_min": data["daily"]["temperature_2m_min"]
})

output_path = Path(__file__).resolve().parents[1] / "data" / "milan_weather.csv"
output_path.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(output_path, index=False)

print(df)
print(f"\nData saved to: {output_path}")
