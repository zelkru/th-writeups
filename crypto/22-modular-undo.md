# Modular Undo

**Category:** Crypto  
**Points:** 100  
**Difficulty:** easy  
**Date solved:** 2026-12-04  
**Connection:** Static files only  

## Challenge statement

A secret number was multiplied by a, had b added to it, and was reduced modulo a prime p. You have every value except the secret.

## Status

Solved. Full technical write-up below.

## Analysis

A secret integer was transformed with `c = (a * secret + b) mod p` for a public prime
`p` and public `a`, `b`, `c`. This is a linear congruence: inverting it only requires
the modular inverse of `a` modulo `p`, which exists because `p` is prime and `a` is
not a multiple of it.

## Exploitation

```python
secret = ((c - b) * pow(a, -1, p)) % p
flag = secret.to_bytes((secret.bit_length() + 7) // 8, "big")
print(flag)
```

## Flag

```
TH{d1v1d1ng_1s_mult1ply1ng_by_th3_1nv3rs3}
```
