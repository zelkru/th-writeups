# La Fotografia Protegida

**Category:** Misc  
**Points:** 100  
**Difficulty:** easy  
**Date solved:** 2026-12-06  
**Connection:** Static files only  

## Challenge statement

A glaciology researcher returned from base camp without her notebook, only a photograph, `expedicion.jpg`, and a cryptic note that everything needed is inside the photo, including the key. Recover the field diary stored in the file and the verification code inside it.

## Status

Solved. Full technical write-up below.

## Analysis

As with id33, a ZIP archive is concatenated after the JPEG's End Of Image marker, but
this one is password protected. The photo's own EXIF metadata (`UserComment`) states
the password in plain text: "Clave del archivo adjunto: aurora-glaciar-2026" , the
photo itself was "announcing" where the key was, per the challenge's hint.

## Exploitation

```python
import exifread
with open("expedicion.jpg", "rb") as f:
    tags = exifread.process_file(f, details=True)
print(tags["EXIF UserComment"])
# Clave del archivo adjunto: aurora-glaciar-2026
```

```bash
data = open("expedicion.jpg","rb").read()
idx = data.rfind(b"\xff\xd9")
open("attached.zip","wb").write(data[idx+2:])
7z x -paurora-glaciar-2026 attached.zip
```

## Flag

```
TH{la_clave_estaba_en_los_metadatos_33}
```
