# -*- coding: utf-8 -*-
"""Poster figures generated at final printed size (1 pt here = 1 pt on A1 paper)."""
import json, os
import numpy as np
import pandas as pd
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from sklearn.decomposition import PCA, SparsePCA
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import cross_val_predict
from sklearn.metrics import confusion_matrix

OUT = str(Path(os.environ.get("MATH_PROJECT", Path(__file__).resolve().parent.parent)) / "outputs")
FIG = str(Path(__file__).resolve().parent / "figures")
os.makedirs(FIG, exist_ok=True)
os.makedirs(FIG, exist_ok=True)
RS = 42
HOURS = [6, 7, 8, 9]
MM = 1 / 25.4

INK, GREY, LIGHT = "#0E2233", "#5A6B7A", "#E8EDF1"
TEAL, AMBER, CRIM, BLUE = "#2A7F8F", "#D9822B", "#A63D4A", "#1F6FB2"
BG = "#FFFFFF"

plt.rcParams.update({
    "font.family": "Arial", "font.size": 12,
    "axes.edgecolor": "#B9C4CD", "axes.labelcolor": INK, "axes.titlecolor": INK,
    "xtick.color": GREY, "ytick.color": GREY,
    "axes.spines.top": False, "axes.spines.right": False,
    "figure.facecolor": BG, "savefig.facecolor": BG, "axes.unicode_minus": False,
})

d = np.load(OUT + r"\X_standardized.npz", allow_pickle=True)
X, raw, fences = d["X"], d["raw_X"], d["fence_ids"]
gx = np.array([int(f.split("_")[0]) for f in fences])
gy = np.array([int(f.split("_")[1]) for f in fences])
lng, lat = (gx + .5) * .005, (gy + .5) * .005
tot = raw.sum(1)
PAD = 0.0045
XLIM = (lng.min() - PAD, lng.max() + PAD)
YLIM = (lat.min() - PAD, lat.max() + PAD)

pca = PCA(n_components=4, random_state=RS).fit(X)
sp = SparsePCA(n_components=4, alpha=0.01, random_state=RS, n_jobs=1).fit(X)
Z = sp.transform(X)
mode = np.abs(Z[:, 1:4]).argmax(1) + 2
size = 30 + 190 * (tot / tot.max())


def fig_hourly():
    fig, ax = plt.subplots(figsize=(172 * MM, 34 * MM))
    vals, share = raw.mean(0), raw.sum(0) / raw.sum() * 100
    bars = ax.bar([str(h) for h in HOURS], vals, width=0.6,
                  color=[LIGHT, "#A9BECB", TEAL, "#A9BECB"])
    for b, v, s in zip(bars, vals, share):
        ax.text(b.get_x() + b.get_width() / 2, v + 1.5, f"{s:.0f}%", ha="center",
                va="bottom", fontsize=13.5, color=INK, fontweight="bold")
    ax.set_ylim(0, vals.max() * 1.28)
    ax.set_yticks([])
    ax.set_xticks(range(4))
    ax.set_xticklabels([f"{h}:00" for h in HOURS], fontsize=12)
    ax.tick_params(axis="x", length=0, pad=1)
    ax.spines["left"].set_visible(False)
    ax.spines["bottom"].set_color("#C9D3DB")
    fig.subplots_adjust(left=0.01, right=0.995, top=0.99, bottom=0.17)
    fig.savefig(f"{FIG}/f_hourly.png", dpi=400)
    plt.close(fig)


def fig_loadings():
    fig, axes = plt.subplots(1, 2, figsize=(172 * MM, 90 * MM))
    cmap = LinearSegmentedColormap.from_list(
        "div", ["#1F6FB2", "#7FA8C9", "#FFFFFF", "#D98A6A", "#A63D4A"])
    for ax, M, title in [
        (axes[0], pca.components_.T, "Dense PCA: all 16 loadings non-zero"),
        (axes[1], sp.components_.T, "Sparse PCA: \u03b1 = 0.01"),
    ]:
        ax.imshow(M, cmap=cmap, vmin=-1.05, vmax=1.05, aspect="auto")
        for i in range(4):
            for j in range(4):
                v, zero = M[i, j], abs(M[i, j]) < 1e-9
                ax.text(j, i, "0" if zero else f"{v:.2f}", ha="center", va="center",
                        fontsize=12,
                        color="#B9C4CD" if zero else ("white" if abs(v) > .62 else INK),
                        fontweight="normal" if zero else "bold")
        ax.set_xticks(range(4)); ax.set_xticklabels([f"PC{i+1}" for i in range(4)], fontsize=11.5)
        ax.set_yticks(range(4)); ax.set_yticklabels([f"{h}:00" for h in HOURS], fontsize=11.5)
        ax.set_xticks(np.arange(-.5, 4, 1), minor=True)
        ax.set_yticks(np.arange(-.5, 4, 1), minor=True)
        ax.grid(which="minor", color="white", linewidth=2.4)
        ax.tick_params(which="both", length=0)
        for s in ax.spines.values():
            s.set_visible(False)
        ax.set_title(title, fontsize=12.5, fontweight="bold", loc="left", pad=9)
    axes[0].set_ylabel("hour of day", fontsize=11.5, labelpad=1)
    fig.subplots_adjust(left=0.085, right=0.985, top=0.895, bottom=0.085, wspace=0.28)
    fig.savefig(f"{FIG}/f_loadings.png", dpi=400)
    plt.close(fig)


