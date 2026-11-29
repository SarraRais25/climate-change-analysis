"""Analysis of the daily weather data: anomalies, trends, seasons, hot days, rain."""

import pandas as pd
from scipy import stats

BASELINE = (1991, 2020)   # WMO-style reference period
SEASONS = {
    12: "Winter", 1: "Winter", 2: "Winter",
    3: "Spring", 4: "Spring", 5: "Spring",
    6: "Summer", 7: "Summer", 8: "Summer",
    9: "Autumn", 10: "Autumn", 11: "Autumn",
}


def add_calendar_columns(df):
    """Add year, month, season and season_year columns.

    December is counted in the winter of the following year, so that a
    winter (Dec, Jan, Feb) is not split in two.

    Parameters
    ----------
    df : pandas.DataFrame
        Daily data with a datetime "date" column.

    Returns
    -------
    pandas.DataFrame
        A copy of df with the four new columns.
    """
    result = df.copy()
    result["year"] = result["date"].dt.year
    result["month"] = result["date"].dt.month
    result["season"] = result["month"].map(SEASONS)
    result["season_year"] = result["year"] + (result["month"] == 12)
    return result


def keep_complete_years(df):
    """Remove the years that do not contain every day (e.g. the current year).

    Parameters
    ----------
    df : pandas.DataFrame
        Daily data with a datetime "date" column.

    Returns
    -------
    pandas.DataFrame
        Only the rows of years with at least 365 days.
    """
    days_per_year = df.groupby(df["date"].dt.year)["date"].transform("count")
    return df[days_per_year >= 365].reset_index(drop=True)


def annual_mean(df, column="temperature_mean"):
    """Return the mean of a column for each year (pandas.Series)."""
    return df.groupby(df["date"].dt.year)[column].mean()


def annual_anomaly(df, baseline=BASELINE):
    """Compute the annual temperature anomaly.

    Parameters
    ----------
    df : pandas.DataFrame
        Daily data (use complete years only).
    baseline : tuple of int, optional
        First and last year of the reference period.

    Returns
    -------
    pandas.Series
        Annual mean temperature minus its mean over the baseline, in °C.
    """
    yearly = annual_mean(df)
    reference = yearly.loc[baseline[0]:baseline[1]].mean()
    return yearly - reference


def _fit_trend(series):
    """Linear regression of a yearly series (scipy.stats.linregress result)."""
    clean = series.dropna()
    return stats.linregress(clean.index.to_numpy(dtype=float),
                            clean.to_numpy())


def trend_per_decade(series):
    """Fit a linear trend on a yearly series.

    Parameters
    ----------
    series : pandas.Series
        Values indexed by year.

    Returns
    -------
    tuple of float
        (slope per decade, p-value). The slope is in the unit of the series.
    """
    result = _fit_trend(series)
    return result.slope * 10, result.pvalue


def trend_line(series):
    """Return the fitted linear trend values for a yearly series.

    Parameters
    ----------
    series : pandas.Series
        Values indexed by year.

    Returns
    -------
    numpy.ndarray
        The value of the regression line for each year of the series.
    """
    result = _fit_trend(series)
    return result.intercept + result.slope * series.index.to_numpy(dtype=float)


def seasonal_mean(df):
    """Mean temperature per season and season year.

    Returns
    -------
    pandas.DataFrame
        Index = season year, columns = Winter, Spring, Summer, Autumn.
        Incomplete seasons (fewer than 85 days) are set to NaN.
    """
    data = add_calendar_columns(df)
    grouped = data.groupby(["season_year", "season"])["temperature_mean"]
    table = grouped.mean().unstack()
    counts = grouped.count().unstack()
    table = table.where(counts >= 85)
    return table[["Winter", "Spring", "Summer", "Autumn"]]


def hot_day_threshold(df, quantile=0.95, baseline=BASELINE):
    """Maximum temperature above which a day is "hot" (baseline percentile).

    Returns
    -------
    float
        The threshold in °C.
    """
    years = df["date"].dt.year
    reference = df[(years >= baseline[0]) & (years <= baseline[1])]
    return reference["temperature_max"].quantile(quantile)


def hot_days_per_year(df, threshold):
    """Count the days per year whose maximum exceeds the threshold."""
    hot = df["temperature_max"] > threshold
    return hot.groupby(df["date"].dt.year).sum()


