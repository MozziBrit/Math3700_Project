"""Spatial structure of the demand modes: Moran's I and a join-count test.

Two different questions, two different statistics:

* **Moran's I** on the continuous component scores asks whether a mode varies
  *smoothly* over space (grid cells that are neighbours have similar scores).
* A **join-count test** on the discrete mode labels (each cell assigned to the
  dominant of PC2-PC4) asks whether neighbouring cells tend to share a label.

Both use a row-standardised 8-neighbour weight matrix over the 0.005 degree grid,
with an exhaustive permutation null (labels/scores shuffled over cells).

Run from the repository root:

    python src/spatial_stats.py

Outputs
-------
outputs/spatial_stats.csv
"""
import logging
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.decomposition import SparsePCA

sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import *  # noqa: E402,F401,F403

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

CHOSEN_ALPHA = 0.01
N_PERM = 4999


def neighbour_weights(fence_ids):
    """Row-standardised 8-neighbour weights; cells without neighbours are dropped."""
    gx = np.array([int(f.split("_")[0]) for f in fence_ids])
    gy = np.array([int(f.split("_")[1]) for f in fence_ids])
    index = {(int(a), int(b)): i for i, (a, b) in enumerate(zip(gx, gy))}

    rows, cols = [], []
    for (a, b), i in index.items():
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if dx == 0 and dy == 0:
                    continue
                j = index.get((a + dx, b + dy))
                if j is not None:
                    rows.append(i)
                    cols.append(j)

    rows, cols = np.array(rows), np.array(cols)
    keep = np.bincount(rows, minlength=len(fence_ids)) > 0
    idx = np.where(keep)[0]
    remap = -np.ones(len(fence_ids), dtype=int)
    remap[idx] = np.arange(len(idx))
    r, c = remap[rows], remap[cols]
    mask = (r >= 0) & (c >= 0)

    W = np.zeros((len(idx), len(idx)))
    np.add.at(W, (r[mask], c[mask]), 1.0)
    W = W / W.sum(axis=1, keepdims=True)
    return W, idx, r[mask], c[mask]


def morans_i(values, W):
    z = values - values.mean()
    n = len(values)
    return float((n / W.sum()) * (z @ W @ z) / (z @ z))


def main():
    data = np.load(OUTPUT_DIR / "X_standardized.npz", allow_pickle=True)
    X, raw, fence_ids = data["X"], data["raw_X"], data["fence_ids"]

    spca = SparsePCA(
        n_components=N_COMPONENTS, alpha=CHOSEN_ALPHA, random_state=RANDOM_STATE, n_jobs=1
    ).fit(X)
    scores = spca.transform(X)
    modes = np.abs(scores[:, 1:]).argmax(axis=1) + 2  # dominant of PC2..PC4

    W, idx, r, c = neighbour_weights(fence_ids)
    logging.info(f"Moran's I on {len(idx)} cells with >=1 neighbour, {len(r)} adjacent pairs")

    rng = np.random.default_rng(0)
    rows = []
    series = {
        "demand (trips/day)": raw[idx].sum(axis=1),
        "PC1 level": scores[idx, 0],
        "PC2 early-bird": scores[idx, 1],
        "PC3 late-morning": scores[idx, 2],
        "PC4 commuter": scores[idx, 3],
    }
    for name, values in series.items():
        observed = morans_i(values, W)
        null = np.array([morans_i(rng.permutation(values), W) for _ in range(N_PERM)])
        p = (np.abs(null) >= abs(observed)).sum() + 1
        rows.append(
            {
                "statistic": "Moran's I",
                "variable": name,
                "value": round(observed, 4),
                "null_mean": round(float(null.mean()), 4),
                "null_sd": round(float(null.std()), 4),
                "p_value": round(float(p / (N_PERM + 1)), 4),
            }
        )
        logging.info(f"{name:20s} I = {observed:+.4f}   p = {p / (N_PERM + 1):.4f}")

    # ---- join count on the discrete mode labels --------------------------
    labels = modes[idx]
    observed = float((labels[r] == labels[c]).mean())
    null = np.array(
        [
            float((lambda p: (p[r] == p[c]).mean())(rng.permutation(labels)))
            for _ in range(N_PERM)
        ]
    )
    p = (null >= observed).sum() + 1
    rows.append(
        {
            "statistic": "join count (same mode)",
            "variable": "PC2-PC4 labels",
            "value": round(observed, 4),
            "null_mean": round(float(null.mean()), 4),
            "null_sd": round(float(null.std()), 4),
            "p_value": round(float(p / (N_PERM + 1)), 4),
        }
    )
    logging.info(
        f"same-mode neighbours = {observed:.3f} (null {null.mean():.3f}, "
        f"p = {p / (N_PERM + 1):.3f})"
    )

    df = pd.DataFrame(rows)
    out = OUTPUT_DIR / "spatial_stats.csv"
    df.to_csv(out, index=False)
    logging.info(f"Saved {out}")
    print(df.to_string(index=False))


if __name__ == "__main__":
    main()
