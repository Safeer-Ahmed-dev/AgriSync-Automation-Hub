import os
from PIL import Image

img_dir = os.path.join(os.path.dirname(__file__), "supplier-data", "images")

found_files = False
for f in os.listdir(img_dir):
    # Match any JPG or PNG file
    if f.lower().endswith((".jpg", ".jpeg", ".png")):
        found_files = True
        file_path = os.path.join(img_dir, f)
        filename_without_ext = os.path.splitext(f)[0]
        
        # Save as .tiff
        tiff_path = os.path.join(img_dir, f"{filename_without_ext}.tiff")
        try:
            with Image.open(file_path) as im:
                im.save(tiff_path, "TIFF")
                print(f"Created TIFF: {tiff_path}")
        except Exception as e:
            print(f"Error processing {f}: {e}")

if not found_files:
    print(f"No JPG/PNG files found in: {img_dir}")