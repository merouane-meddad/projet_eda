# %% [markdown]
# # 03 – Analyse exploratoire (EDA)

# %%
import sys; sys.path.insert(0, ".")
import pandas as pd, numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, seaborn as sns
from IPython.display import Markdown, display
from src.io import *
sns.set_theme(style="whitegrid", context="talk"); plt.rcParams.update({"figure.dpi": 100, "savefig.dpi": 150, "figure.figsize": (11, 5.5)})
SRC = "Source : NYC Open Data – NYPD Motor Vehicle Collisions"
df = load_processed()
for c in df.select_dtypes("category").columns: df[c] = df[c].astype(object)
full = df[(df.date >= "2012-07-01") & (df.date < "2026-11-01")]
def save(name, fig=None):
    (fig or plt.gcf()).text(0.99, 0.005, SRC, ha="right", fontsize=8, color="gray")
    plt.tight_layout(); plt.savefig(FIG / f"03_{name}.png"); plt.close()
K = {}
def say(txt): display(Markdown("**Lecture :** " + txt))

# %% [markdown]
# ## 1. Évolution mensuelle

# %%
m = full.groupby(full.date.dt.to_period("M")).agg(crashes=("injury", "size"), injured=("persons_injured", "sum"), killed=("persons_killed", "sum"))
m.index = m.index.to_timestamp()
fig, ax = plt.subplots(); ax.plot(m.index, m.crashes, color="#1f77b4", label="Collisions"); ax.set_ylabel("Collisions / mois")
ax2 = ax.twinx(); ax2.plot(m.index, m.killed, color="#d62728", lw=1.2, label="Décès"); ax2.set_ylabel("Décès / mois"); ax2.grid(False)
ax.axvline(pd.Timestamp("2020-03-15"), ls="--", color="k"); ax.text(pd.Timestamp("2020-04-15"), m.crashes.max()*0.95, "COVID-19", fontsize=11)
ax.axvline(pd.Timestamp("2014-01-01"), ls=":", color="gray"); ax.text(pd.Timestamp("2014-02-01"), m.crashes.min(), "Vision Zero", fontsize=11)
ax.set_title("Collisions et décès par mois à New York"); save("monthly")
K["total"] = len(df); K["peak_month"] = str(m.crashes.idxmax())[:7]; K["peak_n"] = int(m.crashes.max())
say(f"Le volume culmine à {K['peak_n']:,} collisions/mois ({K['peak_month']}) puis chute fortement avec le COVID et ne retrouve jamais son niveau.")

# %% [markdown]
# ## 2. Taux de blessés par année

# %%
y = full[full.year.between(2013, 2025)].groupby("year").agg(n=("injury", "size"), inj=("injury", "mean"), fatal=("severe", "mean"), vul=("vulnerable_victim", "mean"))
fig, ax = plt.subplots(); ax.plot(y.index, y.inj * 100, "o-", label="Collisions avec blessé(s)"); ax.plot(y.index, y.vul * 100, "s-", label="Piéton/cycliste touché")
ax.set_ylabel("% des collisions"); ax.set_title("Part des collisions avec blessés, par année"); ax.legend(); save("injury_rate_year")
K["inj_2013"], K["inj_2025"] = y.inj[2013] * 100, y.inj[2025] * 100
say(f"Le taux de collisions avec blessés passe de {K['inj_2013']:.1f}% (2013) à {K['inj_2025']:.1f}% (2025).")

# %% [markdown]
# ## 3. Heure × jour de semaine

# %%
d = df[df.year >= 2016]; days = ["Lun", "Mar", "Mer", "Jeu", "Ven", "Sam", "Dim"]
fig, axs = plt.subplots(1, 2, figsize=(16, 5.5))
cnt = d.pivot_table(index="weekday", columns="hour", values="injury", aggfunc="size"); rate = d.pivot_table(index="weekday", columns="hour", values="injury", aggfunc="mean") * 100
sns.heatmap(cnt, ax=axs[0], cmap="Blues", yticklabels=days); axs[0].set_title("Nombre de collisions")
sns.heatmap(rate, ax=axs[1], cmap="Reds", yticklabels=days); axs[1].set_title("% avec blessé(s)")
for a in axs: a.set_xlabel("Heure"); a.set_ylabel("")
save("hour_weekday")
hr = d.groupby("hour").injury.agg(["size", "mean"]); K["peak_hour"] = int(hr["size"].idxmax()); K["worst_rate_hour"] = int(hr["mean"].idxmax()); K["worst_rate"] = hr["mean"].max() * 100
say(f"Le pic de collisions est à {K['peak_hour']} h (trafic), mais la probabilité de blessure est maximale à {K['worst_rate_hour']} h ({K['worst_rate']:.1f}%).")

