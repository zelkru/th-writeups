# Alien Signal

**Category:** Reversing  
**Points:** 100  
**Difficulty:** easy  
**Date solved:** 2026-12-06  
**Connection:** Static files only  

## Challenge statement

An intercepted alien transmission is encrypted with XOR. The printed bytes are already encrypted; the key is a value inside the code, not a string.

## Status

Solved. Full technical write-up below.

## Analysis

`decode_message` XORs each byte of a 17-byte `signal_bytes` buffer with a single-byte
key returned by `xor_key()`, a function that simply returns the constant `0x5c`. The
same transform printed at runtime is its own inverse, so applying it offline to the raw
bytes in `.rodata` recovers the message without running the program.

## Exploitation

```python
signal_bytes = bytes.fromhex("0814270f6d3b32683003 3a6c2932387d21".replace(" ", ""))
key = 0x5c
print(bytes(b ^ key for b in signal_bytes).decode())
```

## Flag

```
TH{S1gn4l_f0und!}
```
