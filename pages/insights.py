
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

from climate_analysis.collection import load_weather_data
from climate_analysis import analysis, plots


# --------------------------------------------------
# 1. Available cities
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
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# 4. Sidebar
# --------------------------------------------------

with st.sidebar:

    st.title("🌍 Climate Explorer")
    st.write("Explore historical climate patterns.")

    st.divider()

    selected_city = st.selectbox(
        "Select a city",
        options=list(cities.keys())
    )

    st.divider()

    st.caption("Data source: Open-Meteo Historical Weather API")
    st.caption("Weather dataset: ERA5 reanalysis")


# --------------------------------------------------
# 5. Load selected city
# --------------------------------------------------

df = load_data(cities[selected_city])


# --------------------------------------------------
# 6. Page header
# --------------------------------------------------

st.markdown(f"""
<div class="hero">
    <h1>🌍 Climate Insights</h1>
    <p>
        Explore historical climate patterns and identify
        changes in temperature over time in {selected_city}.
    </p>
</div>
""", unsafe_allow_html=True)

st.caption(
    f"Data coverage: {df['date'].min():%Y} – {df['date'].max():%Y}"
)


# --------------------------------------------------
# 7. Analysis navigation
# --------------------------------------------------

section = st.radio(
    "Explore climate analysis",
    [
        "🔥 Temperature Anomalies",
        "🍂 Seasonal Analysis",
        "🌡️ Hot Days",
        "📊 Statistics"
    ],
    horizontal=True,
    label_visibility="collapsed"
)


# --------------------------------------------------
# 8. Chart display
# --------------------------------------------------

def show_chart(fig):
    st.pyplot(fig, width="stretch")
    plt.close(fig)


# --------------------------------------------------
# 9. Temperature anomalies
# --------------------------------------------------

if section == "🔥 Temperature Anomalies":

    st.subheader("Temperature Anomalies")

    st.caption(
        "Temperature differences compared with the 1991–2020 reference period."
    )

    anomalies = analysis.calculate_temperature_anomalies(df)

    fig, ax = plots.plot_temperature_anomalies(anomalies)

    show_chart(fig)


# --------------------------------------------------
# 10. Seasonal analysis
# --------------------------------------------------

elif section == "🍂 Seasonal Analysis":

    st.subheader("Average Temperature by Season")

    st.caption(
        "Compare average temperatures across winter, spring, summer and autumn."
    )

    seasonal_average = analysis.calculate_seasonal_average(df)

    seasonal_average = seasonal_average.reindex(
        ["Winter", "Spring", "Summer", "Autumn"]
    )

    fig, ax = plots.plot_seasonal_average(seasonal_average)

    show_chart(fig)


# --------------------------------------------------
# 11. Hot days
# --------------------------------------------------

elif section == "🌡️ Hot Days":

    st.subheader("Number of Hot Days per Year")

    st.caption(
        "Number of days when maximum temperature exceeded "
        "the city's 95th percentile threshold for 1991–2020."
    )

    hot_days = analysis.calculate_hot_days(df)

    fig, ax = plots.plot_hot_days(hot_days)

    show_chart(fig)


# --------------------------------------------------
# 12. Temperature statistics
# --------------------------------------------------

elif section == "📊 Statistics":

    st.subheader("Temperature Statistics")

    st.caption(
        "Statistical summary of daily mean temperatures "
        "across the selected historical period."
    )

    statistics = analysis.calculate_temperature_statistics(df)

    statistics_table = pd.DataFrame({
        "Measure": [
            "Mean",
            "Median",
            "Standard Deviation",
            "Minimum",
            "25th Percentile",
            "75th Percentile",
            "Maximum"
        ],
        "Temperature (°C)": [
            statistics["mean"],
            statistics["50%"],
            statistics["std"],
            statistics["min"],
            statistics["25%"],
            statistics["75%"],
            statistics["max"]
        ]
    })

    statistics_table["Temperature (°C)"] = (
        statistics_table["Temperature (°C)"].round(2)
    )

    st.dataframe(
        statistics_table,
        hide_index=True,
        width="stretch"
    )
