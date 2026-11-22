# %% [markdown]
# # 04 – Méthode A : règles d'association (FP-Growth / Apriori)
# Objectif : trouver des combinaisons de conditions (lieu, heure, cause, véhicule, météo) associées à une blessure, à une victime piéton/cycliste ou à un décès.

# %%
import sys; sys.path.insert(0, ".")
import pandas as pd, numpy as np, time, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, seaborn as sns
from mlxtend.frequent_patterns import fpgrowth, apriori, association_rules
from src.io import *
sns.set_theme(style="whitegrid", context="talk")
df = load_processed()
for c in df.select_dtypes("category").columns: df[c] = df[c].astype(object)
df = df[(df.year >= 2016) & (df.date < "2026-11-01")].reset_index(drop=True)
print(len(df))

# %% [markdown]
# ## 1. Construction des transactions
# Chaque collision = un panier d'items catégoriels. Les valeurs « Unknown » sont exclues (règles triviales).

# %%
def build(d):
    X = {}
    def add(name, mask): X[name] = mask.to_numpy(bool)
    for b in d.borough.dropna().unique(): add(f"borough={b}", d.borough == b)
    for t in ["night", "morning_rush", "midday", "evening_rush", "evening"]: add(f"time={t}", d.time_band == t)
    add("weekend", d.is_weekend); add("holiday", d.is_holiday); add("intersection", d.is_intersection)
    for s in ["winter", "spring", "summer", "autumn"]: add(f"season={s}", d.season == s)
    add("rain", d.is_rainy); add("snow", d.is_snowy); add("period=post_covid", d.post_covid)
    add("1_vehicle", d.n_vehicles == 1); add("3+_vehicles", d.n_vehicles >= 3)
    for c in [c for c in d.columns if c.startswith("f_")]: add("cause=" + c[2:], d[c])
    for v in ["Truck", "Bus", "Motorcycle/Moped", "Bicycle", "E-Bike", "E-Scooter", "Taxi/For-hire", "Pickup/Van", "Emergency"]:
        add("veh=" + v, (d[[f"veh{i}_class" for i in range(1, 6)]] == v).any(axis=1))
    out = pd.DataFrame(X)
    out["OUT=injury"] = d.injury.to_numpy(); out["OUT=ped_victim"] = d.ped_victim.to_numpy()
    out["OUT=cyc_victim"] = d.cyc_victim.to_numpy(); out["OUT=fatal"] = d.severe.to_numpy()
    return out
T = build(df)
# drop items too rare/too common to be informative
sup = T.mean(); print(sup.sort_values().round(4).to_string())

# %% [markdown]
# ## 2. Extraction (FP-Growth) et règles dont la conséquence est un résultat

# %%
rng = np.random.RandomState(42)
S = T.iloc[rng.choice(len(T), 500_000, replace=False)]
OUT = [c for c in T.columns if c.startswith("OUT=")]

def mine(S, outcome, min_support, max_len=4, min_lift=1.2, min_conf=0.0):
    t0 = time.time()
    fi = fpgrowth(S, min_support=min_support, use_colnames=True, max_len=max_len)
    ru = association_rules(fi, metric="lift", min_threshold=min_lift)
    ru = ru[ru.consequents.apply(lambda s: s == frozenset([outcome]))]
    ru = ru[~ru.antecedents.apply(lambda s: any(i.startswith("OUT=") for i in s))]
    ru = ru[ru.confidence >= min_conf]
    print(outcome, len(fi), "itemsets", len(ru), "rules", round(time.time() - t0), "s")
    return ru

def prune(ru, tol=0.10):
    """drop a rule if a simpler rule (antecedent subset) already reaches lift >= lift/(1+tol): the extra items add little"""
    ru = ru.sort_values("lift", ascending=False).reset_index(drop=True)
    ants = ru.antecedents.tolist(); lifts = ru.lift.to_numpy(); keep = []
    for i in range(len(ru)):
        red = any(ants[j] < ants[i] and lifts[i] <= lifts[j] * (1 + tol) for j in range(len(ru)) if j != i)
        if not red: keep.append(i)
    return ru.loc[keep]

def fmt(ru):
    o = ru.copy(); o["antecedents"] = o.antecedents.apply(lambda s: " & ".join(sorted(s))); o["consequents"] = o.consequents.apply(lambda s: ", ".join(s))
    return o[["antecedents", "consequents", "support", "confidence", "lift"]].round(4)

R = {}
R["injury"] = prune(mine(S, "OUT=injury", 0.01, min_lift=1.15))
R["ped"] = prune(mine(S, "OUT=ped_victim", 0.005, min_lift=1.3))
R["cyc"] = prune(mine(S, "OUT=cyc_victim", 0.002, max_len=3, min_lift=1.3))
for k in R: print(k); print(fmt(R[k].head(12)).to_string(index=False))

