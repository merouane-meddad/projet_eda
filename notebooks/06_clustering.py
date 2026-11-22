# %% [markdown]
# # 06 – Méthode C : clustering spatial (hotspots piétons/cyclistes)

# %%
import sys; sys.path.insert(0, ".")
import pandas as pd, numpy as np, time, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, seaborn as sns, folium
from pyproj import Transformer
from sklearn.cluster import DBSCAN, KMeans, MiniBatchKMeans
from sklearn.neighbors import NearestNeighbors
from sklearn.metrics import silhouette_score
from src.io import *
sns.set_theme(style="whitegrid", context="talk"); RS = 42
df = load_processed()
for c in df.select_dtypes("category").columns: df[c] = df[c].astype(object)
v = df[(df.year >= 2016) & (df.date < "2026-11-01") & df.vulnerable_victim & df.has_coords].reset_index(drop=True)
tf = Transformer.from_crs("EPSG:4326", "EPSG:2263", always_xy=True)
x, y = tf.transform(v.longitude.to_numpy(), v.latitude.to_numpy()); XY = np.c_[x, y] * 0.3048  # feet -> metres
print(len(v), "points")

# %% [markdown]
# ## 1. Choix de eps (graphe des k-distances)

# %%
MS = 30
samp = np.random.RandomState(RS).choice(len(XY), 30_000, replace=False)
nn = NearestNeighbors(n_neighbors=MS).fit(XY); kd = np.sort(nn.kneighbors(XY[samp])[0][:, -1])
fig, ax = plt.subplots(figsize=(9, 5.5)); ax.plot(kd); ax.set_ylim(0, 400); ax.set_ylabel(f"Distance au {MS}e voisin (m)"); ax.set_xlabel("Points triés (échantillon)"); ax.set_title("Graphe des k-distances (min_samples=30)")
for e in [50, 100]: ax.axhline(e, ls="--", color="gray")
fig.text(0.99, 0.005, "Source : NYC Open Data – NYPD", ha="right", fontsize=8, color="gray"); plt.tight_layout(); plt.savefig(FIG / "06_kdistance.png", dpi=150); plt.close()
print("median k-dist (m):", np.median(kd))

# %% [markdown]
# ## 2. DBSCAN : sensibilité à eps

# %%
def run_db(XYs, eps, ms=MS):
    lab = DBSCAN(eps=eps, min_samples=ms, algorithm="ball_tree", n_jobs=-1).fit_predict(XYs)
    return lab
sens = []
for eps in [30, 50, 75, 100]:
    t0 = time.time(); lab = run_db(XY, eps); k = lab.max() + 1; sz = np.bincount(lab[lab >= 0]) if k else np.array([0])
    sens.append({"eps_m": eps, "clusters": k, "noise_%": round((lab < 0).mean() * 100, 1), "largest_cluster": int(sz.max()), "s": round(time.time() - t0)}); print(sens[-1])
sens = pd.DataFrame(sens); sens.to_csv(TAB / "clustering_eps_sensitivity.csv", index=False)

# %%
# choose: the largest eps whose biggest cluster stays < 1% of points (avoid chaining along avenues)
ok = sens[sens.largest_cluster < 0.01 * len(XY)]; EPS = int(ok.eps_m.max()) if len(ok) else 50
print("EPS =", EPS); lab = run_db(XY, EPS); v["cluster"] = lab; K = lab.max() + 1
sub = np.where(lab >= 0)[0]; ss = np.random.RandomState(RS).choice(sub, 10_000, replace=False)
SIL_DB = silhouette_score(XY[ss], lab[ss]); print("clusters", K, "noise", (lab < 0).mean(), "silhouette (non-noise sample)", SIL_DB)

# %% [markdown]
# ## 3. Comparaison avec k-means (même nombre de clusters)

# %%
km = MiniBatchKMeans(n_clusters=K, random_state=RS, n_init=3, batch_size=10_000).fit(XY); kl = km.labels_
sk = np.random.RandomState(RS).choice(len(XY), 10_000, replace=False); SIL_KM = silhouette_score(XY[sk], kl[sk])
d_km = np.linalg.norm(XY - km.cluster_centers_[kl], axis=1)
cent = np.array([XY[lab == c].mean(0) for c in range(K)]); d_db = np.linalg.norm(XY[lab >= 0] - cent[lab[lab >= 0]], axis=1)
CMP = pd.DataFrame({"method": ["DBSCAN", "K-means"], "k": [K, K], "points_assigned_%": [round((lab >= 0).mean() * 100, 1), 100.0],
                    "median_dist_to_centre_m": [round(np.median(d_db)), round(np.median(d_km))], "p90_dist_m": [round(np.percentile(d_db, 90)), round(np.percentile(d_km, 90))],
                    "silhouette": [round(SIL_DB, 3), round(SIL_KM, 3)]}); print(CMP.to_string(index=False)); CMP.to_csv(TAB / "clustering_comparison.csv", index=False)
fig, axs = plt.subplots(1, 2, figsize=(17, 8))
for a, (lb, t) in zip(axs, [(lab, f"DBSCAN (eps={EPS} m) : {K} hotspots"), (kl, f"K-means : k={K}")]):
    m = lb >= 0; a.scatter(v.longitude[~m], v.latitude[~m], s=0.3, c="lightgray"); a.scatter(v.longitude[m], v.latitude[m], s=0.5, c=lb[m] % 20, cmap="tab20")
    a.set_aspect(1 / np.cos(np.radians(40.7))); a.set_xlim(-74.05, -73.75); a.set_ylim(40.55, 40.9); a.set_title(t, fontsize=14); a.set_xlabel("Longitude"); a.set_ylabel("Latitude")
