import sys
import cv2
import numpy as np
from PIL import Image
from rembg import remove, new_session

def prep(input_path, output_path="source-prepped.png"):
    session = new_session("u2netp")
    with open(input_path, "rb") as f:
        no_bg = remove(f.read(), session=session)

    with open("temp_nobg.png", "wb") as f:
        f.write(no_bg)

    rgba = Image.open("temp_nobg.png").convert("RGBA")
    white_bg = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
    composited = Image.alpha_composite(white_bg, rgba).convert("L")

    img_np = np.array(composited)
    clahe = cv2.createCLAHE(clipLimit=2.5, tileGridSize=(8, 8))
    enhanced = clahe.apply(img_np)

    cv2.imwrite(output_path, enhanced)
    print(f"Saved {output_path}")

if __name__ == "__main__":
    prep(sys.argv[1])
