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
    
    for alpha in [0.001, 0.005, 0.01, 0.05, 0.1, 0.5]:
        logging.info(f"Training SparsePCA with alpha={alpha}...")
        
        # n_jobs=-1 uses all CPU cores, random_state ensures reproducibility
        spca = SparsePCA(n_components=N_COMPONENTS, alpha=alpha, random_state=RANDOM_STATE, n_jobs=-1)
        spca.fit(X)
        
        # Count non-zero loadings (using LOADING_EPS threshold)
        components = spca.components_
        non_zero_counts = (np.abs(components) > LOADING_EPS).sum(axis=1)
        mean_non_zero = non_zero_counts.mean()
        
        # Calculate explained variance manually (SparsePCA doesn't have this built-in)
        # Project X onto components and calculate variance
        X_transformed = spca.transform(X)
        var_explained = np.var(X_transformed, axis=0)
        var_ratio = var_explained / np.var(X, axis=0).sum()
        total_var = sum(var_ratio)
        
        results.append({
            'alpha': alpha,
            'mean_non_zero': mean_non_zero,
            'total_var_explained': total_var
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

if __name__ == "__main__":
    scan_and_fit_sparse()