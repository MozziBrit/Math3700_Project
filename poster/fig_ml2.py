# -*- coding: utf-8 -*-
"""Fig. 5 for the poster: F1 heatmap (6 learners x 3 representations) + confusion matrix."""
import numpy as np
import pandas as pd
import os
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from sklearn.decomposition import SparsePCA
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import cross_val_predict
from sklearn.metrics import confusion_matrix

MM = 1 / 25.4
HERE = Path(__file__).resolve().parent
PROJ = Path(os.environ.get("MATH_PROJECT", HERE.parent))
OUT = str(PROJ / "outputs")
FIG = HERE / "figures"
FIG.mkdir(parents=True, exist_ok=True)
FIG = str(FIG)


INK, GREY = "#0E2233", "#5A6B7A"
TEAL = "#2A7F8F"
plt.rcParams.update({
    "font.family": "Arial", "font.size": 11,
    "axes.edgecolor": "#B9C4CD", "axes.labelcolor": INK, "axes.titlecolor": INK,
    "xtick.color": GREY, "ytick.color": GREY,
    "figure.facecolor": "white", "savefig.facecolor": "white",
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.unicode_minus": False,
})

df = pd.read_csv(OUT + r"\model_comparison.csv")
cols = ["raw 4 hours", "dense PCA (4)", "sparse PCA (4)"]
short = ["raw\n4 hours", "dense\nPCA", "sparse\nPCA"]
f1 = df.pivot(index="model", columns="feature_set", values="f1_mean")[cols]
f1 = f1.loc[f1.mean(axis=1).sort_values(ascending=False).index]

# confusion matrix from the project's sparse + random-forest model
d = np.load(OUT + r"\X_standardized.npz", allow_pickle=True)
X, raw = d["X"], d["raw_X"]
tot = raw.sum(1)
y = (tot >= np.percentile(tot, 70)).astype(int)
Z = SparsePCA(n_components=4, alpha=0.01, random_state=42, n_jobs=1).fit_transform(X)
yp = cross_val_predict(RandomForestClassifier(random_state=42, n_estimators=100, max_depth=5),
                       Z, y, cv=5)
cm = confusion_matrix(y, yp)

fig = plt.figure(figsize=(172 * MM, 92 * MM))
gs = fig.add_gridspec(1, 2, width_ratios=[1.95, 1], wspace=0.30,
                      left=0.155, right=0.985, top=0.86, bottom=0.115)

# ---------------------------------------------------------------- heatmap
ax = fig.add_subplot(gs[0, 0])
cmap = LinearSegmentedColormap.from_list("t", ["#EEF3F6", "#A8C7D0", "#4E93A3", "#2A7F8F", "#0B2C3A"])
im = ax.imshow(f1.values, cmap=cmap, vmin=0.74, vmax=1.0, aspect="auto")
for i in range(f1.shape[0]):
    for j in range(f1.shape[1]):
        v = f1.values[i, j]
        ax.text(j, i, f"{v:.3f}", ha="center", va="center", fontsize=11.5,
                fontweight="bold", color="white" if v > 0.93 else INK)
ax.set_xticks(range(3)); ax.set_xticklabels(short, fontsize=10, linespacing=1.15)
ax.set_yticks(range(len(f1))); ax.set_yticklabels(f1.index, fontsize=10)
ax.tick_params(length=0)
ax.set_xticks(np.arange(-.5, 3, 1), minor=True)
ax.set_yticks(np.arange(-.5, len(f1), 1), minor=True)
ax.grid(which="minor", color="white", linewidth=2.0)
for s in ax.spines.values():
    s.set_visible(False)
ax.set_title("F1 by representation and learner", fontsize=11, fontweight="bold", loc="left", pad=6)

# ---------------------------------------------------------------- confusion matrix
ax2 = fig.add_subplot(gs[0, 1])
cmap2 = LinearSegmentedColormap.from_list("b", ["#FFFFFF", "#5E93BE", "#0B2E45"])
ax2.imshow(cm, cmap=cmap2, aspect="auto")
for i in range(2):
    for j in range(2):
        v = cm[i, j]
        ax2.text(j, i, str(v), ha="center", va="center", fontsize=13,
                 fontweight="bold", color="white" if v > 120 else INK)
ax2.set_xticks([0, 1]); ax2.set_yticks([0, 1])
ax2.set_xticklabels(["normal", "high"], fontsize=9.5)
ax2.set_yticklabels(["normal", "high"], fontsize=9.5)
ax2.tick_params(length=0)
for s in ax2.spines.values():
    s.set_visible(False)
ax2.set_xticks(np.arange(-.5, 2, 1), minor=True)
ax2.set_yticks(np.arange(-.5, 2, 1), minor=True)
ax2.grid(which="minor", color="white", linewidth=2.5)
ax2.set_box_aspect(0.92)
ax2.set_title("sparse PCA + RF", fontsize=11, fontweight="bold", loc="left", pad=6)

fig.savefig(FIG + r"\f_ml2.png", dpi=400)
print("saved f_ml2.png  cm:", cm.tolist())
