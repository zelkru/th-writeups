# Tree

**Category:** Reversing  
**Points:** 350  
**Difficulty:** hard  
**Date solved:** 2026-12-06  
**Connection:** Static files only  

## Challenge statement

Four subroutines each print a piece of the flag, but the program never calls them, and some check a register that must be modified to pass.

## Status

Solved. Full technical write-up below.

## Analysis

Four functions, `stage1` through `stage4`, each print a piece of the flag (XORed with
`0x5a`) through a shared `emit` helper, but `main` never calls any of them. `stage1` has
no guard and always runs; `stage2` requires its argument to equal `0x1337`; `stage3`
requires `0xbeef`; `stage4` requires two arguments, `10` and `11`. None of this needs a
live debugger session: reading each stage's XOR-encoded literal bytes directly from
`.rodata` reconstructs the flag offline, in the same order the stages would print it.

## Exploitation

```python
enc3 = [0x0e, 0x12, 0x21, 0x29, 0x6e]   # stage1
enc2 = [0x36, 0x2e, 0x6e, 0x05, 0x23]   # stage2
enc1 = [0x05, 0x2a, 0x6e, 0x28, 0x39]   # stage3
enc0 = [0x32, 0x69, 0x6e, 0x27]         # stage4

def dec(chunk):
    return bytes(b ^ 0x5a for b in chunk)

flag = dec(enc3) + dec(enc2) + dec(enc1) + dec(enc0)
print(flag.decode())
```

## Flag

```
TH{s4lt4_y_p4rch34}
```
