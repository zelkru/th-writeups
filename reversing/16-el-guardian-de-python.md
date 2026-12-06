# El Guardian de Python

**Category:** Reversing  
**Points:** 50  
**Difficulty:** very easy  
**Date solved:** 2026-12-06  
**Connection:** Static files only  

## Challenge statement

A small Python program acts as a guardian behind a secret door, asking for a password and rejecting anyone who does not type the right one. Its author left the full source code, `guardian.py`, out in the open, confident that the password is not written in it. Read the guardian's code, understand how it checks what you type, and find the password.

## Status

Solved. Full technical write-up below.

## Analysis

`guardian.py` reverses the attempted password and Base64-encodes it, then compares the
result against a fixed Base64 string. The author's confidence that "the password is not
written in it" is misplaced: the stored secret is still a reversible transform of the
real password, not the password itself, so reversing the transform recovers it directly.

## Exploitation

```python
import base64
secreto = "fTcyX2F0cmV1cF9hbF9lcmJhX29naWRvY19sZV9yZWVse0hU"
volteado = base64.b64decode(secreto).decode()
print(volteado[::-1])
```

## Flag

```
TH{leer_el_codigo_abre_la_puerta_27}
```
