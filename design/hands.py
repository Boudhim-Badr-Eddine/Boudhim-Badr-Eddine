# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
"""Cuts both arms out of The Creation of Adam and dithers them into hands.png.

Run with: uv run design/hands.py path/to/painting.jpg
Source (public domain, 3524x1599):
https://upload.wikimedia.org/wikipedia/commons/5/5b/Michelangelo_-_Creation_of_Adam_%28cropped%29.jpg
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageOps

# outlines traced on 2x crops; (ox, oy) is where each crop starts in the painting
ADAM = (560, 590), """0,330 90,290 200,322 330,303 450,292 540,303 610,262 670,232 800,207 920,192 1040,140 1125,98 1220,105 1300,128 1365,132 1392,160
 1440,180 1482,205 1540,290 1522,296 1478,268 1462,250 1474,305 1492,350 1466,354 1440,296 1446,345 1456,352 1436,354 1410,270 1384,262 1404,330 1394,347
 1366,343 1340,308 1296,283 1250,272 1205,262 1170,228 1090,292 1010,362 920,420 820,472 740,482 650,498 560,498 470,520 330,552 220,560 100,545 0,590"""
GOD = (1320, 610), """38,226 60,212 130,188 195,190 260,172 345,143 420,126 520,102 620,88 720,52 800,22 900,18 1000,0 1420,0 1425,30 1290,100
 1150,160 1000,232 880,268 800,282 700,272 600,277 520,262 470,262 430,300 392,328 350,330 330,335 322,352 312,385 318,408 298,412 282,390 280,345
 290,322 268,342 254,372 246,416 224,418 220,390 228,330 210,362 214,418 192,422 184,385 186,330 172,318 166,297 200,278 248,246 222,250 196,236
 150,232 100,236 60,242 40,236"""
CELL, TOP, GAP = 3.6, 560, 5    # painting pixels per dot; first row; extra dots between the fingertips
BAYER = [0, 32, 8, 40, 2, 34, 10, 42, 48, 16, 56, 24, 50, 18, 58, 26, 12, 44, 4, 36, 14, 46, 6, 38, 60, 28, 52, 20, 62, 30, 54, 22,
         3, 35, 11, 43, 1, 33, 9, 41, 51, 19, 59, 27, 49, 17, 57, 25, 15, 47, 7, 39, 13, 45, 5, 37, 63, 31, 55, 23, 61, 29, 53, 21]

painting = Image.open(sys.argv[1]).convert("L").filter(ImageFilter.UnsharpMask(6, 160))
cols, rows = 324, 96
out = Image.new("1", (cols, rows), 0)
for (ox, oy), outline in (ADAM, GOD):
    mask = Image.new("L", painting.size, 0)
    ImageDraw.Draw(mask).polygon([(ox + x / 2, oy + y / 2) for x, y in (map(int, p.split(",")) for p in outline.split())], fill=255)
    tone = ImageOps.equalize(painting, mask=mask)
    left = 1330 - 160 * CELL - (GAP * CELL if (ox, oy) == GOD[0] else 0)
    box = (left, TOP, left + cols * CELL, TOP + rows * CELL)
    size = (cols, rows)
    tone = Image.blend(tone, painting, .35).transform(size, Image.EXTENT, box, Image.BILINEAR)
    mask = mask.transform(size, Image.EXTENT, box, Image.BILINEAR)
    for y in range(rows):
        for x in range(cols):
            if mask.getpixel((x, y)) > 127:
                level = .06 + .98 * (tone.getpixel((x, y)) / 255) ** 1.25
                if level > (BAYER[(y % 8) * 8 + x % 8] + .5) / 64:
                    out.putpixel((x, y), 1)
out.save(Path(__file__).parent / "hands.png")
out.resize((cols * 4, rows * 4), Image.NEAREST).save(sys.argv[2]) if len(sys.argv) > 2 else None
