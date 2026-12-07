# Time Of Check To Time Of Use

**Category:** Pwn  
**Points:** 350  
**Difficulty:** hard  
**Date solved:** 2026-12-07  
**Connection:** nc chals.tropicalhunters.com 9010  

## Challenge statement

A document vault only allows reading public files. Before reading one, it checks that it is public and, after a pause, reopens it. Your session can be used from several connections at once. Make it read the secret.

## Status

Solved. Full technical write-up below.

## Analysis

`cmd_read` runs `lstat()` on the file (checking that it is a regular file, not a
symlink) and `fopen()`s it to confirm its content is `PUBLIC`. It then prints a message,
calls `sleep(3)`, and reopens the same path without revalidating anything, this time
comparing it against `SECRET` to hand out the flag. Since the service allows several
connections to share the same session, the file can be replaced by another connection
during those three seconds. In addition, `cmd_link` calls `symlink()` on a temporary
file and then `rename()`s it onto the destination name, which atomically replaces any
existing file, regular or not, with the symlink.

## Exploitation

Two connections sharing the same session, see `race.py`:

1. Connection A: `write foo PUBLIC`, `write secret SECRET`.
2. Connection B: joins with the same session.
3. Connection A: `read foo`, passes the first check, and enters the 3-second sleep.
4. During those 3 seconds, Connection B: `link foo secret`, atomically replacing `foo`
   with a symlink to `secret`.
5. Connection A wakes up, reopens `foo` (now a symlink to `secret`), reads `SECRET`, and
   receives the flag.

```bash
python3 race.py chals.tropicalhunters.com 9010 mi_sesion_unica
```

## Flag

```
TH{RLnl6YM4uxOq7SPjS7nTuebU}
```
