# Stargazer

**Category:** Reversing  
**Points:** 100  
**Difficulty:** easy  
**Date solved:** 2026-12-06  
**Connection:** Static files only  

## Challenge statement

A telescope observes a starry sky. The flag is in plain text inside the binary, but `strings` will not reveal it, since it is likely built at runtime.

## Status

Solved. Full technical write-up below.

## Analysis

`main` builds the flag directly on the stack with a sequence of single-byte `mov`
instructions before ever printing anything, which is why `strings` finds nothing: the
flag is never stored contiguously in the binary's data, only assembled in memory at
runtime. Reading the literal byte values written to each stack offset in the
disassembly of `main` reconstructs the string.

## Exploitation

```python
flag = bytes([
    0x54, 0x48, 0x7b, 0x30, 0x62, 0x73, 0x65, 0x72, 0x76, 0x34, 0x5f, 0x79,
    0x5f, 0x33, 0x6e, 0x63, 0x75, 0x33, 0x6e, 0x74, 0x72, 0x61, 0x7d,
]).decode()
print(flag)
```

## Flag

```
TH{0bserv4_y_3ncu3ntra}
```
