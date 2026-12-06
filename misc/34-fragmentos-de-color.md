# Fragmentos de Color

**Category:** Misc  
**Points:** 100  
**Difficulty:** easy  
**Date solved:** 2026-12-06  
**Connection:** Static files only  

## Challenge statement

An art collective published a digital work, `obra_prisma.png`, and one of its members hinted on social media that not everything she paints is visible at first glance. Examine the image and find the message hidden among its color tones.

## Status

Solved. Full technical write-up below.

## Analysis

The artwork's color channels look unremarkable individually, but isolating the least
significant bit of the blue channel across every pixel and rendering it as a
black-and-white image (bit set = white, bit clear = black) reveals legible text
drawn directly into that bit plane, no byte-alignment or decoding needed.

## Exploitation

```python
from PIL import Image

im = Image.open("obra_prisma.png").convert("RGB")
w, h = im.size
px = im.load()
out = Image.new("L", (w, h))
opx = out.load()
for y in range(h):
    for x in range(w):
        opx[x, y] = 255 if (px[x, y][2] & 1) else 0
out.save("lsb_blue.png")
```

## Flag

```
TH{el_canal_azul_guarda_secretos}
```
