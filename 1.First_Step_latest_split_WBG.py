# splitting flipbook page into 
from PIL import Image
import os
import re

def natural_sort_key(s):
    """Helper function to extract numerical values for natural sorting."""
    return [int(text) if text.isdigit() else text.lower() for text in re.split(r'([0-9]+)', s)]

def split_and_save_images(image_directory, output_directory):
    """
    Splits each image into two halves, adds a white background, and saves them individually.
    """
    os.makedirs(output_directory, exist_ok=True)
    image_files = [f for f in os.listdir(image_directory) if f.endswith(('jpg', 'jpeg', 'png')) and not f.startswith('.')]
    image_files.sort(key=natural_sort_key)
    
    processed_images = []
    
    for idx, file in enumerate(image_files):
        img_path = os.path.join(image_directory, file)
        img = Image.open(img_path)
        
        if img.mode != 'RGBA':
            img = img.convert('RGBA')
        
        # Create a white background
        white_bg = Image.new('RGBA', img.size, (255, 255, 255, 255))
        composite = Image.alpha_composite(white_bg, img).convert('RGB')
        
        # Split into left and right halves
        split_point = img.width // 2 
        
        left_half = composite.crop((0, 0, split_point, img.height))
        left_half_name = os.path.join(output_directory, f"split_{idx * 2 + 1}.jpg")
        left_half.save(left_half_name)
        processed_images.append(left_half_name)
        
        right_half = composite.crop((split_point, 0, img.width, img.height))
        right_half_name = os.path.join(output_directory, f"split_{idx * 2 + 2}.jpg")
        right_half.save(right_half_name)
        processed_images.append(right_half_name)
    
    return processed_images

# Example usage
if __name__ == "__main__":
    image_directory = '/Volumes/LeileiSSD/PlantMan/Assets/EN 2.6'
    output_directory = '/Volumes/LeileiSSD/PlantMan/Distributes/EN2.6_moreGAP'
    
    split_and_save_images(image_directory, output_directory)
