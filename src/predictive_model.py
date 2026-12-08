import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.ensemble import RandomForestClassifier
from sklearn.decomposition import SparsePCA
import logging
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import *

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# ------------Predict the probability of vehicle shortage in the grid-----------

def plot_dispatch_priority_map():
    """Plot 5: Dispatch Priority Map based on ML prediction probability."""
    logging.info("Generating Dispatch Priority Map...")
    
    # 1. Load Data
    data = np.load(OUTPUT_DIR / "X_standardized.npz", allow_pickle=True)
    X_raw = data['raw_X']
    X_std = data['X']
    fence_ids = data['fence_ids']
    
    # 2. Rebuild Target and Train Model
    total_demand = np.sum(X_raw, axis=1)
    y = (total_demand >= np.percentile(total_demand, 70)).astype(int)
    
    # Train SPCA to obtain features (four modes, as everywhere else in the analysis)
    spca = SparsePCA(
        n_components=N_COMPONENTS, alpha=0.01, random_state=RANDOM_STATE
    )
    X_spca = spca.fit_transform(X_std)
    
    # Train the random forest (using the full dataset)
    clf = RandomForestClassifier(random_state=RANDOM_STATE, n_estimators=100, max_depth=5)
    clf.fit(X_spca, y)
    
    # Obtain the predicted probability
    dispatch_prob = clf.predict_proba(X_spca)[:, 1]
    
    # 3. Get Spatial Coordinates
    grid_size = 0.005
    lngs, lats = [], []
    for fid in fence_ids:
        x_str, y_str = fid.split('_')
        lngs.append((int(x_str) + 0.5) * grid_size)
        lats.append((int(y_str) + 0.5) * grid_size)
        
    df_plot = pd.DataFrame({
        'lng': lngs,
        'lat': lats,
        'prob': dispatch_prob
    })
    
    # 4. Plotting
    plt.figure(figsize=(10, 8))
    
    df_plot = df_plot.sort_values(by='prob', ascending=True)
    
    # Low probability-blue, medium probability-yellow, high probability-red.
    scatter = plt.scatter(df_plot['lng'], df_plot['lat'], 
                          c=df_plot['prob'], cmap='RdYlBu_r', 
                          s=120, alpha=0.9, edgecolors='grey', linewidth=0.5)
    
    cbar = plt.colorbar(scatter)
    cbar.set_label('Dispatch Priority (Predicted Probability)', fontsize=12)
    
    plt.title("Dispatch Priority Map for Morning Peak\n(Based on Random Forest Prediction)", fontsize=16)
    plt.xlabel("Longitude", fontsize=12)
    plt.ylabel("Latitude", fontsize=12)
    plt.grid(True, linestyle='--', alpha=0.5)
    plt.tight_layout()
    
    # Save
    priority_path = OUTPUT_DIR / "figures" / "dispatch_priority_map.png"
    plt.savefig(priority_path, dpi=300)
    plt.close()
    logging.info(f"Saved dispatch priority map to {priority_path}")


def report_feature_importance():
    """Where does the forest spend its splits? (PC1 is the level axis.)

    Writes outputs/feature_importance.csv so the claim on the poster ("76 % of
    the splits fall on the level axis") is reproducible.
    """
    data = np.load(OUTPUT_DIR / "X_standardized.npz", allow_pickle=True)
    X_raw, X_std = data["raw_X"], data["X"]

    total = np.sum(X_raw, axis=1)
    y = (total >= np.percentile(total, 70)).astype(int)

    Z = SparsePCA(
        n_components=N_COMPONENTS, alpha=0.01, random_state=RANDOM_STATE
    ).fit_transform(X_std)
    clf = RandomForestClassifier(
        random_state=RANDOM_STATE, n_estimators=100, max_depth=5
    ).fit(Z, y)

    importance = clf.feature_importances_
    df = pd.DataFrame({
        "component": [f"PC{i + 1}" for i in range(len(importance))],
        "importance": np.round(importance, 4),
    })
    out = OUTPUT_DIR / "feature_importance.csv"
    df.to_csv(out, index=False)

    print(df.to_string(index=False))
    logging.info(f"PC1 (level axis) share of splits: {importance[0]:.3f}")
    logging.info(f"Saved {out}")


if __name__ == "__main__":
    plot_dispatch_priority_map()
    report_feature_importance()