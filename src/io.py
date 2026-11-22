"""Load / save helpers. Paths are relative to the project root."""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
INTERIM = ROOT / "data" / "interim"
PROCESSED = ROOT / "data" / "processed"
FIG = ROOT / "reports" / "figures"
TAB = ROOT / "reports" / "tables"

RAW_CSV = RAW / "export.csv"

STR_COLS = ["BOROUGH", "ZIP CODE", "ON STREET NAME", "CROSS STREET NAME", "OFF STREET NAME",
            "CONTRIBUTING FACTOR VEHICLE 1", "CONTRIBUTING FACTOR VEHICLE 2",
            "CONTRIBUTING FACTOR VEHICLE 3", "CONTRIBUTING FACTOR VEHICLE 4",
            "CONTRIBUTING FACTOR VEHICLE 5", "COLLISION_ID",
            "VEHICLE TYPE CODE 1", "VEHICLE TYPE CODE 2", "VEHICLE TYPE CODE 3",
            "VEHICLE TYPE CODE 4", "VEHICLE TYPE CODE 5"]
COUNT_COLS = ["NUMBER OF PERSONS INJURED", "NUMBER OF PERSONS KILLED",
              "NUMBER OF PEDESTRIANS INJURED", "NUMBER OF PEDESTRIANS KILLED",
              "NUMBER OF CYCLIST INJURED", "NUMBER OF CYCLIST KILLED",
              "NUMBER OF MOTORIST INJURED", "NUMBER OF MOTORIST KILLED"]


def load_raw(**kw):
    dtypes = {c: "string" for c in STR_COLS}
    dtypes.update({c: "Int16" for c in COUNT_COLS})
    dtypes.update({"LATITUDE": "float32", "LONGITUDE": "float32"})
    return pd.read_csv(RAW_CSV, dtype=dtypes, usecols=lambda c: c != "LOCATION",
                       **kw)


def save_parquet(df, path):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(path, index=False)


def load_interim():
    return pd.read_parquet(INTERIM / "crashes.parquet")


def load_processed(name="crashes_clean"):
    return pd.read_parquet(PROCESSED / f"{name}.parquet")
