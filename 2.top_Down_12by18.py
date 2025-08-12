import os
import math
import re
from PIL import Image, ImageDraw

# ---------------------------------------------
# CONFIG
# ---------------------------------------------

# New paper size: 18"x12" at 300 DPI (landscape)
PAPER_WIDTH = 5400  # 18" * 300 DPI
PAPER_HEIGHT = 3600  # 12" * 300 DPI

# Original card layout dimensions (unchanged)
CARD_LAYOUT_WIDTH = 5100  # 17" wide at 300 DPI
CARD_LAYOUT_HEIGHT = 3300  # 11" tall at 300 DPI

ROWS = 5
COLS = 4
SLOTS_PER_SHEET = ROWS * COLS  # 20

PADDING = 20
H_GAP = 35  # gap (px) between columns
V_GAP = 35   # gap (px) between rows

CROP_MARK_LENGTH = 40
BLEED_MARK_LENGTH = 10
CROP_MARK_DRAW = 15 #how long the crop mark offset
CROP_MARK_THICKNESS = 3
BLEED_MARK_THICKNESS = 5

IMAGE_DIR = '/Volumes/LeileiSSD/PlantMan/Distributes/EN5.23/split'
OUTPUT_DIR = '/Volumes/LeileiSSD/PlantMan/Distributes/EN5.23/layout'

# ---------------------------------------------
# HELPER FUNCTIONS
# ---------------------------------------------

def numeric_sort_key(filename):
    """Sort so that '2' < '10' in numeric sense."""
    return [
        int(s) if s.isdigit() else s.lower()
        for s in re.split(r'(\d+)', filename)
    ]

def resize_keep_aspect(image, max_w, max_h):
    """Resize to fit within (max_w × max_h), preserving aspect ratio."""
    w, h = image.size
    ratio = w / float(h)
    if ratio > 1:
        # wide
        new_w = min(w, max_w)
        new_h = int(new_w / ratio)
        if new_h > max_h:
            new_h = max_h
            new_w = int(new_h * ratio)
    else:
        # tall or square
        new_h = min(h, max_h)
        new_w = int(new_h * ratio)
        if new_w > max_w:
            new_w = max_w
            new_h = int(new_w / ratio)
    return image.resize((new_w, new_h), Image.Resampling.LANCZOS)

def draw_crop_marks(draw, x, y, w, h,color="black"):
    """Draw corner crop marks around (x,y,w,h)."""
    # top-left
    draw.line([(x - CROP_MARK_LENGTH, y), (x-CROP_MARK_DRAW, y)], fill=color, width=CROP_MARK_THICKNESS)
    draw.line([(x, y - CROP_MARK_LENGTH), (x, y-CROP_MARK_DRAW)], fill=color, width=CROP_MARK_THICKNESS)
    # top-right
    draw.line([(x + w, y - CROP_MARK_LENGTH), (x + w, y-CROP_MARK_DRAW)], fill=color, width=CROP_MARK_THICKNESS)
    draw.line([(x + w+CROP_MARK_DRAW, y), (x + w + CROP_MARK_LENGTH, y)], fill=color, width=CROP_MARK_THICKNESS)
    # bottom-left
    draw.line([(x - CROP_MARK_LENGTH, y + h), (x-CROP_MARK_DRAW, y + h)], fill=color, width=CROP_MARK_THICKNESS)
    draw.line([(x, y + h+CROP_MARK_DRAW), (x, y + h + CROP_MARK_LENGTH)], fill=color, width=CROP_MARK_THICKNESS)
    # bottom-right
    draw.line([(x + w+CROP_MARK_DRAW, y + h), (x + w + CROP_MARK_LENGTH, y + h)], fill=color, width=CROP_MARK_THICKNESS)
    draw.line([(x + w, y + h+CROP_MARK_DRAW), (x + w, y + h + CROP_MARK_LENGTH)], fill=color, width=CROP_MARK_THICKNESS)
    """draw bleed mark"""
    
def draw_bleed_marks(draw, x, y, w, h,color="black"):
    """Draw corner bleed marks around (x,y,w,h)."""
    # top-left
    draw.line([(x - CROP_MARK_LENGTH, y), (x, y)], fill=color, width=BLEED_MARK_THICKNESS)
    draw.line([(x, y - CROP_MARK_LENGTH), (x, y)], fill=color, width=BLEED_MARK_THICKNESS)
    # top-right
    draw.line([(x + w, y - CROP_MARK_LENGTH), (x + w, y)], fill=color, width=BLEED_MARK_THICKNESS)
    draw.line([(x + w, y), (x + w + CROP_MARK_LENGTH, y)], fill=color, width=BLEED_MARK_THICKNESS)
    # bottom-left
    draw.line([(x - CROP_MARK_LENGTH, y + h), (x, y + h)], fill=color, width=BLEED_MARK_THICKNESS)
    draw.line([(x, y + h), (x, y + h + CROP_MARK_LENGTH)], fill=color, width=BLEED_MARK_THICKNESS)
    # bottom-right
    draw.line([(x + w, y + h), (x + w + CROP_MARK_LENGTH, y + h)], fill=color, width=BLEED_MARK_THICKNESS)
    draw.line([(x + w, y + h), (x + w, y + h + CROP_MARK_LENGTH)], fill=color, width=BLEED_MARK_THICKNESS)

