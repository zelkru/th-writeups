# Serpiente Compilada

**Category:** Reversing  
**Points:** 100  
**Difficulty:** easy  
**Date solved:** 2026-12-06  
**Connection:** Static files only  

## Challenge statement

A compromised system yielded a small password checker written in Python. The source was deleted and only the compiled file, `serpiente.pyc` (Python 3.12), survived, along with a colleague's disassembly in `serpiente_dis.txt`. Understand what the checker does and recover the password it accepts.

## Status

Solved. Full technical write-up below.

## Analysis

The provided disassembly of `serpiente.pyc` shows `verificar(clave)` checking the input
length against a fixed ciphertext tuple, `CIFRADO`, and then, for every index `i` and
character `c`, verifying that `ord(c) ^ ((i*7 + 3) & 255) == CIFRADO[i]`. This is a
straightforward position-dependent XOR, directly invertible.

## Exploitation

```python
CIFRADO = (87, 66, 106, 125, 115, 121, 79, 77, 79, 39, 42, 63, 51, 59, 58, 24, 18,
           23, 227, 225, 234, 248, 194, 215, 206, 237, 213, 165, 162, 145, 230, 228, 158)
flag = "".join(chr(c ^ ((i * 7 + 3) & 255)) for i, c in enumerate(CIFRADO))
print(flag)
```

## Flag

```
TH{el_bytecode_tambien_se_lee_38}
```