fig.text(0.99, 0.005, "Source : NYC Open Data – NYPD", ha="right", fontsize=8, color="gray"); plt.tight_layout(); plt.savefig(FIG / "06_dbscan_vs_kmeans.png", dpi=150); plt.close()

# %% [markdown]
# ## 4. Profil des 15 principaux hotspots

# %%
def mode(s): s = s.dropna(); return s.mode().iat[0] if len(s) else ""
rows = []
v["street"] = v.on_street.fillna("") + " / " + v.cross_street.fillna("")
for c, g in v[v.cluster >= 0].groupby("cluster"):
    streets = g.on_street.dropna().value_counts()
    fg = g.factor1_group[g.factor1_group != "Unknown"].value_counts()
    rows.append({"cluster": c, "collisions": len(g), "ped_victims": int(g.ped_victim.sum()), "cyc_victims": int(g.cyc_victim.sum()), "injured": int(g.persons_injured.sum()), "killed": int(g.persons_killed.sum()),
                 "borough": mode(g.borough), "main_streets": " | ".join(streets.index[:2]), "peak_hour": int(g.hour.mode().iat[0]), "top_cause": fg.index[0] if len(fg) else "",
                 "top_vehicle": mode(g.veh1_class[g.veh1_class != "Unknown"]), "lat": g.latitude.mean(), "lon": g.longitude.mean(), "share_ped_%": round(g.ped_victim.mean() * 100)})
H = pd.DataFrame(rows).sort_values("collisions", ascending=False).reset_index(drop=True)
H.head(15).round(5).to_csv(TAB / "hotspots_top15.csv", index=False); H.round(5).to_csv(TAB / "hotspots_all.csv", index=False)
print(H.head(15)[["collisions", "ped_victims", "cyc_victims", "killed", "borough", "main_streets", "peak_hour", "top_cause", "top_vehicle"]].to_string())
top15_share = H.head(15).collisions.sum() / (lab >= 0).sum() * 100
print("top-15 share of clustered points %:", top15_share)

# %% [markdown]
# ## 5. Cartes

# %%
mp = folium.Map(location=[40.73, -73.95], zoom_start=11, tiles="cartodbpositron")
for i, r in H.head(100).iterrows():
    folium.CircleMarker([r.lat, r.lon], radius=4 + r.collisions ** 0.5 / 3, color="#d62728" if i < 15 else "#1f77b4", fill=True, fill_opacity=0.6,
                        popup=f"#{i+1} {r.main_streets}<br>{r.collisions} collisions, {r.ped_victims} piétons, {r.cyc_victims} cyclistes, {r.killed} décès<br>pic: {r.peak_hour} h; cause: {r.top_cause}").add_to(mp)
mp.save(FIG / "06_hotspots_map.html")
fig, ax = plt.subplots(figsize=(9, 9)); ax.scatter(v.longitude, v.latitude, s=0.2, c="lightgray")
sc = ax.scatter(H.lon[15:100], H.lat[15:100], s=H.collisions[15:100] / 2, c="#1f77b4", alpha=0.5, label="hotspots 16-100"); ax.scatter(H.lon[:15], H.lat[:15], s=H.collisions[:15] / 2, c="#d62728", alpha=0.8, label="Top 15")
for i, r in H.head(15).iterrows(): ax.annotate(str(i + 1), (r.lon, r.lat), fontsize=10, ha="center", va="center", color="white")
ax.set_aspect(1 / np.cos(np.radians(40.7))); ax.set_xlim(-74.05, -73.75); ax.set_ylim(40.55, 40.9); ax.legend(loc="lower right", fontsize=10); ax.set_title("Hotspots de collisions avec piéton/cycliste (DBSCAN)"); ax.set_xlabel("Longitude"); ax.set_ylabel("Latitude")
fig.text(0.99, 0.005, "Source : NYC Open Data – NYPD", ha="right", fontsize=8, color="gray"); plt.tight_layout(); plt.savefig(FIG / "06_hotspots_map.png", dpi=150); plt.close()

# %% [markdown]
# ## 6. Stabilité temporelle : hotspots 2016-2019 vs 2022+

# %%
def centroids(mask):
    sel = np.where(mask)[0]; l = run_db(XY[sel], EPS); good = np.where(l >= 0)[0]
    out = pd.DataFrame({"x": XY[sel][good, 0], "y": XY[sel][good, 1], "c": l[good]}).groupby("c").agg(x=("x", "mean"), y=("y", "mean"), n=("x", "size")).sort_values("n", ascending=False)
    return out
A = centroids((v.year <= 2019).to_numpy()); B = centroids((v.year >= 2022).to_numpy()); print(len(A), "clusters 2016-19;", len(B), "clusters 2022+")
tA = A.head(15); nnB = NearestNeighbors(n_neighbors=1).fit(B[["x", "y"]].to_numpy()); dist = nnB.kneighbors(tA[["x", "y"]].to_numpy())[0][:, 0]
STAB = (dist < 150).mean() * 100; print("share of top-15 (2016-19) hotspots with a 2022+ hotspot within 150 m: %.0f%%" % STAB)
(TAB / "clustering_notes.md").write_text(f"- Points: {len(v):,}; eps={EPS} m, min_samples={MS}; clusters={K}; noise={(lab<0).mean()*100:.1f}%; silhouette DBSCAN={SIL_DB:.3f} vs k-means={SIL_KM:.3f}\n- Top-15 hotspots hold {top15_share:.1f}% of clustered points\n- Stability: {STAB:.0f}% of the 2016-19 top-15 hotspots still have a hotspot within 150 m in 2022+ ({len(A)} vs {len(B)} clusters)\n", encoding="utf-8")
