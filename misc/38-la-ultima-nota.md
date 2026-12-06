# La Ultima Nota

**Category:** Misc  
**Points:** 50  
**Difficulty:** very easy  
**Date solved:** 2026-12-06  
**Connection:** Static files only  

## Challenge statement

A missing photographer's last session left behind a single image, `ultima_foto.jpg`, of a sunset. Colleagues insist he always left notes in his photos. Find the message he left before disappearing, using only standard system tools.

## Status

Solved. Full technical write-up below.

## Analysis

No special tool is required beyond an EXIF reader: the photo's `UserComment` field
holds a Base64 string directly.

## Exploitation

```python
import exifread
with open("ultima_foto.jpg", "rb") as f:
    tags = exifread.process_file(f)
print(tags["EXIF UserComment"])
```

```python
import base64
print(base64.b64decode("VEh7bG9zX21ldGFkYXRvc19jdWVudGFuX2hpc3Rvcmlhc18wMX0=").decode())
```

## Flag

```
TH{los_metadatos_cuentan_historias_01}
```
