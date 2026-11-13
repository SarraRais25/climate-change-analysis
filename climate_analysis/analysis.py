
import pandas as pd


def calculate_average_temperature(df):
    return df["temperature_mean"].mean()


def calculate_yearly_average(df):
    df = df.copy()
    df["date"] = pd.to_datetime(df["date"])
    df["year"] = df["date"].dt.year
    return df.groupby("year")["temperature_mean"].mean()


def calculate_temperature_range(df):
    return (df["temperature_max"] - df["temperature_min"]).mean()


def calculate_temperature_statistics(df):
    return df["temperature_mean"].describe()


def calculate_temperature_anomalies(df, baseline_start=1991, baseline_end=2020):
    df = df.copy()
    df["date"] = pd.to_datetime(df["date"])
    df["year"] = df["date"].dt.year

    baseline = df[df["year"].between(baseline_start, baseline_end)]
    reference = baseline["temperature_mean"].mean()

    yearly = df.groupby("year")["temperature_mean"].mean()

    return yearly - reference

def calculate_seasonal_average(df):
    df = df.copy()
    df["date"] = pd.to_datetime(df["date"])

    df["season"] = df["date"].dt.month.map({
        12: "Winter", 1: "Winter", 2: "Winter",
        3: "Spring", 4: "Spring", 5: "Spring",
        6: "Summer", 7: "Summer", 8: "Summer",
        9: "Autumn", 10: "Autumn", 11: "Autumn"
    })

    return df.groupby("season")["temperature_mean"].mean()


def calculate_hot_days(df, baseline_start=1991, baseline_end=2020):
    df = df.copy()
    df["date"] = pd.to_datetime(df["date"])
    df["year"] = df["date"].dt.year

    baseline = df[df["year"].between(baseline_start, baseline_end)]
    threshold = baseline["temperature_max"].quantile(0.95)

    complete_years = df[df["year"] < df["year"].max()]

    return (
        complete_years[complete_years["temperature_max"] > threshold]
        .groupby("year")
        .size()
    )
