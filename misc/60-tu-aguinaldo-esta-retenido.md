# Tu Aguinaldo Esta Retenido

**Category:** Misc  
**Points:** 50  
**Difficulty:** very easy  
**Date solved:** 2026-12-01  
**Connection:** Static files only  

## Challenge statement

Santa went missing overnight, and shortly after, the workshop's elves received a message claiming their year-end bonus was on hold, to be confirmed through a short link. The link-shortening service's full log and a set of forwarded text messages are provided to trace where the link really leads and what its creator was carrying.

## Status

Solved. Full technical write-up below.

## Analysis

An SMS warns that a year-end bonus is "on hold" unless confirmed through a shortened
link, `ch.lat/Ag24`. The shortener's full log records every code and its destination,
including other shortened links, so the redirect chain can be followed entirely
offline instead of visiting the live (and possibly malicious) link.

## Exploitation

```python
import csv

rows = {}
with open("chat_export.csv") as f:
    for row in csv.DictReader(f):
        rows[row["codigo"]] = row["destino"]

code = "Ag24"
while code in rows:
    dest = rows[code]
    print(code, "->", dest)
    if dest.startswith("https://ch.lat/"):
        code = dest.split("/")[-1]
    else:
        break
```

The chain resolves through two more short links to a final URL on
`taIlerdesanta.lat` (a homograph of the real domain, with a capital `I` in place of an
`l`), whose query string is itself percent-encoded and contains the flag directly:

```python
import urllib.parse
print(urllib.parse.unquote(final_query))
```

## Flag

```
TH{los_enlaces_cortos_tambien_mienten_30}
```
