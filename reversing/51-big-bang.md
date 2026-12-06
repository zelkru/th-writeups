# Big Bang

**Category:** Reversing  
**Points:** 50  
**Difficulty:** very easy  
**Date solved:** 2026-12-06  
**Connection:** Static files only  

## Challenge statement

Every great destiny starts with a single point. Run the binary and the universe keeps a secret inside the executable itself.

## Status

Solved. Full technical write-up below.

## Analysis

The flag is stored as a plain ASCII string in the binary, no encoding at all; running it
and watching the animation is a red herring, since the same string is visible with
`strings` on the executable.

## Exploitation

```bash
strings bigbang | grep 'TH{'
```

## Flag

```
TH{B4by_st3ps}
```