# %% [markdown]
# ## 4. Causes

# %%
f1 = d[d.factor_1_n.notna()].groupby("factor_1_n").agg(n=("injury", "size"), rate=("injury", "mean")).sort_values("n", ascending=False).head(15)
fig, axs = plt.subplots(1, 2, figsize=(16, 7), sharey=True)
axs[0].barh(f1.index[::-1], f1.n[::-1], color="#1f77b4"); axs[0].set_title("Nombre de collisions")
axs[1].barh(f1.index[::-1], f1.rate[::-1] * 100, color="#d62728"); axs[1].set_title("% avec blessé(s)")
save("factors")
K["top_factor"] = f1.index[0]; K["unk_factor"] = (d.factor1_group == "Unknown").mean() * 100
K["worst_factor"] = f1.rate.idxmax(); K["worst_factor_rate"] = f1.rate.max() * 100
say(f"Cause n°1 : « {K['top_factor']} ». La cause la plus blessante du top 15 est « {K['worst_factor']} » ({K['worst_factor_rate']:.0f}% de blessés). {K['unk_factor']:.0f}% des collisions n'ont pas de cause renseignée.")

# %% [markdown]
# ## 5. Types de véhicules

# %%
share = df[df.year.between(2016, 2025)].groupby(["year", "veh1_class"]).size().unstack(fill_value=0)
share = share.div(share.sum(1), axis=0)[["E-Bike", "E-Scooter", "Motorcycle/Moped", "Bicycle", "Truck", "Bus"]] * 100
fig, axs = plt.subplots(1, 2, figsize=(16, 5.5)); share.plot(ax=axs[0], marker="o"); axs[0].set_title("Part du véhicule 1 par année (%)"); axs[0].set_ylabel("%"); axs[0].legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=3, frameon=False, fontsize=12, title=None); axs[0].set_xlabel("")
vr = d[d.veh1_class != "Unknown"].groupby("veh1_class").injury.mean().sort_values() * 100; vr.plot.barh(ax=axs[1], color="#d62728"); axs[1].set_title("% avec blessé(s) (véhicule 1)"); axs[1].set_ylabel("")
save("vehicles")
K["moto_rate"] = vr["Motorcycle/Moped"]; K["car_rate"] = vr["Car"]; K["bike_rate"] = vr["Bicycle"]
say(f"Les deux-roues sont bien plus à risque : {K['moto_rate']:.0f}% de blessés pour moto/mobylette et {K['bike_rate']:.0f}% pour vélo, contre {K['car_rate']:.0f}% pour une voiture.")

# %% [markdown]
# ## 6. Arrondissements

# %%
b = d[d.borough.notna()].groupby("borough").agg(n=("injury", "size"), inj=("injury", "mean"), vul=("vulnerable_victim", "mean"))
b["n"] = b.n / b.n.sum() * 100
fig, axs = plt.subplots(1, 3, figsize=(17, 5), sharey=True)
for a, (c, t) in zip(axs, [("n", "% des collisions"), ("inj", "% avec blessé(s)"), ("vul", "% piéton/cycliste touché")]):
    (b[c] * (1 if c == "n" else 100)).sort_values().plot.barh(ax=a, color="#1f77b4"); a.set_title(t); a.set_ylabel("")
save("borough")
K["borough_top"] = b.n.idxmax(); K["borough_vul"] = b.vul.idxmax(); K["borough_vul_rate"] = b.vul.max() * 100
say(f"{K['borough_top']} concentre le plus de collisions ; {K['borough_vul']} a la plus forte part de victimes piétons/cyclistes ({K['borough_vul_rate']:.1f}%).")

# %% [markdown]
# ## 7. Carte de densité des collisions avec piéton/cycliste

# %%
v = d[d.vulnerable_victim & d.has_coords]
fig, ax = plt.subplots(figsize=(9, 9)); hb = ax.hexbin(v.longitude, v.latitude, gridsize=130, bins="log", cmap="inferno", mincnt=1)
ax.set_aspect(1 / np.cos(np.radians(40.7))); ax.set_xlim(-74.27, -73.69); ax.set_ylim(40.49, 40.92); plt.colorbar(hb, label="log10(collisions)")
ax.set_title("Collisions avec piéton/cycliste touché (2016+)"); ax.set_xlabel("Longitude"); ax.set_ylabel("Latitude"); save("density_map")
say(f"{len(v):,} collisions localisées touchent un piéton ou un cycliste ; elles se concentrent à Manhattan, au nord de Brooklyn et dans le Bronx, ce qui motive le clustering spatial (méthode C).")

