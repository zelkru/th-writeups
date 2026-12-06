# Construida en la Pila

**Category:** Reversing  
**Points:** 100  
**Difficulty:** easy  
**Date solved:** 2026-12-06  
**Connection:** Static files only  

## Challenge statement

Incident response recovered `verificador`, a small Linux program that asks for a password and only answers Correct or Incorrect. Running `strings` on it finds nothing interesting, yet the program clearly knows the right password. Find out which password it expects by reading what `main` does.

## Status

Solved. Full technical write-up below.

## Analysis

`main` builds the expected password on the stack byte by byte with individual `movb`
instructions, then XORs every byte with a constant key (`0x9d`) in a loop before
comparing it against the user's input with `strlen`. Since the password is assembled at
runtime and never stored as a contiguous string, `strings` finds nothing, but reading
the `movb` immediates directly from the disassembly recovers the ciphertext.

## Exploitation

```python
ciphertext = bytes([
    0xc9, 0xd5, 0xe6, 0xf8, 0xf1, 0xc2, 0xe9, 0xf8, 0xe5, 0xe9, 0xf2, 0xc2,
    0xee, 0xf8, 0xc2, 0xfc, 0xef, 0xf0, 0xfc, 0xc2, 0xf8, 0xf3, 0xc2, 0xf1,
    0xfc, 0xc2, 0xed, 0xf4, 0xf1, 0xfc, 0xc2, 0xab, 0xa9, 0xe0,
])
print(bytes(b ^ 0x9d for b in ciphertext).decode())
```

## Flag

```
TH{el_texto_se_arma_en_la_pila_64}
```
