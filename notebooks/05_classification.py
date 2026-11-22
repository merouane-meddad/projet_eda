# %% [markdown]
# # 05 – Méthode B : classification (la collision fait-elle un blessé ?)
# Cible : `injury`. Variables : uniquement des informations connues sans le bilan humain (pas de *_injured / *_killed / n_victims).
# Découpage temporel : entraînement 2016-2022, validation 2023, test 2024. (2025-26 exclus : la cause est « Unknown » dans >50 % des lignes, données encore incomplètes.)

# %%
import sys; sys.path.insert(0, ".")
import pandas as pd, numpy as np, time, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, seaborn as sns
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import BernoulliNB
from sklearn.tree import DecisionTreeClassifier, plot_tree
from sklearn.ensemble import RandomForestClassifier, HistGradientBoostingClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score, average_precision_score, f1_score, precision_score, recall_score, roc_curve, precision_recall_curve, confusion_matrix, ConfusionMatrixDisplay
from sklearn.inspection import permutation_importance
from src.io import *
sns.set_theme(style="whitegrid", context="talk"); RS = 42
df = load_processed()
for c in df.select_dtypes("category").columns: df[c] = df[c].astype(object)
df = df[(df.year >= 2016) & (df.year <= 2024)].reset_index(drop=True)

CAT = ["borough", "veh1_class", "veh2_class", "factor1_group", "factor2_group", "time_band", "season"]
NUM = ["hour", "weekday", "month", "n_vehicles", "precip_mm", "snow_cm", "tmax", "wind_max"]
BIN = ["is_weekend", "is_holiday", "is_intersection", "post_covid", "is_rainy", "is_snowy"] + [c for c in df.columns if c.startswith("f_") or c.startswith("involves_")]
COORD = ["latitude", "longitude"]
FEATS = CAT + NUM + BIN
FORBIDDEN = [c for c in df.columns if "injured" in c or "killed" in c] + ["n_victims", "injury", "severe", "vulnerable_victim", "ped_victim", "cyc_victim"]
assert not set(FEATS + COORD) & set(FORBIDDEN), "target leakage"
print(len(FEATS), "features;", len(df), "rows")

tr = (df.year <= 2022).to_numpy(); va = (df.year == 2023).to_numpy(); te = (df.year == 2024).to_numpy()
y = df.injury.astype(int).to_numpy()
print("positive rate train/val/test:", y[tr].mean().round(3), y[va].mean().round(3), y[te].mean().round(3))

# %% [markdown]
# ## Encodages
# - `X_oh` : one-hot (LR, NB, arbres lisibles, RF) ; `X_ord` : codes ordinaux avec variables catégorielles natives (HistGradientBoosting).

# %%
def make_oh(cols, coords=False):
    X = pd.get_dummies(df[cols], columns=[c for c in CAT if c in cols], dtype=np.float32)
    X = X.astype(np.float32)
    for c in X.columns:
        if X[c].isna().any(): X[c] = X[c].fillna(X.loc[tr, c].median())
    if coords:
        for c in COORD: X[c] = df[c].fillna(df.loc[tr, c].median()).astype(np.float32)
    return X
X_oh = make_oh(FEATS)
cat_codes = {c: df[c].astype("category").cat.codes for c in CAT}
def make_ord(cols, coords=False):
    X = pd.DataFrame({c: (cat_codes[c] if c in CAT else df[c]) for c in cols}).astype(np.float32)
    if coords:
        for c in COORD: X[c] = df[c].astype(np.float32)
    return X
X_ord = make_ord(FEATS)
print(X_oh.shape, X_ord.shape)

# %% [markdown]
# ## Évaluation : seuil choisi sur la validation (max F1), métriques sur le test

# %%
RES = []; PRED = {}
def evaluate(name, model, Xtr, Xva, Xte, ytr=None, fit_idx=None, fit=True):
    t0 = time.time()
    if fit: model.fit(Xtr, y[tr] if ytr is None else ytr)
    tt = time.time() - t0
    pv = model.predict_proba(Xva)[:, 1]; pt = model.predict_proba(Xte)[:, 1]
    p, r, th = precision_recall_curve(y[va], pv); f = 2 * p * r / (p + r + 1e-9); thr = th[np.argmax(f[:-1])]
    yhat = pt >= thr
    RES.append({"model": name, "roc_auc": roc_auc_score(y[te], pt), "pr_auc": average_precision_score(y[te], pt), "f1": f1_score(y[te], yhat),
                "precision": precision_score(y[te], yhat), "recall": recall_score(y[te], yhat), "threshold": thr, "train_s": tt})
    PRED[name] = (pt, thr); print(RES[-1]); return model

