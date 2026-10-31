import requests
import pandas as pd

API_URL = "https://archive-api.open-meteo.com/v1/archive"


def download_weather_data(latitude, longitude, start_date, end_date):
    """
    Download daily maximum and minimum temperatures from Open-Meteo.
    """

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "start_date": start_date,
        "end_date": end_date,
        "daily": "temperature_2m_max,temperature_2m_min",
        "timezone": "auto",
        "models": "era5"
    }

    response = requests.get(API_URL, params=params, timeout=60)
    response.raise_for_status()

    data = response.json()

    df = pd.DataFrame({
        "date": data["daily"]["time"],
        "temperature_max": data["daily"]["temperature_2m_max"],
        "temperature_min": data["daily"]["temperature_2m_min"]
    })

    return df