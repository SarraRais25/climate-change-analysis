
import streamlit as st
import pandas as pd

from climate_analysis.collection import load_weather_data
from climate_analysis.analysis import calculate_average_temperature

st.title("🌍 Climate Change Dashboard")

st.write(
    "Explore historical climate data and temperature trends "
    "in Milan, Tunis and Dubai."
)

cities = {
    "Milan": "milan_weather.csv",
    "Tunis": "tunis_weather.csv",
    "Dubai": "dubai_weather.csv"
}

columns = st.columns(3)

for column, (city, filename) in zip(columns, cities.items()):

    df = load_weather_data(filename)

    average_temp = calculate_average_temperature(df)

    dates = pd.to_datetime(df["date"])

    with column:
        st.subheader(city)
        st.metric("Average temperature", f"{average_temp:.1f} °C")
        st.metric("Daily records", f"{len(df):,}")
        st.caption(
            f"Period: {dates.min():%Y} – {dates.max():%Y}"
        )
