from PIL import Image, ImageDraw
import os
import math
import re

def natural_sort_key(s):
    """Helper function to extract the numerical values for natural sorting."""
    return [int(text) if text.isdigit() else text.lower() for text in re.split('([0-9]+)', s)]

def split_and_save_images(image_directory, intermediate_output_directory):
    """
    Split each image into two halves, add a white background, and save them.
    """
    os.makedirs(intermediate_output_directory, exist_ok=True)
    image_files = [f for f in os.listdir(image_directory) if f.endswith(('jpg', 'jpeg', 'png')) and not f.startswith('.')]
    image_files.sort(key=natural_sort_key)
    
    split_images = []
    
    # Create and save a blank plank image as the first image
    plank_image_name = os.path.join(intermediate_output_directory, "split_0.jpg")
    white_bg = Image.new('RGB', (2550, 3300), (255, 255, 255))  # Adjust size as needed
    white_bg.save(plank_image_name)
    split_images.append(plank_image_name)
    
    for idx, file in enumerate(image_files):
        img_path = os.path.join(image_directory, file)
        img = Image.open(img_path)
        
        if img.mode != 'RGBA':
            img = img.convert('RGBA')
        
        white_bg = Image.new('RGBA', img.size, (255, 255, 255, 255))
        composite = Image.alpha_composite(white_bg, img).convert('RGB')
        
        split_point = img.width // 2
        
        left_half = composite.crop((0, 0, split_point, img.height))
        left_half_name = os.path.join(intermediate_output_directory, f"split_{idx * 2 + 1}.jpg")
        left_half.save(left_half_name)
        split_images.append(left_half_name)
        
        right_half = composite.crop((split_point, 0, img.width, img.height))
        right_half_name = os.path.join(intermediate_output_directory, f"split_{idx * 2 + 2}.jpg")
        right_half.save(right_half_name)
        split_images.append(right_half_name)
    
    return split_images

def resize_image_with_aspect_ratio(image, target_width, target_height):
    aspect_ratio = image.width / image.height
    if aspect_ratio > 1:
        new_width = target_width
        new_height = int(target_width / aspect_ratio)
    else:
        new_height = target_height
        new_width = int(target_height * aspect_ratio)
    
    resized_img = image.resize((new_width, new_height), Image.LANCZOS)
    final_img = Image.new("RGB", (target_width, target_height), (255, 255, 255))
    offset_x = (target_width - new_width) // 2
    offset_y = (target_height - new_height) // 2
    final_img.paste(resized_img, (offset_x, offset_y))
    
    return final_img

def create_grids(total_images, images_per_layout=20):
    grids = []
    num_layouts = math.ceil(total_images / images_per_layout)
    
    for layout_num in range(num_layouts):
        base_idx = layout_num * images_per_layout
        
        grid1 = [base_idx + idx for idx in [1, 2, 5, 6, 9, 10, 13, 14, 17, 18] if base_idx + idx < total_images]
        grid2 = [base_idx + idx for idx in [3, 0, 7, 4, 11, 8, 15, 12, 19, 16] if base_idx + idx < total_images]
        
        if grid1:
            grids.append(grid1)
        if grid2:
            grids.append(grid2)
    
    return grids

def draw_crop_marks(draw, x, y, img_width, img_height):
    crop_mark_length = 15
    crop_mark_thickness = 2
    draw.line([(x - crop_mark_length, y), (x, y)], fill="black", width=crop_mark_thickness)
    draw.line([(x, y - crop_mark_length), (x, y)], fill="black", width=crop_mark_thickness)
    draw.line([(x + img_width + crop_mark_length, y), (x + img_width, y)], fill="black", width=crop_mark_thickness)
    draw.line([(x + img_width, y - crop_mark_length), (x + img_width, y)], fill="black", width=crop_mark_thickness)
    draw.line([(x - crop_mark_length, y + img_height), (x, y + img_height)], fill="black", width=crop_mark_thickness)
    draw.line([(x, y + img_height), (x, y + img_height + crop_mark_length)], fill="black", width=crop_mark_thickness)
    draw.line([(x + img_width + crop_mark_length, y + img_height), (x + img_width, y + img_height)], fill="black", width=crop_mark_thickness)
    draw.line([(x + img_width, y + img_height), (x + img_width, y + img_height + crop_mark_length)], fill="black", width=crop_mark_thickness)

def generate_layout(images, grid, output_file, paper_width=2550, paper_height=3300):
    top_bottom_margin = 20
    side_padding = 50
    
    usable_width = paper_width - 2 * side_padding
    usable_height = paper_height - 2 * top_bottom_margin
    
    image_width = usable_width // 2
    image_height = usable_height // 5
    
    canvas = Image.new('RGB', (paper_width, paper_height), (255, 255, 255))
    draw = ImageDraw.Draw(canvas)
    
    for idx, img_pos in enumerate(grid):
        if img_pos >= len(images):
            continue
        
        row = idx // 2
        col = idx % 2
        
        x = side_padding + col * image_width
        y = top_bottom_margin + row * image_height
        
        img = images[img_pos]
        resized_img = resize_image_with_aspect_ratio(img, image_width, image_height)
        canvas.paste(resized_img, (x, y))
        draw_crop_marks(draw, x, y, resized_img.width, resized_img.height)
    
    canvas.save(output_file)

