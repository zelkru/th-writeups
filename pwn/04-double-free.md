# Double Free

**Category:** Pwn  
**Points:** 200  
**Difficulty:** medium  
**Date solved:** 2026-12-07  
**Connection:** nc chals.tropicalhunters.com 9009  

## Challenge statement

A badge allocator reuses freed slots, but does not check whether a slot was already free. Free the same slot twice and make two badges share memory.

## Status

Solved. Full technical write-up below.

## Analysis

`next_slot` starts at 1, so the only index `release_slot()` accepts as input is 0.
`release_slot()` never checks whether a slot is already in the free list, only whether
the index is valid and whether the list is not full (max 2). Freeing slot 0 twice
(`0 0`) leaves the free list as `[0, 0]`. The next two calls to `allocate_slot()` pop
that list in LIFO order and both return index 0, meaning both "badges" get the same
pointer (`&slots[0]`), so `ptr1 == ptr2`.

The program sets `*ptr2 = 0`, asks for a new value, writes it to `*ptr1` (the same
address), and then compares `*ptr2 == 1337`. Since both point at the same byte, writing
`1337` directly satisfies the check.

## Exploitation

```bash
printf '0 0\n1337\n' | nc chals.tropicalhunters.com 9009
```

## Flag

```
TH{hOFCRDxLA7lQWmtlgevzLsu2}
```
