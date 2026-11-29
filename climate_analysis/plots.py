"""Figures for the climate analysis.

The first group of functions plots one city (Streamlit pages and notebook).
The functions named plot_cities_* compare several cities.
Every function returns (figure, axes) and does not compute anything itself:
the numbers come from climate_analysis.analysis.
"""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from climate_analysis.analysis import BASELINE, trend_line, trend_per_decade

SEASON_ORDER = ["Winter", "Spring", "Summer", "Autumn"]


def _title_prefix(city):
    """Return "<city> - " when a city is given, otherwise an empty string."""
    return f"{city} - " if city else ""


# ---------------------------------------------------------------------------
# One city
# ---------------------------------------------------------------------------

def plot_daily_temperatures(df, city=None):
    """Plot the daily maximum and minimum temperatures of one city.

    Parameters
    ----------
    df : pandas.DataFrame
        Daily data with the columns date, temperature_max, temperature_min.
    city : str, optional
        City name, used in the title.

    Returns
    -------
    tuple
        (matplotlib Figure, matplotlib Axes).
    """
    df = df.copy()
    df["date"] = pd.to_datetime(df["date"])

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(df["date"], df["temperature_max"], label="Maximum", linewidth=0.6)
    ax.plot(df["date"], df["temperature_min"], label="Minimum", linewidth=0.6)
    ax.set_title(f"{_title_prefix(city)}Daily Temperatures")
    ax.set_xlabel("Date")
    ax.set_ylabel("Temperature (°C)")
    ax.legend()
    ax.grid(True, alpha=0.4)
    fig.tight_layout()
    return fig, ax


def plot_yearly_average(df, city=None):
    """Plot the yearly average temperature of one city.

    Parameters
    ----------
    df : pandas.DataFrame
        Daily data with the columns date and temperature_mean.
    city : str, optional
        City name, used in the title.

    Returns
    -------
    tuple
        (matplotlib Figure, matplotlib Axes).
    """
    yearly_average = df.groupby(pd.to_datetime(df["date"]).dt.year)[
        "temperature_mean"].mean()

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(yearly_average.index, yearly_average.values, marker="o")
    ax.set_title(f"{_title_prefix(city)}Yearly Average Temperature")
    ax.set_xlabel("Year")
    ax.set_ylabel("Average Temperature (°C)")
    ax.grid(True, alpha=0.4)
    fig.tight_layout()
    return fig, ax


def plot_temperature_anomalies(anomalies, city=None):
    """Plot the yearly anomalies as red/blue bars with a linear trend line.

    Parameters
    ----------
    anomalies : pandas.Series
        Anomaly in °C, indexed by year.
    city : str, optional
        City name, used in the title.

    Returns
    -------
    tuple
        (matplotlib Figure, matplotlib Axes).
    """
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.bar(anomalies.index, anomalies.values,
           color=np.where(anomalies.values >= 0, "tab:red", "tab:blue"))
    ax.plot(anomalies.index, trend_line(anomalies),
            color="darkorange", linestyle="--", linewidth=2)
    ax.axhline(0, color="black", linewidth=0.8)
    ax.set_title(f"{_title_prefix(city)}Temperature Anomalies "
                 f"({BASELINE[0]}-{BASELINE[1]})")
    ax.set_xlabel("Year")
    ax.set_ylabel("Anomaly (°C)")
    ax.grid(axis="y", alpha=0.4)
    fig.tight_layout()
    return fig, ax


def plot_seasonal_average(seasonal_average, city=None):
    """Plot the average temperature of each season (bar chart).

    Parameters
    ----------
    seasonal_average : pandas.Series
        Mean temperature in °C, indexed by season name.
    city : str, optional
        City name, used in the title.

    Returns
    -------
    tuple
        (matplotlib Figure, matplotlib Axes).
    """
    fig, ax = plt.subplots(figsize=(6, 5))
    ax.bar(seasonal_average.index, seasonal_average.values)
    ax.set_title(f"{_title_prefix(city)}Average Temperature by Season")
    ax.set_xlabel("Season")
    ax.set_ylabel("Temperature (°C)")
    ax.grid(axis="y", alpha=0.4)
    fig.tight_layout()
    return fig, ax


def plot_seasonal_trends(seasonal_table, city=None):
    """Plot the mean temperature of each season over the years.

    Parameters
    ----------
    seasonal_table : pandas.DataFrame
        Index = year, columns = Winter, Spring, Summer, Autumn.
    city : str, optional
        City name, used in the title.

    Returns
    -------
    tuple
        (matplotlib Figure, matplotlib Axes).
    """
    fig, ax = plt.subplots(figsize=(10, 5))
    for season in seasonal_table.columns:
        ax.plot(seasonal_table.index, seasonal_table[season], label=season)
    ax.set_title(f"{_title_prefix(city)}Seasonal Temperatures")
    ax.set_xlabel("Year")
    ax.set_ylabel("Temperature (°C)")
    ax.grid(True, alpha=0.4)
    ax.legend(ncol=4)
    fig.tight_layout()
    return fig, ax