evaluate("Majority baseline", DummyClassifier(strategy="prior"), X_oh[tr], X_oh[va], X_oh[te])
sc = StandardScaler().fit(X_oh[tr]); Z = lambda m: sc.transform(X_oh[m])
evaluate("Logistic Regression", LogisticRegression(max_iter=300, class_weight="balanced", C=0.5), Z(tr), Z(va), Z(te))
binary_cols = [c for c in X_oh.columns if set(X_oh[c].unique()) <= {0, 1}]
evaluate("Bernoulli Naive Bayes", BernoulliNB(), X_oh.loc[tr, binary_cols], X_oh.loc[va, binary_cols], X_oh.loc[te, binary_cols])

# %% [markdown]
# ## Arbre de décision (méthode du cours) : choix de la profondeur sur la validation

# %%
best = None
for d in [3, 5, 8, 12]:
    m = DecisionTreeClassifier(max_depth=d, min_samples_leaf=200, class_weight="balanced", random_state=RS).fit(X_oh[tr], y[tr])
    a = roc_auc_score(y[va], m.predict_proba(X_oh[va])[:, 1]); print("depth", d, "val AUC", round(a, 4))
    if best is None or a > best[0]: best = (a, d)
DEPTH = best[1]
dt = evaluate(f"Decision Tree (depth {DEPTH})", DecisionTreeClassifier(max_depth=DEPTH, min_samples_leaf=200, class_weight="balanced", random_state=RS), X_oh[tr], X_oh[va], X_oh[te])

# %%
dt3 = DecisionTreeClassifier(max_depth=3, min_samples_leaf=500, class_weight="balanced", random_state=RS).fit(X_oh[tr], y[tr])
fig, ax = plt.subplots(figsize=(26, 9)); plot_tree(dt3, feature_names=list(X_oh.columns), class_names=["sans blessé", "blessé(s)"], filled=True, rounded=True, impurity=False, proportion=True, fontsize=11, ax=ax)
ax.set_title("Arbre de décision (profondeur 3) – cible : collision avec blessé(s)"); plt.tight_layout(); plt.savefig(FIG / "05_decision_tree.png", dpi=130); plt.close()

# %% [markdown]
# ## Random Forest et Gradient Boosting

# %%
idx = np.random.RandomState(RS).choice(np.where(tr)[0], 400_000, replace=False)
rf = RandomForestClassifier(n_estimators=150, max_depth=18, min_samples_leaf=50, class_weight="balanced_subsample", n_jobs=-1, random_state=RS)
t0 = time.time(); rf.fit(X_oh.iloc[idx], y[idx]); t_rf = time.time() - t0
evaluate("Random Forest", rf, None, X_oh[va], X_oh[te], fit=False); RES[-1]["train_s"] = t_rf

cat_mask = [c in CAT for c in X_ord.columns]
# light tuning on a sample
sub = np.random.RandomState(RS).choice(np.where(tr)[0], 400_000, replace=False); grid = []
for lr, leaves, it in [(0.1, 31, 200), (0.1, 63, 300), (0.05, 63, 400)]:
    m = HistGradientBoostingClassifier(learning_rate=lr, max_leaf_nodes=leaves, max_iter=it, categorical_features=cat_mask, early_stopping=True, random_state=RS).fit(X_ord.iloc[sub], y[sub])
    a = roc_auc_score(y[va], m.predict_proba(X_ord[va])[:, 1]); grid.append((a, lr, leaves, it)); print(lr, leaves, it, "val AUC", round(a, 4))
_, lr, leaves, it = max(grid)
hgb = evaluate("HistGradientBoosting", HistGradientBoostingClassifier(learning_rate=lr, max_leaf_nodes=leaves, max_iter=it, categorical_features=cat_mask, early_stopping=True, random_state=RS), X_ord[tr], X_ord[va], X_ord[te])

# %% [markdown]
# ## Ablations : que valent les causes, les véhicules, la localisation ?

# %%
def hgb_with(cols, coords=False, label=""):
    X = make_ord(cols, coords); cm = [c in CAT for c in X.columns]
    m = HistGradientBoostingClassifier(learning_rate=lr, max_leaf_nodes=leaves, max_iter=it, categorical_features=cm, early_stopping=True, random_state=RS)
    return evaluate(label, m, X[tr], X[va], X[te])
VEH = ["veh1_class", "veh2_class"] + [c for c in FEATS if c.startswith("involves_")]
CAUSE = ["factor1_group", "factor2_group"] + [c for c in FEATS if c.startswith("f_")]
n0 = len(RES)
hgb_with([c for c in FEATS if c not in CAUSE], label="HGB sans causes")
hgb_with([c for c in FEATS if c not in VEH], label="HGB sans véhicules")
hgb_with([c for c in FEATS if c not in CAUSE + VEH], label="HGB contexte seul (temps/lieu/météo)")
hgb_with(FEATS, coords=True, label="HGB + latitude/longitude")

