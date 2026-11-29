"""Climate Insights: detailed analysis of one city."""

import pandas as pd
import streamlit as st

from climate_analysis import analysis, plots, ui


# --------------------------------------------------
# 1. Style, header placeholder and city filter
# --------------------------------------------------

ui.apply_style()

# The header depends on the selected city, so a placeholder is created
# first (to keep it at the top) and filled once the city is known.
header = st.container()

filter_column, _ = st.columns([1, 3])
with filter_column:
    selected_city = st.selectbox("City", options=list(ui.CITY_FILES))


# --------------------------------------------------
# 2. Load the selected city (complete years only)
# --------------------------------------------------

df = ui.load_or_stop(ui.load_complete_city, selected_city)

first_year = int(df["date"].dt.year.min())
last_year = int(df["date"].dt.year.max())

anomalies = ui.city_anomalies(selected_city)
trend, p_value = analysis.trend_per_decade(anomalies)
threshold = analysis.hot_day_threshold(df)
hot_days = analysis.hot_days_per_year(df, threshold)

with header:
    ui.hero(
        f"Climate insights: {selected_city}",
        "How temperature, seasons, heat extremes and rain have changed "
        f"in {selected_city} between {first_year} and {last_year}.",
        eyebrow=f"City analysis · {first_year}–{last_year}",
        anomalies=anomalies,
        credit=f"Background: yearly temperature anomaly of {selected_city}, "
               "one stripe per year",
    )


# --------------------------------------------------
# 3. Key figures
# --------------------------------------------------

col1, col2, col3, col4 = st.columns(4)
col1.metric(
    "Warming trend",
    f"{trend:+.2f} °C",
    delta="per decade",
    delta_color="off",
)
col2.metric(
    "Last 10 years",
    f"{anomalies.tail(10).mean():+.2f} °C",
    delta="vs 1991–2020",
    delta_color="off",
)
col3.metric(
    "Hot days per year",
    f"{hot_days.tail(10).mean():.0f}",
    delta=f"{hot_days.tail(10).mean() - hot_days.head(10).mean():+.0f} "
          "vs first 10 years",
    delta_color="inverse",
)
col4.metric(
    "Trend significance",
    "Significant" if p_value < 0.05 else "Not significant",
    delta=f"p = {p_value:.1e}",
    delta_color="off",
)

st.write("")


# --------------------------------------------------
# 4. Analysis navigation
# --------------------------------------------------

SECTIONS = [
    "Temperature Anomalies",
    "Monthly Heatmap",
    "Seasons",
    "Hot Days & Heatwaves",
    "Rainfall",
    "Statistics",
]

# Button bar; clicking the selected button again unselects it (None),
# in that case the first section is shown.
section = st.segmented_control(
    "Explore climate analysis",
    SECTIONS,
    default=SECTIONS[0],
    label_visibility="collapsed",
) or SECTIONS[0]


# --------------------------------------------------
# 5. Temperature anomalies
# --------------------------------------------------

if section == "Temperature Anomalies":

    ui.section(
        "flame", "Temperature Anomalies",
        "Difference between each year and the 1991–2020 average. "
        "Red bars are warmer years, blue bars colder years.",
        eyebrow="Temperature",
    )
    with ui.card():
        fig, ax = plots.plot_temperature_anomalies(anomalies, selected_city)
        ui.show_chart(fig)
    ui.note(
        "<b>How to read it:</b> the dashed orange line is the linear trend. "
        "If the bars move from mostly blue to mostly red, the city is warming."
    )


# --------------------------------------------------
# 6. Monthly heatmap
# --------------------------------------------------

elif section == "Monthly Heatmap":

    ui.section(
        "calendar", "Monthly Heatmap",
        "Each cell is one month of one year, compared with the average of "
        "that month over the whole period.",
        eyebrow="Temperature",
    )
    monthly = analysis.monthly_mean_table(df)
    left, center, right = st.columns([1, 3, 1])
    with center:
        with ui.card():
            fig, ax = plots.plot_monthly_heatmap(monthly, selected_city)
            ui.show_chart(fig)
    ui.note(
        "<b>How to read it:</b> red cells at the bottom (recent years) and "
        "blue cells at the top (old years) mean that every month has become "
        "warmer."
    )


