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

    for file_name in image_files:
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
    directory = '/Volumes/LeileiSSD/PlantMan/Assets/EN 5.23 inside_cover/inside'# Replace with the path to your image directory
    output_pdf = '/Volumes/LeileiSSD/PlantMan/Distributes/EN5.23/pdf/5.23rederView.pdf'  # Replace with your desired output PDF name

    # Prompt user for ascending or descending
    user_choice = input("Sort order (asc/desc): ").strip().lower()
    descending_order = True if user_choice == "desc" else False

    images_to_pdf(directory, output_pdf, descending=descending_order)
