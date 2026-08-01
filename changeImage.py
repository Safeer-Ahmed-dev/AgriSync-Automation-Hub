import os
from PIL import Image


def process_image(directory):
    for file in os.listdir(directory):
        if file.lower().endswith((".tiff", ".tif")):
         file_path= os.path.join(directory, file)
         filename_without_ext= os.path.splitext(file)[0]
         output_path=os.path.join(directory, f"{filename_without_ext}.jpeg")
         
        try:
             with Image.open(file_path) as im:
                 rgb_im= im.convert("RGB")
                 resized_im= rgb_im.resize((600, 400))
                 resized_im.save(output_path, "JPEG")
                 print(f"Processed image saved: {output_path}")
        except Exception as e:   
            print(f"Failed to process {file}: {e}")
            

if __name__ == "__main__":
    img_dir= os.path.join(os.path.dirname(__file__), "supplier-data", "images")
    process_image(img_dir)
