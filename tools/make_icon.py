#!/usr/bin/env python3
"""Generate the mod icon (128x128 RGBA PNG) with Pillow."""
from PIL import Image, ImageDraw

OUT = r"D:\dsh\botban\src\main\resources\assets\botban\icon.png"

S = 4                      # supersampling factor
SIZE = 128 * S
img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
d = ImageDraw.Draw(img)

# Rounded dark blue-grey background
d.rounded_rectangle([0, 0, SIZE - 1, SIZE - 1], radius=26 * S, fill=(37, 46, 59, 255))

cx, cy = SIZE // 2, int(SIZE * 0.44)

# Player head (rounded square) and shoulders in white
head_half = int(SIZE * 0.185)
d.rounded_rectangle([cx - head_half, cy - head_half, cx + head_half, cy + head_half],
                    radius=8 * S, fill=(236, 241, 247, 255))
sh_y = cy + head_half + 7 * S
d.rounded_rectangle([cx - int(SIZE * 0.27), sh_y, cx + int(SIZE * 0.27), sh_y + int(SIZE * 0.15)],
                    radius=12 * S, fill=(236, 241, 247, 255))

# Prohibition sign: red ring plus diagonal slash, drawn on top of the avatar
r = int(SIZE * 0.355)
lw = int(SIZE * 0.055)
red = (228, 57, 57, 255)
d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=red, width=lw)
off = int(r * 0.66)
d.line([cx - off, cy - off, cx + off, cy + off], fill=red, width=lw)
# Round the slash caps a little
cap = lw // 2
d.ellipse([cx - off - cap, cy - off - cap, cx - off + cap, cy - off + cap], fill=red)
d.ellipse([cx + off - cap, cy + off - cap, cx + off + cap, cy + off + cap], fill=red)

img = img.resize((128, 128), Image.LANCZOS)
img.save(OUT, "PNG")
print("wrote", OUT, img.size)
