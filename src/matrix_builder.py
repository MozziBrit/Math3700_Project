import pandas as pd
import numpy as np
import logging
import sys
from pathlib import Path

# Add root directory to sys.path to import config
sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import *

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def build_matrix():
    logging.info("Building grid x hour matrix...")
    
    # 1. Load the matched orders
    parquet_file = OUTPUT_DIR / "matched_orders.parquet"
    if not parquet_file.exists():
        raise FileNotFoundError(f"Cannot find {parquet_file}. Run spatial_match.py first.")
        
    df = pd.read_parquet(parquet_file)
    
    # 2. Count trips for each grid and hour
    # Rows: fence_id (grid), Columns: hour (6, 7, 8, 9), Values: count
    pivot_df = df.groupby(['fence_id', 'hour']).size().unstack(fill_value=0)
    
    # Ensure all hours (6,7,8,9) are present as columns even if some have 0
    for h in HOURS:
        if h not in pivot_df.columns:
            pivot_df[h] = 0
            
    # Sort columns to match HOURS order
    pivot_df = pivot_df[HOURS]
    
    # 3. Calculate average trips per day (divide by 5 workdays)
    # This represents the average departures per hour for each grid
    matrix_df = pivot_df / N_WORKDAYS
    
    # 4. Filter out low-traffic grids
    # MIN_TOTAL_TRIPS is defined in config.py (e.g., 20 total trips over 5 days = avg 4/day)
    total_trips = matrix_df.sum(axis=1)
    valid_grids = total_trips[total_trips >= MIN_TOTAL_TRIPS].index
    
    matrix_df = matrix_df.loc[valid_grids]
    
    logging.info(f"Original grids: {len(pivot_df)}")
    logging.info(f"Filtered grids (total trips >= {MIN_TOTAL_TRIPS}): {len(matrix_df)}")
    
    # 5. Z-score Standardization
    # This makes each hour column have mean 0 and std 1
    X = matrix_df.values
    means = np.mean(X, axis=0)
    stds = np.std(X, axis=0)
    
    # Avoid division by zero if a column is all zeros
    stds[stds == 0] = 1.0 
    
    X_standardized = (X - means) / stds
    
    # 6. Save the matrix and metadata
    out_npz = OUTPUT_DIR / "X_standardized.npz"
    np.savez(
        out_npz, 
        X=X_standardized, 
        fence_ids=matrix_df.index.values,
        means=means,
        stds=stds,
        raw_X=X
    )
    
    # Also save a CSV version for easy reading/inspection
    csv_out = OUTPUT_DIR / "matrix_raw.csv"
    matrix_df.to_csv(csv_out)
    
    logging.info(f"Matrix shape: {X_standardized.shape} (Grids x Hours)")
    logging.info(f"Saved standardized matrix to {out_npz}")
    logging.info(f"Saved raw matrix CSV to {csv_out}")

if __name__ == "__main__":
    build_matrix()