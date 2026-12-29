import os
from PIL import Image
from fpdf import FPDF

def ensure_extension(filename, default_ext):
    if not os.path.splitext(filename)[1]:
        filename += default_ext
    return filename

def create_cover_image(in_image=None, out_image="cover.png", enc_priv_data=None):
    out_image = ensure_extension(out_image, ".png")
    width, height = 500, 500
    color = (255, 255, 255) # White

    if in_image and os.path.isfile(in_image):
        try:
            img = Image.open(in_image)
            img.save(out_image)
            print(f"[OK] Image copied to {out_image}")
        except Exception as e:
             print(f"[!] Error processing input image: {e}")
    else:
        img = Image.new("RGB", (width, height), color)
        img.save(out_image, "PNG")
        print(f"[OK] Blank image cover created: {out_image}")

def create_text_cover(filename="cover.txt", enc_priv=None):
    filename = ensure_extension(filename, ".txt")
    with open(filename, "w", encoding="utf-8") as f:
        f.write("This is a plain text cover file for MTP Stego.\n")
        f.write("You can hide your keys inside this file.\n")
        f.write("-" * 50 + "\n")
        # Add filler text
        for i in range(10):
            f.write(f"Log entry {i}: System status normal.\n")
    print(f"[OK] Blank text cover created: {filename}")

def create_pdf_cover(filename="cover.pdf", enc_priv=None):
    filename = ensure_extension(filename, ".pdf")
    try:
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", size=12)
        pdf.cell(200, 10, txt="MTP Security Suite - Cover PDF", ln=1, align='C')
        pdf.ln(20)
        pdf.multi_cell(0, 10, "This document is a container for steganography operations.\nIt contains no visible sensitive information.")
        pdf.output(filename)
        print(f"[OK] Blank PDF cover created: {filename}")
    except Exception as e:
        print(f"[!] FPDF error: {e}. Creating dummy text-based PDF.")
        with open(filename, "wb") as f:
            f.write(b"%PDF-1.4\n%Dummy PDF content for testing only.")