# Chip

**Category:** Reversing  
**Points:** 350  
**Difficulty:** hard  
**Date solved:** 2026-12-06  
**Connection:** Static files only  

## Challenge statement

A chip transmits data. The routine that decrypts the flag is a block of machine code executed on the fly, which a decompiler sees only as data.

## Status

Solved. Full technical write-up below.

## Analysis

`run_microcode` copies a short hand-written byte sequence, `MICROCODE`, into an
executable `mmap`'d page via `mprotect`, and calls it as a function pointer with the
ciphertext and its length as arguments. Because this routine only exists as raw machine
code built at runtime, a decompiler sees `MICROCODE` purely as opaque data, never as a
function. Disassembling those bytes by hand shows a simple in-place loop: for every byte,
`b = (b ^ 0x5a) - 0x11`.

## Exploitation

```python
cipher = bytes.fromhex("3f03d62e1b2f18221b2a2e1b241b2a2f1fdf1bded4")
flag = bytes(((b ^ 0x5a) - 0x11) & 0xff for b in cipher)
print(flag.decode())
```

## Flag

```
TH{c0d1g0_c0m0_d4t0s}
```
