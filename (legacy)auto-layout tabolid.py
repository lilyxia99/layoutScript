from PIL import Image, ImageDraw
import os

# Define image grid order for both grids
grid1 = [1, 2, 5, 6, 9, 10, 13, 14, 17, 18]
grid2 = [3, 0, 7, 4, 11, 8, 15, 12, 19, 16]

# Directory where your images are located
image_directory = '/Volumes/LeileiSSD/PlantMan/Distributes/EN 4.29/split'
output_directory = '/Volumes/LeileiSSD/PlantMan/Distributes/EN 4.29/tabloid_old_old'

# Get list of images from the directory, skipping files that start with a dot
image_files = [f for f in os.listdir(image_directory) if f.endswith(('jpg', 'png')) and not f.startswith('.')]
image_files.sort()  # Sort files by name

# Load the images from the sorted list
images = [Image.open(os.path.join(image_directory, file)) for file in image_files]

# Dimensions
paper_width, paper_height = 2550, 3300  # Letter size (300 DPI, 8.5" x 11")
tabloid_width, tabloid_height = 3300, 5100  # Tabloid size (11" x 17")
padding = 35  # 3mm padding in pixels
usable_width = paper_width - 2 * padding
usable_height = paper_height - 2 * padding
image_width = usable_width // 2
image_height = usable_height // 5
crop_mark_length = 15
crop_mark_thickness = 2

# Resize image while maintaining aspect ratio
def resize_image_with_aspect_ratio(image, target_width, target_height):
    aspect_ratio = image.width / image.height
    if aspect_ratio > 1:  # Landscape
        new_width = target_width
        new_height = int(target_width / aspect_ratio)
    else:  # Portrait
        new_height = target_height
        new_width = int(target_height * aspect_ratio)
    return image.resize((new_width, new_height), Image.Resampling.LANCZOS)

# Draw crop marks
def draw_crop_marks(draw, x, y, img_width, img_height):
    draw.line([(x - crop_mark_length, y), (x, y)], fill="black", width=crop_mark_thickness)
    draw.line([(x + img_width, y), (x + img_width + crop_mark_length, y)], fill="black", width=crop_mark_thickness)
    draw.line([(x - crop_mark_length, y + img_height), (x, y + img_height)], fill="black", width=crop_mark_thickness)
    draw.line([(x + img_width, y + img_height), (x + img_width + crop_mark_length, y + img_height)], fill="black", width=crop_mark_thickness)

# Generate letter-sized layouts
def generate_layout(grid, output_file):
    canvas = Image.new('RGB', (paper_width, paper_height), (255, 255, 255))  # White background
    draw = ImageDraw.Draw(canvas)
    for idx, img_pos in enumerate(grid):
        row = idx // 2
        col = idx % 2
        x = padding + col * image_width
        y = padding + row * image_height
        if img_pos < len(images):
            img = images[img_pos]
            resized_img = resize_image_with_aspect_ratio(img, image_width, image_height)
            canvas.paste(resized_img, (x, y))
            draw_crop_marks(draw, x, y, resized_img.width, resized_img.height)
    canvas.save(output_file)

# Generate tabloid layouts
def combine_to_tabloid(front_pages, back_pages, output_file):
    tabloid_canvas = Image.new('RGB', (tabloid_width, tabloid_height), (255, 255, 255))
    # Paste front pages
    for i, page in enumerate(front_pages):
        layout = Image.open(page)
        offset = (0, i * paper_height) if i == 0 else (paper_width, 0)
        tabloid_canvas.paste(layout, offset)
    # Paste back pages
    for i, page in enumerate(back_pages):
        layout = Image.open(page)
        offset = (0, i * paper_height) if i == 0 else (paper_width, 0)
        tabloid_canvas.paste(layout, offset)
    tabloid_canvas.save(output_file)

# Generate layouts for all grids
layout_files = []
num_pages = len(images) // 10 + (1 if len(images) % 10 else 0)
for i in range(num_pages):
    grid = grid1 if i % 2 == 0 else grid2
    output_file = os.path.join(output_directory, f"layout_{i + 1}.jpg")
    generate_layout(grid, output_file)
    layout_files.append(output_file)

# Combine layouts into tabloid sheets
tabloid_files = []
front_pages = layout_files[::2]  # Odd-numbered layouts (front)
back_pages = layout_files[1::2]  # Even-numbered layouts (back), reversed
back_pages.reverse()

for i in range(len(front_pages)):
    tabloid_output = os.path.join(output_directory, f"tabloid_{i + 1}.jpg")
    combine_to_tabloid([front_pages[i]], [back_pages[i]], tabloid_output)
    tabloid_files.append(tabloid_output)

print(f"Generated {len(tabloid_files)} tabloid sheets.")