# --------------------------------------------------
# 7. Seasons
# --------------------------------------------------

elif section == "Seasons":

    ui.section(
        "leaf", "Seasonal Analysis",
        "Average temperature of each season, and how each season "
        "changed over time.",
        eyebrow="Seasons",
    )
    seasonal_table = analysis.seasonal_mean(df)

    left, right = st.columns([1, 2])
    with left:
        with ui.card():
            seasonal_average = analysis.calculate_seasonal_average(df).reindex(
                ["Winter", "Spring", "Summer", "Autumn"]
            )
            fig, ax = plots.plot_seasonal_average(seasonal_average, selected_city)
            ui.show_chart(fig)
    with right:
        with ui.card():
            fig, ax = plots.plot_seasonal_trends(seasonal_table, selected_city)
            ui.show_chart(fig)

    season_trends = {
        season: analysis.trend_per_decade(seasonal_table[season])[0]
        for season in seasonal_table.columns
    }
    columns = st.columns(len(season_trends))
    for column, (season, value) in zip(columns, season_trends.items()):
        column.metric(f"{season} trend", f"{value:+.2f} °C/decade")


# --------------------------------------------------
# 8. Hot days and heatwaves
# --------------------------------------------------

elif section == "Hot Days & Heatwaves":

    ui.section(
        "thermometer", "Hot Days & Heatwaves",
        f"A hot day is a day above {threshold:.1f} °C, the city's 95th "
        "percentile of maximum temperature in 1991–2020. A heatwave is at "
        "least 3 hot days in a row.",
        eyebrow="Extremes",
    )
    with ui.card():
        tab_days, tab_waves = st.tabs(["Hot days per year", "Longest heatwave"])
        with tab_days:
            fig, ax = plots.plot_hot_days(hot_days, selected_city)
            ui.show_chart(fig)
        with tab_waves:
            heatwaves = analysis.longest_heatwave_per_year(df, threshold)
            fig, ax = plots.plot_heatwaves(heatwaves, selected_city)
            ui.show_chart(fig)


# --------------------------------------------------
# 9. Rainfall
# --------------------------------------------------

elif section == "Rainfall":

    ui.section(
        "rain", "Rainfall",
        "Total precipitation of each year, and the number of days with "
        "heavy rain (above the 95th percentile of wet days in 1991–2020).",
        eyebrow="Precipitation",
    )
    annual_rain = analysis.annual_precipitation(df)
    heavy_days = analysis.heavy_rain_days_per_year(df)

    rain_trend, rain_p = analysis.trend_per_decade(annual_rain)
    col1, col2 = st.columns(2)
    col1.metric("Average yearly rain", f"{annual_rain.mean():.0f} mm")
    col2.metric(
        "Rain trend",
        f"{rain_trend:+.1f} mm/decade",
        delta="significant" if rain_p < 0.05 else "not significant",
        delta_color="off",
    )

    with ui.card():
        fig, axes = plots.plot_precipitation(annual_rain, heavy_days, selected_city)
        ui.show_chart(fig)


# --------------------------------------------------
# 10. Temperature statistics
# --------------------------------------------------

elif section == "Statistics":

    ui.section(
        "sigma", "Temperature Statistics",
        "Statistical summary of the daily mean temperature over the "
        "whole period.",
        eyebrow="Statistics",
    )
    statistics = analysis.calculate_temperature_statistics(df)

    statistics_table = pd.DataFrame({
        "Measure": [
            "Mean", "Median", "Standard Deviation", "Minimum",
            "25th Percentile", "75th Percentile", "Maximum",
        ],
        "Temperature (°C)": [
            statistics["mean"], statistics["50%"], statistics["std"],
            statistics["min"], statistics["25%"], statistics["75%"],
            statistics["max"],
        ],
    })
    statistics_table["Temperature (°C)"] = (
        statistics_table["Temperature (°C)"].round(2)
    )

    left, right = st.columns([2, 1])
    with left:
        with ui.card():
            st.dataframe(statistics_table, hide_index=True, width="stretch")
    with right:
        st.metric(
            "Average daily range",
            f"{analysis.calculate_temperature_range(df):.1f} °C",
            delta="max minus min",
            delta_color="off",
        )

ui.footer()
