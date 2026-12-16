# La Hora del Alumbrado

**Category:** Forensics  
**Points:** 200  
**Difficulty:** medium  
**Date solved:** 2026-12-15  
**Connection:** Static files only  

## Challenge statement

The workshop's lights flickered all night like a discotheque and nobody admits to touching the lighting controller. A full triage of the machine is provided: its scheduled tasks, its log, the firewall log, and its configuration. The controller and its logs run in UTC. Reconstruct the whole story: what happened, at what time, who scheduled it, and what they hid in those lights.

## Status

Solved. Full technical write-up below.

## Analysis

The triage bundle documents `ALUMBRADO-01` (10.12.24.50), the workshop's
lighting controller. Of the five exported scheduled tasks, `ActualizarFocos.xml`
stands out: it was registered by `TALLER\elfo.temporal` instead of the usual
`chispa.admin`, runs hidden, and launches a Base64/UTF-16 `-EncodedCommand`.
Decoded, that PowerShell script:

1. Reads its own task's `StartBoundary` and converts it to Central America
   time, formatted `yyyyMMddHHmm`, to build an XOR key.
2. Uses that key to decrypt the `patron_extra` field of `alumbrado.ini`.
3. Writes the result to `patron_activo.txt`, beacons the hostname to
   `traviesos-c2.lat/alumbrado/ok`, and restarts the controller service.

The controller and its logs run in UTC, and the task's `StartBoundary` is
already given with its own `-06:00` offset, so the key is just that
timestamp, formatted the way the script says.

## Exploitation

```python
import base64

ini = open("config/alumbrado.ini").read()
b64 = ini.split("patron_extra=")[1].split()[0]
data = base64.b64decode(b64)

key = b"202612050230"  # StartBoundary 2026-12-05T02:30:00-06:00 -> yyyyMMddHHmm
plain = bytes(b ^ key[i % len(key)] for i, b in enumerate(data))
print(plain.decode())
```

The recovered text is addressed "solo para el Jefe": a blink-SOS signal on
the main tree, repeated three times a night, and the flag.

## Flag

```
TH{la_hora_del_alumbrado_72}
```
