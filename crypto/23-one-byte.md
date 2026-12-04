# One Byte

**Category:** Crypto  
**Points:** 50  
**Difficulty:** very easy  
**Date solved:** 2026-12-04  
**Connection:** Static files only  

## Challenge statement

A message encrypted with XOR. The key is quite short.

## Status

Solved. Full technical write-up below.

## Analysis

The ciphertext is XOR-encrypted with a single repeating byte, the simplest possible
key. With only 256 possible keys, every one can be tried directly and scored by
whether the result is readable and matches the expected flag format.

## Exploitation

```python
ct = bytes.fromhex(open("message.txt").read().strip())
for key in range(256):
    pt = bytes(b ^ key for b in ct)
    if pt.startswith(b"TH{") and pt.endswith(b"}"):
        print(key, pt)
```

Key `145` produces the flag.

## Flag

```
TH{256_tr13s_1s_n0th1ng}
```
