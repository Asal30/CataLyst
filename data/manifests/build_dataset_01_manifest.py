import os
import pandas as pd
from PIL import Image
from tqdm import tqdm

DATASET_NAME = "dataset_01"

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RAW_PATH = os.path.join(BASE_DIR, "raw", "dataset_01")
OUTPUT_PATH = os.path.join(BASE_DIR, "manifests", "dataset_01.csv")

SUPPORTED = (".jpg", ".jpeg", ".png", ".bmp")

records = []
counter = 1

for file in tqdm(os.listdir(RAW_PATH)):
    if file.lower().endswith(SUPPORTED):
        full_path = os.path.join(RAW_PATH, file)
        rel_path = os.path.relpath(full_path, BASE_DIR)

        try:
            with Image.open(full_path) as img:
                w, h = img.size
                resolution = f"{w}x{h}"
        except:
            resolution = "unknown"

        image_id = f"{DATASET_NAME}_{counter:06d}"
        counter += 1

        records.append([
            image_id,
            rel_path.replace("\\", "/"),
            DATASET_NAME,
            resolution,
            "unknown",
            "cataract",
            "all images are cataract",
            "OK"
        ])

df = pd.DataFrame(records, columns=[
    "image_id", "file_path", "source_dataset",
    "resolution", "eye", "label_raw", "notes", "quality_flag"
])

os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
df.to_csv(OUTPUT_PATH, index=False)

print("dataset_01 manifest created at:", OUTPUT_PATH)