import os
import math
import re
from PIL import Image, ImageDraw

# ---------------------------------------------
# CONFIG
# ---------------------------------------------

PAGE_WIDTH  = 5100  # 17" wide at 300 DPI
PAGE_HEIGHT = 3300  # 11" tall at 300 DPI

ROWS = 5
COLS = 4
SLOTS_PER_SHEET = ROWS * COLS  # 20

# Each slot = front/back => 2 images => 40 images per physical sheet
PADDING = 20

# NEW: horizontal & vertical gap between images
H_GAP = 35  # gap (px) between columns
V_GAP = 35   # gap (px) between rows (set >0 if you want a vertical gap too)

CROP_MARK_LENGTH = 40
BLEED_MARK_LENGTH = 10
CROP_MARK_DRAW = 15 #how long the crop mark offset
CROP_MARK_THICKNESS = 3
BLEED_MARK_THICKNESS = 5

IMAGE_DIR = '/Volumes/LeileiSSD/PlantMan/Distributes/EN 4.29/split'
OUTPUT_DIR = '/Volumes/LeileiSSD/PlantMan/Distributes/EN 4.29/tabloid'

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
    
# ---------------------------------------------
# "VERTICAL STACKING" + MIRRORED BACK
# ---------------------------------------------
def vertical_stacking_double_sided_flipped():
    """
    Fill each slot s=0..19 across all sheets, placing two images (front/back)
    in ascending order, with horizontally flipped columns for the backside.
    Now with horizontal (and optional vertical) gap between cells.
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
    
    # Each sheet => 20 slots * 2 images/slot = 40 images
    images_per_sheet = SLOTS_PER_SHEET * 2
    total_sheets = math.ceil(total_images / images_per_sheet)
    print(f"Found {total_images} images => {total_sheets} sheets needed.")

    # Create front/back canvases
    fronts = []
    backs  = []
    draw_fronts = []
    draw_backs  = []
    for i in range(total_sheets):
        f_img = Image.new("RGB", (PAGE_WIDTH, PAGE_HEIGHT), "white")##should be white, the background
        b_img = Image.new("RGB", (PAGE_WIDTH, PAGE_HEIGHT), "white")
        fronts.append(f_img)
        backs.append(b_img)
        draw_fronts.append(ImageDraw.Draw(f_img))
        draw_backs.append(ImageDraw.Draw(b_img))
    
    # 2) Cell geometry with horizontal/vertical gap
    usable_w = PAGE_WIDTH  - 2*PADDING
    usable_h = PAGE_HEIGHT - 2*PADDING
    
    # Subtract total gap space from usable space
    #   horizontally => (COLS - 1)*H_GAP
    #   vertically   => (ROWS - 1)*V_GAP
    cell_w = usable_w  // COLS
    cell_h = usable_h // ROWS
    #crop_cell_w = (usable_w - (COLS - 1)*H_GAP) // COLS
    #crop_cell_h = (usable_h - (ROWS - 1)*V_GAP) // ROWS
    
    
    idx = 0  # pointer into sorted_paths
    
    # 3) For each slot s=0..19, place images in ascending order across sheets
    for s in range(SLOTS_PER_SHEET):  # 20
        row_f = s // COLS
        col_f = s % COLS
        #print(f"row_f is{row_f},col_f is{col_f}")
        # mirrored on the back
        col_b = (COLS - 1) - col_f
        row_b = row_f
        #print(f"row_b is{row_b},col_b is{col_b}")
        
        for i in range(total_sheets):
            if idx >= total_images:
                break
            
            front_idx = idx
            back_idx  = idx + 1
            
            # FRONT image
            if front_idx < total_images:
                try:
                    with Image.open(sorted_paths[front_idx]) as imf:
                        imf = resize_keep_aspect(imf, cell_w, cell_h)
                        #print("col_f",col_f,"row_f",row_f)
                        x_f = PADDING +col_f*cell_w
                        y_f =  PADDING +row_f*cell_h
                        gap_w_f = cell_w-imf.width
                        new_x_f = int(x_f+gap_w_f/2)
                        #crop_x_f = PADDING + col_f*(crop_cell_w + H_GAP)
                        #crop_y_f = PADDING + row_f*(crop_cell_h + V_GAP)
                        fronts[i].paste(imf, (new_x_f, y_f))
                        draw_crop_marks(draw_fronts[i], x_f+H_GAP, y_f+V_GAP, cell_w-H_GAP*2, cell_h-V_GAP*2)
                        draw_bleed_marks(draw_fronts[i],new_x_f,y_f,imf.width,imf.height)
                except Exception as e:
                    print(f"Error front {front_idx+1}: {e}")
            
            # BACK image
            if back_idx < total_images:
                try:
                    with Image.open(sorted_paths[back_idx]) as imb:
                        imb = resize_keep_aspect(imb, cell_w, cell_h)
                        x_b = PADDING +col_b*cell_w
                        y_b =  PADDING +row_b*cell_h
                        gap_w_b = cell_w-imb.width
                        new_x_b= int(x_b+gap_w_b/2)
                        #crop_x_b = PADDING + col_b*(crop_cell_w + H_GAP)
                        #crop_y_b = PADDING + row_b*(crop_cell_h + V_GAP)
                        backs[i].paste(imb, (new_x_b, y_b))
                        draw_crop_marks(draw_backs[i], x_b+H_GAP, y_b+V_GAP, cell_w-H_GAP*2, cell_h-V_GAP*2)
                        # draw bleed line
                        draw_bleed_marks(draw_backs[i],new_x_b,y_b,imb.width,cell_h)
                except Exception as e:
                    print(f"Error back {back_idx+1}: {e}")
            
            idx += 2  # we used 2 images
            if idx >= total_images:
                break
    
    # 4) Save results
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    for i in range(total_sheets):
        front_path = os.path.join(OUTPUT_DIR, f"sheet_{i+1:02d}_A.jpg")
        back_path  = os.path.join(OUTPUT_DIR, f"sheet_{i+1:02d}_B.jpg")
        fronts[i].save(front_path, "JPEG", quality=90)
        backs[i].save(back_path,   "JPEG", quality=90)
        print(f"Saved sheet {i+1:02d}: {front_path}, {back_path}")
    
# testing out single page 
#    front_path = os.path.join(OUTPUT_DIR, f"sheet__A.jpg")
#    back_path  = os.path.join(OUTPUT_DIR, f"sheet__B.jpg")
#    fronts[0].save(front_path, "JPEG", quality=90, dpi=(300, 300))
#    backs[0].save(back_path,   "JPEG", quality=90, dpi=(300, 300))
#    print(f"Saved sheet test: {front_path}, {back_path}")
    


# ---------------------------------------------
# RUN
# ---------------------------------------------
if __name__ == "__main__":
    vertical_stacking_double_sided_flipped()
