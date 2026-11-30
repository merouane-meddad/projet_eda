"""Version lisible de l'arbre de décision (profondeur 3), redessinée à partir des
coupures de notebooks/05_classification.py. Sortie : reports/figures/05_decision_tree.png"""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

BLUE, ORANGE, NAVY = "#cfe3f5", "#f6d3b8", "#14283d"
fig, ax = plt.subplots(figsize=(13.8, 7.6)); ax.set_xlim(-0.3, 13.5); ax.set_ylim(-0.4, 7.2); ax.axis("off")

def box(x, y, w, h, text, fc, bold=False):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.02,rounding_size=0.12", fc=fc, ec=NAVY, lw=1.2))
    ax.text(x, y, text, ha="center", va="center", fontsize=12, color=NAVY, fontweight="bold" if bold else "normal", linespacing=1.25)

def link(x1, y1, x2, y2, lab):
    ax.annotate("", (x2, y2 + 0.38), (x1, y1 - 0.38), arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.2))
    ax.text((x1 + x2) / 2 + (0.12 if x2 > x1 else -0.12), (y1 + y2) / 2 + 0.05, lab, ha="right" if x2 < x1 else "left", fontsize=12, color="#b34700", fontweight="bold")

W, H = 2.5, 0.8
# niveau 0
box(6.5, 6.2, 3.2, H, "Un vélo est impliqué ?\n(100 % des collisions)", "white", True)
# niveau 1
box(3.3, 4.3, 3.0, H, "Après le COVID ?\n(96,7 %)", "white", True)
box(10.3, 4.3, 3.0, H, "Collision à Manhattan ?\n(3,3 %)", "white", True)
link(6.5, 6.2, 3.3, 4.3, "non"); link(6.5, 6.2, 10.3, 4.3, "oui")
# niveau 2
box(1.7, 2.4, 2.9, H, "Plusieurs véhicules ?\n(74 %)", "white", True)
box(4.9, 2.4, 2.9, H, "Vélo électrique /\ntrottinette ? (22 %)", "white", True)
box(8.6, 2.4, 2.9, H, "2e véhicule connu ?\n(1,1 %)", "white", True)
box(11.7, 2.4, 2.9, H, "Plusieurs véhicules ?\n(2,2 %)", "white", True)
link(3.3, 4.3, 1.7, 2.4, "non"); link(3.3, 4.3, 4.9, 2.4, "oui")
link(10.3, 4.3, 8.6, 2.4, "oui"); link(10.3, 4.3, 11.7, 2.4, "non")
# feuilles
leaves = [(0.95, "non", "BLESSÉ\n(14,9 %)", BLUE, 1.7, "non"), (2.45, "oui", "SANS\nBLESSÉ\n(59,2 %)", ORANGE, 1.7, "oui"),
          (4.15, "non", "BLESSÉ\n(21,7 %)", BLUE, 4.9, "non"), (5.65, "oui", "BLESSÉ\n(0,8 %)", BLUE, 4.9, "oui"),
          (7.85, "oui", "BLESSÉ\n(0,9 %)", BLUE, 8.6, "oui"), (9.35, "non", "BLESSÉ\n(0,2 %)", BLUE, 8.6, "non"),
          (11.05, "non", "BLESSÉ\n(0,3 %)", BLUE, 11.8, "non"), (12.55, "oui", "BLESSÉ\n(1,9 %)", BLUE, 11.8, "oui")]
for x, _, t, c, px, lab in leaves:
    box(x, 0.55, 1.4, 0.95, t, c, True)
    ax.annotate("", (x, 0.55 + 0.4), (px, 2.4 - 0.4), arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.2))
# étiquettes des branches du niveau 2 (corrigées selon le sens des coupures)
for (x, lab, px) in [(0.85, "non", 1.7), (2.55, "oui", 1.7), (4.15, "non", 4.9), (5.65, "oui", 4.9), (7.85, "oui", 8.6), (9.35, "non", 8.6), (10.95, "non", 11.7), (12.45, "oui", 11.7)]:
    ax.text((x + px) / 2 + (0.08 if x > px else -0.08), 1.45, lab, ha="left" if x > px else "right", fontsize=12, color="#b34700", fontweight="bold")
ax.text(-0.3, 7.2, "Arbre de décision (profondeur 3) : la collision fait-elle au moins un blessé ?", fontsize=15, fontweight="bold", color=NAVY, va="top")
ax.text(13.5, -0.3, "% = part de toutes les collisions d'entraînement qui arrivent à ce nœud", fontsize=10, ha="right", color="#5f6b78")
plt.savefig("reports/figures/05_decision_tree.png", dpi=170, bbox_inches="tight", facecolor="white")
