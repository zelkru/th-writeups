# PowerShell Mystery

**Category:** Forensics  
**Points:** 100  
**Difficulty:** easy  
**Date solved:** 2026-12-06  
**Connection:** Static files only  

## Challenge statement

A scheduled task on the Proyecto Aurora reporting server ran a script, `tarea_programada.ps1`, that looks like a harmless weekly routine but is suspected of hiding an internal note that never made it into the reports. Analyze the script without running it and recover the hidden message.

## Status

Solved. Full technical write-up below.

## Analysis

The script reconstructs its "internal note" at runtime by concatenating several
variables (`$registro`, `$sello`, `$marca`, `$codigo`, `$etiqueta`) in a specific
order before Base64-decoding the result. Reading the source without running it is
enough, as long as the concatenation order (`-join` order given in the script) is
respected.

## Exploitation

```python
import base64
parts = (
    "Tm90YSBpbnRlcm5hIGRlIEF"
    "1cm9yYTogbGEgY2xhd"
    "mUgZGVsIHJlcG9ydGUgZXMgVE"
    "h7dmFyaWFibGVzX3VuaWRh"
    "c19yZXZlbGFuX2xhX3ZlcmRhZF85OX0="
)
print(base64.b64decode(parts).decode())
```

## Flag

```
TH{variables_unidas_revelan_la_verdad_99}
```
