import os
import pandas as pd
from PIL import Image
from tqdm import tqdm

DATASET_NAME = "dataset_03"

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RAW_PATH = os.path.join(BASE_DIR, "data", "raw", "dataset_03", "train")
OUTPUT_PATH = os.path.join(BASE_DIR, "data", "manifests", "dataset_03.csv")

SUPPORTED = (".jpg", ".jpeg", ".png", ".bmp")

label_map = {
    "No": "normal",
    "Mild": "mild",
    "Moderate": "moderate",
    "Sevre": "severe"
}

def get_eye(filename):
    f = filename.lower()
    if "left" in f:
        return "left"
    if "right" in f:
        return "right"
    return "unknown"

records = []
counter = 1

for folder, label in label_map.items():
    folder_path = os.path.join(RAW_PATH, folder)

    if not os.path.exists(folder_path):
        print("Missing folder:", folder_path)
        continue

    for file in tqdm(os.listdir(folder_path), desc=folder):
        if file.lower().endswith(SUPPORTED):
            full_path = os.path.join(folder_path, file)
            rel_path = os.path.relpath(full_path, BASE_DIR)

            try:
                with Image.open(full_path) as img:
                    w, h = img.size
                    resolution = f"{w}x{h}"
            except:
                resolution = "unknown"

            image_id = f"{DATASET_NAME}_{counter:06d}"
            counter += 1

            eye = get_eye(file)

            records.append([
                image_id,
                rel_path.replace("\\", "/"),
                DATASET_NAME,
                resolution,
                eye,
                label,
                "label & eye from folder and filename",
                "OK"
            ])

df = pd.DataFrame(records, columns=[
    "image_id", "file_path", "source_dataset",
    "resolution", "eye", "label_raw", "notes", "quality_flag"
])

os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
df.to_csv(OUTPUT_PATH, index=False)

print("dataset_03 manifest created at:", OUTPUT_PATH)