def plot_hot_days(hot_days, city=None):
    """Plot the number of hot days per year.

    Parameters
    ----------
    hot_days : pandas.Series
        Number of hot days, indexed by year.
    city : str, optional
        City name, used in the title.

    Returns
    -------
    tuple
        (matplotlib Figure, matplotlib Axes).
    """
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.bar(hot_days.index, hot_days.values, color="tab:red")
    ax.set_title(f"{_title_prefix(city)}Hot Days per Year")
    ax.set_xlabel("Year")
    ax.set_ylabel("Number of hot days")
    ax.grid(axis="y", alpha=0.4)
    fig.tight_layout()
    return fig, ax


def plot_heatwaves(heatwaves, city=None):
    """Plot the length of the longest heatwave of each year.

    Parameters
    ----------
    heatwaves : pandas.Series
        Length in days of the longest heatwave, indexed by year.
    city : str, optional
        City name, used in the title.

    Returns
    -------
    tuple
        (matplotlib Figure, matplotlib Axes).
    """
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.bar(heatwaves.index, heatwaves.values, color="tab:orange")
    ax.set_title(f"{_title_prefix(city)}Longest Heatwave per Year")
    ax.set_xlabel("Year")
    ax.set_ylabel("Days")
    ax.grid(axis="y", alpha=0.4)
    fig.tight_layout()
    return fig, ax


def plot_precipitation(annual_rain, heavy_days, city=None):
    """Plot annual rainfall and the number of heavy-rain days.

    Parameters
    ----------
    annual_rain : pandas.Series
        Total precipitation in mm, indexed by year.
    heavy_days : pandas.Series
        Number of heavy-rain days, indexed by year.
    city : str, optional
        City name, used in the title.

    Returns
    -------
    tuple
        (matplotlib Figure, array of 2 Axes).
    """
    fig, axes = plt.subplots(2, 1, figsize=(10, 7), sharex=True)
    axes[0].bar(annual_rain.index, annual_rain.values, color="tab:blue")
    axes[0].set_ylabel("Rainfall (mm)")
    axes[0].set_title(f"{_title_prefix(city)}Annual Precipitation")
    axes[1].bar(heavy_days.index, heavy_days.values, color="tab:purple")
    axes[1].set_ylabel("Heavy-rain days")
    axes[1].set_xlabel("Year")
    for ax in axes:
        ax.grid(axis="y", alpha=0.4)
    fig.tight_layout()
    return fig, axes


def plot_monthly_heatmap(table, city=None):
    """Plot a heatmap of the monthly mean temperature (rows = years).

    Parameters
    ----------
    table : pandas.DataFrame
        Mean temperature, index = year, columns = months 1 to 12.
    city : str, optional
        City name, used in the title.

    Returns
    -------
    tuple
        (matplotlib Figure, matplotlib Axes).
    """
    fig, ax = plt.subplots(figsize=(10, 12))
    image = ax.imshow(table.values, aspect="auto", cmap="RdYlBu_r")
    ax.set_xticks(range(12))
    ax.set_xticklabels(["J", "F", "M", "A", "M", "J",
                        "J", "A", "S", "O", "N", "D"])
    years = table.index.to_numpy()
    ticks = list(range(0, len(years), 10))
    ax.set_yticks(ticks)
    ax.set_yticklabels(years[ticks])
    ax.set_title(f"{_title_prefix(city)}Monthly Mean Temperature")
    ax.set_xlabel("Month")
    ax.set_ylabel("Year")
    fig.colorbar(image, ax=ax, label="Temperature (°C)")
    fig.tight_layout()
    return fig, ax


# ---------------------------------------------------------------------------
# Several cities
# ---------------------------------------------------------------------------

def plot_cities_temperature(yearly_by_city):
    """Plot the annual mean temperature of several cities on one chart.

    Parameters
    ----------
    yearly_by_city : dict
        City name -> pandas.Series of annual means, indexed by year.

    Returns
    -------
    tuple
        (matplotlib Figure, matplotlib Axes).
    """
    fig, ax = plt.subplots(figsize=(12, 6))
    for city, series in yearly_by_city.items():
        ax.plot(series.index, series.values, label=city)
    ax.set_title("Annual Average Temperature")
    ax.set_xlabel("Year")
    ax.set_ylabel("Temperature (°C)")
    ax.grid(True, alpha=0.4)
    ax.legend()
    fig.tight_layout()
    return fig, ax