def longest_heatwave_per_year(df, threshold, min_length=3):
    """Longest run of consecutive hot days in each year.

    A run is counted only inside its own year: it starts again at zero
    on the first day of each year.

    Parameters
    ----------
    df : pandas.DataFrame
        Daily data sorted by date.
    threshold : float
        Hot-day threshold in °C.
    min_length : int, optional
        Runs shorter than this are not counted as a heatwave (set to 0).

    Returns
    -------
    pandas.Series
        Length in days of the longest heatwave, indexed by year.
    """
    hot = (df["temperature_max"] > threshold).to_numpy()
    years = df["date"].dt.year.to_numpy()
    longest = {}
    run = 0
    previous_year = None
    for is_hot, year in zip(hot, years):
        if year != previous_year:      # a new year starts: reset the run
            run = 0
            previous_year = year
        run = run + 1 if is_hot else 0
        longest[year] = max(longest.get(year, 0), run)
    series = pd.Series(longest).sort_index()
    return series.where(series >= min_length, 0)


def annual_precipitation(df):
    """Total precipitation per year in mm (NaN if a year has no data)."""
    return df.groupby(df["date"].dt.year)["precipitation"].sum(min_count=1)


def heavy_rain_days_per_year(df, quantile=0.95, baseline=BASELINE):
    """Count the days per year with heavy rain.

    Heavy rain = more than the baseline percentile of the wet days (> 1 mm).
    """
    years = df["date"].dt.year
    reference = df[(years >= baseline[0]) & (years <= baseline[1])]
    wet = reference.loc[reference["precipitation"] > 1, "precipitation"]
    threshold = wet.quantile(quantile)
    return (df["precipitation"] > threshold).groupby(years).sum()


def monthly_mean_table(df):
    """Average temperature for each year (rows) and month (columns)."""
    data = add_calendar_columns(df)
    return data.pivot_table(
        index="year", columns="month", values="temperature_mean", aggfunc="mean"
    )


def summary_table(cities):
    """Summary of the warming trend of every city.

    Parameters
    ----------
    cities : dict
        City name -> daily DataFrame (complete years only).

    Returns
    -------
    pandas.DataFrame
        One row per city: trend per decade (°C), p-value and the anomaly
        averaged over the last ten complete years.
    """
    rows = []
    for name, df in cities.items():
        anomaly = annual_anomaly(df)
        slope, p_value = trend_per_decade(anomaly)
        rows.append({
            "City": name,
            "Trend (°C/decade)": round(slope, 3),
            "p-value": float(f"{p_value:.2e}"),
            "Anomaly, last 10 years (°C)": round(anomaly.tail(10).mean(), 2),
        })
    return pd.DataFrame(rows).set_index("City")


def quality_report(cities):
    """Check the quality of the daily data of every city.

    Parameters
    ----------
    cities : dict
        City name -> daily DataFrame.

    Returns
    -------
    pandas.DataFrame
        One row per city: rows, first and last date, duplicated dates,
        missing days, missing values, days where max < min, and
        temperatures outside the range -90..60 °C.
    """
    rows = []
    for name, df in cities.items():
        expected = pd.date_range(df["date"].min(), df["date"].max(), freq="D")
        rows.append({
            "City": name,
            "Rows": len(df),
            "First date": df["date"].min().date(),
            "Last date": df["date"].max().date(),
            "Duplicated dates": int(df["date"].duplicated().sum()),
            "Missing days": len(expected.difference(df["date"])),
            "Missing values": int(df.isna().sum().sum()),
            "Max < min": int((df["temperature_max"] < df["temperature_min"]).sum()),
            "Out of range": int(((df["temperature_min"] < -90)
                                 | (df["temperature_max"] > 60)).sum()),
        })
    return pd.DataFrame(rows).set_index("City")


# ---------------------------------------------------------------------------
# Simple statistics used by the Streamlit pages.
# ---------------------------------------------------------------------------

def calculate_average_temperature(df):
    """Return the mean of the daily mean temperature, in °C."""
    return df["temperature_mean"].mean()


def calculate_yearly_average(df):
    """Return the mean temperature of each year (pandas.Series)."""
    return annual_mean(df)


def calculate_temperature_range(df):
    """Return the average daily range (max minus min), in °C."""
    return (df["temperature_max"] - df["temperature_min"]).mean()


def calculate_temperature_statistics(df):
    """Return count, mean, std, min, quartiles and max of the mean temperature."""
    return df["temperature_mean"].describe()


def calculate_temperature_anomalies(df, baseline_start=1991, baseline_end=2020):
    """Return the annual anomaly against the baseline period (see annual_anomaly)."""
    return annual_anomaly(df, baseline=(baseline_start, baseline_end))


def calculate_seasonal_average(df):
    """Return the mean temperature of each season over all years.

    December is counted in the winter of the following year, as in
    seasonal_mean.
    """
    return seasonal_mean(df).mean()


def calculate_hot_days(df, baseline_start=1991, baseline_end=2020):
    """Return the number of hot days of each complete year.

    Years without any hot day are included with a value of 0, so the
    series has no gaps.
    """
    complete = keep_complete_years(df)
    threshold = hot_day_threshold(complete, baseline=(baseline_start, baseline_end))
    return hot_days_per_year(complete, threshold)