# %% [markdown]
# ## 3. Décès : support très faible → extraction séparée sur les collisions avec blessés

# %%
inj = T[T["OUT=injury"]]
Sf = inj.iloc[rng.choice(len(inj), min(500_000, len(inj)), replace=False)]
R["fatal"] = prune(mine(Sf, "OUT=fatal", 0.0008, max_len=3, min_lift=1.5))
print("fatal | injury base rate:", Sf["OUT=fatal"].mean()); print(fmt(R["fatal"].head(12)).to_string(index=False))

# %% [markdown]
# ## 4. Comparaison Apriori vs FP-Growth (même résultat, temps différents) sur un échantillon

# %%
S2 = S.iloc[:100_000]
t0 = time.time(); a = apriori(S2, min_support=0.02, use_colnames=True, max_len=3); ta = time.time() - t0
t0 = time.time(); f = fpgrowth(S2, min_support=0.02, use_colnames=True, max_len=3); tf = time.time() - t0
print(f"Apriori: {len(a)} itemsets en {ta:.1f}s | FP-Growth: {len(f)} itemsets en {tf:.1f}s")
APRIORI_TXT = f"Apriori {len(a)} itemsets en {ta:.1f}s vs FP-Growth {len(f)} itemsets en {tf:.1f}s (100k transactions, support 2%)"

# %% [markdown]
# ## 5. Stabilité avant / après COVID
# Pour les meilleures règles « blessure », on recalcule support/confiance/lift séparément sur 2016–2019 et 2021+.

# %%
def stats(rule_ant, outcome, mask):
    m = np.ones(mask.sum(), bool); sub = T[mask]
    for i in rule_ant: m &= sub[i].to_numpy()
    n = m.sum(); conf = sub.loc[m, outcome].mean() if n else np.nan
    return n, conf, conf / sub[outcome].mean() if n else np.nan
pre = (df.year <= 2019).to_numpy(); post = (df.year >= 2021).to_numpy()
rows = []
for _, r in R["injury"].head(10).iterrows():
    npre, cpre, lpre = stats(r.antecedents, "OUT=injury", pre); npo, cpo, lpo = stats(r.antecedents, "OUT=injury", post)
    rows.append({"antecedents": " & ".join(sorted(r.antecedents)), "lift_all": round(r.lift, 2), "lift_pre": round(lpre, 2), "lift_post": round(lpo, 2), "conf_pre": round(cpre, 3), "conf_post": round(cpo, 3)})
stab = pd.DataFrame(rows); print(stab.to_string(index=False))

# %% [markdown]
# ## 6. Export et figures

# %%
fmt(R["injury"].head(20)).to_csv(TAB / "rules_injury_top20.csv", index=False)
pd.concat([fmt(R["ped"].head(10)).assign(target="ped"), fmt(R["cyc"].head(10)).assign(target="cyc")]).to_csv(TAB / "rules_vulnerable_top20.csv", index=False)
fmt(R["fatal"].head(10)).to_csv(TAB / "rules_fatal_top10.csv", index=False)
stab.to_csv(TAB / "rules_injury_stability.csv", index=False)
(TAB / "rules_notes.md").write_text(f"- {APRIORI_TXT}\n- Base rates (500k sample): injury {S['OUT=injury'].mean():.3f}, ped {S['OUT=ped_victim'].mean():.3f}, cyc {S['OUT=cyc_victim'].mean():.4f}; fatal among injury {Sf['OUT=fatal'].mean():.4f}\n", encoding="utf-8")
fig, axs = plt.subplots(1, 3, figsize=(20, 6))
for ax, (k, t) in zip(axs, [("injury", "Blessure"), ("ped", "Piéton touché"), ("cyc", "Cycliste touché")]):
    r = R[k]; sc = ax.scatter(r.support, r.confidence, c=r.lift, cmap="viridis", s=40); plt.colorbar(sc, ax=ax, label="lift"); ax.set_xscale("log")
    ax.set_xlabel("Support"); ax.set_ylabel("Confiance"); ax.set_title(f"Règles → {t}")
fig.text(0.99, 0.005, "Source : NYC Open Data – NYPD", ha="right", fontsize=8, color="gray"); plt.tight_layout(); plt.savefig(FIG / "04_rules_scatter.png", dpi=150); plt.close()
top = fmt(R["injury"].head(10)); fig, ax = plt.subplots(figsize=(12, 6)); ax.barh(top.antecedents[::-1], top.lift[::-1], color="#1f77b4")
ax.axvline(1, color="k", ls="--"); ax.set_xlabel("Lift"); ax.set_title("Top règles → blessure (élagage des redondances)"); plt.tight_layout(); plt.savefig(FIG / "04_rules_top_injury.png", dpi=150); plt.close()
