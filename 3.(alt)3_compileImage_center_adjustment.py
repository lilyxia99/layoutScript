#把图片按照顺序（正或者反）整理成pdf，并且背面可以往上或者下挪一点

import os
from PIL import Image, ImageOps
import re

def natural_sort_key(s):
    """
    Key function for natural sorting (e.g., 1, 2, 10 instead of 1, 10, 2).
    """
    return [int(text) if text.isdigit() else text.lower() for text in re.split(r'(\d+)', s)]

def images_to_pdf(directory, output_pdf, descending=False):
    """
    Combine all images in a directory into a single PDF, sorted naturally.
    Adds a white background behind transparent images.
    Shifts even-numbered pages left by 2mm and up by 0.1mm.

    :param directory: Path to the folder containing images.
    :param output_pdf: Output PDF file path.
    :param descending: If True, sort in descending order; otherwise ascending.
    """
    # Get all image file paths (jpg and png)
    image_files = [
        f for f in os.listdir(directory)
        if f.lower().endswith((".jpg", ".jpeg", ".png"))
        and not f.startswith("._")
    ]

    # Sort images naturally, with an option for ascending or descending
    image_files.sort(key=natural_sort_key, reverse=descending)

    # Initialize an empty list to hold PIL Image objects
    image_list = []

    for index, file_name in enumerate(image_files, start=1):
        file_path = os.path.join(directory, file_name)
        image = Image.open(file_path)

        # Check if image has an alpha channel (transparency)
        if image.mode in ("RGBA", "LA") or ("transparency" in image.info):
            # Create a white background
            background = Image.new("RGB", image.size, (255, 255, 255))
            background.paste(image, mask=image.split()[3] if image.mode == "RGBA" else None)
            image = background
        else:
            # Convert to RGB if not already
            image = image.convert("RGB")
            
        # Set DPI metadata (300x300)
        image.info['dpi'] = (300, 300)

        # For even-numbered pages (2, 4, 6...)
        if index % 2 == 0:
            # Calculate shift amounts in pixels (300 DPI)
            # 2mm = 2/25.4 inches * 300 DPI = ~23.62 pixels
            # 0.1mm = 0.1/25.4 inches * 300 DPI = ~1.18 pixels
            left_shift = int(2 / 25.4 * 300)  # 2mm to pixels
            up_shift = int(0.1 / 25.4 * 300)  # 0.1mm to pixels
            
            # Create a new image with the same size and white background
            shifted_image = Image.new("RGB", image.size, (255, 255, 255))
            
            # Paste the original image shifted left and up
            shifted_image.paste(image, (+left_shift, -up_shift))
            
            # Replace the original image with the shifted version
            image = shifted_image

        image_list.append(image)

    if image_list:
        # Save the images as a single PDF
        image_list[0].save(
            output_pdf,
            save_all=True,
            append_images=image_list[1:],
            dpi=(300, 300)  # Explicitly set DPI for PDF
        )
        print(f"PDF created successfully: {output_pdf}")
    else:
        print("No images found in the specified directory.")

# Example usage:
if __name__ == "__main__":
    directory = '/Volumes/LeileiSSD/PlantMan/Distributes/EN 4.29/tabloid_noLayout'  # Replace with the path to your image directory
    output_pdf = '/Volumes/LeileiSSD/PlantMan/Distributes/EN 4.29/pdf/noLayout.pdf'  # Replace with your desired output PDF name

    # Prompt user for ascending or descending
    user_choice = input("Sort order (asc/desc): ").strip().lower()
    descending_order = True if user_choice == "desc" else False

    images_to_pdf(directory, output_pdf, descending=descending_order)