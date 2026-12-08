"""Benchmark six classifiers on three representations of the grid x hour matrix.

The comparison answers a single question: do the sparse-PCA modes keep the
predictive signal that the raw four-hour profile carries, or does the L1 penalty
throw information away?  Every model sees the same 287 grid cells, the same
5-fold split and the same top-30 % demand label; only the representation changes.

Run from the repository root:

    python src/model_comparison.py

Outputs
-------
outputs/model_comparison.csv
outputs/figures/model_comparison_heatmap.png
"""
import logging
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.decomposition import PCA, SparsePCA
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score
from sklearn.neighbors import KNeighborsClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import *  # noqa: E402,F401,F403

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

# Sparse model used throughout the project (see src/sparse_pca.py and Fig. 2).
CHOSEN_ALPHA = 0.01


def build_features():
    """Return {name: matrix} for the three representations of the same data."""
    data = np.load(OUTPUT_DIR / "X_standardized.npz", allow_pickle=True)
    X = data["X"]
    raw = data["raw_X"]

    dense = PCA(n_components=N_COMPONENTS, random_state=RANDOM_STATE).fit_transform(X)
    sparse = SparsePCA(
        n_components=N_COMPONENTS,
        alpha=CHOSEN_ALPHA,
        random_state=RANDOM_STATE,
        n_jobs=1,
    ).fit_transform(X)

    features = {
        "raw 4 hours": X,
        "dense PCA (4)": dense,
        "sparse PCA (4)": sparse,
    }
    return features, raw


def build_models():
    """Six learners with fixed, untuned defaults so the comparison is controlled."""
    return {
        "Logistic reg.": lambda: make_pipeline(
            StandardScaler(), LogisticRegression(max_iter=5000, C=1.0)
        ),
        "KNN (k=15)": lambda: make_pipeline(
            StandardScaler(), KNeighborsClassifier(n_neighbors=15)
        ),
        "Linear SVM": lambda: make_pipeline(StandardScaler(), SVC(kernel="linear", C=1.0)),
        "MLP (16)": lambda: make_pipeline(
            StandardScaler(),
            MLPClassifier(hidden_layer_sizes=(16,), max_iter=3000, random_state=RANDOM_STATE),
        ),
        "Grad. boosting": lambda: HistGradientBoostingClassifier(
            max_depth=4, random_state=RANDOM_STATE
        ),
        "Random forest": lambda: RandomForestClassifier(
            random_state=RANDOM_STATE, n_estimators=100, max_depth=5
        ),
    }


def main():
    logging.info("Loading matrix and building the three representations...")
    features, raw = build_features()

    # Target: top 30 % of morning demand per grid cell.
    total = raw.sum(axis=1)
    threshold = np.percentile(total, 70)
    y = (total >= threshold).astype(int)
    logging.info(
        f"{len(y)} cells, threshold = {threshold:.0f} trips/day, "
        f"{int(y.sum())} high-demand cells"
    )

    rows = []
    for feature_name, X in features.items():
        for model_name, factory in build_models().items():
            clf = factory()
            f1 = cross_val_score(clf, X, y, cv=5, scoring="f1")
            acc = cross_val_score(clf, X, y, cv=5, scoring="accuracy")
            rows.append(
                {
                    "feature_set": feature_name,
                    "model": model_name,
                    "f1_mean": round(float(f1.mean()), 4),
                    "f1_sd": round(float(f1.std()), 4),
                    "acc_mean": round(float(acc.mean()), 4),
                    "acc_sd": round(float(acc.std()), 4),
                }
            )
            logging.info(
                f"{feature_name:15s} {model_name:15s} "
                f"F1 = {f1.mean():.4f} +/- {f1.std():.4f}   acc = {acc.mean():.4f}"
            )

    df = pd.DataFrame(rows)
    csv_path = OUTPUT_DIR / "model_comparison.csv"
    df.to_csv(csv_path, index=False)
    logging.info(f"Saved {csv_path}")

    # ---------------------------------------------------------------- figure
    fig_dir = OUTPUT_DIR / "figures"
    fig_dir.mkdir(exist_ok=True)

    f1_table = df.pivot(index="model", columns="feature_set", values="f1_mean")
    sd_table = df.pivot(index="model", columns="feature_set", values="f1_sd")
    order = ["raw 4 hours", "dense PCA (4)", "sparse PCA (4)"]
    f1_table = f1_table[order].loc[f1_table.mean(axis=1).sort_values(ascending=False).index]
    sd_table = sd_table[order].loc[f1_table.index]

    fig, ax = plt.subplots(figsize=(9.5, 5.6))
    sns.heatmap(
        f1_table,
        annot=True,
        fmt=".3f",
        cmap="Blues",
        vmin=0.75,
        vmax=1.0,
        cbar_kws={"label": "F1 (5-fold CV)"},
        linewidths=1.5,
        linecolor="white",
        ax=ax,
    )
    for text, (i, j) in zip(ax.texts, np.ndindex(f1_table.shape)):
        text.set_text(f"{f1_table.iloc[i, j]:.3f}\n+/-{sd_table.iloc[i, j]:.3f}")
        text.set_fontsize(9)
    ax.set_title(
        "F1 on high-demand cells: 6 learners x 3 representations",
        fontsize=13,
        fontweight="bold",
        pad=12,
    )
    ax.set_xlabel("")
    ax.set_ylabel("")
    ax.tick_params(labelsize=10)
    plt.setp(ax.get_xticklabels(), rotation=0)
    plt.tight_layout()
    heatmap_path = fig_dir / "model_comparison_heatmap.png"
    fig.savefig(heatmap_path, dpi=300)
    plt.close(fig)
    logging.info(f"Saved {heatmap_path}")

    print("\nF1 by representation and learner")
    print(f1_table.round(3).to_string())
    print("\nMean F1 across the six learners")
    print(f1_table.mean().round(4).to_string())
    print("\nFold-level SD spans %.3f to %.3f, so gaps below ~0.03 are not meaningful."
          % (sd_table.values.min(), sd_table.values.max()))


if __name__ == "__main__":
    main()
