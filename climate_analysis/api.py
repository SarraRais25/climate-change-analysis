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
        "daily":  (
            "temperature_2m_max,"
            "temperature_2m_min,"
            "temperature_2m_mean,"
            "precipitation_sum"
        ),
        "timezone": "auto",
        "models": "era5"
    }

    response = requests.get(API_URL, params=params, timeout=180)
    response.raise_for_status()

    print("Status code:", response.status_code)
    print("Response type:", response.headers.get("Content-Type"))
    print("Response preview:", response.text[:500])

    data = response.json()
    df = pd.DataFrame({
        "date": data["daily"]["time"],
        "temperature_max": data["daily"]["temperature_2m_max"],
        "temperature_min": data["daily"]["temperature_2m_min"],
        "temperature_mean": data["daily"]["temperature_2m_mean"],
        "precipitation": data["daily"]["precipitation_sum"]
    })
    return df