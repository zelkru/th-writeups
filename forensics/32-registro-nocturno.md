# Registro Nocturno

**Category:** Forensics  
**Points:** 50  
**Difficulty:** very easy  
**Date solved:** 2026-12-06  
**Connection:** Static files only  

## Challenge statement

The Archivo Delta internal portal logs every login and automated task. Something odd happened during the night of March 14 to 15, 2026. Read the full log for that night, find the entry that does not fit, and recover the evidence recorded in it.

## Status

Solved. Full technical write-up below.

## Analysis

Out of 108 lines in the combined auth/http/system log, only one uses the `[ALERT]`
level, instead of the usual `[INFO]` or `[WARN]`: an admin login from an external
`10.0.99.66` address at 03:00, right after four failed attempts, explicitly annotated
as `acceso_fuera_de_horario_desde_ip_desconocida` and carrying a Base64 `mensaje`
field.

## Exploitation

```bash
grep -oE '\[[A-Z]+\]' servidor_nocturno.log | sort -u
grep ALERT servidor_nocturno.log
```

```python
import base64
print(base64.b64decode("VEh7ZWxfbG9nX251bmNhX21pZW50ZV8wMzAwfQ==").decode())
```

## Flag

```
TH{el_log_nunca_miente_0300}
```
