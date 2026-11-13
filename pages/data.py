
import streamlit as st
import pandas as pd

from climate_analysis.collection import load_weather_data


# --------------------------------------------------
# 1. Available datasets
# --------------------------------------------------

cities = {
    "Milan": "milan_weather.csv",
    "Tunis": "tunis_weather.csv",
    "Dubai": "dubai_weather.csv"
}


# --------------------------------------------------
# 2. Load data
# --------------------------------------------------

@st.cache_data
def load_data(filename):
    df = load_weather_data(filename)
    df["date"] = pd.to_datetime(df["date"])
    return df


# --------------------------------------------------
# 3. Page styling
# --------------------------------------------------

st.markdown("""
<style>
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    .hero {
        padding: 1.8rem;
        border-radius: 16px;
        background: linear-gradient(120deg, #0f766e, #155e75);
        color: white;
        margin-bottom: 1.5rem;
    }

    .hero h1 {
        color: white;
        margin-bottom: 0.4rem;
    }

    .hero p {
        color: #e0f2f1;
        margin-bottom: 0;
    }

    div[data-testid="stMetric"] {
        background: rgba(128, 128, 128, 0.08);
        border: 1px solid rgba(128, 128, 128, 0.15);
        padding: 16px;
        border-radius: 12px;
    }
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# 4. Page header
# --------------------------------------------------

st.markdown("""
<div class="hero">
    <h1>📂 Historical Weather Explorer</h1>
    <p>
        Explore daily weather records, inspect historical observations
        and download datasets for different cities.
    </p>
</div>
""", unsafe_allow_html=True)


# --------------------------------------------------
# 5. Sidebar filters
# --------------------------------------------------

with st.sidebar:

    st.title("🌍 Climate Explorer")
    st.caption("Explore the historical weather datasets.")

    st.divider()

    selected_city = st.selectbox(
        "Select a city",
        options=list(cities.keys())
    )

    df = load_data(cities[selected_city])

    min_year = int(df["date"].dt.year.min())
    max_year = int(df["date"].dt.year.max())

    selected_years = st.slider(
        "Select year range",
        min_value=min_year,
        max_value=max_year,
        value=(min_year, max_year)
    )

    st.divider()

    st.caption("Source: Open-Meteo Historical Weather API")
    st.caption("Weather dataset: ERA5 reanalysis")


# --------------------------------------------------
# 6. Filter selected dataset
# --------------------------------------------------

filtered_df = df[
    df["date"].dt.year.between(*selected_years)
].copy()


if filtered_df.empty:
    st.warning("No weather records found for this selection.")
    st.stop()


# --------------------------------------------------
# 7. Dataset information
# --------------------------------------------------

st.subheader(f"📍 {selected_city} Dataset")

st.caption(
    f"Daily observations from {selected_years[0]} "
    f"to {selected_years[1]}."
)

total_records = len(filtered_df)
missing_values = int(filtered_df.isna().sum().sum())

col1, col2 = st.columns(2)

col1.metric(
    "Total Records",
    f"{total_records:,}"
)

col2.metric(
    "Missing Values",
    f"{missing_values:,}"
)

st.divider()


# --------------------------------------------------
# 8. Daily weather records
# --------------------------------------------------

st.subheader("📋 Daily Weather Records")

st.caption(
    "Browse the original daily observations for the selected city."
)

st.write(f"**{total_records:,} records found**")


st.dataframe(
    filtered_df,
    width="stretch",
    hide_index=True,
    column_config={
        "date": st.column_config.DateColumn(
            "Date",
            format="YYYY-MM-DD"
        ),
        "temperature_max": st.column_config.NumberColumn(
            "Maximum Temperature (°C)",
            format="%.1f"
        ),
        "temperature_min": st.column_config.NumberColumn(
            "Minimum Temperature (°C)",
            format="%.1f"
        ),
        "temperature_mean": st.column_config.NumberColumn(
            "Mean Temperature (°C)",
            format="%.1f"
        ),
        "precipitation": st.column_config.NumberColumn(
            "Precipitation (mm)",
            format="%.1f"
        )
    }
)


# --------------------------------------------------
# 9. Download filtered dataset
# --------------------------------------------------

st.divider()

st.download_button(
    label="⬇️ Download filtered dataset (CSV)",
    data=filtered_df.to_csv(index=False),
    file_name=(
        f"{selected_city.lower()}_weather_"
        f"{selected_years[0]}-{selected_years[1]}.csv"
    ),
    mime="text/csv",
    type="primary"
)
