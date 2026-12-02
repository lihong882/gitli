"""Crop the slide out of each rendered chapter page and rotate it upright.

Both chapter PDFs print a 16:9 slide rotated 90 degrees CCW on an A4 portrait
page; at a 192 dpi render the slide occupies x 137..738, y 110..1176, with the
Rain Classroom furniture strip to the right of x = 840.
"""
import os
import sys

from PIL import Image

SRC = sys.argv[1]
DST = sys.argv[2]
DPI = 192
BOX = (239, 192, 1288, 2053)  # scaled by 192/110 from (137, 110, 738, 1176)


def main():
    os.makedirs(DST, exist_ok=True)
    files = sorted(f for f in os.listdir(SRC) if f.lower().endswith(".png"))
    for f in files:
        im = Image.open(os.path.join(SRC, f))
        crop = im.crop(BOX).transpose(Image.Transpose.ROTATE_270)
        out = os.path.join(DST, f.replace(".png", ".jpg"))
        crop.convert("RGB").save(out, "JPEG", quality=90, optimize=True)
    print(len(files), "slides ->", DST, crop.size)


if __name__ == "__main__":
    main()
