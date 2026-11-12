
import streamlit as st

from climate_analysis.collection import load_weather_data
from climate_analysis import analysis, plots

st.title("📊 Climate Insights")

cities = {
    "Milan": "milan_weather.csv",
    "Tunis": "tunis_weather.csv",
    "Dubai": "dubai_weather.csv"
}

selected_city = st.selectbox("Choose a city", list(cities.keys()))
df = load_weather_data(cities[selected_city])

tab_trends, tab_statistics = st.tabs([
    "Temperature Trends",
    "Temperature Statistics"
])

with tab_trends:
    st.subheader("Yearly Average Temperature")
    fig, ax = plots.plot_yearly_average(df)
    st.pyplot(fig)

    st.subheader("Temperature Anomalies (1991–2020)")
    anomalies = analysis.calculate_temperature_anomalies(df)
    fig, ax = plots.plot_temperature_anomalies(anomalies)
    st.pyplot(fig)

    st.subheader("Daily Temperature Evolution")
    fig, ax = plots.plot_daily_temperatures(df)
    st.pyplot(fig)

with tab_statistics:
    statistics = analysis.calculate_temperature_statistics(df)

    col1, col2, col3 = st.columns(3)
    col1.metric("Average", f"{statistics['mean']:.2f} °C")
    col2.metric("Minimum", f"{statistics['min']:.2f} °C")
    col3.metric("Maximum", f"{statistics['max']:.2f} °C")
