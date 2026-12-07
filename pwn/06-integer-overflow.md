# Integer Overflow

**Category:** Pwn  
**Points:** 100  
**Difficulty:** easy  
**Date solved:** 2026-12-07  
**Connection:** nc chals.tropicalhunters.com 9007  

## Challenge statement

You owe an enormous amount and can only pay between 0 and 100. The sum is carried out in unsigned 32 bits. Choose the payment that makes the total wrap around to zero.

## Status

Solved. Full technical write-up below.

## Analysis

The debt is fixed at `0xfffffff0` (4294967280) as an unsigned 32-bit integer. The
payment (0 to 100) is added to that debt in 32 bits, and success requires the
resulting total to be `<= 9`. Since `0xfffffff0 + 16 = 0x100000000`, which overflows to
0 in 32 bits, paying 16 (or any value between 16 and 25) settles the debt through
overflow.

## Exploitation

```bash
printf '16\n' | nc chals.tropicalhunters.com 9007
```

## Flag

```
TH{4WlMGgczl5uyXw0HXje5IGQv}
```
