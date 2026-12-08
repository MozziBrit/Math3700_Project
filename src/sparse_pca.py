import numpy as np
import pandas as pd
import logging
import sys
from pathlib import Path
from sklearn.decomposition import SparsePCA

sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import *

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def scan_and_fit_sparse():
    logging.info("Starting Sparse PCA alpha scan...")
    
    data = np.load(OUTPUT_DIR / "X_standardized.npz", allow_pickle=True)
    X = data['X']
    
    results = []
    
    for alpha in [0.001, 0.005, 0.01, 0.02, 0.05, 0.1]:
        logging.info(f"Training SparsePCA with alpha={alpha}...")
        
        # n_jobs=-1 uses all CPU cores, random_state ensures reproducibility
        spca = SparsePCA(n_components=N_COMPONENTS, alpha=alpha, random_state=RANDOM_STATE, n_jobs=-1)
        spca.fit(X)
        
        # Count non-zero loadings (using LOADING_EPS threshold)
        components = spca.components_
        non_zero_counts = (np.abs(components) > LOADING_EPS).sum(axis=1)
        mean_non_zero = non_zero_counts.mean()
        
        # Fidelity of the two-component embedding.
        # Sparse components are not orthogonal, so per-component variance shares
        # cannot be added up (that metric is biased and non-monotone in alpha).
        # Reconstruction R2 is well defined for any basis:
        #   R2 = 1 - ||X - Z2 B2^T||^2 / ||X - mean||^2
        X_transformed = spca.transform(X)
        X_two = X_transformed[:, :2] @ components[:2]
        ss_res = float(((X - X_two) ** 2).sum())
        ss_tot = float(((X - X.mean(axis=0)) ** 2).sum())
        recon_r2 = 1.0 - ss_res / ss_tot

        results.append({
            'alpha': alpha,
            'mean_non_zero': mean_non_zero,
            'recon_r2_two_components': recon_r2
        })
        
        # Save individual model
        np.savez(
            OUTPUT_DIR / f"spca_alpha_{alpha}.npz",
            components=components,
            non_zero_counts=non_zero_counts
        )
        
    # Save summary
    df_results = pd.DataFrame(results)
    df_results.to_csv(OUTPUT_DIR / "alpha_scan.csv", index=False)
    
    print("\nAlpha Scan Results:")
    print(df_results.to_string(index=False))
    
    logging.info("Scan complete. Check alpha_scan.csv to select the best alpha.")


def check_seed_stability(n_seeds=10):
    """Refit the chosen model with other random seeds and compare the loadings.

    Sparse PCA is non-convex, so the poster claims "ten seeds give identical
    loadings".  This writes outputs/seed_stability.csv to back that claim.
    """
    data = np.load(OUTPUT_DIR / "X_standardized.npz", allow_pickle=True)
    X = data["X"]

    ref = SparsePCA(
        n_components=N_COMPONENTS, alpha=0.01, random_state=RANDOM_STATE, n_jobs=1
    ).fit(X).components_

    rows = []
    for seed in range(n_seeds):
        B = SparsePCA(
            n_components=N_COMPONENTS, alpha=0.01, random_state=seed, n_jobs=1
        ).fit(X).components_
        for k in range(len(B)):
            if np.dot(B[k], ref[k]) < 0:
                B[k] = -B[k]
        rows.append({
            "seed": seed,
            "max_abs_loading_diff": round(float(np.abs(B - ref).max()), 6),
            "n_nonzero_loadings": int((np.abs(B) > LOADING_EPS).sum()),
        })

    df = pd.DataFrame(rows)
    out = OUTPUT_DIR / "seed_stability.csv"
    df.to_csv(out, index=False)
    print(df.to_string(index=False))
    logging.info(f"Saved {out}")


if __name__ == "__main__":
    scan_and_fit_sparse()
    check_seed_stability()
