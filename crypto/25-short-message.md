# Short Message

**Category:** Crypto  
**Points:** 200  
**Difficulty:** medium  
**Date solved:** 2026-12-04  
**Connection:** Static files only  

## Challenge statement

RSA with a 2048-bit modulus that nobody is going to factor. You only have n, e, and c.

## Status

Solved. Full technical write-up below.

## Analysis

RSA with a 2048-bit modulus is unbreakable by factoring, but the public exponent is
`e = 3` and the message is short relative to the modulus. If the plaintext integer
`m` satisfies `m^3 < n` (no modular wraparound happened during encryption), then
`c = m^3` exactly over the integers, and `m` can be recovered with a plain integer
cube root, no RSA private key needed.

## Exploitation

```python
def icbrt(x):
    lo, hi = 0, 1 << ((x.bit_length() // 3) + 2)
    while lo < hi:
        mid = (lo + hi + 1) // 2
        lo = mid if mid ** 3 <= x else lo
        hi = hi if mid ** 3 <= x else mid - 1
    return lo

m = icbrt(c)
assert m ** 3 == c
print(m.to_bytes((m.bit_length() + 7) // 8, "big"))
```

The cube root is exact on the first try, confirming no padding and no wraparound.

## Flag

```
TH{sm4ll_3_4nd_n0_p4dd1ng}
```
