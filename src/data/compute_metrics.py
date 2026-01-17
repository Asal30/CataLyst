import cv2
import pandas as pd
import numpy as np
import os
from tqdm import tqdm

# Constants
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
MANIFEST_PATH = os.path.join(BASE_DIR, "data", "manifest.csv")

def compute_metrics(image_path):
    try:
        image = cv2.imread(image_path)
        if image is None:
            return None, None
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        brightness = np.mean(gray)
        contrast = np.std(gray)
        
        return brightness, contrast
    except Exception as e:
        print(f"Error processing {image_path}: {e}")
        return None, None

def main():
    if not os.path.exists(MANIFEST_PATH):
        print(f"Manifest not found at {MANIFEST_PATH}")
        return

    print("Reading manifest...")
    df = pd.read_csv(MANIFEST_PATH)
    
    brightness_scores = []
    contrast_scores = []
    
    print("Computing brightness and contrast scores...")
    
    for idx, row in tqdm(df.iterrows(), total=len(df)):
        full_path = os.path.join(BASE_DIR, row['file_path'])
        
        if os.path.exists(full_path):
            brightness, contrast = compute_metrics(full_path)
            brightness_scores.append(brightness if brightness is not None else -1.0)
            contrast_scores.append(contrast if contrast is not None else -1.0)
        else:
            brightness_scores.append(-1.0)
            contrast_scores.append(-1.0)
            
    df['brightness_score'] = brightness_scores
    df['contrast_score'] = contrast_scores
    
    print("Saving updated manifest...")
    df.to_csv(MANIFEST_PATH, index=False)
    print(f"Manifest updated with brightness and contrast scores at {MANIFEST_PATH}")

if __name__ == "__main__":
    main()
