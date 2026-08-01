import os
import requests

url= "http://localhost:8000/fruits/"
desc_dir= os.path.join(os.path.dirname(__file__), "supplier-data", "descriptions")

for file in os.listdir(desc_dir):
    if file.endswith(".txt"):
        file_path= os.path.join(desc_dir, file)
        base_name= os.path.splitext(file)[0]
        
        with open(file_path, 'r', encoding="utf-8") as f:
            lines= [line.strip() for line in f.readlines() if line.strip()]
            
            if len(lines) >= 3:
                name=lines[0]
                weight_str=lines[1].split()[0]
                weight= int(weight_str)
                description= " ".join(lines[2:])
                image_name= f"{base_name}.jpeg"
                
                
                fruit_data= {
                    "name": name,
                    "weight": weight,
                    "description": description,
                    "image_name": image_name
                }
                
                response= requests.post(url, json=fruit_data)
                print(f"Uploaded {name}: Status {response.status_code}")
                
                