import pandas as pd
import numpy as np
import os
import yaml
from tqdm import tqdm

# Constants
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
MANIFEST_PATH = os.path.join(BASE_DIR, "data", "manifest.csv")
CONFIG_PATH = os.path.join(BASE_DIR, "config", "severity_config.yaml")

def load_config():
    if not os.path.exists(CONFIG_PATH):
        raise FileNotFoundError(f"Config not found at {CONFIG_PATH}")
    with open(CONFIG_PATH, "r") as f:
        return yaml.safe_load(f)

def normalize_series(series):
    """Min-Max normalization 0-1"""
    # Filter out error values (-1) before calc min/max
    valid = series[series != -1.0]
    if valid.empty:
        return series # All invalid
    
    min_val = valid.min()
    max_val = valid.max()
    
    if max_val == min_val:
        return pd.Series(0.5, index=series.index) # Default if no variance
        
    # Apply to all, keeping -1 as is (or handle separately)
    # We will compute only for valid indices
    normalized = (valid - min_val) / (max_val - min_val)
    return normalized

def main():
    if not os.path.exists(MANIFEST_PATH):
        print(f"Manifest not found at {MANIFEST_PATH}")
        return

    print("Reading manifest...")
    df = pd.read_csv(MANIFEST_PATH)
    
    config = load_config()
    thresholds = sorted(config["thresholds"], key=lambda x: x["max_score"])
    
    # Check for required columns
    required_cols = ["blur_score", "brightness_score", "edge_density", "source_dataset"]
    for col in required_cols:
        if col not in df.columns:
            print(f"Error: Column {col} missing from manifest.")
            return

    print("Normalizing metrics per dataset...")
    
    # Initialize result columns
    df["severity_score"] = -1.0
    df["severity_pseudo"] = -1
    
    # Process by dataset
    for dataset in df["source_dataset"].unique():
        print(f"Processing dataset: {dataset}")
        ds_indices = df[df["source_dataset"] == dataset].index
        
        subset = df.loc[ds_indices]
        
        # Normalize (Higher value in raw metric = BETTER quality)
        # We want 1.0 to be BEST quality in normalized form initially
        norm_blur = normalize_series(subset["blur_score"])
        norm_bright = normalize_series(subset["brightness_score"])
        norm_edge = normalize_series(subset["edge_density"])
        
        # Combine: Average of normalized "Quality" metrics
        # Valid indices (intersection of valid normalized values)
        valid_idx = norm_blur.index.intersection(norm_bright.index).intersection(norm_edge.index)
        
        if valid_idx.empty:
            continue
            
        # Composite Quality Score (0=Worst, 1=Best)
        quality_score = (norm_blur[valid_idx] + norm_bright[valid_idx] + norm_edge[valid_idx]) / 3.0
        
        # Severity Score (0=Clear, 1=Severe)
        severity_score = 1.0 - quality_score
        
        df.loc[valid_idx, "severity_score"] = severity_score
        
    print("Assigning severity grades...")
    
    def assign_grade(score):
        if score == -1.0:
            return -1
        for thresh in thresholds:
            if score <= thresh["max_score"]:
                return thresh["grade"]
        return thresholds[-1]["grade"] # Fallback to max

    df["severity_pseudo"] = df["severity_score"].apply(assign_grade)
    
    print("Saving updated manifest...")
    df.to_csv(MANIFEST_PATH, index=False)
    print(f"Manifest updated with severity_pseudo at {MANIFEST_PATH}")
    
    # Stats
    print("\nSeverity Grade Distribution:")
    print(df["severity_pseudo"].value_counts().sort_index())

if __name__ == "__main__":
    main()
