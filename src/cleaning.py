"""Cleaning functions (pure: take a DataFrame, return a DataFrame)."""
import re
import numpy as np
import pandas as pd

LAT_MIN, LAT_MAX, LON_MIN, LON_MAX = 40.49, 40.92, -74.26, -73.69

# ---------- factors ----------
FACTOR_FIX = {"illnes": "illness", "drugs (illegal)": "drugs (illegal)", "cell phone (hand-held)": "cell phone (hand-held)",
              "reaction to other uninvolved vehicle": "reaction to uninvolved vehicle",
              "tire/wheel failure/inadequate": "tire failure/inadequate",
              "drug involvement": "drugs (illegal)", "failure to maintain lane": "failure to keep right"}
UNKNOWN_F = {"unspecified", "does not apply", "1", "80", ""}

FACTOR_GROUPS = [
    ("Distraction", r"distraction|cell phone|texting|electronic|headphones|navigation|eating|inattention"),
    ("Speed", r"unsafe speed|aggressive"),
    ("Right-of-way", r"yield|traffic control disregarded"),
    ("Following too closely", r"following too closely"),
    ("Impairment", r"alcohol|drug|cannabis|prescription|fatigued|fell asleep|lost consciousness|illness|physical disability"),
    ("Lane/turning", r"lane|passing|turning|backing|keep right|over-correcting|slow moving"),
    ("Vehicle defect", r"defective|failure/inadequate|steering failure|tow hitch|lighting|headlights|windshield|tinted|oversized"),
    ("Road/environment", r"pavement|obstruction|glare|view obstructed|animals|shoulders|traffic control device|bus stop|lane marking"),
    ("Pedestrian/cyclist error", r"pedestrian|bicyclist"),
    ("Other", r"other vehicular|reaction to|driverless|vandalism|inexperience"),
]


def norm_factor(s: pd.Series) -> pd.Series:
    """Lowercase/strip, fix spelling variants, map placeholders to NaN (-> 'Unknown')."""
    x = s.astype("string").str.strip().str.lower().replace(FACTOR_FIX)
    x = x.where(~x.isin(UNKNOWN_F), pd.NA)
    return x


def group_factor(s: pd.Series) -> pd.Series:
    """s: normalised factor (lowercase, NA = unknown) -> family."""
    uniq = s.dropna().unique()
    mp = {}
    for u in uniq:
        mp[u] = "Other"
        for name, pat in FACTOR_GROUPS:
            if re.search(pat, u):
                mp[u] = name
                break
    return s.map(mp).fillna("Unknown")


# ---------- vehicles ----------
VEH_RULES = [
    ("E-Bike", r"E-?\s?BIK|EBIKE"),
    ("E-Scooter", r"E-?\s?SCOOT|STANDING SCOOTER|^SCOOTER$|ESCOOT"),
    ("Motorcycle/Moped", r"MOTORC|MOPED|MOTORSC|MOTORBIKE|MINIBIKE|MINICYCLE|DIRT BIKE|^MC$|SCOOTER"),
    ("Bicycle", r"^BIKE$|BICYCL|PEDICAB|^BICYCLE"),
    ("Emergency", r"AMBUL|FIRE|FDNY|POLICE|^EMS|NYPD"),
    ("Bus", r"\bBUS\b|OMNIBUS|BUS\b"),
    ("Taxi/For-hire", r"TAXI|LIVERY|LIMO|UBER|LYFT|FOR HIRE"),
    ("Truck", r"TRUCK|TRACT|DUMP|TANKER|FLAT|GARBAGE|REFUSE|CHASSIS|CONCRETE|MIXER|TRAIL|LARGE COM|STAKE|LIFT BOOM|SNOW PLOW|\bTOW\b|BOX|BEVERAGE|ARMORED|REFRIG|^TRK|^TK$"),
    ("Car", r"SEDAN|STATION|SPORT UTIL|PASSENGER|\bSUV\b|CONVERTIBLE|COUPE|\bDR\b|SUBN|3-DOOR|\bCAR\b|^4DSD|^2DSD"),
    ("Pickup/Van", r"PICK|^PK$|\bVAN\b|SMALL COM|UTILITY|CARRY ALL|DELIVERY|^VN$"),
    ("Unknown", r"^UNKNOWN$|^UNK$|^$|^NAN$|^NA$"),
    ("Other", r"OTHER"),
]


def classify_vehicle(s: pd.Series) -> pd.Series:
    up = s.astype("string").str.upper().str.strip()
    mp = {}
    for u in up.dropna().unique():
        cls = "Other"
        for name, pat in VEH_RULES:
            if re.search(pat, u):
                cls = name
                break
        mp[u] = cls
    return up.map(mp).fillna("Unknown")


# ---------- geo ----------
def clean_coords(df: pd.DataFrame, log: dict) -> pd.DataFrame:
    bad = ~df.latitude.between(LAT_MIN, LAT_MAX) | ~df.longitude.between(LON_MIN, LON_MAX)
    bad &= df.latitude.notna()
    log["coords_outside_nyc_or_zero"] = int(bad.sum())
    df.loc[bad | df.latitude.isna() | df.longitude.isna(), ["latitude", "longitude"]] = np.nan
    return df


def impute_borough(df: pd.DataFrame, log: dict, k: int = 5) -> pd.DataFrame:
    """KNN on (lat, lon) trained on rows with known borough; holdout accuracy is logged."""
    from sklearn.neighbors import KNeighborsClassifier
    from sklearn.model_selection import train_test_split
    df["borough"] = df["borough"].astype("string").str.upper().str.strip()
    known = df.borough.notna() & df.latitude.notna()
    X = df.loc[known, ["latitude", "longitude"]].to_numpy("float64")
    y = df.loc[known, "borough"].to_numpy()
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.02, random_state=42)
    knn = KNeighborsClassifier(n_neighbors=k, n_jobs=-1).fit(Xtr, ytr)
    log["borough_knn_holdout_acc"] = float((knn.predict(Xte) == yte).mean())
    knn.fit(X, y)
    todo = df.borough.isna() & df.latitude.notna()
    df["borough_imputed"] = False
    df.loc[todo, "borough"] = knn.predict(df.loc[todo, ["latitude", "longitude"]].to_numpy("float64"))
    df.loc[todo, "borough_imputed"] = True
    log["borough_imputed_rows"] = int(todo.sum())
    return df


def clean_street(s: pd.Series) -> pd.Series:
    return s.astype("string").str.upper().str.replace(r"\s+", " ", regex=True).str.strip().replace("", pd.NA)
