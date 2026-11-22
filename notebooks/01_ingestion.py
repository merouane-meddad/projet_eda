# %% [markdown]
# # 01 – Ingestion
# Conversion du CSV brut (NYC Open Data – NYPD Motor Vehicle Collisions) en parquet typé + météo.

# %%
import sys; sys.path.insert(0, ".")
import pandas as pd, requests, time
from src.io import *

# %%
df = load_raw()
df["crash_dt"] = pd.to_datetime(df["CRASH DATE"] + " " + df["CRASH TIME"], format="%m/%d/%Y %H:%M", errors="coerce")
print("unparsed datetimes:", df.crash_dt.isna().sum())
df = df.drop(columns=["CRASH DATE", "CRASH TIME"])
rename = {"NUMBER OF PERSONS INJURED": "persons_injured", "NUMBER OF PERSONS KILLED": "persons_killed",
          "NUMBER OF PEDESTRIANS INJURED": "ped_injured", "NUMBER OF PEDESTRIANS KILLED": "ped_killed",
          "NUMBER OF CYCLIST INJURED": "cyc_injured", "NUMBER OF CYCLIST KILLED": "cyc_killed",
          "NUMBER OF MOTORIST INJURED": "mot_injured", "NUMBER OF MOTORIST KILLED": "mot_killed",
          "ZIP CODE": "zip_code", "ON STREET NAME": "on_street", "CROSS STREET NAME": "cross_street",
          "OFF STREET NAME": "off_street", "COLLISION_ID": "collision_id"}
df = df.rename(columns=rename)
df.columns = [c.lower().replace(" ", "_") for c in df.columns]
df = df.rename(columns={f"contributing_factor_vehicle_{i}": f"factor_{i}" for i in range(1, 6)})
df = df.rename(columns={f"vehicle_type_code_{i}": f"veh_{i}" for i in range(1, 6)})
print(df.shape, df.crash_dt.min(), df.crash_dt.max())
print((df.isna().mean() * 100).round(1).to_string())

# %%
save_parquet(df, INTERIM / "crashes.parquet")
import os; print(os.path.getsize(INTERIM / "crashes.parquet") / 1e6, "MB")

# %% [markdown]
# ## Météo quotidienne (Open-Meteo archive API, New York Central Park)

# %%
url = ("https://archive-api.open-meteo.com/v1/archive?latitude=40.78&longitude=-73.97"
       "&start_date=2012-07-01&end_date=2026-11-18&timezone=America%2FNew_York"
       "&daily=precipitation_sum,snowfall_sum,temperature_2m_max,temperature_2m_min,wind_speed_10m_max")
try:
    r = requests.get(url, timeout=120); r.raise_for_status()
    w = pd.DataFrame(r.json()["daily"]).rename(columns={"time": "date"})
    w.to_csv(RAW / "weather_nyc_daily.csv", index=False)
    print(w.shape, w.head(), "accessed", time.strftime("%Y-%m-%d"))
except Exception as e:
    print("WEATHER FAILED", e)
