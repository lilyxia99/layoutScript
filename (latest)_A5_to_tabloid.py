import os
import math
import re
from PIL import Image, ImageDraw
import pdf2image

# ---------------------------------------------
# CONFIG
# ---------------------------------------------
PAGE_WIDTH  = 5100  # 17" wide at 300 DPI
PAGE_HEIGHT = 3300  # 11" tall at 300 DPI

ROWS = 2  # 2 rows
COLS = 2  # 2 columns
SLOTS_PER_SHEET = ROWS * COLS  # 4 slots per sheet

PADDING = 100  # Space around the images
H_GAP = 50  # Gap between columns
V_GAP = 50  # Gap between rows

CROP_MARK_LENGTH = 20
CROP_MARK_THICKNESS = 3

OUTPUT_DIR = '/Volumes/LeileiSSD/iscosaMagazine/SignLanguage/Distributes/手语漫画/英文/python 0225 new'

# ---------------------------------------------
# HELPER FUNCTIONS
# ---------------------------------------------
def numeric_sort_key(filename):
    return [int(s) if s.isdigit() else s.lower() for s in re.split(r'(\d+)', filename)]

def resize_keep_aspect(image, max_w, max_h):
    image = image.rotate(-90, expand=True)  # Rotate A5 to lay horizontally
    w, h = image.size
    ratio = w / float(h)
    if ratio > 1:
        new_w = min(w, max_w)
        new_h = int(new_w / ratio)
        if new_h > max_h:
            new_h = max_h
            new_w = int(new_h * ratio)
    else:
        new_h = min(h, max_h)
        new_w = int(new_h * ratio)
        if new_w > max_w:
            new_w = max_w
            new_h = int(new_w / ratio)
    return image.resize((new_w, new_h), Image.ANTIALIAS)

def draw_crop_marks(draw, x, y, w, h):
    draw.line([(x - CROP_MARK_LENGTH, y), (x, y)], fill="black", width=CROP_MARK_THICKNESS)
    draw.line([(x, y - CROP_MARK_LENGTH), (x, y)], fill="black", width=CROP_MARK_THICKNESS)
    draw.line([(x + w, y - CROP_MARK_LENGTH), (x + w, y)], fill="black", width=CROP_MARK_THICKNESS)
    draw.line([(x + w, y), (x + w + CROP_MARK_LENGTH, y)], fill="black", width=CROP_MARK_THICKNESS)
    draw.line([(x - CROP_MARK_LENGTH, y + h), (x, y + h)], fill="black", width=CROP_MARK_THICKNESS)
    draw.line([(x, y + h), (x, y + h + CROP_MARK_LENGTH)], fill="black", width=CROP_MARK_THICKNESS)
    draw.line([(x + w, y + h), (x + w + CROP_MARK_LENGTH, y + h)], fill="black", width=CROP_MARK_THICKNESS)
    draw.line([(x + w, y + h), (x + w, y + h + CROP_MARK_LENGTH)], fill="black", width=CROP_MARK_THICKNESS)

# ---------------------------------------------
# PDF IMAGE EXTRACTION
# ---------------------------------------------
def extract_images_from_pdf(pdf_path):
    return pdf2image.convert_from_path(pdf_path, dpi=300)

# ---------------------------------------------
# "VERTICAL STACKING" + LONG EDGE FLIPPED BACK
# ---------------------------------------------
def vertical_stacking_double_sided_long_edge(pdf_path):
    images = extract_images_from_pdf(pdf_path)
    total_images = len(images)
    
    if total_images == 0:
        print("No images found in PDF")
        return 

    images_per_sheet = SLOTS_PER_SHEET * 2
    total_sheets = math.ceil(total_images / images_per_sheet)
    print(f"Found {total_images} images => {total_sheets} sheets needed.")

    fronts = []
    backs  = []
    draw_fronts = []
    draw_backs  = []
    for i in range(total_sheets):
        f_img = Image.new("RGB", (PAGE_WIDTH, PAGE_HEIGHT), "white")
        b_img = Image.new("RGB", (PAGE_WIDTH, PAGE_HEIGHT), "white")
        fronts.append(f_img)
        backs.append(b_img)
        draw_fronts.append(ImageDraw.Draw(f_img))
        draw_backs.append(ImageDraw.Draw(b_img))

    usable_w = PAGE_WIDTH  - 2*PADDING
    usable_h = PAGE_HEIGHT - 2*PADDING
    cell_w = (usable_w - (COLS - 1)*H_GAP) // COLS
    cell_h = (usable_h - (ROWS - 1)*V_GAP) // ROWS

    idx = 0
    for s in range(SLOTS_PER_SHEET):
        row_f = s // COLS
        col_f = s % COLS
        row_b = (ROWS - 1) - row_f  # Flip vertically
        col_b = col_f  # Keep same column

        for i in range(total_sheets):
            if idx >= total_images:
                break

            front_idx = idx
            back_idx  = idx + 1

            if front_idx < total_images:
                imf = resize_keep_aspect(images[front_idx], cell_w, cell_h)
                x_f = PADDING + col_f*(cell_w + H_GAP)
                y_f = PADDING + row_f*(cell_h + V_GAP)
                fronts[i].paste(imf, (x_f, y_f))
                draw_crop_marks(draw_fronts[i], x_f, y_f, imf.width, imf.height)

            if back_idx < total_images:
                imb = resize_keep_aspect(images[back_idx], cell_w, cell_h)
                x_b = PADDING + col_b*(cell_w + H_GAP)
                y_b = PADDING + row_b*(cell_h + V_GAP)
                backs[i].paste(imb, (x_b, y_b))
                draw_crop_marks(draw_backs[i], x_b, y_b, imb.width, imb.height)
            
            idx += 2
            if idx >= total_images:
                break

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    for i in range(total_sheets):
        front_path = os.path.join(OUTPUT_DIR, f"sheet_{i+1:02d}_A.jpg")
        back_path  = os.path.join(OUTPUT_DIR, f"sheet_{i+1:02d}_B.jpg")
        fronts[i].save(front_path, "JPEG", quality=90)
        backs[i].save(back_path, "JPEG", quality=90)
        print(f"Saved sheet {i+1:02d}: {front_path}, {back_path}")

if __name__ == "__main__":
    pdf_path = '/Volumes/LeileiSSD/iscosaMagazine/SignLanguage/Distributes/手语漫画/英文/Full- Eng SignLanguage Comic 0225.pdf'  # Replace with actual PDF path
    vertical_stacking_double_sided_long_edge(pdf_path)
