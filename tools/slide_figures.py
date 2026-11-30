"""Figures refaites pour les diapositives (grandes polices, un message par graphique).
Usage : python tools/slide_figures.py   ->  reports/slides/figs/*.png
Les chiffres hors données brutes (AUC, lifts, hotspots) proviennent de reports/rapport.md."""
import sys; sys.path.insert(0, ".")
import pandas as pd, numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from src.io import ROOT, PROCESSED

OUT = ROOT / "reports" / "slides" / "figs"; OUT.mkdir(parents=True, exist_ok=True)
NAVY, ORANGE, GREY, INK, MUTE = "#1f4e79", "#e07b00", "#b8c2cc", "#222a33", "#6b7785"
plt.rcParams.update({"font.family": "Segoe UI", "font.size": 20, "axes.edgecolor": GREY, "axes.labelcolor": MUTE,
                     "xtick.color": MUTE, "ytick.color": MUTE, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": "#e8ecf0", "grid.linewidth": 1, "axes.axisbelow": True,
                     "figure.figsize": (12, 6.2), "savefig.dpi": 160, "figure.facecolor": "white"})
SRC = "Source : NYC Open Data – NYPD Motor Vehicle Collisions"


def save(name, title, sub=None):
    fig = plt.gcf()
    fig.text(0.02, 0.965, title, fontsize=24, fontweight="bold", color=INK, va="top")
    if sub: fig.text(0.02, 0.905, sub, fontsize=17, color=MUTE, va="top")
    fig.text(0.99, 0.01, SRC, ha="right", fontsize=11, color=MUTE)
    plt.tight_layout(rect=(0, 0.02, 1, 0.86 if sub else 0.9)); plt.savefig(OUT / f"{name}.png"); plt.close()


def hbar(labels, vals, hi, fmt, title, sub, name, xlabel=None, xmax=None, ref=None, ref_label=None):
    fig, ax = plt.subplots(); y = np.arange(len(labels))[::-1]
    ax.barh(y, vals, color=[ORANGE if i in hi else GREY for i in range(len(vals))], height=0.62)
    for yi, v, i in zip(y, vals, range(len(vals))):
        ax.text(v + (xmax or max(vals)) * 0.012, yi, fmt(v), va="center", fontsize=20, fontweight="bold" if i in hi else "normal", color=INK)
    ax.set_yticks(y, labels, color=INK); ax.grid(False); ax.set_xticks([]); ax.spines[["left", "bottom"]].set_visible(False)
    ax.tick_params(axis="y", length=0)
    if xmax: ax.set_xlim(0, xmax)
    if ref is not None:
        ax.axvline(ref, color=NAVY, ls="--", lw=2); ax.text(ref, len(vals) - 0.35, ref_label, color=NAVY, fontsize=16, ha="center")
    save(name, title, sub)


d = pd.read_parquet(PROCESSED / "crashes_clean.parquet", columns=["date", "year", "hour", "injury", "veh1_class"])
d = d[(d.date >= "2012-07-01") & (d.date < "2026-11-01")]

# 1. Collisions mensuelles (une seule série, un seul axe)
m = d.groupby(d.date.dt.to_period("M")).size(); m.index = m.index.to_timestamp()
fig, ax = plt.subplots(); ax.plot(m.index, m.values / 1000, color=NAVY, lw=2.5)
ax.axvline(pd.Timestamp("2020-03-15"), color=ORANGE, lw=2, ls="--")
ax.annotate("Mars 2020 : COVID-19", (pd.Timestamp("2020-03-15"), m.loc["2020-04-01":"2020-04-30"].iloc[0] / 1000), xytext=(pd.Timestamp("2020-09-01"), 15.5), fontsize=18, color=ORANGE, fontweight="bold", arrowprops=dict(arrowstyle="->", color=ORANGE, lw=2))
ax.set_ylabel("Collisions par mois (milliers)"); ax.set_ylim(0, None)
save("monthly", "Le volume chute en mars 2020 et ne revient pas", "Collisions par mois, New York, 2012-2026")

# 2. Taux de blessure par année
y = d[d.year.between(2013, 2025)].groupby("year").injury.mean() * 100
fig, ax = plt.subplots(); ax.plot(y.index, y.values, color=NAVY, lw=3, marker="o", ms=9, mfc="white", mew=2.5)
for yr in (2013, 2019, 2025):
    ax.annotate(f"{y[yr]:.0f} %", (yr, y[yr]), textcoords="offset points", xytext=(0, 16), ha="center", fontsize=22, fontweight="bold", color=ORANGE if yr != 2019 else INK)
ax.set_ylim(0, 55); ax.set_ylabel("% de collisions avec blessé(s)"); ax.set_xticks(range(2013, 2026, 2))
save("injury_rate", "La part de collisions blessantes a plus que doublé", "Probable sous-déclaration des cas légers après 2020")

