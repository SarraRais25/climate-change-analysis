
import streamlit as st
import pandas as pd

from climate_analysis.collection import load_weather_data

st.title("📂 Explore Historical Weather Data")

st.write(
    "Select a city to explore its historical daily weather observations."
)

# Available cities
cities = {
    "Milan": "milan_weather.csv",
    "Tunis": "tunis_weather.csv",
    "Dubai": "dubai_weather.csv"
}

# Select a city
selected_city = st.selectbox("Choose a city", list(cities.keys()))

# Load the selected dataset
df = load_weather_data(cities[selected_city])

df["date"] = pd.to_datetime(df["date"])
df["year"] = df["date"].dt.year

# Filter by year
years = sorted(df["year"].unique())

selected_years = st.slider(
    "Select year range",
    min_value=int(min(years)),
    max_value=int(max(years)),
    value=(int(min(years)), int(max(years)))
)

filtered_df = df[
    (df["year"] >= selected_years[0]) &
    (df["year"] <= selected_years[1])
]

# Display information
st.subheader(f"{selected_city} Weather Data")

col1, col2, col3 = st.columns(3)

col1.metric("Total records", f"{len(filtered_df):,}")
col2.metric("First year", selected_years[0])
col3.metric("Last year", selected_years[1])

# Display dataset
st.dataframe(filtered_df, width="stretch", hide_index=True)

# Download filtered data
st.download_button(
    "Download CSV",
    data=filtered_df.to_csv(index=False),
    file_name=f"{selected_city.lower()}_weather_filtered.csv",
    mime="text/csv"
)
