
import streamlit as st
import pandas as pd
import altair as alt

from climate_analysis.collection import load_weather_data


# --------------------------------------------------
# 1. Load climate datasets
# --------------------------------------------------

cities = {
    "Milan": "milan_weather.csv",
    "Tunis": "tunis_weather.csv",
    "Dubai": "dubai_weather.csv"
}


@st.cache_data
def load_data(filename):
    df = load_weather_data(filename)
    df["date"] = pd.to_datetime(df["date"])
    df["year"] = df["date"].dt.year
    return df


city_data = {
    city: load_data(filename)
    for city, filename in cities.items()
}


# --------------------------------------------------
# 2. Exclude the incomplete final year
# --------------------------------------------------

last_year = min(
    df["year"].max()
    for df in city_data.values()
)

last_complete_year = last_year - 1

complete_data = {
    city: df[df["year"] <= last_complete_year].copy()
    for city, df in city_data.items()
}


# --------------------------------------------------
# 3. Calculate city comparisons
# --------------------------------------------------

average_temperatures = {
    city: df["temperature_mean"].mean()
    for city, df in complete_data.items()
}

temperature_comparison = pd.DataFrame({
    "Average Temperature (°C)": average_temperatures
})


yearly_comparison = pd.DataFrame({
    city: df.groupby("year")["temperature_mean"].mean()
    for city, df in complete_data.items()
})


# --------------------------------------------------
# 4. Page styling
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
# 5. Dashboard header
# --------------------------------------------------

st.markdown("""
<div class="hero">
    <h1>🌍 Climate Change Dashboard</h1>
    <p>
        Compare historical climate patterns across Milan,
        Tunis and Dubai.
    </p>
</div>
""", unsafe_allow_html=True)


# --------------------------------------------------
# 6. Average temperature comparison
# --------------------------------------------------

st.subheader("🌡️ Climate at a Glance")

st.caption(
    f"Average daily mean temperature across the three cities "
    f"({min(df['year'].min() for df in complete_data.values())}"
    f"–{last_complete_year})."
)

col1, col2, col3 = st.columns(3)

for column, (city, temperature) in zip(
    [col1, col2, col3],
    average_temperatures.items()
):
    column.metric(
        city,
        f"{temperature:.1f} °C"
    )


st.divider()


# --------------------------------------------------
# 7. Compare average temperatures
# --------------------------------------------------

st.subheader("City Temperature Comparison")

st.write(
    "Which city has the highest average temperature "
    "over the complete historical period?"
)

st.bar_chart(
    temperature_comparison,
    horizontal=True,
    x_label="Average temperature (°C)"
)



# --------------------------------------------------
# 8. Compare yearly temperature evolution
# --------------------------------------------------

st.divider()

st.subheader("📈 Historical Temperature Evolution")

st.write(
    "Compare how annual average temperatures have evolved "
    "in the three cities over time."
)

# Prepare data for the chart
chart_data = (
    yearly_comparison
    .reset_index()
    .melt(
        id_vars="year",
        var_name="City",
        value_name="Average Temperature"
    )
)

# Create the chart
temperature_chart = alt.Chart(chart_data).mark_line(
    strokeWidth=2.5
).encode(

    x=alt.X(
        "year:Q",
        title="Year",
        scale=alt.Scale(
            domain=[
                int(chart_data["year"].min()),
                int(chart_data["year"].max())
            ],
            nice=False
        ),
        axis=alt.Axis(
            format="d",
            tickMinStep=5
        )
    ),

    y=alt.Y(
        "Average Temperature:Q",
        title="Average Temperature (°C)"
    ),

    color=alt.Color(
        "City:N",
        title="City",
        scale=alt.Scale(
            domain=["Dubai", "Milan", "Tunis"],
            range=["#0875D1", "#69BFFF", "#FF4545"]
        )
    ),

    tooltip=[
        alt.Tooltip("year:Q", title="Year", format="d"),
        alt.Tooltip("City:N", title="City"),
        alt.Tooltip(
            "Average Temperature:Q",
            title="Temperature",
            format=".2f"
        )
    ]

).properties(
    height=350
)

st.altair_chart(
    temperature_chart,
    width="stretch"
)

