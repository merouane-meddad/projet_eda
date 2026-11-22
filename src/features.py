"""Feature engineering."""
import numpy as np
import pandas as pd
import holidays

COVID_START = pd.Timestamp("2020-03-15")


def time_features(df):
    dt = df.crash_dt
    df["date"] = dt.dt.normalize()
    df["year"] = dt.dt.year.astype("int16")
    df["month"] = dt.dt.month.astype("int8")
    df["weekday"] = dt.dt.dayofweek.astype("int8")
    df["hour"] = dt.dt.hour.astype("int8")
    df["is_weekend"] = df.weekday >= 5
    df["time_band"] = pd.cut(df.hour, [-1, 5, 9, 15, 19, 23],
                             labels=["night", "morning_rush", "midday", "evening_rush", "evening"]).astype("string")
    df["season"] = df.month.map({12: "winter", 1: "winter", 2: "winter", 3: "spring", 4: "spring", 5: "spring",
                                 6: "summer", 7: "summer", 8: "summer", 9: "autumn", 10: "autumn", 11: "autumn"})
    df["post_covid"] = dt >= COVID_START
    hol = holidays.US(years=range(2012, 2027))
    df["is_holiday"] = df.date.dt.date.isin(set(hol.keys()))
    df["time_placeholder"] = (dt.dt.minute == 0) & dt.dt.hour.isin([0, 12])  # suspicious round times
    return df


def targets(df):
    df["n_victims"] = (df.persons_injured + df.persons_killed).astype("int16")
    df["injury"] = df.n_victims > 0
    df["severe"] = df.persons_killed > 0
    df["vulnerable_victim"] = (df.ped_injured + df.ped_killed + df.cyc_injured + df.cyc_killed) > 0
    df["ped_victim"] = (df.ped_injured + df.ped_killed) > 0
    df["cyc_victim"] = (df.cyc_injured + df.cyc_killed) > 0
    return df


def weather(df, path):
    w = pd.read_csv(path, parse_dates=["date"])
    w = w.rename(columns={"precipitation_sum": "precip_mm", "snowfall_sum": "snow_cm",
                          "temperature_2m_max": "tmax", "temperature_2m_min": "tmin",
                          "wind_speed_10m_max": "wind_max"})
    df = df.merge(w, on="date", how="left")
    df["is_rainy"] = df.precip_mm >= 1
    df["is_snowy"] = df.snow_cm > 0
    return df