def plot_city_comparison(anomaly_by_city, colors=None, window=10):
    """Plot the rolling-mean anomaly of several cities on one chart.

    Parameters
    ----------
    anomaly_by_city : dict
        City name -> pandas.Series of anomalies in °C, indexed by year.
    colors : dict, optional
        City name -> color.
    window : int, optional
        Size of the rolling window, in years.

    Returns
    -------
    tuple
        (matplotlib Figure, matplotlib Axes).
    """
    colors = colors or {}
    fig, ax = plt.subplots(figsize=(10, 5))
    for city, series in anomaly_by_city.items():
        ax.plot(series.index, series.rolling(window).mean(),
                label=city, color=colors.get(city), linewidth=2.5)
    ax.axhline(0, color="black", linewidth=0.8)
    ax.set_title(f"Temperature Anomaly ({window}-year moving average)")
    ax.set_xlabel("Year")
    ax.set_ylabel("Anomaly (°C)")
    ax.grid(True, alpha=0.4)
    ax.legend()
    fig.tight_layout()
    return fig, ax


def plot_cities_anomalies(anomaly_by_city):
    """Plot the annual anomalies of each city with a linear trend line.

    Parameters
    ----------
    anomaly_by_city : dict
        City name -> pandas.Series of anomalies in °C, indexed by year.

    Returns
    -------
    tuple
        (matplotlib Figure, array of Axes), one panel per city.
    """
    fig, axes = plt.subplots(
        len(anomaly_by_city), 1, figsize=(12, 3.5 * len(anomaly_by_city)),
        sharex=True,
    )
    axes = np.atleast_1d(axes)
    for ax, (city, series) in zip(axes, anomaly_by_city.items()):
        slope, _ = trend_per_decade(series)
        ax.bar(series.index, series.values,
               color=np.where(series.values >= 0, "tab:red", "tab:blue"))
        ax.plot(series.index, trend_line(series), color="black",
                linestyle="--", label=f"Trend: {slope:+.2f} °C/decade")
        ax.set_title(f"{city} - Anomaly vs {BASELINE[0]}-{BASELINE[1]}")
        ax.set_ylabel("Anomaly (°C)")
        ax.grid(True, alpha=0.4)
        ax.legend(loc="upper left")
    axes[-1].set_xlabel("Year")
    fig.tight_layout()
    return fig, axes


def plot_cities_seasons(season_tables):
    """Plot the seasonal mean temperature, one panel per season.

    Parameters
    ----------
    season_tables : dict
        City name -> DataFrame (index = year, columns = the four seasons).

    Returns
    -------
    tuple
        (matplotlib Figure, 2x2 array of Axes).
    """
    fig, axes = plt.subplots(2, 2, figsize=(14, 9))
    for ax, season in zip(axes.flat, SEASON_ORDER):
        for city, table in season_tables.items():
            ax.plot(table.index, table[season], label=city)
        ax.set_title(season)
        ax.set_xlabel("Year")
        ax.set_ylabel("Temperature (°C)")
        ax.grid(True, alpha=0.4)
        ax.legend()
    fig.suptitle("Seasonal Temperature Trends")
    fig.tight_layout()
    return fig, axes


def plot_cities_hot_days(hot_days_by_city, window=10):
    """Plot hot days per year (light) and their rolling mean (bold).

    Parameters
    ----------
    hot_days_by_city : dict
        City name -> pandas.Series of hot days, indexed by year.
    window : int, optional
        Size of the rolling window, in years.

    Returns
    -------
    tuple
        (matplotlib Figure, matplotlib Axes).
    """
    fig, ax = plt.subplots(figsize=(12, 6))
    for city, series in hot_days_by_city.items():
        line = ax.plot(series.index, series.values, alpha=0.3)[0]
        ax.plot(series.index, series.rolling(window).mean(),
                color=line.get_color(), linewidth=2.5, label=city)
    ax.set_title(f"Hot Days per Year ({window}-year rolling mean in bold)")
    ax.set_xlabel("Year")
    ax.set_ylabel("Number of hot days")
    ax.grid(True, alpha=0.4)
    ax.legend()
    fig.tight_layout()
    return fig, ax


def plot_cities_precipitation(precip_by_city):
    """Plot the annual precipitation, one panel per city.

    Parameters
    ----------
    precip_by_city : dict
        City name -> pandas.Series of yearly totals in mm, indexed by year.

    Returns
    -------
    tuple
        (matplotlib Figure, array of Axes).
    """
    fig, axes = plt.subplots(
        len(precip_by_city), 1, figsize=(12, 3.5 * len(precip_by_city)),
        sharex=True,
    )
    axes = np.atleast_1d(axes)
    for ax, (city, series) in zip(axes, precip_by_city.items()):
        ax.plot(series.index, series.values)
        ax.set_title(f"{city} - Annual Precipitation")
        ax.set_ylabel("Rainfall (mm)")
        ax.grid(True, alpha=0.4)
    axes[-1].set_xlabel("Year")
    fig.tight_layout()
    return fig, axes