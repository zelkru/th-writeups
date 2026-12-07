# Preopened Descriptor

**Category:** Pwn  
**Points:** 100  
**Difficulty:** easy  
**Date solved:** 2026-12-07  
**Connection:** nc chals.tropicalhunters.com 9011  

## Challenge statement

You cannot open new files, but the program already left one open with the secret. Pick the right descriptor to read it.

## Status

Solved. Full technical write-up below.

## Analysis

The program opens a `tmpfile()` holding the flag, calls `dup2(fileno(tmp), 7)` to
duplicate that descriptor onto fd 7, then checks whether `fileno(tmp) == 7`. Since the
tmpfile's original fd was never 7, that check fails, and the program calls
`fclose(tmp)` on the original fd. That does not close fd 7, which remains a valid
reference to the same open file. The program then lets the user freely choose which
descriptor to read (3 to 9).

## Exploitation

```bash
printf '7\n' | nc chals.tropicalhunters.com 9011
```

## Flag

```
TH{5KZMjn51mOCC2bjnTxCVJpfq}
```
