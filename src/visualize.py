import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import cross_val_score, cross_val_predict
from sklearn.decomposition import PCA, SparsePCA
from sklearn.metrics import f1_score, confusion_matrix, classification_report
import logging
import sys
from pathlib import Path

# Add root directory to sys.path to import config
sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import *

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def run_predictive_model():
    logging.info("Starting Future Work: Predictive Modeling...")
    
    # 1. Load Data
    data = np.load(OUTPUT_DIR / "X_standardized.npz", allow_pickle=True)
    X_raw = data['raw_X']
    X_std = data['X']
    
    # 2. Create Target: Top 30% demand = 1, else 0
    total_demand = np.sum(X_raw, axis=1)
    threshold = np.percentile(total_demand, 70)
    y = (total_demand >= threshold).astype(int)
    logging.info(f"Target distribution: {np.bincount(y)} (0: Normal, 1: High)")
    
    # 3. Initialize Model
    clf = RandomForestClassifier(random_state=RANDOM_STATE, n_estimators=100, max_depth=5)
    
    # 4. Generate Feature Sets (four components, matching the analysis everywhere else)
    X_pca = PCA(n_components=N_COMPONENTS, random_state=RANDOM_STATE).fit_transform(X_std)
    X_spca = SparsePCA(
        n_components=N_COMPONENTS, alpha=0.01, random_state=RANDOM_STATE
    ).fit_transform(X_std)
    
    # 5. Evaluate via Cross-Validation (F1-Score)
    score_raw = cross_val_score(clf, X_std, y, cv=5, scoring='f1').mean()
    score_pca = cross_val_score(clf, X_pca, y, cv=5, scoring='f1').mean()
    score_spca = cross_val_score(clf, X_spca, y, cv=5, scoring='f1').mean()
    

    # -----------------Output 1: Text Table in Terminal----------------
    
    print("\n" + "="*50)
    print("Model Performance Comparison (F1-Score):")
    print("="*50)
    print(f"{'Feature Type':<25} | {'Dimensions':<10} | {'F1-Score':<10}")
    print("-" * 50)
    print(f"{'Raw Dense Features':<25} | {'4D':<10} | {score_raw:.4f}")
    print(f"{'Standard PCA Features':<25} | {'4 PCs':<10} | {score_pca:.4f}")
    print(f"{'Sparse PCA Features (Ours)':<25} | {'4 modes':<10} | {score_spca:.4f}")
    print("="*50 + "\n")
    
    # 6. Get Predictions for Confusion Matrix (using Sparse PCA)
    clf.fit(X_spca, y)
    y_pred = cross_val_predict(clf, X_spca, y, cv=5)
    

    # ----------------- Classification Report in Terminal-------------------

    print("Classification Report (Sparse PCA Features):")
    print("-" * 50)
    print(classification_report(y, y_pred, target_names=["Normal Demand", "High Demand"]))
    
    print("Confusion Matrix (Raw Counts):")
    print("-" * 50)
    print(confusion_matrix(y, y_pred))
    print("="*50 + "\n")
    

    # ------------ Generate and Save Plots--------------

    fig_dir = OUTPUT_DIR / "figures"
    fig_dir.mkdir(exist_ok=True)
    
    # Plot 1: Bar Chart (Model Performance)
    plt.figure(figsize=(8, 5))
    models = ['Raw Dense\n(4D)', 'Dense PCA\n(4 PCs)', 'Sparse PCA\n(4 modes)']
    scores = [score_raw, score_pca, score_spca]
    colors = ['#a0a0a0', '#a0a0a0', '#1f77b4'] 
    
    bars = plt.bar(models, scores, color=colors, width=0.5)
    for bar in bars:
        yval = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2, yval + 0.01, f"{yval:.3f}", 
                 ha='center', va='bottom', fontweight='bold')
                 
    plt.title("Predicting High-Demand Grids: F1-Score Comparison", fontsize=14)
    plt.ylabel("F1-Score (5-Fold CV)", fontsize=12)
    plt.ylim(0, 1.1)
    plt.grid(axis='y', linestyle='--', alpha=0.7)
    plt.tight_layout()
    plt.savefig(fig_dir / "ml_performance_bar.png", dpi=300)
    plt.close()
    
    # Plot 2: Confusion Matrix Heatmap
    cm = confusion_matrix(y, y_pred)
    plt.figure(figsize=(6, 5))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', cbar=False,
                xticklabels=['Predict Normal', 'Predict High'],
                yticklabels=['Actual Normal', 'Actual High'],
                annot_kws={"size": 16})
    plt.title("Confusion Matrix (Sparse PCA Features)", fontsize=14)
    plt.ylabel("True Label", fontsize=12)
    plt.xlabel("Predicted Label", fontsize=12)
    plt.tight_layout()
    plt.savefig(fig_dir / "ml_confusion_matrix.png", dpi=300)
    plt.close()
    
    logging.info("Saved ML performance charts to outputs/figures.")
    logging.info("Predictive modeling task finished.")

if __name__ == "__main__":
    run_predictive_model()