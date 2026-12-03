# La Jugueteria Clonada

**Category:** Web  
**Points:** 50  
**Difficulty:** very easy  
**Date solved:** 2026-12-03  
**Connection:** Static files only  

## Challenge statement

A fake official store appeared, selling wooden toys with free shipping, and some elves already made purchases there. A recorded browsing session of a test purchase with a fake card, `visita_tienda.har`, is provided to determine what really happens when a customer pays, where the data goes, and whether the operator left any note for their employer.

## Status

Solved. Full technical write-up below.

## Analysis

The provided HAR file records a test purchase with a fake card at a cloned toy-store
site. Inspecting the captured requests, the checkout form's POST body is sent not to the
site's own backend but to a suspicious external IP, with the card data hex-encoded and
then byte-reversed before transmission, a lightweight obfuscation meant to defeat a
casual look at the request body.

## Exploitation

```python
import json

# body extracted from the HAR entry whose destination is the external IP
hex_reversed = "...captured POST body..."
hex_str = hex_reversed[::-1]
data = bytes.fromhex(hex_str).decode()
print(data)
```

Decoding the exfiltrated payload reveals the stolen card fields together with a note
left by the operator of the skimmer, which contains the flag.

## Flag

```
TH{la_tienda_clonada_robaba_tarjetas_49}
```
