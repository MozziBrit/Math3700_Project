import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import cross_val_score, cross_val_predict
from sklearn.decomposition import PCA, SparsePCA
from sklearn.metrics import f1_score, confusion_matrix, classification_report
import logging
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import *

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def run_predictive_model():
    logging.info("Starting Future Work: Predictive Modeling...")
    
    # 1. Load Data
    data = np.load(OUTPUT_DIR / "X_standardized.npz", allow_pickle=True)
    X_raw = data['raw_X'] # Shape: (287, 4)
    X_std = data['X']
    
    # 2. Create Target: High Demand Grids (Top 30%)
    total_demand = np.sum(X_raw, axis=1)
    threshold = np.percentile(total_demand, 70)
    y = (total_demand >= threshold).astype(int)
    logging.info(f"Target distribution: {np.bincount(y)} (0: Normal, 1: High)")
    
    # 3. Initialize Model
    clf = RandomForestClassifier(random_state=RANDOM_STATE, n_estimators=100, max_depth=5)
    
    # 4. Evaluate Feature Sets (F1-Score)
    # Method A: Raw Features
    score_raw = cross_val_score(clf, X_std, y, cv=5, scoring='f1').mean()
    
    # Method B: Dense PCA
    pca = PCA(n_components=2, random_state=RANDOM_STATE)
    X_pca = pca.fit_transform(X_std)
    score_pca = cross_val_score(clf, X_pca, y, cv=5, scoring='f1').mean()
    
    # Method C: Sparse PCA (Alpha=0.01)
    spca = SparsePCA(n_components=2, alpha=0.01, random_state=RANDOM_STATE)
    X_spca = spca.fit_transform(X_std)
    score_spca = cross_val_score(clf, X_spca, y, cv=5, scoring='f1').mean()
    
    # 5. Output 1: Performance Comparison
    print("\n" + "="*50)
    print("Model Performance (F1-Score):")
    print(f"Raw Features (4D)   : {score_raw:.4f}")
    print(f"Dense PCA (2D)      : {score_pca:.4f}")
    print(f"Sparse PCA (2D)     : {score_spca:.4f}")
    print("="*50)
    
    # 6. Output 2: Confusion Matrix & Report (Using Sparse PCA features)
    clf.fit(X_spca, y)
    y_pred = cross_val_predict(clf, X_spca, y, cv=5)
    
    print("\nClassification Report (Sparse PCA Features):")
    print(classification_report(y, y_pred, target_names=["Normal", "High Demand"]))
    
    print("Confusion Matrix:")
    print(confusion_matrix(y, y_pred))
    print("="*50)

if __name__ == "__main__":
    run_predictive_model()


# ------------Predict the probability of vehicle shortage in the grid-----------

sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import *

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
    
    # Train SPCA to obtain features
    spca = SparsePCA(n_components=2, alpha=0.01, random_state=RANDOM_STATE)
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

if __name__ == "__main__":
    plot_dispatch_priority_map()