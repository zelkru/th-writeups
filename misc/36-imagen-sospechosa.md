# Imagen Sospechosa

**Category:** Misc  
**Points:** 50  
**Difficulty:** very easy  
**Date solved:** 2026-12-06  
**Connection:** Static files only  

## Challenge statement

A seemingly ordinary corporate banner, `banner_portal.jpg`, was uploaded to NovaTech Labs's internal portal outside business hours from an unrecognized account. Find out what the file really hides.

## Status

Solved. Full technical write-up below.

## Analysis

As with id33, the JPEG has 170 extra bytes trailing its End Of Image marker. Here the
appended data is not a second archive but a plain-text internal note left directly in
the file, containing a Base64-encoded access code.

## Exploitation

```python
data = open("banner_portal.jpg", "rb").read()
idx = data.rfind(b"\xff\xd9")
print(data[idx + 2:])
```

```python
import base64
print(base64.b64decode("VEh7Y2FkZW5hc192aXNpYmxlc19lbnRyZV9ieXRlc18wN30=").decode())
```

## Flag

```
TH{cadenas_visibles_entre_bytes_07}
```