def center_on_paper(card_sheet):
    """Center the card layout on an 18x12 paper (landscape)"""
    paper_img = Image.new("RGB", (PAPER_WIDTH, PAPER_HEIGHT), "white")
    x_offset = (PAPER_WIDTH - CARD_LAYOUT_WIDTH) // 2
    y_offset = (PAPER_HEIGHT - CARD_LAYOUT_HEIGHT) // 2
    paper_img.paste(card_sheet, (x_offset, y_offset))
    return paper_img
    
# ---------------------------------------------
# MODIFIED VERSION - SAME IMAGE ON ALL SLOTS PER SIDE
# ---------------------------------------------
def same_image_per_side():
    """
    Fill all front slots with same image, all back slots with same image.
    First image goes on all front slots of first sheet,
    second image goes on all back slots of first sheet,
    third image goes on all front slots of second sheet, etc.
    """
    # 1) Gather & sort
    all_files = [
        f for f in os.listdir(IMAGE_DIR)
        if f.lower().endswith(('.jpg','.jpeg','.png')) and not f.startswith('.')
    ]
    all_files.sort(key=numeric_sort_key)
    sorted_paths = [os.path.join(IMAGE_DIR, f) for f in all_files]
    total_images = len(sorted_paths)
    if total_images == 0:
        print("No images found in:", IMAGE_DIR)
        return
    
    # Each sheet uses 2 images (one for front, one for back)
    total_sheets = math.ceil(total_images / 2)
    print(f"Found {total_images} images => {total_sheets} sheets needed.")

    # Create front/back canvases (using original card layout size)
    fronts = []
    backs  = []
    draw_fronts = []
    draw_backs  = []
    for i in range(total_sheets):
        f_img = Image.new("RGB", (CARD_LAYOUT_WIDTH, CARD_LAYOUT_HEIGHT), "white")
        b_img = Image.new("RGB", (CARD_LAYOUT_WIDTH, CARD_LAYOUT_HEIGHT), "white")
        fronts.append(f_img)
        backs.append(b_img)
        draw_fronts.append(ImageDraw.Draw(f_img))
        draw_backs.append(ImageDraw.Draw(b_img))
    
    # 2) Cell geometry with horizontal/vertical gap
    usable_w = CARD_LAYOUT_WIDTH  - 2*PADDING
    usable_h = CARD_LAYOUT_HEIGHT - 2*PADDING
    
    cell_w = usable_w  // COLS
    cell_h = usable_h // ROWS
    
    idx = 0  # pointer into sorted_paths
    
    # 3) For each sheet, place one image on all front slots, next image on all back slots
    for i in range(total_sheets):
        # FRONT image (same on all slots)
        if idx < total_images:
            try:
                with Image.open(sorted_paths[idx]) as imf:
                    imf = resize_keep_aspect(imf, cell_w, cell_h)
                    for s in range(SLOTS_PER_SHEET):
                        row = s // COLS
                        col = s % COLS
                        x = PADDING + col * cell_w
                        y = PADDING + row * cell_h
                        gap_w = cell_w - imf.width
                        new_x = int(x + gap_w / 2)
                        fronts[i].paste(imf, (new_x, y))
                        draw_crop_marks(draw_fronts[i], x + H_GAP, y + V_GAP, cell_w - H_GAP*2, cell_h - V_GAP*2)
                        draw_bleed_marks(draw_fronts[i], new_x, y, imf.width, imf.height)
            except Exception as e:
                print(f"Error front {idx+1}: {e}")
        idx += 1
        
        # BACK image (same on all slots, mirrored columns)
        if idx < total_images:
            try:
                with Image.open(sorted_paths[idx]) as imb:
                    imb = resize_keep_aspect(imb, cell_w, cell_h)
                    for s in range(SLOTS_PER_SHEET):
                        row = s // COLS
                        col = (COLS - 1) - (s % COLS)  # mirrored columns
                        x = PADDING + col * cell_w
                        y = PADDING + row * cell_h
                        gap_w = cell_w - imb.width
                        new_x = int(x + gap_w / 2)
                        backs[i].paste(imb, (new_x, y))
                        draw_crop_marks(draw_backs[i], x + H_GAP, y + V_GAP, cell_w - H_GAP*2, cell_h - V_GAP*2)
                        draw_bleed_marks(draw_backs[i], new_x, y, imb.width, imb.height)
            except Exception as e:
                print(f"Error back {idx+1}: {e}")
        idx += 1
    
    # 4) Save results - now centered on 18x12 paper (landscape)
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    for i in range(total_sheets):
        # Center the card layout on the paper
        front_centered = center_on_paper(fronts[i])
        back_centered = center_on_paper(backs[i])
        
        front_path = os.path.join(OUTPUT_DIR, f"sheet_{i+1:02d}_A.jpg")
        back_path  = os.path.join(OUTPUT_DIR, f"sheet_{i+1:02d}_B.jpg")
        front_centered.save(front_path, "JPEG", quality=90)
        back_centered.save(back_path,   "JPEG", quality=90)
        print(f"Saved sheet {i+1:02d}: {front_path}, {back_path}")

# ---------------------------------------------
# RUN
# ---------------------------------------------
if __name__ == "__main__":
    same_image_per_side()