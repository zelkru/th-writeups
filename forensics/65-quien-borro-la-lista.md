# Quien Borro la Lista

**Category:** Forensics  
**Points:** 100  
**Difficulty:** medium  
**Date solved:** 2026-12-06  
**Connection:** Static files only  

## Challenge statement

The workshop's master list of who has been good or bad vanished from the main server shortly after Santa left with the sleigh. The domain controller's security events for those hours, `dc_eventos.jsonl`, are provided to determine who got in, from which machine, and exactly what they did, including anything exfiltrated before the deletion.

## Status

Solved. Full technical write-up below.

## Analysis

Among 3000 Windows Security events (logons, logoffs, process creation, failed
logons, and privilege assignments), only four `4672` (special privileges assigned)
events exist. One of them assigns full administrative privileges to an account named
`elfo.temporal` whose SID (`S-1-5-21-2412-1225-2026-1113`) is identical to the SID
already seen for `tecnico.redes`, meaning the same underlying account was renamed or
reused under a throwaway name. That logon came in over RDP (`LogonType 10`) from
workstation `TALLER-TEMP-01` / `10.12.24.37`.

## Exploitation

```python
import json
data = [json.loads(l) for l in open("dc_eventos.jsonl")]
for d in data:
    if d["EventID"] == 4672:
        print(d["TimeCreated"], d["EventData"]["SubjectUserName"], d["EventData"]["SubjectUserSid"])
```

Following that logon's `LogonId` through subsequent `4688` (process creation) events
shows reconnaissance (`whoami /groups`, `net group "Domain Admins" /domain`), a
listing of `C:\Taller\Lista`, and finally a hidden, Base64-encoded PowerShell command
(`-EncodedCommand`) that copies `mapa_de_ruta_nochebuena.kml` to
`\\10.12.24.37\botin$` before deleting `buenos_y_traviesos.csv` and its backup.

```python
import base64
cmd = "<EncodedCommand value>"
print(base64.b64decode(cmd).decode("utf-16-le"))
```

The decoded script ends with a comment containing the flag.

## Flag

```
TH{el_elfo_temporal_borro_la_lista_41}
```
