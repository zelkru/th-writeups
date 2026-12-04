# Repeat After Me

**Category:** Crypto  
**Points:** 100  
**Difficulty:** easy  
**Date solved:** 2026-12-04  
**Connection:** Static files only  

## Challenge statement

A flag encrypted with XOR and a multi-byte key that repeats. You already know what a flag looks like.

## Status

Solved. Full technical write-up below.

## Analysis

The ciphertext is XOR-encrypted with a repeating key longer than a single byte. The
key length is not given, but the plaintext is known to be a flag: it starts with
`TH{` and ends with `}`. Those four known plaintext bytes constrain the key bytes at
their respective positions modulo the (unknown) key length, for any key length for
which the positions 0, 1, 2, and the last index do not collide inconsistently.

## Exploitation

For each candidate key length `L` from 1 upward, derive the key bytes at the residues
fixed by the known plaintext (`0`, `1`, `2`, and `len(ct)-1`, each taken mod `L`). For
the remaining residues, intersect, across every ciphertext byte sharing that residue,
the set of key bytes that would decrypt it to a printable ASCII character. If that
intersection stays small enough, brute-force the remaining combinations and keep the
one that decrypts the whole ciphertext to printable text starting with `TH{` and
ending with `}`.

```python
import itertools

ct = bytes.fromhex(open("ciphertext.txt").read().strip())
n = len(ct)
known = {0: ord('T'), 1: ord('H'), 2: ord('{'), n - 1: ord('}')}
printable = set(range(0x20, 0x7f))

for L in range(1, n):
    key_known = {}
    ok = True
    for pos, pc in known.items():
        j = pos % L
        kb = ct[pos] ^ pc
        if j in key_known and key_known[j] != kb:
            ok = False
            break
        key_known[j] = kb
    if not ok:
        continue
    unknown = [j for j in range(L) if j not in key_known]
    cand = {}
    for j in unknown:
        positions = [p for p in range(n) if p % L == j]
        s = None
        for p in positions:
            poss = {ct[p] ^ ch for ch in printable}
            s = poss if s is None else s & poss
        cand[j] = s
    total = 1
    for s in cand.values():
        total *= len(s)
    if total > 2_000_000:
        continue
    for combo in itertools.product(*cand.values()):
        key = [0] * L
        for j, kb in key_known.items():
            key[j] = kb
        for j, kb in zip(unknown, combo):
            key[j] = kb
        out = bytes(ct[i] ^ key[i % L] for i in range(n))
        if all(32 <= b < 127 for b in out) and out[:3] == b"TH{" and out[-1:] == b"}":
            print(L, bytes(key), out)
```

Key length 4 (`qfil`) is the only one producing a fully printable match.

## Flag

```
TH{th3_l4st_byt3_c0unts_t00}
```
