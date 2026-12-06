# Cow

**Category:** Reversing  
**Points:** 200  
**Difficulty:** medium  
**Date solved:** 2026-12-06  
**Connection:** Static files only  

## Challenge statement

A validator checks a system of constraints (sums, differences, XOR) over the bytes of an input. Only one string satisfies them all.

## Status

Solved. Full technical write-up below.

## Analysis

`check` enforces a system of constraints on an 18-character input: a fixed `TH{` prefix
and trailing `}`, a 14-character body of printable characters whose byte sum must equal
`0x4dc`, 13 fixed differences between consecutive body bytes (read from an `int32` table
in `.rodata`), and two XOR relations between specific positions. No single constraint
pins down the body on its own, but together they leave exactly one solution, which is
easiest to find by brute-forcing the single free variable (the first body byte) rather
than setting up a full SMT model.

## Exploitation

```python
diffs = [-71, 44, 13, -60, 47, 19, -63, 64, 2, -66, 57, 10, -67]

for s0 in range(256):
    body = [s0]
    for d in diffs:
        body.append(body[-1] + d)
    if any(c < 0x21 or c > 0x7e for c in body):
        continue
    if sum(body) != 0x4dc:
        continue
    if (body[0] ^ body[2]) != 0x25:
        continue
    if (body[3] ^ body[5]) != 0x33:
        continue
    flag = "TH{" + bytes(body).decode() + "}"
    print(flag)
```

## Flag

```
TH{z3_l0_r3su3lv3}
```
