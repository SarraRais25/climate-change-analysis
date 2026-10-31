import pandas as pd


def calculate_average_temperature(df):
    """
    Calculate the overall average daily temperature.
    """

    daily_average = (
        df["temperature_max"] + df["temperature_min"]
    ) / 2

    return daily_average.mean()


def calculate_yearly_average(df):
    """
    Calculate the average temperature for each year.
    """

    df = df.copy()

    df["date"] = pd.to_datetime(df["date"])

    df["year"] = df["date"].dt.year

    df["daily_average"] = (
        df["temperature_max"] + df["temperature_min"]
    ) / 2

    yearly_average = df.groupby("year")["daily_average"].mean()

    return yearly_average


def calculate_temperature_range(df):
    """
    Calculate the average daily temperature range.
    """

    temperature_range = (
        df["temperature_max"] - df["temperature_min"]
    )

    return temperature_range.mean()


def calculate_temperature_statistics(df):
    """
    Return descriptive statistics of daily average temperatures.
    """

    daily_average = (
        df["temperature_max"] + df["temperature_min"]
    ) / 2

    return daily_average.describe()