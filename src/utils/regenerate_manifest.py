import os
import subprocess
import sys

# Constants
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
VENV_PYTHON = os.path.join(BASE_DIR, "venv", "Scripts", "python.exe")

def run_script(script_path):
    print(f"Running {script_path}...")
    try:
        subprocess.check_call([VENV_PYTHON, script_path], cwd=BASE_DIR)
    except subprocess.CalledProcessError as e:
        print(f"Error running {script_path}: {e}")
        sys.exit(1)

def main():
    # 1. Build individual manifests
    # manifest_scripts = [
    #     "data/manifests/build_dataset_01_manifest.py",
    #     "data/manifests/build_dataset_02_manifest.py",
    #     "data/manifests/build_dataset_03_manifest.py",
    #     "data/manifests/build_dataset_04_manifest.py"
    # ]
    
    # for script in manifest_scripts:
    #     run_script(os.path.join(BASE_DIR, script))
        
    # 2. Deduplicate (Merges and adds phash)
    run_script(os.path.join(BASE_DIR, "src", "data", "deduplicate.py"))
    
    # 3. Compute Blur
    run_script(os.path.join(BASE_DIR, "src", "data", "compute_blur.py"))
    
    # 4. Compute Brightness/Contrast
    run_script(os.path.join(BASE_DIR, "src", "data", "compute_metrics.py"))
    
    # 5. Compute Edge Density
    run_script(os.path.join(BASE_DIR, "src", "data", "compute_edge_density.py"))
    
    # 6. Compute Severity
    run_script(os.path.join(BASE_DIR, "src", "data", "compute_severity.py"))
    
    # 7. Generate Labels
    run_script(os.path.join(BASE_DIR, "src", "data", "generate_labels.py"))
    
    print("Manifest regeneration complete.")

if __name__ == "__main__":
    main()
