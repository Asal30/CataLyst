import pandas as pd
import numpy as np
import os

# Constants
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
MANIFEST_PATH = os.path.join(BASE_DIR, "data", "manifest.csv")
LABELS_PATH = os.path.join(BASE_DIR, "data", "labels", "labels.csv")

def normalize_series(series):
    """Min-Max normalization 0-1"""
    valid = series[series != -1.0]
    if valid.empty:
        return series
    
    min_val = valid.min()
    max_val = valid.max()
    
    if max_val == min_val:
        return pd.Series(0.5, index=series.index)
        
    normalized = (valid - min_val) / (max_val - min_val)
    return normalized

def generate_labels():
    if not os.path.exists(MANIFEST_PATH):
        print(f"Manifest not found at {MANIFEST_PATH}")
        return

    print("Reading manifest...")
    df = pd.read_csv(MANIFEST_PATH)
    
    # Check for required columns
    required_cols = ["image_id", "severity_pseudo", "blur_score", "brightness_score", "contrast_score", "edge_density", "source_dataset"]
    missing = [c for c in required_cols if c not in df.columns]
    if missing:
        print(f"Error: Missing columns {missing}")
        return

    print("Generating synthetic concept scores...")
    
    # Initialize score columns
    df["NO_score"] = 0.0
    df["NC_score"] = 0.0
    df["CO_score"] = 0.0
    df["PSC_score"] = 0.0
    
    # Process per dataset for normalization consistency
    for dataset in df["source_dataset"].unique():
        idxs = df[df["source_dataset"] == dataset].index
        subset = df.loc[idxs]
        
        # Normalize metrics (0-1) where 1 is "High value" of that metric
        n_blur = normalize_series(subset["blur_score"])         # High = Sharp
        n_bright = normalize_series(subset["brightness_score"]) # High = Bright
        n_contrast = normalize_series(subset["contrast_score"]) # High = High Contrast
        n_edge = normalize_series(subset["edge_density"])       # High = Many Edges
        
        # Heuristics for Concepts (Synthetic)
        
        # NO (Nuclear Opalescence): Associated with opacity/cloudiness.
        # High NO -> Low Brightness, Low Contrast.
        # Score = Average of inverted brightness and inverted contrast.
        # (1 = Severe NO)
        no_syn = ( (1.0 - n_bright) + (1.0 - n_contrast) ) / 2.0
        
        # NC (Nuclear Color): Associated with browning/yellowing.
        # Often correlates with NO, but let's map it primarily to texture/brightness changes.
        # Using similar metric to NO for now as we lack color.
        # (1 = Severe NC)
        nc_syn = (1.0 - n_bright)
        
        # CO (Cortical Opacity): Spoke-like opacities.
        # High Edge Density might actually correlate with the spokes of CO?
        # Or maybe blur? Let's assume spokes increase edge density locally but overall scene might be blurry? 
        # Actually, cataracts usually REDUCE edge density because they blur things?
        # But if we treat CO spokes as 'edges', then maybe High Edge Density = CO?
        # Let's pivot: Cataract = Blur. So Low Edge Density = Bad.
        # HOWEVER, User prompt said: "Loss of edges indicates structural degradation".
        # So "Severe" = Low Edge Density.
        # But for CO (Spokes), maybe we want to detect the spokes?
        # Let's stick to the "Severity" logic: High Score = Severe Disease.
        # If "Loss of edges" = Bad, then severe CO score should be high when edge density is low.
        co_syn = (1.0 - n_edge)
        
        # PSC (Posterior Subcapsular): Granular, causes glare/blur.
        # High PSC -> High Blur (Low Sharpness).
        psc_syn = (1.0 - n_blur)
        
        df.loc[idxs, "NO_score"] = no_syn
        df.loc[idxs, "NC_score"] = nc_syn
        df.loc[idxs, "CO_score"] = co_syn
        df.loc[idxs, "PSC_score"] = psc_syn

    # Clip scores 0-1 just in case
    df["NO_score"] = df["NO_score"].clip(0, 1)
    df["NC_score"] = df["NC_score"].clip(0, 1)
    df["CO_score"] = df["CO_score"].clip(0, 1)
    df["PSC_score"] = df["PSC_score"].clip(0, 1)

    # Select final columns
    output_cols = ["image_id", "severity_pseudo", "NO_score", "NC_score", "CO_score", "PSC_score"]
    final_df = df[output_cols]
    
    # Populate missing severity if any (though manifest update should have handled it)
    final_df = final_df.fillna(0) # Default to 0 if something slipped
    
    # Ensure directory exists
    os.makedirs(os.path.dirname(LABELS_PATH), exist_ok=True)
    
    print(f"Saving labels to {LABELS_PATH}...")
    final_df.to_csv(LABELS_PATH, index=False)
    print("Done.")
    
    # Sample check
    print("\nSample Labels:")
    print(final_df.head())

if __name__ == "__main__":
    generate_labels()
