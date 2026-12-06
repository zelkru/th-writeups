# El Script Olvidado

**Category:** Forensics  
**Points:** 50  
**Difficulty:** very easy  
**Date solved:** 2026-12-06  
**Connection:** Static files only  

## Challenge statement

While cleaning up an already closed incident folder at NovaTech Labs, the support team found a PowerShell script left behind by the night-shift technician. It looks like routine maintenance, but one of its variables holds text that cannot be read at a glance. Read the script without running it and recover that note.

## Status

Solved. Full technical write-up below.

## Analysis

The PowerShell script reads normally without execution. A single variable,
`$notaCodificada`, holds a Base64 string that the script itself decodes and prints at
runtime; reading the script source directly gives the same string without needing to
run anything.

## Exploitation

```python
import base64
print(base64.b64decode(
    "UmVjb3JkYXRvcmlvIGRlbCB0ZWNuaWNvOiBsYSBjbGF2ZSBkZWwgaW5jaWRlbnRlIGVzIFRIe3Bvd2Vy"
    "c2hlbGxfY29kaWZpY2Fkb19ub19jaWZyYWRvXzExfQ=="
).decode())
```

## Flag

```
TH{powershell_codificado_no_cifrado_11}
```
