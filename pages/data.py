"""Explore Data: browse, check and download the daily weather records."""

import streamlit as st

from climate_analysis import analysis, ui


# --------------------------------------------------
# 1. Style, header placeholder and filters
# --------------------------------------------------

ui.apply_style()

# The header depends on the selected city, so a placeholder is created
# first (to keep it at the top) and filled once the city is known.
header = st.container()

city_column, years_column, _ = st.columns([1, 2, 1])

with city_column:
    selected_city = st.selectbox("City", options=list(ui.CITY_FILES))

df = ui.load_or_stop(ui.load_city, selected_city)

min_year = int(df["date"].dt.year.min())
max_year = int(df["date"].dt.year.max())

with years_column:
    selected_years = st.slider(
        "Year range",
        min_value=min_year,
        max_value=max_year,
        value=(min_year, max_year),
    )

with header:
    ui.hero(
        "Historical weather explorer",
        "Browse the daily weather records, check the quality of the data "
        "and download the datasets of each city.",
        eyebrow=f"Data · {selected_city}",
        anomalies=ui.city_anomalies(selected_city),
        credit=f"Background: yearly temperature anomaly of {selected_city}, "
               "one stripe per year",
    )


# --------------------------------------------------
# 2. Filter the selected dataset
# --------------------------------------------------

filtered_df = df[df["date"].dt.year.between(*selected_years)].copy()

if filtered_df.empty:
    st.warning("No weather records found for this selection.")
    st.stop()


# --------------------------------------------------
# 3. Dataset information
# --------------------------------------------------

ui.section(
    "pin", f"{selected_city} dataset",
    f"Daily observations from {selected_years[0]} to {selected_years[1]}.",
    eyebrow="Summary",
)

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total records", f"{len(filtered_df):,}")
col2.metric("Missing values", f"{int(filtered_df.isna().sum().sum()):,}")
col3.metric("Hottest day", f"{filtered_df['temperature_max'].max():.1f} °C")
col4.metric("Coldest day", f"{filtered_df['temperature_min'].min():.1f} °C")


# --------------------------------------------------
# 4. Data quality
# --------------------------------------------------

ui.section(
    "shield", "Data quality check",
    "Checks run before the analysis: duplicated or missing days, missing "
    "values and impossible values (max < min, temperatures outside "
    "-90..60 °C).",
    eyebrow="Quality",
)

with ui.card():
    all_cities = {city: ui.load_city(city) for city in ui.CITY_FILES}
    st.dataframe(analysis.quality_report(all_cities), width="stretch")


# --------------------------------------------------
# 5. Daily weather records
# --------------------------------------------------

ui.section(
    "table", "Daily weather records",
    f"The original daily observations: <b>{len(filtered_df):,} records</b> "
    "for the selected period.",
    eyebrow="Records",
)

with ui.card():
    st.dataframe(
        filtered_df,
        width="stretch",
        hide_index=True,
        height=420,
        column_config={
            "date": st.column_config.DateColumn("Date", format="YYYY-MM-DD"),
            "temperature_max": st.column_config.NumberColumn(
                "Maximum Temperature (°C)", format="%.1f"),
            "temperature_min": st.column_config.NumberColumn(
                "Minimum Temperature (°C)", format="%.1f"),
            "temperature_mean": st.column_config.NumberColumn(
                "Mean Temperature (°C)", format="%.1f"),
            "precipitation": st.column_config.NumberColumn(
                "Precipitation (mm)", format="%.1f"),
        },
    )

    st.download_button(
        label="Download filtered dataset (CSV)",
        icon=":material/download:",
        data=filtered_df.to_csv(index=False),
        file_name=(
            f"{selected_city.lower()}_weather_"
            f"{selected_years[0]}-{selected_years[1]}.csv"
        ),
        mime="text/csv",
        type="primary",
    )

ui.footer()
