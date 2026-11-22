# %% [markdown]
# # 02 – Nettoyage, normalisation, features

# %%
import sys; sys.path.insert(0, ".")
import pandas as pd, numpy as np, json
from src.io import *
from src import cleaning as C, features as F
df = load_interim(); log = {"rows_in": len(df)}
miss_before = (df.isna().mean() * 100).round(1)

# %% [markdown]
# ## 1. Doublons, coordonnées, arrondissement

# %%
log["dup_collision_id"] = int(df.collision_id.duplicated().sum()); log["dup_rows"] = int(df.duplicated().sum())
df = df.drop_duplicates("collision_id")
na_cnt = df[["persons_injured","persons_killed"]].isna().any(axis=1)
log["dropped_na_person_counts"] = int(na_cnt.sum()); df = df[~na_cnt].copy()
df = C.clean_coords(df, log)
df = C.impute_borough(df, log)
for c in ["on_street", "cross_street", "off_street"]: df[c] = C.clean_street(df[c])
df["zip_code"] = df.zip_code.astype("string").str.strip()
df["has_coords"] = df.latitude.notna()
df["is_intersection"] = df.on_street.notna() & df.cross_street.notna()
print(log)

# %% [markdown]
# ## 2. Facteurs contributifs et types de véhicules

# %%
for i in range(1, 6):
    df[f"factor_{i}_n"] = C.norm_factor(df[f"factor_{i}"])
    df[f"factor{i}_group"] = C.group_factor(df[f"factor_{i}_n"])
    df[f"veh{i}_class"] = C.classify_vehicle(df[f"veh_{i}"])
log["factor1_unknown_pct"] = float((df.factor1_group == "Unknown").mean() * 100)
log["veh1_other_pct"] = float((df.veh1_class == "Other").mean() * 100)
log["veh1_unknown_pct"] = float((df.veh1_class == "Unknown").mean() * 100)
print(df.factor1_group.value_counts(normalize=True).round(3)); print(df.veh1_class.value_counts(normalize=True).round(3))
# check the biggest raw labels that fell in "Other"
print(df.loc[df.veh1_class == "Other", "veh_1"].str.upper().value_counts().head(25))

# %% [markdown]
# ## 3. Features

# %%
df = F.time_features(df); df = F.targets(df)
vcols = [f"veh{i}_class" for i in range(1, 6)]
df["n_vehicles"] = df[[f"veh_{i}" for i in range(1, 6)]].notna().sum(axis=1).clip(lower=1).astype("int8")
V = df[vcols]
df["involves_truck"] = (V == "Truck").any(axis=1); df["involves_bus"] = (V == "Bus").any(axis=1)
df["involves_moto"] = (V == "Motorcycle/Moped").any(axis=1); df["involves_bike"] = (V == "Bicycle").any(axis=1)
df["involves_ebike_escooter"] = V.isin(["E-Bike", "E-Scooter"]).any(axis=1)
G = df[[f"factor{i}_group" for i in range(1, 6)]]
for g in [x for x, _ in C.FACTOR_GROUPS]:
    df["f_" + g.lower().replace("/", "_").replace(" ", "_").replace("-", "_")] = (G == g).any(axis=1)
df = F.weather(df, RAW / "weather_nyc_daily.csv")
log["time_placeholder_pct"] = float(df.time_placeholder.mean() * 100)
log["midnight_exact_pct"] = float(((df.crash_dt.dt.hour == 0) & (df.crash_dt.dt.minute == 0)).mean() * 100)
log["weather_missing_pct"] = float(df.precip_mm.isna().mean() * 100)
print(log)

# %%
keep = ["collision_id", "crash_dt", "date", "year", "month", "weekday", "hour", "is_weekend", "time_band", "season",
        "post_covid", "is_holiday", "time_placeholder", "borough", "borough_imputed", "zip_code", "latitude", "longitude",
        "has_coords", "on_street", "cross_street", "off_street", "is_intersection",
        "persons_injured", "persons_killed", "ped_injured", "ped_killed", "cyc_injured", "cyc_killed", "mot_injured", "mot_killed",
        "n_victims", "injury", "severe", "vulnerable_victim", "ped_victim", "cyc_victim", "n_vehicles"]
keep += [f"factor{i}_group" for i in range(1, 6)] + [f"factor_{i}_n" for i in range(1, 6)] + vcols
keep += [c for c in df.columns if c.startswith("f_") or c.startswith("involves_")]
keep += ["precip_mm", "snow_cm", "tmax", "tmin", "wind_max", "is_rainy", "is_snowy"]
out = df[keep].copy()
for c in out.select_dtypes("string").columns: out[c] = out[c].astype("category")
save_parquet(out, PROCESSED / "crashes_clean.parquet")
log["rows_out"] = len(out); log["cols_out"] = out.shape[1]
miss_after = (out.isna().mean() * 100).round(1)

# %% [markdown]
# ## Résumé qualité (export vers reports/tables)

# %%
lines = ["# Data quality summary", "", "## Log", "", "```json", json.dumps(log, indent=2), "```", "",
         "## Missing values (%) before / after", "", "| column | before | after |", "|---|---|---|"]
for c in miss_after.index:
    b = miss_before.get(c, np.nan)
    if (not pd.isna(b) and b > 0) or miss_after[c] > 0: lines.append(f"| {c} | {b} | {miss_after[c]} |")
(TAB / "data_quality.md").write_text("\n".join(lines), encoding="utf-8")
dd = ["# Data dictionary (crashes_clean.parquet)", "", "| column | dtype |", "|---|---|"] + [f"| {c} | {t} |" for c, t in out.dtypes.astype(str).items()]
dd += ["", "Targets: `injury` (≥1 injured/killed), `severe` (≥1 killed), `vulnerable_victim` (pedestrian or cyclist hurt/killed). Never use *_injured/*_killed/n_victims as features."]
(TAB / "data_dictionary.md").write_text("\n".join(dd), encoding="utf-8")
print(out.shape)
