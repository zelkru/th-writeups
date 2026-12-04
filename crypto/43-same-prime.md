# Same Prime

**Category:** Crypto  
**Points:** 100  
**Difficulty:** easy  
**Date solved:** 2026-12-04  
**Connection:** Static files only  

## Challenge statement

RSA with a 1024-bit modulus. The prime generator had a bug.

## Status

Solved. Full technical write-up below.

## Analysis

RSA normally uses two distinct primes `p` and `q` with `n = p * q`. Here the key
generator reused the same prime for both, so `n = p^2` is a perfect square. Recovering
`p` is then a plain integer square root, after which the private key follows exactly
as in standard RSA with `p` and `q` both equal to that root.

## Exploitation

```python
import math

p = math.isqrt(n)
assert p * p == n
phi = p * (p - 1)
d = pow(e, -1, phi)
m = pow(c, d, n)
print(m.to_bytes((m.bit_length() + 7) // 8, "big"))
```

## Flag

```
TH{sqr00t_g1v3s_y0u_p}
```
