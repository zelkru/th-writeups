# Polyalphabet

**Category:** Crypto  
**Points:** 100  
**Difficulty:** easy  
**Date solved:** 2026-12-04  
**Connection:** Static files only  

## Challenge statement

A long message encrypted with a short keyword that repeats. Three hundred years ago this was called unbreakable.

## Status

Solved. Full technical write-up below.

## Analysis

A long ciphertext is encrypted with a Vigenere cipher: a short keyword repeating over
the whole message, shifting each letter by the corresponding keyword letter. The key
length is unknown, but Vigenere ciphertext leaks it through repeated letter frequency
once split by residue class modulo the key length.

## Exploitation

For each candidate key length L, split the ciphertext into L interleaved streams (all
characters at position `i mod L == j`). Each stream is a plain Caesar shift of the
underlying plaintext, so its letter frequencies should resemble Spanish/English
letter frequencies for the correct shift. Score every shift of every stream with a
chi-squared statistic against expected letter frequencies, and pick the shift that
minimizes it; sum the best scores across all L streams to score the candidate key
length itself.

```python
from collections import Counter

EXPECTED = {...}  # standard English letter frequencies

def chi2_score(text):
    best = (None, float("inf"))
    n = len(text)
    for shift in range(26):
        shifted = [(ord(c) - ord('A') - shift) % 26 for c in text]
        counts = Counter(shifted)
        score = sum((counts.get(i, 0) - EXPECTED[i] * n) ** 2 / (EXPECTED[i] * n or 1)
                     for i in range(26))
        if score < best[1]:
            best = (shift, score)
    return best

for L in range(1, 20):
    total = 0
    key = []
    for j in range(L):
        stream = ciphertext[j::L]
        shift, score = chi2_score(stream)
        key.append(shift)
        total += score
    # L = 6 minimizes total, with key bytes spelling XNJSFE
```

Key length 6 gives the lowest aggregate score, and the recovered per-position shifts
spell the keyword `XNJSFE`. Decrypting the full ciphertext with that repeating key
yields readable text ending in the flag.

## Flag

```
TH{p0ly_m34ns_m4ny_4lph4b3ts}
```
