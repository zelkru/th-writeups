# El PDF Tiene Historial

**Category:** Forensics  
**Points:** 100  
**Difficulty:** easy  
**Date solved:** 2026-12-15  
**Connection:** Static files only  

## Challenge statement

The ransom demands arrive as a PDF sent from an account inside the workshop: cookies, the sleigh, taking Krampus off the naughty list, the usual. The file is heavier than a single page should be, and its modification date does not match its creation date: someone wrote it, thought better of it, and corrected it before sending. Recover what `exigencias.pdf` said before it was fixed.

## Status

Solved. Full technical write-up below.

## Analysis

`exigencias.pdf` contains two `%%EOF` markers: it was saved once, edited,
and saved again as an incremental update, the normal way PDF editors append
changes without rewriting the whole file. The second trailer carries
`/Prev 1060`, pointing back at the first xref table, and its own xref only
redefines objects `3`, `6`, and `7` (a new page content stream and a later
`ModDate`). Nothing in the incremental-update model deletes superseded
objects, so object `4`, the original page content from the first save, is
still sitting untouched inside the file.

## Exploitation

```python
import re
import zlib

data = open("exigencias.pdf", "rb").read()

for obj in (4, 7):  # 4 = original content, 7 = corrected content
    m = re.search(rf"{obj} 0 obj.*?stream\r?\n(.*?)endstream".encode(), data, re.S)
    print(f"--- object {obj} ---")
    print(zlib.decompress(m.group(1)).decode())
```

Object 4, the pre-correction version, still contains a line removed from the
final letter: "Los esperamos desde los 3.400 metros, donde el aire es fino y
el frío es de verdad", the altitude and conditions of the meeting point,
along with the flag.

## Flag

```
TH{el_pdf_tiene_historial_97}
```
