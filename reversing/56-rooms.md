# Rooms

**Category:** Reversing  
**Points:** 200  
**Difficulty:** medium  
**Date solved:** 2026-12-06  
**Connection:** Static files only  

## Challenge statement

An explorer walks through ten rooms, each a function hiding a differently encoded piece of the flag (XOR, base64, ROT13, hex, and so on). The program never prints it.

## Status

Solved. Full technical write-up below.

## Analysis

`assemble_flag` calls ten `room_NN` functions in sequence, each decoding a short chunk
of its own `.rodata` bytes with a different, simple scheme (XOR with a constant, byte
subtraction, Base64, byte-order reversal, index-dependent XOR, ROT13, bitwise NOT, hex
decoding, and a bit rotation), and writing its result into the next slice of the output
buffer. None of the rooms print anything; the flag only exists assembled in memory.

## Exploitation

```python
import base64

def rotr8(v, n):
    return ((v >> n) | (v << (8 - n))) & 0xff

room01 = bytes(b ^ 0x5a for b in [0x0e, 0x12])                    # XOR 0x5a
room02 = bytes(b - 0x10 for b in [0x8b, 0x75])                    # subtract 0x10
room03 = base64.b64decode("eHA=")                                 # Base64
room04 = bytes([0x6c, 0x30])                                      # e.6 reversed
room05 = bytes(b ^ i for i, b in enumerate([0x72, 0x35]))         # XOR index
room06 = "".join(
    chr((ord(c) - 97 + 13) % 26 + 97) for c in bytes([0x61, 0x71]).decode()
).encode()                                                        # ROT13
room07 = bytes((~b) & 0xff for b in [0xcf, 0xa0])                 # bitwise NOT
room08 = bytes.fromhex("7334")                                    # hex decode
room09 = bytes(rotr8(b, 3) for b in [0x63, 0xa1])                 # rotate right 3
room10 = bytes(b + 0x25 for b in [0x4e, 0x58])                    # add 0x25

flag = room01 + room02 + room03 + room04 + room05 + room06 + room07 + room08 + room09 + room10
print(flag.decode())
```

## Flag

```
TH{expl0r4nd0_s4l4s}
```
