# La Red del Taller

**Category:** Forensics  
**Points:** 150  
**Difficulty:** medium  
**Date solved:** 2026-12-15  
**Connection:** Static files only  

## Challenge statement

The firewall swears nothing left the workshop's network overnight: no odd downloads, no emails with attachments, no connections to strange sites. But the temporary elf's machine was unusually chatty with the domain controller right before midnight. Analyze `taller.pcap`, find out what actually left, and rebuild it.

## Status

Solved. Full technical write-up below.

## Analysis

`taller.pcap` is mostly decoy traffic: bare TCP handshakes to port 443 with
no payload, and routine DNS lookups for the workshop's own services (`wpad`,
`intranet`, `correo`, the domain controller's `_ldap._tcp` record). One
host, `10.12.24.37`, additionally resolves hundreds of names under
`x.traviesos-c2.lat`, each shaped `NNN-<label>.x.traviesos-c2.lat`, every
one answered with the same sinkhole address. The numeric prefix is a chunk
index and the label is Base32 data, so the DNS queries themselves are the
exfiltration channel: nothing ever crossed the firewall on an obviously
suspicious port, because it never had to leave port 53.

## Exploitation

Pull every query from that host, sort by the embedded index, concatenate
the Base32 labels, and decode.

```python
import base64
import re
import subprocess

out = subprocess.run(
    ["tcpdump", "-r", "taller.pcap", "-nn", "host", "10.12.24.37"],
    capture_output=True, text=True,
).stdout

chunks = {}
for m in re.finditer(r"(\d+)-([a-z0-9]+)\.x\.traviesos-c2\.lat", out):
    chunks[int(m.group(1))] = m.group(2)

payload = "".join(chunks[i] for i in sorted(chunks)).upper()
payload += "=" * (-len(payload) % 8)
open("exfil.pdf", "wb").write(base64.b32decode(payload))
```

The 116 reassembled chunks form a valid PDF titled `mapa_ruta`, authored by
`elfo.temporal`: a hand-drawn route to "the isthmus", the delivery note
"carga grande, roja, barbuda", and the flag in its content stream.

## Flag

```
TH{susurros_por_dns_57}
```
