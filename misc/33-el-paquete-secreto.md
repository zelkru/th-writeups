# El Paquete Secreto

**Category:** Misc  
**Points:** 100  
**Difficulty:** easy  
**Date solved:** 2026-12-06  
**Connection:** Static files only  

## Challenge statement

A PixelWorks designer mistakenly sent a poster sketch, `boceto_final.jpg`, to the wrong mailing list. The image opens without problems, but a colleague warned that the file carries more than an image should. Find out what else travels inside it.

## Status

Solved. Full technical write-up below.

## Analysis

The JPEG's End Of Image marker (`FF D9`) does not fall at the end of the file: 750
extra bytes follow it. Those bytes are themselves a valid ZIP local file header
(`PK\x03\x04`), meaning a ZIP archive was concatenated directly onto the JPEG,
a technique that keeps the file opening normally as an image while still carrying a
second payload parseable by any ZIP tool that scans from the end of the file.

## Exploitation

```python
data = open("boceto_final.jpg", "rb").read()
idx = data.rfind(b"\xff\xd9")
open("attached.zip", "wb").write(data[idx + 2:])
```

```bash
unzip attached.zip
cat paquete/mensaje_de_la_disenadora.txt
```

## Flag

```
TH{un_zip_escondido_tras_la_foto_22}
```
