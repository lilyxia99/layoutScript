import os
from PyPDF2 import PdfReader, PdfWriter
from copy import deepcopy

def split_pdf_into_8_parts(input_pdf_path, output_dir):
    os.makedirs(output_dir, exist_ok=True)
    reader = PdfReader(input_pdf_path)

    for page_num, page in enumerate(reader.pages):
        width = float(page.mediabox.width)
        height = float(page.mediabox.height)

        col_width = width / 4
        row_height = height / 2

        for row in range(2):
            for col in range(4):
                left = col * col_width #x
                bottom = height - (row + 1) * row_height # y
                right = (col + 1) * col_width
                top = height - row * row_height

                new_page = deepcopy(page)
                # Set visible area
                new_page.mediabox.lower_left = (left, bottom)
                new_page.mediabox.upper_right = (right, top)
                new_page.cropbox.lower_left = (left, bottom)
                new_page.cropbox.upper_right = (right, top)

                writer = PdfWriter()
                writer.add_page(new_page)

                part_filename = f"page_{page_num + 1}_part_{row * 4 + col + 1}.pdf"
                part_path = os.path.join(output_dir, part_filename)
                with open(part_path, "wb") as f:
                    writer.write(f)

    print(f"PDF split into 8 parts per page and saved in '{output_dir}'.")


# Example usage:
sample_pdf_path = '/Volumes/LeileiSSD/iscosaMagazine/knotty magic/assets/Front-Eng2022.03.2.pdf'  # Replace with your actual PDF path
output_directory = '/Volumes/LeileiSSD/iscosaMagazine/knotty magic/distribute/pythonDivide/front'
split_pdf_into_8_parts(sample_pdf_path, output_directory)
