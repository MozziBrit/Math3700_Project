import requests
from pathlib import Path
import zipfile
import shutil
import os

# Configuration
RECORD_ID = "17415891"
DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)

def download_and_extract_data():
    api_url = f"https://zenodo.org/api/records/{RECORD_ID}"
    print(f"Fetching metadata from: {api_url}")
    
    try:
        resp = requests.get(api_url)
        resp.raise_for_status()
        metadata = resp.json()
    except Exception as e:
        print(f"Failed to fetch metadata: {e}")
        return
    
    # Find the zip file
    target_file = None
    for f in metadata.get("files", []):
        if f["key"].endswith(".zip"):
            target_file = f
            break
            
    if not target_file:
        print("No zip file found in the record.")
        return

    zip_path = DATA_DIR / target_file["key"]
    download_url = target_file["links"]["self"]
    file_size = target_file["size"]
    
    # 1. Download the ZIP file
    if not zip_path.exists():
        print(f"Downloading: {zip_path.name} ({file_size / 1024 / 1024:.1f} MB)")
        with requests.get(download_url, stream=True) as r:
            r.raise_for_status()
            with open(zip_path, "wb") as fp:
                for chunk in r.iter_content(chunk_size=8192):
                    fp.write(chunk)
        print("Download completed.")
    else:
        print("Zip file already exists, skipping download.")

    # 2. Extract and filter files
    print("Extracting data...")
    extract_dir = DATA_DIR / "extracted"
    extract_dir.mkdir(exist_ok=True)
    
    with zipfile.ZipFile(zip_path, 'r') as z:
        # Check the file structure inside the zip
        all_files = z.namelist()
        # Only extract CSVs containing 'order' or 'fence' (ignore trajectory data)
        for file_info in all_files:
            if ("order" in file_info.lower() or "fence" in file_info.lower()) and file_info.endswith(".csv"):
                print(f"Extracting: {file_info}")
                z.extract(file_info, extract_dir)

    # 3. Organize files into the data root directory
    print("Organizing files...")
    for root, dirs, files in os.walk(extract_dir):
        for file in files:
            if file.endswith(".csv"):
                src = Path(root) / file
                dst = DATA_DIR / file
                # Move file to data/ and overwrite if exists
                shutil.move(str(src), str(dst))
                print(f"Moved {file} to data/")

    # 4. Clean up intermediate artifacts
    shutil.rmtree(extract_dir)  # Delete temporary extraction folder

    print("All done! Check the 'data' folder.")

if __name__ == "__main__":
    download_and_extract_data()