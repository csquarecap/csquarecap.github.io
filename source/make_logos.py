#!/usr/bin/env python3
"""Turn the original colour logos in logos-src/ into the web versions in src/assets/logos/ (needs Pillow).

White backgrounds are made transparent so the logo can sit behind the card text;
logos that fill their whole square keep it, with rounded corners.
To add a company: drop its logo in logos-src/ named after its slug (e.g. "nebula-security.png"), then run this.
"""
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw

ROOT = Path(__file__).parent
SRC, OUT = ROOT / "logos-src", ROOT / "src" / "assets" / "logos"
SIZE = 320  # output square, px


def near_white(px):
    return px[3] < 8 or min(px[:3]) >= 236


def prepare(im):
    im = im.convert("RGBA")
    w, h = im.size
    corners = [im.getpixel(p) for p in ((1, 1), (w - 2, 1), (1, h - 2), (w - 2, h - 2))]
    if all(near_white(c) for c in corners):
        # background = near-white area connected to the edges
        mask = Image.new("L", (w + 2, h + 2), 255)
        r, g, b, a = im.split()
        light = ImageChops.darker(ImageChops.darker(r, g), b).point(lambda v: 255 if v >= 236 else 0)
        clear = a.point(lambda v: 255 if v < 8 else 0)
        mask.paste(ImageChops.lighter(light, clear), (1, 1))
        ImageDraw.floodfill(mask, (0, 0), 128)
        keep = mask.crop((1, 1, w + 1, h + 1)).point(lambda v: 0 if v == 128 else 255)
        im.putalpha(ImageChops.multiply(im.split()[3], keep))
        box = im.getbbox()
        if box:
            im = im.crop(box)
        rounded = False
    else:
        rounded = True
    side = max(im.size)
    sq = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    sq.paste(im, ((side - im.width) // 2, (side - im.height) // 2))
    sq = sq.resize((SIZE, SIZE), Image.LANCZOS)
    if rounded:
        big = Image.new("L", (SIZE * 4, SIZE * 4), 0)
        ImageDraw.Draw(big).rounded_rectangle((0, 0, SIZE * 4 - 1, SIZE * 4 - 1), radius=int(SIZE * 4 * 0.2), fill=255)
        sq.putalpha(ImageChops.multiply(sq.split()[3], big.resize((SIZE, SIZE), Image.LANCZOS)))
    return sq


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("*"):
        old.unlink()
    for f in sorted(SRC.iterdir()):
        if f.name.startswith("."):
            continue
        prepare(Image.open(f)).save(OUT / f"{f.stem}.webp", "WEBP", quality=88, method=6)
        print("ok", f.stem)


if __name__ == "__main__":
    main()
