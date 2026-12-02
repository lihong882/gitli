"""Crop the slide box out of each rendered PDF page and rotate it upright.

The source PDF prints landscape 4:3 slides rotated 90 degrees CCW inside a
portrait A4 page with printer furniture (page number, Rain Classroom logo)
outside the slide border.

At a 192 dpi render the slide is delimited by a 1 pt border rectangle at
x 65..1466, y 191..2056 (the printer furniture strip starts at x=1499 and is
excluded).  A 2 px inset removes the border line itself so the picture can be
placed full-bleed on a 4:3 slide without a dark frame.
"""
from PIL import Image
import os

SRC = r"C:\Users\li091\Documents\deepseek-harness\default-workspace\jidao\pages192"
DST = r"C:\Users\li091\Documents\deepseek-harness\default-workspace\jidao\slides"
BOX = (67, 193, 1464, 2054)  # left, top, right(excl), bottom(excl)


def main():
    os.makedirs(DST, exist_ok=True)
    files = sorted(f for f in os.listdir(SRC) if f.lower().endswith(".png"))
    for f in files:
        im = Image.open(os.path.join(SRC, f))
        crop = im.crop(BOX).transpose(Image.Transpose.ROTATE_270)  # 90 deg CW
        out = os.path.join(DST, f.replace(".png", ".jpg"))
        crop.convert("RGB").save(out, "JPEG", quality=92, optimize=True)
        print(f, crop.size)


if __name__ == "__main__":
    main()
