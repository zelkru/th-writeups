# Evidencia Comprimida

**Category:** Forensics  
**Points:** 100  
**Difficulty:** easy  
**Date solved:** 2026-12-06  
**Connection:** Static files only  

## Challenge statement

Incident response at Archivo Delta collected the files from workstation 07 after an employee reported unusual access to the lookup application: shift notes, an inventory, correspondence, and a program's configuration, all inside a compressed package. Find the access code left stored inside the evidence.

## Status

Solved. Full technical write-up below.

## Analysis

The zip extracts without a password into five plain files. Nothing in the written
notes directly states the flag, but the support email thread explains that the
access code was stored Base64-encoded in `config/app_config.ini` under
`codigo_acceso`, since the application's configuration format required it, not as a
secret.

## Exploitation

```bash
unzip evidencia_estacion_07.zip
```

```python
import base64
value = "Q8OzZGlnbyBkZSBhY2Nlc28gZGUgbGEgZXN0YWNpw7NuIDA3OiBUSHtkb3NfcGlzdGFzX3VuYV9yZXNwdWVzdGFfMjAyNn0uIE5vIGxvIGNvbXBhcnRhcyBjb24gbmFkaWUu"
print(base64.b64decode(value).decode())
```

## Flag

```
TH{dos_pistas_una_respuesta_2026}
```
