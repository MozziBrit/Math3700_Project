import numpy as np
import pandas as pd
import logging
import sys
from pathlib import Path
from sklearn.decomposition import PCA

sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import *

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def run_dense_pca():
    logging.info("Running Dense PCA baseline...")
    
    # Load matrix
    data = np.load(OUTPUT_DIR / "X_standardized.npz", allow_pickle=True)
    X = data['X']
    
    # Fit PCA
    pca = PCA(n_components=N_COMPONENTS, random_state=RANDOM_STATE)
    pca.fit(X)
    
    # Save components and explained variance
    np.savez(
        OUTPUT_DIR / "dense_pca.npz",
        components=pca.components_,
        explained_variance_ratio=pca.explained_variance_ratio_
    )
    
    # Print results
    logging.info(f"Dense PCA Explained Variance Ratio: {pca.explained_variance_ratio_}")
    logging.info(f"Total explained variance (4 PCs): {sum(pca.explained_variance_ratio_):.4f}")
    
    print("\nDense PCA Loadings:")
    df_loadings = pd.DataFrame(pca.components_.T, columns=[f"PC{i+1}" for i in range(N_COMPONENTS)], index=HOURS)
    print(df_loadings)
    
    # Save to CSV
    df_loadings.to_csv(OUTPUT_DIR / "dense_loadings.csv")

if __name__ == "__main__":
    run_dense_pca()