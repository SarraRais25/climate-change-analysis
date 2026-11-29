"""Dashboard: compare the climate of the three cities at a glance."""

import altair as alt
import pandas as pd
import streamlit as st

from climate_analysis import analysis, plots, ui


# --------------------------------------------------
# 1. Style and data
# --------------------------------------------------

ui.apply_style()

complete_data = {
    city: ui.load_or_stop(ui.load_complete_city, city)
    for city in ui.CITY_FILES
}

first_year = min(df["date"].dt.year.min() for df in complete_data.values())
last_complete_year = min(df["date"].dt.year.max() for df in complete_data.values())


# --------------------------------------------------
# 2. Calculations (all done by the climate_analysis package)
# --------------------------------------------------

average_temperatures = {
    city: analysis.calculate_average_temperature(df)
    for city, df in complete_data.items()
}

temperature_comparison = pd.DataFrame({
    "Average Temperature (°C)": average_temperatures
})

yearly_comparison = pd.DataFrame({
    city: analysis.annual_mean(df)
    for city, df in complete_data.items()
})
yearly_comparison.index.name = "year"

summary = analysis.summary_table(complete_data)

anomalies = {city: ui.city_anomalies(city) for city in ui.CITY_FILES}
mean_anomaly = pd.DataFrame(anomalies).mean(axis=1)


# --------------------------------------------------
# 3. Header
# --------------------------------------------------

ui.hero(
    "Is the climate really changing where we live?",
    f"More than {last_complete_year - first_year} years of daily weather in "
    "Milan, Tunis and Dubai, analysed to measure how fast each city is "
    "warming.",
    eyebrow=f"Dashboard · {first_year}–{last_complete_year}",
    anomalies=mean_anomaly,
    credit="Background: average yearly anomaly of the three cities, "
           "one stripe per year",
)

with st.expander("How to read this dashboard"):
    st.markdown(
        "1. **Climate at a glance**: the average temperature of each city "
        "and how fast it is warming.\n"
        "2. **Warming compared**: the temperature anomaly of each city, "
        "i.e. the difference from its own 1991–2020 average.\n"
        "3. **Historical evolution**: the yearly average temperatures.\n\n"
        "Use **Climate Insights** for one city in detail (seasons, heatwaves, "
        "rain) and **Explore Data** to browse and download the raw data."
    )


# --------------------------------------------------
# 4. Climate at a glance
# --------------------------------------------------

ui.section(
    "thermometer", "Climate at a Glance",
    f"Average daily mean temperature ({first_year}–{last_complete_year}) "
    "and the warming trend of each city.",
    eyebrow="Overview",
)

columns = st.columns(len(average_temperatures))
for column, (city, temperature) in zip(columns, average_temperatures.items()):
    trend = summary.loc[city, "Trend (°C/decade)"]
    column.metric(
        city,
        f"{temperature:.1f} °C",
        delta=f"{trend:+.2f} °C per decade",
        delta_color="inverse",
    )


# --------------------------------------------------
# 5. Warming compared
# --------------------------------------------------

ui.section(
    "flame", "Warming Compared",
    "Temperature anomaly versus each city's 1991–2020 average "
    "(10-year moving average). Above zero means warmer than usual.",
    eyebrow="Trends",
)

chart_column, table_column = st.columns([2, 1])

with chart_column:
    with ui.card():
        fig, ax = plots.plot_city_comparison(anomalies, colors=ui.CITY_COLORS)
        ui.show_chart(fig)

with table_column:
    with ui.card():
        st.markdown("**Warming trend per city**")
        st.dataframe(
            summary,
            width="stretch",
            column_config={
                "Trend (°C/decade)": st.column_config.NumberColumn(
                    "Trend", format="%+.2f", help="°C per decade"),
                "p-value": st.column_config.NumberColumn(format="%.1e"),
                "Anomaly, last 10 years (°C)": st.column_config.NumberColumn(
                    "Last 10 yrs", format="%+.2f",
                    help="Mean anomaly of the last 10 years vs 1991–2020, in °C"),
            },
        )
        st.caption(
            "**Trend**: °C per decade, slope of a linear regression (scipy). "
            "**Last 10 yrs**: mean anomaly of the last decade, in °C. "
            "A p-value below 0.05 means the trend is statistically significant."
        )


# --------------------------------------------------
# 6. Average temperature comparison
# --------------------------------------------------

ui.section(
    "chart", "City Temperature Comparison",
    "Which city has the highest average temperature over the whole period?",
    eyebrow="Comparison",
)

bar_data = (
    temperature_comparison
    .rename_axis("City")
    .reset_index()
    .sort_values("Average Temperature (°C)", ascending=False)
)

bars = alt.Chart(bar_data).mark_bar(
    cornerRadiusEnd=6, height=34
).encode(
    x=alt.X("Average Temperature (°C):Q", title="Average temperature (°C)"),
    y=alt.Y("City:N", sort=list(bar_data["City"]), title=None),
    color=alt.Color(
        "City:N",
        scale=alt.Scale(
            domain=list(ui.CITY_COLORS),
            range=list(ui.CITY_COLORS.values()),
        ),
        legend=None,
    ),
    tooltip=[
        alt.Tooltip("City:N"),
        alt.Tooltip("Average Temperature (°C):Q", format=".1f"),
    ],
)

labels = bars.mark_text(align="left", dx=6, fontWeight="bold").encode(
    text=alt.Text("Average Temperature (°C):Q", format=".1f"),
    color=alt.value("#0B1F33"),
)

with ui.card():
    st.altair_chart((bars + labels).properties(height=200), width="stretch")


# --------------------------------------------------
# 7. Yearly temperature evolution
# --------------------------------------------------

ui.section(
    "trend", "Historical Temperature Evolution",
    "How the annual average temperature evolved in the three cities. "
    "Hover over the lines to see the values.",
    eyebrow="History",
)

chart_data = (
    yearly_comparison
    .reset_index()
    .melt(id_vars="year", var_name="City", value_name="Average Temperature")
)

temperature_chart = alt.Chart(chart_data).mark_line(
    strokeWidth=2.5
).encode(
    x=alt.X(
        "year:Q",
        title="Year",
        scale=alt.Scale(
            domain=[int(chart_data["year"].min()), int(chart_data["year"].max())],
            nice=False,
        ),
        axis=alt.Axis(format="d", tickMinStep=5),
    ),
    y=alt.Y("Average Temperature:Q", title="Average Temperature (°C)"),
    color=alt.Color(
        "City:N",
        title="City",
        scale=alt.Scale(
            domain=list(ui.CITY_COLORS),
            range=list(ui.CITY_COLORS.values()),
        ),
    ),
    tooltip=[
        alt.Tooltip("year:Q", title="Year", format="d"),
        alt.Tooltip("City:N", title="City"),
        alt.Tooltip("Average Temperature:Q", title="Temperature", format=".2f"),
    ],
).properties(height=350)

with ui.card():
    st.altair_chart(temperature_chart, width="stretch")

ui.footer()
