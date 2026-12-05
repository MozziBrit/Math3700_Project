from pathlib import Path

# Path configurations
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True) # Automatically create outputs directory if it doesn't exist

# Data file paths (Based on your downloaded filenames)
ORDER_FILE = DATA_DIR / "order data.csv" 
FENCE_FILE = DATA_DIR / "STATION.csv"

# Experiment parameters
RANDOM_STATE = 42
N_WORKDAYS = 5
HOURS = [6, 7, 8, 9]
MIN_TOTAL_TRIPS = 20
N_COMPONENTS = 4
ALPHA_CANDIDATES = [0.1, 0.2, 0.3, 0.5, 0.7, 1.0, 1.5, 2.0]
LOADING_EPS = 0.01

# Xiamen bounding box (for sanity checks)
LNG_MIN, LNG_MAX = 118.0, 118.4
LAT_MIN, LAT_MAX = 24.4, 24.8