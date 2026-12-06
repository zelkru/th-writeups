# Las Luces del Arbol Hablan

**Category:** Misc  
**Points:** 50  
**Difficulty:** very easy  
**Date solved:** 2026-12-06  
**Connection:** Static files only  

## Challenge statement

The lights on the workshop's Christmas tree started blinking in an unusual pattern overnight, as if reprogrammed on purpose. A phone recording of the tree, `arbol.gif`, is provided to decode whatever message is being sent and who is signing it.

## Status

Solved. Full technical write-up below.

## Analysis

Each of the 64 GIF frames shows the same Christmas tree with 8 string lights, each
either lit (a bright color) or unlit (a flat dark gray, `(60, 60, 66)`). Reading the
8 lights left to right as one bit per light, per frame, turns the animation into 64
raw bytes, one per frame.

## Exploitation

```python
from PIL import Image, ImageSequence

im = Image.open("arbol.gif")
frames = [f.convert("RGB").copy() for f in ImageSequence.Iterator(im)]
xs = [95, 136, 177, 218, 259, 300, 341, 382]
y = 178
off_color = (60, 60, 66)

out = bytearray()
for f in frames:
    px = f.load()
    bits = "".join("0" if px[x, y] == off_color else "1" for x in xs)
    out.append(int(bits, 2))
print(bytes(out))
```

## Flag

```
TH{luces_en_binario_73}
```
