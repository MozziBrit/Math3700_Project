import pandas as pd
import geopandas as gpd
import numpy as np
import logging
import sys
from pathlib import Path

# Add root directory to sys.path to import config
sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import *
from data_loader import load_orders

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def match_orders_to_grid():
    logging.info("Starting spatial grid mapping...")
    
    # 1. Load orders
    orders = load_orders()
    
    # 2. Define grid size in degrees 
    # 0.005 degrees is roughly 500m x 500m in Xiamen
    grid_size = 0.005 
    
    # 3. Create grid IDs based on coordinates
    # We floor the coordinates to the nearest grid_size
    orders['grid_x'] = (orders['LONGITUDE'] // grid_size).astype(int)
    orders['grid_y'] = (orders['LATITUDE'] // grid_size).astype(int)
    
    # Combine x and y into a unique string ID
    orders['fence_id'] = orders['grid_x'].astype(str) + "_" + orders['grid_y'].astype(str)
    
    # 4. Keep only necessary columns
    final_df = orders[['hour', 'fence_id']].copy()
    
    # 5. Calculate some stats
    total = len(final_df)
    unique_grids = final_df['fence_id'].nunique()
    
    logging.info(f"Total orders mapped: {total}")
    logging.info(f"Unique grid cells (fences) generated: {unique_grids}")
    
    # 6. Save to parquet
    out_file = OUTPUT_DIR / "matched_orders.parquet"
    final_df.to_parquet(out_file, index=False)
    logging.info(f"Saved matched orders to {out_file}")

if __name__ == "__main__":
    match_orders_to_grid()