# %% [markdown]
# ## 8. Types de victimes

# %%
vt = full[full.year.between(2013, 2025)].groupby("year")[["ped_injured", "cyc_injured", "mot_injured"]].sum()
vt.columns = ["Piétons", "Cyclistes", "Automobilistes"]
fig, ax = plt.subplots(); vt.plot(ax=ax, marker="o"); ax.set_ylabel("Blessés / an"); ax.set_title("Blessés par type de victime"); save("victims")
say(f"Les blessés cyclistes passent de {vt.Cyclistes[2013]:,} (2013) à {vt.Cyclistes[2025]:,} (2025) ; les automobilistes blessés passent de {vt.Automobilistes[2013]:,} à {vt.Automobilistes[2025]:,}.")

# %% [markdown]
# ## 9. Météo

# %%
d2 = d.assign(weather=np.where(d.is_snowy, "Neige", np.where(d.is_rainy, "Pluie", "Sec")))
w = d2.groupby("weather").agg(n=("injury", "size"), inj=("injury", "mean"), vul=("vulnerable_victim", "mean"))
w[["inj", "vul"]] *= 100
fig, ax = plt.subplots(); w[["inj", "vul"]].plot.bar(ax=ax, rot=0); ax.set_ylabel("%"); ax.set_title("Taux de blessure selon la météo"); ax.legend(["Blessé(s)", "Piéton/cycliste"]); save("weather")
say("Taux de blessés : " + ", ".join(f"{i} {r.inj:.1f}%" for i, r in w.iterrows()) + ".")

# %% [markdown]
# ## 10. Valeurs manquantes

# %%
raw = pd.read_parquet(INTERIM / "crashes.parquet", columns=["borough", "latitude", "zip_code", "on_street", "cross_street", "factor_1", "factor_2"])
raw_miss = raw.isna().mean() * 100
fig, ax = plt.subplots(); raw_miss.sort_values().plot.barh(ax=ax, color="gray"); ax.set_xlabel("% manquant (brut)"); ax.set_title("Valeurs manquantes (données brutes)"); save("missing")
fu = (raw.factor_1 == "Unspecified").mean() * 100
say(f"L'arrondissement (29%) et la localisation sont souvent absents ; la cause 1 est « Unspecified » dans {fu:.0f}% des cas : limite importante pour les méthodes A et B.")

# %% [markdown]
# ## Chiffres clés et hypothèses

# %%
hyp = d.groupby("time_band").injury.mean() * 100
sev = full[full.persons_killed > 0]; ped_share = sev.ped_killed.sum() / sev.persons_killed.sum() * 100
lines = ["# EDA key numbers", "",
 f"- Collisions (clean): {K['total']:,}; période 2012-07 → 2026-11",
 f"- Pic mensuel: {K['peak_n']:,} ({K['peak_month']})",
 f"- Taux de collisions avec blessé: {K['inj_2013']:.1f}% (2013) → {K['inj_2025']:.1f}% (2025)",
 f"- Heure du pic: {K['peak_hour']} h ; heure avec le plus fort taux de blessure: {K['worst_rate_hour']} h ({K['worst_rate']:.1f}%)",
 f"- Cause n°1: {K['top_factor']} ; cause non renseignée: {K['unk_factor']:.0f}%",
 f"- Taux de blessure: moto/mobylette {K['moto_rate']:.0f}%, vélo {K['bike_rate']:.0f}%, voiture {K['car_rate']:.0f}%",
 f"- Arrondissement le plus touché en volume: {K['borough_top']}; plus forte part piétons/cyclistes: {K['borough_vul']} ({K['borough_vul_rate']:.1f}%)",
 f"- Taux de blessure par tranche horaire: " + ", ".join(f"{i} {v:.1f}%" for i, v in hyp.items()),
 f"- Part des piétons dans les décès: {ped_share:.0f}%",
 "", "## Hypothèses à tester (méthodes A–C)",
 "- La nuit + vitesse/alcool augmente la probabilité de blessure (A, B).",
 "- Les deux-roues (moto, vélo, e-bike) sont sur-représentés dans les collisions blessantes (A, B).",
 "- Les victimes piétons/cyclistes se concentrent en hotspots stables aux grands carrefours (C).",
 "- La météo a un effet secondaire (B : importance faible)."]
(TAB / "eda_key_numbers.md").write_text("\n".join(lines), encoding="utf-8"); print("\n".join(lines))