def fig_alpha():
    df = pd.read_csv(OUT + r"\alpha_scan.csv")
    a = df["alpha"].tolist()
    nz = df["mean_non_zero"].tolist()
    r2 = df["recon_r2_two_components"].tolist()
    fig, ax1 = plt.subplots(figsize=(172 * MM, 88 * MM))
    ax1.plot(a, nz, "-o", color=TEAL, lw=2.6, ms=8, zorder=5, clip_on=False)
    ax1.set_xscale("log")
    ax1.set_xlabel("sparsity penalty  $\\alpha$", fontsize=12)
    ax1.set_ylabel("non-zero loadings per PC", fontsize=11.5, color=TEAL, labelpad=8)
    ax1.tick_params(axis="y", colors=TEAL, labelsize=10.5)
    ax1.tick_params(axis="x", labelsize=11)
    ax1.set_ylim(0.4, 4.5); ax1.set_yticks([1, 2, 3, 4])
    ax1.spines["left"].set_color(TEAL)

    ax2 = ax1.twinx()
    ax2.plot(a, r2, "--s", color=AMBER, lw=2.4, ms=7, zorder=4)
    ax2.set_ylabel("2-component reconstruction $R^2$", fontsize=11.5, color=AMBER, labelpad=10)
    ax2.tick_params(axis="y", colors=AMBER, labelsize=10.5)
    ax2.set_ylim(0.35, 1.08)
    ax2.spines["right"].set_color(AMBER)
    ax2.spines["top"].set_visible(False)

    ax1.axvline(0.01, color=CRIM, ls=(0, (4, 3)), lw=1.6, zorder=2)
    ax1.plot([0.01], [2.25], "o", ms=15, mfc="none", mec=CRIM, mew=2.2, zorder=6)
    ax1.annotate("chosen $\\alpha$ = 0.01", xy=(0.0118, 2.55), xytext=(0.0138, 3.5),
                 fontsize=11, color=CRIM, fontweight="bold",
                 arrowprops=dict(arrowstyle="-|>", color=CRIM, lw=1.3,
                                 connectionstyle="arc3,rad=0.25"))
    ax1.text(0.00103, 3.05, "dense limit\n(no sparsity)", fontsize=10, color=GREY, va="top")
    ax1.text(0.052, 2.05, "degenerate\n(one hour per PC)", fontsize=10, color=GREY, ha="left")
    fig.subplots_adjust(left=0.125, right=0.865, top=0.96, bottom=0.175)
    fig.savefig(f"{FIG}/f_alpha.png", dpi=400)
    plt.close(fig)


def fig_map():
    fig, ax = plt.subplots(figsize=(172 * MM, 148 * MM))
    cols = {2: BLUE, 3: AMBER, 4: "#2C8C7A"}
    names = {2: "Early-bird 6 AM", 3: "Late-morning 9 AM", 4: "Commuter 8 AM"}
    for k in (2, 3, 4):
        m = mode == k
        ax.scatter(lng[m], lat[m], s=size[m], color=cols[k], alpha=.9,
                   linewidths=.7, edgecolors="white", label=f"{names[k]} \u00b7 {m.sum()}")
    ax.set_xlim(*XLIM); ax.set_ylim(*YLIM)
    ax.set_xlabel("longitude", fontsize=11); ax.set_ylabel("latitude", fontsize=11)
    ax.tick_params(labelsize=10)
    ax.grid(color="#EEF2F5", lw=.8); ax.set_axisbelow(True)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.005, 1, 0.1), fontsize=10.5,
              frameon=False, handletextpad=.45, labelspacing=.3,
              borderaxespad=0, ncol=3, columnspacing=1.4)
    fig.subplots_adjust(left=0.105, right=0.99, top=0.895, bottom=0.075)
    fig.savefig(f"{FIG}/f_map.png", dpi=400)
    plt.close(fig)


