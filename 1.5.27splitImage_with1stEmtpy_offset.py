from PIL import Image
import os
import re

def natural_sort_key(s):
    """Helper function for natural sorting."""
    return [int(text) if text.isdigit() else text.lower() for text in re.split(r'([0-9]+)', s)]

def mm_to_pixels(mm, dpi=300):
    """Convert millimeters to pixels at a given DPI."""
    return int((mm * dpi) / 25.4)  # 25.4mm = 1 inch

def split_and_save_images(image_directory, output_directory, dpi=300, gap_mm=3):
    """
    Splits each image into two halves with a 3mm gap from the center.
    - Adds blank white image at the beginning
    - Left half: center + 3mm to the right.
    - Right half: center - 3mm to the left.
    Saves images at specified DPI.
    """
    os.makedirs(output_directory, exist_ok=True)
    image_files = [f for f in os.listdir(image_directory) if f.endswith(('jpg', 'jpeg', 'png')) and not f.startswith('.')]
    image_files.sort(key=natural_sort_key)
    
    processed_images = []
    gap_px = mm_to_pixels(gap_mm, dpi)  # Convert 3mm to pixels

    # Create blank white image (using first image as size reference if available)
    if image_files:
        first_img_path = os.path.join(image_directory, image_files[0])
        with Image.open(first_img_path) as sample_img:
            blank_img = Image.new('RGB', sample_img.size, (255, 255, 255))
            blank_img_name = os.path.join(output_directory, "split_0.jpg")
            blank_img.save(blank_img_name, dpi=(dpi, dpi))
            processed_images.append(blank_img_name)
    
    for idx, file in enumerate(image_files):
        img_path = os.path.join(image_directory, file)
        img = Image.open(img_path)
        
        if img.mode != 'RGBA':
            img = img.convert('RGBA')
        
        # Composite with white background
        white_bg = Image.new('RGBA', img.size, (255, 255, 255, 255))
        composite = Image.alpha_composite(white_bg, img).convert('RGB')
        
        center = img.width // 2
        
        # Left half (center + 3mm to the right)
        left_split = center + gap_px
        left_half = composite.crop((0, 0, left_split, img.height))
        left_half_name = os.path.join(output_directory, f"split_{idx * 2 + 1}.jpg")
        left_half.save(left_half_name, dpi=(dpi, dpi))
        processed_images.append(left_half_name)
        
        # Right half (center - 3mm to the left)
        right_split = center - gap_px
        right_half = composite.crop((right_split, 0, img.width, img.height))
        right_half_name = os.path.join(output_directory, f"split_{idx * 2 + 2}.jpg")
        right_half.save(right_half_name, dpi=(dpi, dpi))
        processed_images.append(right_half_name)
        
        # Add another blank white image at the end
    if image_files:
        last_index = len(processed_images)  # Safe next index
        with Image.open(first_img_path) as sample_img:
            blank_img_end = Image.new('RGB', sample_img.size, (255, 255, 255))
            blank_img_end_name = os.path.join(output_directory, f"split_{last_index}.jpg")
            blank_img_end.save(blank_img_end_name, dpi=(dpi, dpi))
            processed_images.append(blank_img_end_name)

    
    return processed_images

# Example usage
if __name__ == "__main__":
    image_directory = '/Volumes/LeileiSSD/PlantMan/Assets/EN 5.23 inside_cover/cover'
    output_directory = '/Volumes/LeileiSSD/PlantMan/Distributes/EN5.23/cover_split'
    
    split_and_save_images(image_directory, output_directory, dpi=300, gap_mm=3)