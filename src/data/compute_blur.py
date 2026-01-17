import cv2
import pandas as pd
import os
from tqdm import tqdm

# Constants
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
MANIFEST_PATH = os.path.join(BASE_DIR, "data", "manifest.csv")

def compute_blur_score(image_path):
    try:
        image = cv2.imread(image_path)
        if image is None:
            return None
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        return cv2.Laplacian(gray, cv2.CV_64F).var()
    except Exception as e:
        print(f"Error processing {image_path}: {e}")
        return None

def main():
    if not os.path.exists(MANIFEST_PATH):
        print(f"Manifest not found at {MANIFEST_PATH}")
        return

    print("Reading manifest...")
    df = pd.read_csv(MANIFEST_PATH)
    
    blur_scores = []
    print("Computing blur scores...")
    
    for idx, row in tqdm(df.iterrows(), total=len(df)):
        full_path = os.path.join(BASE_DIR, row['file_path'])
        
        if os.path.exists(full_path):
            score = compute_blur_score(full_path)
            blur_scores.append(score if score is not None else -1.0)
        else:
            blur_scores.append(-1.0)
            
    df['blur_score'] = blur_scores
    
    print("Saving updated manifest...")
    df.to_csv(MANIFEST_PATH, index=False)
    print(f"Manifest updated with blur_score at {MANIFEST_PATH}")

if __name__ == "__main__":
    main()
