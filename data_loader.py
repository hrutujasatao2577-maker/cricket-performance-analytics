import os
import requests
import zipfile
import io

def download_cricsheet_data(match_type='t20s_json', target_dir='criket/raw_data'):
    """
    Downloads and extracts ball-by-ball data from Cricsheet.
    match_type: 't20s_json', 'odis_json', 'tests_json', etc.
    """
    url = f"https://cricsheet.org/downloads/{match_type}.zip"
    
    if not os.path.exists(target_dir):
        os.makedirs(target_dir)
        print(f"Created directory: {target_dir}")

    print(f"Downloading data from {url}...")
    try:
        response = requests.get(url)
        response.raise_for_status()
        
        with zipfile.ZipFile(io.BytesIO(response.content)) as z:
            z.extractall(target_dir)
            print(f"Successfully extracted data to {target_dir}")
            
    except Exception as e:
        print(f"Error downloading data: {e}")

if __name__ == "__main__":
    # Defaulting to T20 matches for the initial phase
    download_cricsheet_data('t20s_json')
