import numpy as np
import pandas as pd
import logging
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import *

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def interpret_loadings():
    logging.info("Interpreting Sparse PCA components...")
    
    # We choose alpha=0.01 for the best trade-off between sparsity and variance
    chosen_alpha = 0.01
    data = np.load(OUTPUT_DIR / f"spca_alpha_{chosen_alpha}.npz", allow_pickle=True)
    components = data['components']
    
    # Create a DataFrame for readability
    df_loadings = pd.DataFrame(components.T, columns=[f"PC{i+1}" for i in range(N_COMPONENTS)], index=HOURS)
    
    print(f"\nSparse PCA Loadings (alpha={chosen_alpha}):")
    print(df_loadings.round(4))
    
    # Automatically generate names based on the highest loading
    print("\n--- Component Naming ---")
    names = {}
    for i in range(N_COMPONENTS):
        # Get the indices where absolute loading is greater than LOADING_EPS
        important_idx = np.where(np.abs(components[i]) > LOADING_EPS)[0]
        
        if len(important_idx) > 0:
            # Extract the hours that actually matter
            important_hours = [HOURS[idx] for idx in important_idx]
            # Create a name like "Hours_7_8" or "Hour_9"
            if len(important_hours) == 1:
                name = f"{important_hours[0]}h_Mode"
            else:
                name = "_".join([str(h) for h in important_hours]) + "h_Mode"
        else:
            name = "Empty"
            
        names[f"PC{i+1}"] = name
        print(f"PC{i+1}: Dominated by hours {important_hours} -> Named: '{name}'")

    # Save these names for the next visualization step
    pd.Series(names).to_csv(OUTPUT_DIR / "component_names.csv", header=False)
    logging.info("Saved component names.")

if __name__ == "__main__":
    interpret_loadings()