import requests
import json
import os

API_URL = "http://localhost:8000/api/upload"
FILE_PATH = "data/customer_purchase_data.csv"

if not os.path.exists(FILE_PATH):
    print(f"Error: {FILE_PATH} not found.")
    exit(1)

print(f"Uploading {FILE_PATH} to {API_URL}...")

try:
    with open(FILE_PATH, 'rb') as f:
        files = {'file': (os.path.basename(FILE_PATH), f, 'text/csv')}
        response = requests.post(API_URL, files=files)

    if response.status_code == 200:
        print("\n[SUCCESS] Upload Successful!")
        print("\nClassification Result:")
        print(json.dumps(response.json(), indent=2))
    else:
        print(f"\n[FAILURE] Upload Failed (Status {response.status_code})")
        print(response.text)

except Exception as e:
    print(f"\n[ERROR] Error connecting to API: {e}")
    print("Is the FastAPI server running on port 8000?")
