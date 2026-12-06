# Robot

**Category:** Reversing  
**Points:** 200  
**Difficulty:** medium  
**Date solved:** 2026-12-06  
**Connection:** Static files only  

## Challenge statement

A robot processes the flag but never prints it. It is spread across several functions, each holding its own XOR-encrypted chunk and its own key.

## Status

Solved. Full technical write-up below.

## Analysis

`assemble_flag` calls four helper functions, `part_a` through `part_d`, each writing 4
bytes into a different offset of the output buffer. Every helper XORs its own 4-byte
ciphertext (stored in `.rodata`) with its own single-byte key, both hardcoded, and none
of the results are ever printed, only assembled in memory.

## Exploitation

```python
parts = [
    (bytes([0x47, 0x5b, 0x68, 0x43]), 0x13),  # part_a
    (bytes([0x13, 0x55, 0x53, 0x54]), 0x27),  # part_b
    (bytes([0x15, 0x09, 0x7b, 0x3a]), 0x4a),  # part_c
    (bytes([0x05, 0x08, 0x1f, 0x10]), 0x6d),  # part_d
]
flag = b"".join(bytes(b ^ key for b in enc) for enc, key in parts)
print(flag.decode())
```

## Flag

```
TH{P4rts_C1pher}
```