# 3. Taux de blessure par type de véhicule
v = d[d.year >= 2016].groupby("veh1_class", observed=True).injury.agg(["mean", "size"])
sel = {"Bicycle": "Vélo", "Motorcycle/Moped": "Moto / mobylette", "Car": "Voiture"}
v = v.loc[[k for k in sel if k in v.index]]
hbar([sel[k] for k in v.index], v["mean"].values * 100, {0, 1}, lambda x: f"{x:.0f} %",
     "Un vélo impliqué : 85 % de collisions blessantes", "Part de collisions avec blessé(s), selon le véhicule 1", "vehicles", xmax=100)

# 4. Taux de blessure par heure
h = d[d.year >= 2016].groupby("hour").injury.mean() * 100
fig, ax = plt.subplots(); ax.plot(h.index, h.values, color=NAVY, lw=3)
ax.scatter([21], [h[21]], s=160, color=ORANGE, zorder=3, edgecolor="white", linewidth=2)
ax.annotate(f"21 h : {h[21]:.1f} %", (21, h[21]), xytext=(-110, 6), textcoords="offset points", fontsize=21, fontweight="bold", color=ORANGE)
ax.set_xticks(range(0, 24, 3), [f"{i} h" for i in range(0, 24, 3)]); ax.set_ylabel("% avec blessé(s)"); ax.set_ylim(0, None)
save("hour", "La probabilité de blessure est maximale en soirée", "Part de collisions avec blessé(s), par heure (2016-2026)")

# 5. Règles d'association (lift)
hbar(["Vélo", "1 véhicule + priorité", "Moto / mobylette"], [2.94, 2.83, 2.43], {0, 1, 2}, lambda x: f"×{x:.2f}".replace(".", ","),
     "Vélo et moto : blessure 2,4 à 2,9 fois plus probable", "Lift des règles → blessure (taux de base 28 %, lift = 1)", "rules", xmax=3.6, ref=1, ref_label="lift 1 = hasard")

# 6. Modèles
hbar(["Bayes naïf", "Régression logistique", "Arbre de décision", "Forêt aléatoire", "Gradient boosting"], [0.689, 0.706, 0.720, 0.735, 0.743], {4},
     lambda x: f"{x:.3f}".replace(".", ","), "Le gradient boosting prédit le mieux (AUC 0,743)", "AUC ROC sur l'année test 2024 (découpage temporel)", "models", xmax=0.86)

# 7. Ablations
hbar(["Toutes les variables", "Sans les causes", "Sans les véhicules", "Contexte seul"], [0.743, 0.687, 0.662, 0.563], {2},
     lambda x: f"{x:.3f}".replace(".", ","), "Sans les véhicules, le modèle perd le plus", "AUC ROC selon les variables retirées (0,5 = hasard)", "ablation", xmax=0.86, ref=0.5, ref_label="hasard")

# 8. Hotspots : top 5 (piétons + cyclistes)
t = [("7th Ave / W 42nd St", 468, 260), ("Delancey St / Grand St", 319, 296), ("6th Ave / W 23rd St", 291, 240), ("Canal St / Broadway", 238, 131), ("E Fordham Rd (Bronx)", 285, 83)]
fig, ax = plt.subplots(); yy = np.arange(5)[::-1]
ax.barh(yy, [a for _, a, _ in t], color=NAVY, height=0.6, label="Piétons touchés")
ax.barh(yy, [b for _, _, b in t], left=[a + 4 for _, a, _ in t], color=ORANGE, height=0.6, label="Cyclistes touchés")
for yi, (n, a, b) in zip(yy, t): ax.text(a + b + 12, yi, f"{a + b + 0}", va="center", fontsize=20, fontweight="bold", color=INK)
ax.set_yticks(yy, [n for n, _, _ in t], color=INK); ax.grid(False); ax.set_xticks([]); ax.spines[["left", "bottom"]].set_visible(False); ax.tick_params(axis="y", length=0)
ax.legend(frameon=False, loc="lower right", fontsize=17); ax.set_xlim(0, 860)
save("hotspots_top5", "Cinq carrefours concentrent les piétons et cyclistes touchés", "Piétons et cyclistes touchés par hotspot (DBSCAN, 75 m, 2016-2026)")

# 9. DBSCAN vs k-means
hbar(["DBSCAN", "K-means"], [0.60, 0.36], {0}, lambda x: f"{x:.2f}".replace(".", ","),
     "DBSCAN isole des zones plus nettes que k-means", "Silhouette (plus haut = clusters mieux séparés)", "silhouette", xmax=0.8)
print("ok", sorted(p.name for p in OUT.iterdir()))
