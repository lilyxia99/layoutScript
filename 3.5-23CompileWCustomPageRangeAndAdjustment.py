import os
from PIL import Image, ImageOps
import re

left_shift = int(3 / 25.4 * 300)  # 2mm to pixels #--------在这里修改shift
up_shift = int(-0.3 / 25.4 * 300)  # 0.1mm to pixels

def natural_sort_key(s):
    """
    Key function for natural sorting (e.g., 1, 2, 10 instead of 1, 10, 2).
    """
    return [int(text) if text.isdigit() else text.lower() for text in re.split(r'(\d+)', s)]

def images_to_pdf(directory, output_pdf, descending=False, start_page=None, end_page=None):
    """
    Combine all images in a directory into a single PDF, sorted naturally.
    Adds a white background behind transparent images.
    Shifts even-numbered pages left by 2mm and up by 0.1mm.

    :param directory: Path to the folder containing images.
    :param output_pdf: Output PDF file path.
    :param descending: If True, sort in descending order; otherwise ascending.
    :param start_page: First page to include (1-based index). If None, start from the first page.
    :param end_page: Last page to include (1-based index). If None, go to the last page.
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
        # Skip pages outside the specified range
        if start_page is not None and index < start_page:
            continue
        if end_page is not None and index > end_page:
            break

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

        # For even-numbered pages (0,2, 4, 6...)
        if index % 2 == 0:
            # Calculate shift amounts in pixels (300 DPI)
            # 2mm = 2/25.4 inches * 300 DPI = ~23.62 pixels
            # 0.1mm = 0.1/25.4 inches * 300 DPI = ~1.18 pixels

            
            # Create a new image with the same size and white background
            shifted_image = Image.new("RGB", image.size, (255, 255, 255))
            
            # Paste the original image shifted left and up
            shifted_image.paste(image, (-left_shift, -up_shift))
            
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
        print("No images found in the specified directory or page range.")

# Example usage:
if __name__ == "__main__":
    directory = '/Volumes/LeileiSSD/AnimatedPoker/Assets/moonCards/Print/pythonLayoutPNG/front'  # Replace with the path to your image directory
    output_pdf = '/Volumes/LeileiSSD/AnimatedPoker/Assets/moonCards/Print/pdf/6.25_python.pdf'  # Replace with your desired output PDF name

    # Prompt user for ascending or descending
    user_choice = input("Sort order (asc/desc): ").strip().lower()
    descending_order = True if user_choice == "desc" else False

    # Prompt user for page range (optional)
    start_input = input("Start page (leave empty to start from first page): ").strip()
    end_input = input("End page (leave empty to go to last page): ").strip()

    start_page = int(start_input) if start_input else None
    end_page = int(end_input) if end_input else None

    images_to_pdf(directory, output_pdf, descending=descending_order, start_page=start_page, end_page=end_page)