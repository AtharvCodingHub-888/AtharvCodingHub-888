import sys
import numpy as np
from PIL import Image, ImageOps, ImageEnhance
from rembg import remove, new_session

def prep(input_path, output_path="source-prepped.png"):
    session = new_session("u2net")  # Better hair/shoulder edges than u2netp (~170MB, downloads fast)
    with open(input_path, "rb") as f:
        no_bg = remove(f.read(), session=session)

    with open("temp_nobg.png", "wb") as f:
        f.write(no_bg)

    rgba = Image.open("temp_nobg.png").convert("RGBA")
    
    # Auto-crop empty transparent space around your body so your face is bigger & clearer
    bbox = rgba.getbbox()
    if bbox:
        rgba = rgba.crop(bbox)

    # Composite onto pure white background
    white_bg = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
    composited = Image.alpha_composite(white_bg, rgba).convert("L")

    # Gentle contrast & brightness boost so facial features look natural, not sketched
    composited = ImageOps.autocontrast(composited, cutoff=1)
    composited = ImageEnhance.Contrast(composited).enhance(1.25)
    composited = ImageEnhance.Brightness(composited).enhance(1.08)

    composited.save(output_path)
    print(f"Saved {output_path}")

if __name__ == "__main__":
    prep(sys.argv[1])
