import pandas as pd
import matplotlib.pyplot as plt 

def plot_daily_temperatures(df):
    """
    Plot daily maximum and minimum temperatures.
    """

    df = df.copy()
    df["date"] = pd.to_datetime(df["date"])

    fig, ax = plt.subplots(figsize=(10, 5))

    ax.plot(
        df["date"],
        df["temperature_max"],
        label="Maximum temperature"
    )

    ax.plot(
        df["date"],
        df["temperature_min"],
        label="Minimum temperature"
    )

    ax.set_title("Daily Temperatures")
    ax.set_xlabel("Date")
    ax.set_ylabel("Temperature (°C)")

    ax.legend()
    ax.grid(True)

    fig.tight_layout()

    return fig, ax

def plot_yearly_average(df):
    """
    Plot yearly average temperatures.
    """

    df = df.copy()

    df["date"] = pd.to_datetime(df["date"])

    df["year"] = df["date"].dt.year

    df["daily_average"] = (
        df["temperature_max"] + df["temperature_min"]
    ) / 2

    yearly_average = (
        df.groupby("year")["daily_average"].mean()
    )

    fig, ax = plt.subplots(figsize=(10, 5))

    ax.plot(
        yearly_average.index,
        yearly_average.values,
        marker="o"
    )

    ax.set_title("Yearly Average Temperature")
    ax.set_xlabel("Year")
    ax.set_ylabel("Average Temperature (°C)")

    ax.grid(True)

    fig.tight_layout()

    return fig, ax