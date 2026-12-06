# KeyForge

**Category:** Reversing  
**Points:** 350  
**Difficulty:** hard  
**Date solved:** 2026-12-06  
**Connection:** Static files only  

## Challenge statement

The program forges a key and decrypts the flag, but first waits seven days. A debugger is needed to reach the decryption step without waiting a week.

## Status

Solved. Full technical write-up below.

## Analysis

`main` calls `sleep(604800)` (seven days) before decrypting the flag, but the decryption
in `decrypt()` and the per-byte `subkey()` derivation are entirely deterministic
functions of the byte index, with no dependency on wall-clock time or randomness. The
seven-day wait is therefore cosmetic: reading the ciphertext and key table directly from
the binary and reimplementing the exact arithmetic (a running XOR against the previous
ciphertext byte, a per-index rotation, a linear subtraction, and a final XOR with a
rotating subkey derived from a 16-byte table) reproduces the plaintext instantly.

## Exploitation

```python
K = bytes.fromhex("3fa2175cd48b6629f14e903ac71d825b")
CIPHER = bytes.fromhex("b9046a8003b24c79c7fd7e8be48deeadecd3260362")

def rotl8(v, n):
    return ((v << n) | (v >> (8 - n))) & 0xff

def rotr8(v, n):
    return ((v >> n) | (v << (8 - n))) & 0xff

def subkey(i):
    return (rotl8(K[(5 * i + 3) % 16], (i % 5) + 1) ^ K[i % 16]) & 0xff

out = bytearray()
prev = 0xa5
for i, c in enumerate(CIPHER):
    v = rotr8(c ^ prev, (i % 7) + 1)
    v = (v - 7 * i - 0x3b) & 0xff
    v ^= subkey(i)
    out.append(v)
    prev = c
print(bytes(out).decode())
```

## Flag

```
TH{s4lt4nd0_3l_r3l0j}
```
