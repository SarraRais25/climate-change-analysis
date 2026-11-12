
import pandas as pd
import matplotlib.pyplot as plt


def plot_daily_temperatures(df):
    df = df.copy()
    df["date"] = pd.to_datetime(df["date"])

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(df["date"], df["temperature_max"], label="Maximum")
    ax.plot(df["date"], df["temperature_min"], label="Minimum")

    ax.set_title("Daily Temperatures")
    ax.set_xlabel("Date")
    ax.set_ylabel("Temperature (°C)")
    ax.legend()
    ax.grid(True)
    fig.tight_layout()

    return fig, ax


def plot_yearly_average(df):
    df = df.copy()
    df["date"] = pd.to_datetime(df["date"])
    df["year"] = df["date"].dt.year

    yearly_average = df.groupby("year")["temperature_mean"].mean()

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(yearly_average.index, yearly_average.values, marker="o")

    ax.set_title("Yearly Average Temperature")
    ax.set_xlabel("Year")
    ax.set_ylabel("Average Temperature (°C)")
    ax.grid(True)
    fig.tight_layout()

    return fig, ax


def plot_temperature_anomalies(anomalies):
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(anomalies.index, anomalies.values, marker="o")
    ax.axhline(0, color="black", linestyle="--")

    ax.set_title("Temperature Anomalies (1991–2020)")
    ax.set_xlabel("Year")
    ax.set_ylabel("Anomaly (°C)")
    ax.grid(True)
    fig.tight_layout()

    return fig, ax
