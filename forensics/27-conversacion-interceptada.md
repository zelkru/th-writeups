# Conversacion Interceptada

**Category:** Forensics  
**Points:** 100  
**Difficulty:** easy  
**Date solved:** 2026-12-06  
**Connection:** Static files only  

## Challenge statement

A monitoring drill at NovaTech Labs captured a few seconds of traffic from a workstation on the internal network: name lookups, a couple of pings, and a short conversation with the company's internal portal. Follow the full conversation in a traffic analysis tool and find the message that contains the flag.

## Status

Solved. Full technical write-up below.

## Analysis

The capture contains unencrypted HTTP traffic between a workstation and the internal
NovaTech Labs portal. Following the TCP stream for the request to
`/intranet/avisos/simulacro.html` shows the full response body in clear text,
including a Base64-encoded verification code meant only for the monitoring team.

## Exploitation

```bash
tcpdump -r captura_incidente.pcap -A | grep -A5 "simulacro.html"
```

The HTTP response body contains the line:

```
<strong>VEh7aHR0cF92aWFqYV9lbl90ZXh0b19wbGFub184MH0=</strong>
```

```python
import base64
print(base64.b64decode("VEh7aHR0cF92aWFqYV9lbl90ZXh0b19wbGFub184MH0=").decode())
```

## Flag

```
TH{http_viaja_en_texto_plano_80}
```
