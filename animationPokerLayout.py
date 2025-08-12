import os
import re
import math
import argparse
from PIL import Image, ImageDraw
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import landscape
TABLOID = (792, 1224)  # 11 x 17 inches in points


def natural_sort_key(s):
    return [int(text) if text.isdigit() else text.lower()
            for text in re.split('([0-9]+)', s)]

def create_output_dirs(input_dir):
    parent = os.path.dirname(input_dir)
    image_output = os.path.join(parent, "output_images")
    pdf_output = os.path.join(parent, "output_pdf")
    os.makedirs(image_output, exist_ok=True)
    os.makedirs(pdf_output, exist_ok=True)
    return image_output, pdf_output

def get_valid_png_files(directory):
    files = [
        f for f in os.listdir(directory)
        if f.lower().endswith('.png') and not f.startswith('.') and not f.startswith('._')
    ]
    return sorted(files, key=natural_sort_key)

def add_crop_marks(draw, width, height, mark_len=20, offset=5):
    for x in [0, width]:
        for y in [0, height]:
            x1 = x - offset if x == width else x + offset
            y1 = y - offset if y == height else y + offset
            draw.line([(x, y1), (x, y + (-mark_len if y == height else mark_len))], fill="black")
            draw.line([(x1, y), (x + (-mark_len if x == width else mark_len), y)], fill="black")

def generate_layout_pages(files, input_dir, output_dir, columns=6, rows=3, dpi=300):
    page_width_in = 17
    page_height_in = 11
    page_width_px = int(page_width_in * dpi)
    page_height_px = int(page_height_in * dpi)
    per_page = columns * rows
    pages = math.ceil(len(files) / per_page)
    output_files = []

    for page_num in range(pages):
        img = Image.new("RGB", (page_width_px, page_height_px), "white")
        draw = ImageDraw.Draw(img)
        add_crop_marks(draw, page_width_px, page_height_px)

        for i in range(per_page):
            idx = page_num * per_page + i
            if idx >= len(files):
                break
            file_path = os.path.join(input_dir, files[idx])
            thumb = Image.open(file_path)
            if thumb.mode in ("RGBA", "LA"):
                bg = Image.new("RGB", thumb.size, "white")
                bg.paste(thumb, mask=thumb.split()[-1])  # Use alpha as mask
                thumb = bg
            else:
                thumb = thumb.convert("RGB")

            cell_width = page_width_px // columns
            cell_height = page_height_px // rows
            thumb = thumb.resize((cell_width, cell_height), Image.Resampling.LANCZOS)
            x = (i % columns) * cell_width
            y = (i // columns) * cell_height
            img.paste(thumb, (x, y))
            draw_image_crop_marks(draw, x, y, cell_width, cell_height)


        out_file = os.path.join(output_dir, f"page_{page_num+1:03d}.png")
        img.save(out_file, dpi=(dpi, dpi))
        output_files.append(out_file)

    return output_files

def compile_pdf(image_files, output_pdf_path):
    c = canvas.Canvas(output_pdf_path, pagesize=landscape(TABLOID))
    for img_path in image_files:
        c.drawImage(img_path, 0, 0, width=17 * 72, height=11 * 72)
        c.showPage()
    c.save()

def process_images_to_pdf(input_dir):
    if not os.path.isdir(input_dir):
        raise ValueError("Invalid input directory")
    image_out_dir, pdf_out_dir = create_output_dirs(input_dir)
    files = get_valid_png_files(input_dir)
    if not files:
        raise ValueError("No valid PNG files found")

    print("Generating layout images...")
    layout_pages = generate_layout_pages(files, input_dir, image_out_dir)
    pdf_path = os.path.join(pdf_out_dir, "compiled_output.pdf")
    print(f"Compiling {len(layout_pages)} pages into PDF...")
    compile_pdf(layout_pages, pdf_path)
    print(f"Done! PDF saved at: {pdf_path}")
    
def draw_image_crop_marks(draw, x, y, width, height, mark_len=20, mark_offset=2):
    # Top-left
    draw.line([(x - mark_offset, y), (x - mark_offset + mark_len, y)], fill="black")
    draw.line([(x, y - mark_offset), (x, y - mark_offset + mark_len)], fill="black")

    # Top-right
    draw.line([(x + width + mark_offset, y), (x + width + mark_offset - mark_len, y)], fill="black")
    draw.line([(x + width, y - mark_offset), (x + width, y - mark_offset + mark_len)], fill="black")

    # Bottom-left
    draw.line([(x - mark_offset, y + height), (x - mark_offset + mark_len, y + height)], fill="black")
    draw.line([(x, y + height + mark_offset), (x, y + height + mark_offset - mark_len)], fill="black")

    # Bottom-right
    draw.line([(x + width + mark_offset, y + height), (x + width + mark_offset - mark_len, y + height)], fill="black")
    draw.line([(x + width, y + height + mark_offset), (x + width, y + height + mark_offset - mark_len)], fill="black")

def main():
    # 🔧 Set your input directory here
    input_dir = "/Volumes/LeileiSSD/AnimatedPoker/Assets/testingImageCards/handDrawn/png"

    try:
        process_images_to_pdf(input_dir)
    except Exception as e:
        print(f"Error: {e}")



if __name__ == "__main__":
    main()
