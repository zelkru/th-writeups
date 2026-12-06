# Mensaje del Fotografo

**Category:** Misc  
**Points:** 50  
**Difficulty:** very easy  
**Date solved:** 2026-12-06  
**Connection:** Static files only  

## Challenge statement

A journalist disappeared days before publishing his report, leaving only a night photo of the city, `reportaje.jpg`. Recover the note he left, which travels alongside the pixels rather than inside them.

## Status

Solved. Full technical write-up below.

## Analysis

The flag sits directly in the `ImageDescription` EXIF field, Base64-encoded.

## Exploitation

```python
import exifread
with open("reportaje.jpg", "rb") as f:
    tags = exifread.process_file(f)
print(tags["Image ImageDescription"])
```

```python
import base64
print(base64.b64decode(
    "Tm90YSBkZWwgcGVyaW9kaXN0YTogc2kgZW5jdWVudHJhcyBlc3RvLCBsYSBjbGF2ZSBkZWwgcmVwb3J0"
    "YWplIGVzIFRIe2Jhc2U2NF9ub19lc19jaWZyYWRvXzY0fQ=="
).decode())
```

## Flag

```
TH{base64_no_es_cifrado_64}
```
