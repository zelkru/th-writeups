# Wheel Spin

**Category:** Crypto  
**Points:** 50  
**Difficulty:** very easy  
**Date solved:** 2026-12-04  
**Connection:** Static files only  

## Challenge statement

Someone spun the wheel and wrote something down. They did not leave the wheel behind, but there are only 25 possible spins.

## Status

Solved. Full technical write-up below.

## Analysis

A short note is encrypted with a classic Caesar cipher: every letter shifted by a
fixed amount. Since the alphabet only allows 25 non-trivial shifts, the keyspace is
small enough to try all of them and read off the one that produces readable text.

## Exploitation

```python
ct = open("note.txt").read().strip()
for shift in range(26):
    pt = "".join(
        chr((ord(c) - ord('A') - shift) % 26 + ord('A')) if c.isalpha() else c
        for c in ct
    )
    if "TH{" in pt:
        print(shift, pt)
```

Shift 17 produces the readable plaintext containing the flag.

## Flag

```
TH{25_sp1ns_4nd_y0u_w1n}
```
