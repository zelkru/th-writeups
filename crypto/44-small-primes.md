# Small Primes

**Category:** Crypto  
**Points:** 50  
**Difficulty:** very easy  
**Date solved:** 2026-12-04  
**Connection:** Static files only  

## Challenge statement

RSA, but someone skimped on the size of the primes.

## Status

Solved. Full technical write-up below.

## Analysis

RSA with a modulus of only 128 bits is far too small for its factors to resist
Pollard's rho algorithm, which finds a non-trivial factor in a fraction of a second
for moduli this size.

## Exploitation

```python
import math, random

def pollard_rho(n):
    x = y = random.randint(2, n - 1)
    c = random.randint(1, n - 1)
    d = 1
    while d == 1:
        x = (x * x + c) % n
        y = (y * y + c) % n
        y = (y * y + c) % n
        d = math.gcd(abs(x - y), n)
    return d

p = pollard_rho(n)
q = n // p
phi = (p - 1) * (q - 1)
d = pow(e, -1, phi)
m = pow(c, d, n)
print(m.to_bytes((m.bit_length() + 7) // 8, "big"))
```

## Flag

```
TH{f4ct0rdb}
```
