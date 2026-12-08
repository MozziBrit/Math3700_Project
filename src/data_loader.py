import pandas as pd
import ast
import logging
import sys
from pathlib import Path

# Add root directory to sys.path to import config
sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import *

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def load_orders(filepath=ORDER_FILE):
    """Load and clean the order data (Handling Excel format disguised as CSV)."""
    logging.info("Loading order data...")
    
    # 1. Read as Excel
    df = pd.read_excel(filepath)
    df.columns = df.columns.str.strip()
    
    # 2. We need both TIME1 and TIME2 to get full datetime
    required_cols = ['UPDATE_TIME1', 'UPDATE_TIME2', 'LATITUDE', 'LONGITUDE', 'LOCK_STATUS']
    
    # Fallback for truncated names
    if 'LATITU' in df.columns: required_cols[2] = 'LATITU'
    if 'LONGITU' in df.columns: required_cols[3] = 'LONGITU'
    
    df = df[required_cols].copy()
    df.rename(columns={'LATITU': 'LATITUDE', 'LONGITU': 'LONGITUDE'}, inplace=True)
    
    # 3. Filter unlock events
    df = df[df['LOCK_STATUS'] == 0].copy()
    
    # 4. Combine TIME1 and TIME2
    # Example: If TIME1 is 2020-12-21 00:00:00 and TIME2 is 06:32:48
    # We convert both to string, take date from TIME1, time from TIME2, and concat.
    def combine_time(row):
        try:
            # If TIME1 is datetime
            if isinstance(row['UPDATE_TIME1'], pd.Timestamp):
                date_part = row['UPDATE_TIME1'].strftime('%Y-%m-%d')
            else:
                date_part = str(row['UPDATE_TIME1']).split()[0]
                
            # If TIME2 is time string or datetime
            if isinstance(row['UPDATE_TIME2'], pd.Timestamp):
                time_part = row['UPDATE_TIME2'].strftime('%H:%M:%S')
            else:
                time_part = str(row['UPDATE_TIME2']).split()[-1]
                
            return f"{date_part} {time_part}"
        except:
            return None

    logging.info("Combining date and time columns...")
    df['full_time_str'] = df.apply(combine_time, axis=1)
    df['start_time'] = pd.to_datetime(df['full_time_str'], errors='coerce')
    df = df.dropna(subset=['start_time'])
    
    # --- DEBUG PRINT ---
    print("\n[DEBUG] Sample of reconstructed start_time:")
    print(df['start_time'].head(3).tolist())
    # -------------------

    # 5. Filter by hours (6, 7, 8, 9)
    df['hour'] = df['start_time'].dt.hour
    df = df[df['hour'].isin(HOURS)].copy()
    logging.info(f"Filtered by hours {HOURS}: {len(df)} records left.")
    
    # 6. Filter by bounding box
    df = df[
        (df['LONGITUDE'] >= LNG_MIN) & (df['LONGITUDE'] <= LNG_MAX) &
        (df['LATITUDE'] >= LAT_MIN) & (df['LATITUDE'] <= LAT_MAX)
    ].copy()
    logging.info(f"Filtered by bounding box: {len(df)} records left.")
    
    return df

def load_fences(filepath=FENCE_FILE):
    """Load and parse the electronic fence data.

    geopandas/shapely are imported here rather than at module level: the order
    pipeline (load_orders) does not need them, so the analysis can run on a
    machine without the geospatial stack.
    """
    import geopandas as gpd
    from shapely.geometry import Polygon

    logging.info("Loading fence data...")
    
    try:
        df = pd.read_excel(filepath)
    except Exception:
        df = pd.read_csv(filepath, encoding='utf-8', encoding_errors='ignore')
        
    df.columns = df.columns.str.strip()
    
    loc_col = 'FENCE_LOC' if 'FENCE_LOC' in df.columns else df.columns[-1]
    
    def parse_polygon(loc_str):
        try:
            points = ast.literal_eval(f"[{loc_str}]")
            if len(points) >= 3:
                return Polygon(points)
        except Exception:
            pass
        return None

    df['geometry'] = df[loc_col].apply(parse_polygon)
    valid_fences = df.dropna(subset=['geometry']).copy()
    
    if 'FENCE_ID' not in valid_fences.columns:
        id_cols = [c for c in valid_fences.columns if 'ID' in c.upper()]
        if id_cols:
            valid_fences.rename(columns={id_cols[0]: 'FENCE_ID'}, inplace=True)
            
    logging.info(f"Valid fences parsed: {len(valid_fences)} out of {len(df)}.")
    
    return gpd.GeoDataFrame(valid_fences, geometry='geometry', crs="EPSG:4326")

if __name__ == "__main__":
    print("-" * 30)
    print("Testing Data Loader...")
    print("-" * 30)
    orders = load_orders()
    fences = load_fences()
    print("\n--- Data Preview ---")
    print("Orders shape:", orders.shape)
    print("Fences shape:", fences.shape)