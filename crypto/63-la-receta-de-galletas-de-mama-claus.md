# La Receta de Galletas de Mama Claus

**Category:** Crypto  
**Points:** 50  
**Difficulty:** very easy  
**Date solved:** 2026-12-04  
**Connection:** Static files only  

## Challenge statement

Someone broke into the recipe book backup and tampered with the card for Mama Claus's gingerbread cookies, which she scrambled with her old typewriter following a method she no longer remembers, except for a hint written at the top of the card. Recover the full recipe from `receta_cifrada.txt`, along with any margin notes left by the intruder.

## Status

Solved. Full technical write-up below.

## Analysis

The recipe card between the `INICIO DE LA FICHA` / `FIN DE LA FICHA` markers is
encrypted; the surrounding letter is plain text. The letter describes "a typewriter
with two wheels: one multiplies the letters, and the other shifts them", configured
following a rule from the grandmother: "always five cups of flour for every eight of
sugar." That description is an affine cipher, `c = (a * p + b) mod 26`, applied only
to letters (accentless, uppercase and lowercase handled the same way, digits and
punctuation left untouched), with `a = 5` (multiplies) and `b = 8` (shifts).

## Exploitation

Decrypting an affine cipher only needs the modular inverse of `a` modulo 26:

```python
a, b = 5, 8
a_inv = pow(a, -1, 26)

def decrypt_char(ch):
    if ch.isupper():
        return chr((a_inv * (ord(ch) - 65 - b)) % 26 + 65)
    if ch.islower():
        return chr((a_inv * (ord(ch) - 97 - b)) % 26 + 97)
    return ch

ficha = extract_between(text, "INICIO DE LA FICHA", "FIN DE LA FICHA")
print("".join(decrypt_char(c) for c in ficha))
```

Decrypting only the fenced section recovers the full gingerbread recipe in readable
Spanish, along with a margin note signed "Los Traviesos" that contains the flag
directly.

## Flag

```
TH{la_receta_afin_de_mama_claus_92}
```
