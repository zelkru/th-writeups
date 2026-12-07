# Signed Conversion

**Category:** Pwn  
**Points:** 50  
**Difficulty:** very easy  
**Date solved:** 2026-12-07  
**Connection:** nc chals.tropicalhunters.com 9006  

## Challenge statement

The registration rejects groups larger than 16 people, but the comparison is signed and the later conversion is not. Find the amount that passes the filter and becomes huge.

## Status

Solved. Full technical write-up below.

## Analysis

`main` reads an integer with `atoi()` and runs two checks on the same value `n`:

1. `if (n > 16) reject`, a signed comparison (`jle`), so any negative value passes.
2. `cdqe` sign-extends `n` to 64 bits and compares `n <= 999` with `jbe`, an unsigned
   comparison. A sign-extended negative value (`-1` becomes
   `0xFFFFFFFFFFFFFFFF`) is enormous as unsigned, so it also passes this check and falls
   through to `print_flag()`.

## Exploitation

```bash
printf -- '-1\n' | nc chals.tropicalhunters.com 9006
```

## Flag

```
TH{4GNGl3id7znVhQ0uWT3MGxGD}
```
