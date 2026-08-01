import os
import requests

url= "http://localhost:8000/upload/"
img_dir= os.path.join(os.path.dirname(__file__), "supplier-data", "images")

for file in os.listdir(img_dir):
    if file.endswith(".jpeg") or file.endswith(".png"):
        file_path= os.path.join(img_dir, file)
        with open(file_path, 'rb') as opened:
            response= requests.post(url, files={'file': opened})
            print(f"Uploaded {file}: Status {response.status_code}")
            
            
        
