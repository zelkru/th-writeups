# Layers

**Category:** Crypto  
**Points:** 50  
**Difficulty:** very easy  
**Date solved:** 2026-12-04  
**Connection:** Static files only  

## Challenge statement

There is no key in this challenge. Only layers.

## Status

Solved. Full technical write-up below.

## Analysis

The provided note is a single string with no key anywhere in the challenge, only the
hint that it is built from layers. Inspecting the string shows it is composed
exclusively of hexadecimal digits, which decodes to a second string built exclusively
from the Base64 alphabet. Decoding that layer in turn produces a string using only
uppercase letters, digits 2 through 7, and padding `=`, the alphabet of Base32.

## Exploitation

Peel the layers in order: hex decode, then Base64 decode, then Base32 decode.

```python
import base64
s = open("note.txt").read().strip()
d1 = bytes.fromhex(s)
d2 = base64.b64decode(d1)
flag = base64.b32decode(d2)
print(flag)
```

Each step was identified by checking which charset the intermediate string belonged to
(hex digits only, then the Base64 alphabet only) before applying the next decode.

## Flag

```
TH{thr33_l4y3rs_z3r0_k3ys}
```