def fig_ml():
    y = (tot >= np.percentile(tot, 70)).astype(int)
    sp4 = SparsePCA(n_components=4, alpha=0.01, random_state=RS, n_jobs=1).fit(X).transform(X)
    clf = RandomForestClassifier(random_state=RS, n_estimators=100, max_depth=5)
    yp = cross_val_predict(clf, sp4, y, cv=5)
    cm = confusion_matrix(y, yp)

    fig, axes = plt.subplots(1, 2, figsize=(172 * MM, 86 * MM),
                             gridspec_kw={"width_ratios": [1.6, 1]})
    ax = axes[0]
    labels = ["raw profile\n(4 hours)", "dense PCA\n(4 PCs)", "sparse PCA\n(4 modes)"]
    vals = [0.954, 0.935, 0.952]
    bars = ax.barh(labels, vals, color=["#C6D1D9", "#C6D1D9", TEAL], height=.52)
    for b, v in zip(bars, vals):
        ax.text(v + .015, b.get_y() + b.get_height() / 2, f"{v:.3f}", va="center",
                fontsize=14, fontweight="bold", color=INK)
    ax.set_xlim(0, 1.16); ax.set_xticks([0, .5, 1.])
    ax.set_xticklabels(["0", "0.5", "1.0"], fontsize=10.5)
    ax.tick_params(axis="y", labelsize=11, length=0, pad=2)
    ax.tick_params(axis="x", length=2)
    ax.invert_yaxis()
    ax.set_title("F1 on high-demand grids", fontsize=12.5, fontweight="bold", loc="left", pad=9)
    ax.set_xlabel("5-fold CV F1", fontsize=10.5, labelpad=2)
    ax.spines["left"].set_visible(False)
    ax.spines["bottom"].set_color("#C9D3DB")

    ax = axes[1]
    cmap = LinearSegmentedColormap.from_list("b", ["#FFFFFF", "#5E93BE", "#0B2E45"])
    ax.imshow(cm, cmap=cmap, aspect="auto")
    for i in range(2):
        for j in range(2):
            v = cm[i, j]
            ax.text(j, i, str(v), ha="center", va="center", fontsize=16,
                    fontweight="bold", color="white" if v > 120 else INK)
    ax.set_xticks([0, 1]); ax.set_yticks([0, 1])
    ax.set_xticklabels(["normal", "high"], fontsize=11)
    ax.set_yticklabels(["normal", "high"], fontsize=11)
    ax.set_title("confusion matrix", fontsize=12.5, fontweight="bold", loc="left", pad=9)
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_xticks(np.arange(-.5, 2, 1), minor=True)
    ax.set_yticks(np.arange(-.5, 2, 1), minor=True)
    ax.grid(which="minor", color="white", linewidth=3)
    ax.set_box_aspect(0.85)
    fig.subplots_adjust(left=0.155, right=0.985, top=0.82, bottom=0.16, wspace=0.42)
    fig.savefig(f"{FIG}/f_ml.png", dpi=400)
    plt.close(fig)


def fig_dispatch():
    Z4 = sp.transform(X)
    y = (tot >= np.percentile(tot, 70)).astype(int)
    clf = RandomForestClassifier(random_state=RS, n_estimators=100, max_depth=5).fit(Z4, y)
    p = clf.predict_proba(Z4)[:, 1]

    fig, ax = plt.subplots(figsize=(172 * MM, 134 * MM))
    o = np.argsort(p)
    sc = ax.scatter(lng[o], lat[o], s=size[o], c=p[o], cmap="RdYlBu_r", vmin=0, vmax=1,
                    alpha=.95, linewidths=.7, edgecolors="white")
    cb = fig.colorbar(sc, ax=ax, orientation="horizontal", fraction=.05, pad=.06, aspect=34)
    cb.set_label("predicted probability of top-30% demand", fontsize=10, labelpad=3)
    cb.ax.tick_params(labelsize=9.5, length=2)
    cb.outline.set_visible(False)
    ax.set_xlim(*XLIM); ax.set_ylim(*YLIM)
    ax.set_xlabel("longitude", fontsize=11); ax.set_ylabel("latitude", fontsize=11)
    ax.tick_params(labelsize=10)
    ax.grid(color="#EEF2F5", lw=.8); ax.set_axisbelow(True)
    for s in ax.spines.values():
        s.set_visible(False)
    fig.subplots_adjust(left=0.105, right=0.965, top=0.99, bottom=0.175)
    fig.savefig(f"{FIG}/f_dispatch.png", dpi=400)
    plt.close(fig)


for f in (fig_hourly, fig_loadings, fig_alpha, fig_map, fig_ml, fig_dispatch):
    f(); print("ok", f.__name__)
