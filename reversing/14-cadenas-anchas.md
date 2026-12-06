# Cadenas Anchas

**Category:** Reversing  
**Points:** 50  
**Difficulty:** very easy  
**Date solved:** 2026-12-06  
**Connection:** Static files only  

## Challenge statement

During an incident response at a distributor in Heredia, the team found a program called `cadenas` on a Linux server. According to the administrator it is an internal inventory tool, but no one remembers installing it. A junior analyst ran `strings` on the binary and only saw filler messages and a flag that is obviously fake, then closed the ticket. The senior analyst is not convinced: the program asks for a key, so that key has to be stored somewhere in the file, though maybe not in the way `strings` looks for it by default. Find the hidden key inside `cadenas` without running it.

## Status

Solved. Full technical write-up below.

## Analysis

`strings` only scans for sequences of printable 8-bit ASCII bytes, so it misses text
stored as UTF-16LE (two bytes per character, the second byte usually `0x00`), which is
exactly how the real key is stored in `cadenas`. The fake flag that `strings` finds is
ordinary ASCII filler meant to close the ticket early.

## Exploitation

```python
data = open("cadenas", "rb").read()
wide = data.decode("utf-16le", errors="ignore")
import re
for m in re.finditer(r"TH\{[^}]*\}", wide):
    print(m.group())
```

## Flag

```
TH{las_cadenas_anchas_se_esconden_16}
```
