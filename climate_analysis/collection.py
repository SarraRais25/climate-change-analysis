import pandas as pd
from pathlib import Path


def save_weather_data(df, filename):
    """
    Save weather data into a CSV file.
    """

    project_folder = Path(__file__).resolve().parents[1]
    output_path = project_folder / "data" / filename

    output_path.parent.mkdir(parents=True, exist_ok=True)

    df.to_csv(output_path, index=False)

    print(f"Data saved to: {output_path}")


def load_weather_data(filename):
    """
    Load weather data from a CSV file.
    """

    project_folder = Path(__file__).resolve().parents[1]
    file_path = project_folder / "data" / filename

    df = pd.read_csv(file_path)

    return df