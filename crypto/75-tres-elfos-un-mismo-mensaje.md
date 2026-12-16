# Tres Elfos, Un Mismo Mensaje

**Category:** Crypto  
**Points:** 200  
**Difficulty:** medium  
**Date solved:** 2026-12-16  
**Connection:** Static files only  

## Challenge statement

The workshop's mail server intercepted three emails from the Boss of the Troublemakers. They went to three different elves in the gang, and all three carry the same order, the Boss says so himself, overconfident as ever. Each copy is encrypted with its own elf's RSA public key, and the keys are large. Security says a single copy is hopeless, but there is not one copy: there are three. Recover the order from `ordenes.txt`.

## Status

Solved. Full technical write-up below.

## Analysis

`ordenes.txt` is a plaintext dump of three RSA-encrypted copies of the same
message: `(n1, e1, c1)`, `(n2, e2, c2)`, `(n3, e3, c3)`. All three exponents
are `e = 3`, the three moduli are distinct, and the note explicitly admits
there is no padding ("para qué complicarse"). That combination is the
textbook setup for Håstad's broadcast attack: when the same message `m` is
RSA-encrypted unpadded under the same small exponent `e` for `e` or more
different moduli, `m^e` can be recovered exactly via the Chinese Remainder
Theorem, because `m^e < n1 * n2 * n3` holds as long as `m` is smaller than
any single modulus.

## Exploitation

Combine the three ciphertexts with CRT to recover `m^3 mod (n1 n2 n3)`, then
take an exact integer cube root (no modular reduction needed, since the true
`m^3` never exceeded the product of the moduli).

```python
n1, e1, c1 = ...  # from ordenes.txt
n2, e2, c2 = ...
n3, e3, c3 = ...

moduli = [n1, n2, n3]
residues = [c1, c2, c3]

M = 1
for n in moduli:
    M *= n

x = 0
for ni, ri in zip(moduli, residues):
    Mi = M // ni
    x = (x + ri * Mi * pow(Mi, -1, ni)) % M

def icbrt(n):
    lo, hi = 0, 1 << ((n.bit_length() // 3) + 2)
    while lo < hi:
        mid = (lo + hi + 1) // 2
        lo, hi = (mid, hi) if mid**3 <= n else (lo, mid - 1)
    return lo

m = icbrt(x)
assert m ** 3 == x
print(m.to_bytes((m.bit_length() + 7) // 8, "big").decode())
```

The recovered order reads: "Turnos de guardia en la cabaña junto a las
antenas, a la orilla de la Interamericana", the guard schedule and exact
location of the hideout, followed by the flag.

## Flag

```
TH{tres_elfos_un_teorema_62}
```
