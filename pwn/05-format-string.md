# Format String

**Category:** Pwn  
**Points:** 100  
**Difficulty:** easy  
**Date solved:** 2026-12-07  
**Connection:** nc chals.tropicalhunters.com 9004  

## Challenge statement

The service prints your message with printf and then asks for two keys in hexadecimal. If you can read the keys the program itself holds in memory, it hands you the flag.

## Status

Solved. Full technical write-up below.

## Analysis

The program derives two keys from `getpid()` (`key1 = pid ^ 0x13579bdf`,
`key2 = key1 ^ 0x2468ace0`) and calls `printf(user_message, key1, key2)`. Since the
"message" is fully controlled by the user, sending the format string `%x %x` itself
makes `printf` consume those two values from registers (`rsi`, `rdx`) and print them in
hexadecimal. The program then asks for those same keys via `scanf("%x %x", ...)` to
validate them.

## Exploitation

See `solve.py`:

1. Send `"%x %x\n"` as the message, receiving `key1 key2` in hex.
2. Send those same two hex values back as the answer to `scanf`; the program validates
   them and prints the flag.

```bash
python3 solve.py chals.tropicalhunters.com 9004
```

## Flag

```
TH{VlLhSX4IY89DXTZoBZAk3gml}
```
