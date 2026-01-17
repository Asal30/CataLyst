import cv2
import pandas as pd
import numpy as np
import os
from tqdm import tqdm

# Constants
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
MANIFEST_PATH = os.path.join(BASE_DIR, "data", "manifest.csv")
CANNY_LOW = 100
CANNY_HIGH = 200

def compute_edge_density(image_path):
    try:
        image = cv2.imread(image_path)
        if image is None:
            return None
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        edges = cv2.Canny(gray, CANNY_LOW, CANNY_HIGH)
        
        # Calculate edge density
        number_of_edge_pixels = np.count_nonzero(edges)
        total_pixels = edges.size
        
        density = number_of_edge_pixels / total_pixels
        return density
    except Exception as e:
        print(f"Error processing {image_path}: {e}")
        return None

def main():
    if not os.path.exists(MANIFEST_PATH):
        print(f"Manifest not found at {MANIFEST_PATH}")
        return

    print("Reading manifest...")
    df = pd.read_csv(MANIFEST_PATH)
    
    edge_densities = []
    print(f"Computing edge densities (Canny: {CANNY_LOW}, {CANNY_HIGH})...")
    
    for idx, row in tqdm(df.iterrows(), total=len(df)):
        full_path = os.path.join(BASE_DIR, row['file_path'])
        
        if os.path.exists(full_path):
            density = compute_edge_density(full_path)
            edge_densities.append(density if density is not None else -1.0)
        else:
            edge_densities.append(-1.0)
            
    df['edge_density'] = edge_densities
    
    print("Saving updated manifest...")
    df.to_csv(MANIFEST_PATH, index=False)
    print(f"Manifest updated with edge_density at {MANIFEST_PATH}")

if __name__ == "__main__":
    main()