def combine_to_tabloid(output_directory, tabloid_output_directory):
    """
    Combine letter-sized pages into tabloid-sized pages following the specified sequence:
    - Tabloid1: letter1 (left), letter3 (right)
    - Tabloid2: letter4 (left), letter2 (right)
    - Tabloid3: letter5 (left), letter7 (right)
    - Tabloid4: letter8 (left), letter6 (right)
    """
    import os
    from PIL import Image

    def natural_sort_key(s):
        """Helper function to sort filenames naturally."""
        import re
        return [int(text) if text.isdigit() else text.lower() for text in re.split('(\d+)', s)]

    os.makedirs(tabloid_output_directory, exist_ok=True)

    # Retrieve and sort layouts in natural order
    layouts = sorted([f for f in os.listdir(output_directory) if f.endswith('.jpg')], key=natural_sort_key)

    # Separate into odd and even indexed pages
    odd_pages = layouts[::2]  # e.g., layout1, layout3, layout5, ...
    even_pages = layouts[1::2]  # e.g., layout2, layout4, layout6, ...
    #even_pages.reverse()  # Reverse even pages for correct pairing

    # Construct tabloid pairs
    # Construct tabloid pairs
    tabloid_pairs = []
    odd_index = 0
    even_index = 0

    while odd_index < len(odd_pages) or even_index < len(even_pages):
        print(f"Remaining odd_pages: {odd_pages[odd_index:]}")
        print(f"Remaining even_pages: {even_pages[even_index:]}")

        if odd_index + 1 < len(odd_pages):  # Check for at least two odd pages
            tabloid_pairs.append((odd_pages[odd_index], odd_pages[odd_index + 1]))
            print(f"Added pair: {odd_pages[odd_index]}, {odd_pages[odd_index + 1]}")
            odd_index += 2
            print(f"Odd index: {odd_index}")
        if even_index + 1 < len(even_pages):  # Check for at least two even pages
            tabloid_pairs.append((even_pages[even_index + 1], even_pages[even_index]))
            print(f"Added pair: {even_pages[even_index + 1]}, {even_pages[even_index]}")
            even_index += 2
            print(f"Even index: {even_index}")
        if odd_index + 1 >= len(odd_pages) and even_index + 1 >= len(even_pages):
            print("No more pairs can be added. Exiting loop.")
            break
        

            
    print(f"Tabloid pairs finished")
    # Debugging: Print pairs
    for i, pair in enumerate(tabloid_pairs, start=1):
        print(f"Tabloid {i}: {pair}")

    tabloid_files = []
    # Create tabloid pages
    for index, pair in enumerate(tabloid_pairs):
        left_file, right_file = pair
        left_page = Image.open(os.path.join(output_directory, left_file))
        right_page = Image.open(os.path.join(output_directory, right_file))

        # Create a horizontal tabloid-sized canvas
        tabloid_canvas = Image.new('RGB', (left_page.width * 2, left_page.height), (255, 255, 255))
        tabloid_canvas.paste(left_page, (0, 0))
        tabloid_canvas.paste(right_page, (left_page.width, 0))

        # Save tabloid output
        tabloid_output_file = os.path.join(tabloid_output_directory, f'tabloid_{index + 1}.jpg')
        tabloid_canvas.save(tabloid_output_file)
        print(f"Created tabloid layout: {tabloid_output_file}")
        tabloid_files.append(tabloid_output_file)
    # Combine all tabloid images into a single PDF
    tabloid_images = [Image.open(file) for file in sorted(tabloid_files, key=natural_sort_key)]
    pdf_output_file = os.path.join(tabloid_output_directory, "combined_tabloid.pdf")
    tabloid_images[0].save(pdf_output_file, save_all=True, append_images=tabloid_images[1:], resolution=100.0, quality=95)
    print(f"Created PDF: {pdf_output_file}")




def process_images(image_directory, intermediate_output_directory, final_output_directory, tabloid_output_directory, max_images=None):
    os.makedirs(final_output_directory, exist_ok=True)
    
    split_images = split_and_save_images(image_directory, intermediate_output_directory)
    if max_images is not None:
        split_images = split_images[:max_images]
    
    images = [Image.open(file) for file in split_images]
    grids = create_grids(len(images))
    
    for i, grid in enumerate(grids):
        output_file = os.path.join(final_output_directory, f'layout_{i + 1}.jpg')
        generate_layout(images, grid, output_file)
        print(f"Generated layout {i + 1}")
    
    combine_to_tabloid(final_output_directory, tabloid_output_directory)



# Example usage
if __name__ == "__main__":
    image_directory = '/Volumes/LeileiSSD/PlantMan/Assets/EN 2.6'
    intermediate_output_directory = '/Volumes/LeileiSSD/PlantMan/Distributes/EN2.6_moreGAP/intermediate'
    final_output_directory = '/Volumes/LeileiSSD/PlantMan/Distributes/EN2.6_moreGAP/final'
    tabloid_output_directory = '/Volumes/LeileiSSD/PlantMan/Distributes/EN2.6_moreGAP/tabloid'
    
    process_images(image_directory, intermediate_output_directory, final_output_directory, tabloid_output_directory)