# %% [markdown]
# ## Comparaison avec un découpage aléatoire stratifié (pour montrer l'effet de la dérive temporelle)

# %%
from sklearn.model_selection import train_test_split
i_tr, i_te = train_test_split(np.arange(len(df)), test_size=0.2, stratify=y, random_state=RS)
m = HistGradientBoostingClassifier(learning_rate=lr, max_leaf_nodes=leaves, max_iter=it, categorical_features=cat_mask, early_stopping=True, random_state=RS).fit(X_ord.iloc[i_tr], y[i_tr])
pr = m.predict_proba(X_ord.iloc[i_te])[:, 1]
RAND = {"roc_auc": roc_auc_score(y[i_te], pr), "pr_auc": average_precision_score(y[i_te], pr)}; print("random split HGB:", RAND)

# %% [markdown]
# ## Résultats

# %%
res = pd.DataFrame(RES).round(4); res.to_csv(TAB / "classification_results.csv", index=False); print(res.to_string(index=False))
(TAB / "classification_notes.md").write_text(f"- Positive rate train/val/test: {y[tr].mean():.3f} / {y[va].mean():.3f} / {y[te].mean():.3f}\n- Random stratified split (HGB): {RAND}\n- HGB hyper-params: lr={lr}, leaves={leaves}, iters={it}; DT depth={DEPTH}\n", encoding="utf-8")
main = ["Logistic Regression", "Bernoulli Naive Bayes", f"Decision Tree (depth {DEPTH})", "Random Forest", "HistGradientBoosting"]
fig, axs = plt.subplots(1, 2, figsize=(16, 6.5))
for n in main:
    pt, _ = PRED[n]; f, t, _ = roc_curve(y[te], pt); axs[0].plot(f, t, label=f"{n} ({roc_auc_score(y[te], pt):.3f})")
    p, r, _ = precision_recall_curve(y[te], pt); axs[1].plot(r, p, label=n)
axs[0].plot([0, 1], [0, 1], "k--"); axs[0].set_title("Courbes ROC (test 2024)"); axs[0].set_xlabel("FPR"); axs[0].set_ylabel("TPR"); axs[0].legend(fontsize=10)
axs[1].set_title("Courbes précision-rappel"); axs[1].set_xlabel("Rappel"); axs[1].set_ylabel("Précision"); plt.tight_layout(); plt.savefig(FIG / "05_roc_pr.png", dpi=150); plt.close()
pt, thr = PRED["HistGradientBoosting"]; fig, ax = plt.subplots(figsize=(6.5, 6))
ConfusionMatrixDisplay(confusion_matrix(y[te], pt >= thr), display_labels=["sans blessé", "blessé(s)"]).plot(ax=ax, cmap="Blues", values_format="d"); ax.set_title(f"HGB, seuil={thr:.2f} (test 2024)"); plt.tight_layout(); plt.savefig(FIG / "05_confusion_matrix.png", dpi=150); plt.close()

# %% [markdown]
# ## Importance des variables (permutation, jeu de test)

# %%
ti = np.random.RandomState(RS).choice(np.where(te)[0], 60_000, replace=False)
pi = permutation_importance(hgb, X_ord.iloc[ti], y[ti], scoring="roc_auc", n_repeats=3, random_state=RS, n_jobs=-1)
imp = pd.Series(pi.importances_mean, index=X_ord.columns).sort_values(ascending=False)
# group the binary cause / vehicle flags for display
print(imp.head(15))
top = imp.head(15)[::-1]; fig, ax = plt.subplots(figsize=(10, 7)); ax.barh(top.index, top.values, color="#1f77b4"); ax.set_xlabel("Baisse d'AUC après permutation"); ax.set_title("Importance des variables (HGB, test 2024)")
plt.tight_layout(); plt.savefig(FIG / "05_feature_importance.png", dpi=150); plt.close(); imp.round(4).to_csv(TAB / "classification_importance.csv")

# %% [markdown]
# ## Cible secondaire : victime piéton/cycliste (HGB)

# %%
yv = df.vulnerable_victim.astype(int).to_numpy()
mv = HistGradientBoostingClassifier(learning_rate=lr, max_leaf_nodes=leaves, max_iter=it, categorical_features=cat_mask, early_stopping=True, random_state=RS).fit(X_ord[tr], yv[tr])
pv_ = mv.predict_proba(X_ord[te])[:, 1]
SEC = {"base_rate": yv[te].mean(), "roc_auc": roc_auc_score(yv[te], pv_), "pr_auc": average_precision_score(yv[te], pv_)}; print(SEC)
with open(TAB / "classification_notes.md", "a", encoding="utf-8") as f: f.write(f"- Secondary target vulnerable_victim (HGB, test 2024): {SEC}\n")
