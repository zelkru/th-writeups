# Empaquetado

**Category:** Reversing  
**Points:** 100  
**Difficulty:** easy  
**Date solved:** 2026-12-06  
**Connection:** Static files only  

## Challenge statement

An audit at PixelWorks turned up a Linux executable called `empaquetado` on the backup server. Running it asks for a numeric access code. The team found almost no readable strings inside the file, as if the program were empty inside, even though it runs perfectly. Find the access code and obtain the secret the program shows when it receives it, using only the binary.

## Status

Solved. Full technical write-up below.

## Analysis

The binary is packed with UPX, which is why almost no readable strings or code show up
in a static view: the real program only exists decompressed, in memory, at runtime. The
unpacked `main` checks the numeric code with `code*7 + 1337 == K` for a fixed 64-bit
constant `K`, then derives the 41-character flag by, for each index `i`, XORing byte
`i mod 8` of the little-endian 8-byte `code` value against a lookup table stored in the
unpacked data segment.

## Exploitation

Since direct `/proc/<pid>/mem` access requires attaching from a parent process (blocked
by `ptrace_scope`), run the packed binary under `gdb` directly and catch the first `read`
syscall, which only fires after UPX's stub has fully decompressed the original program
into memory:

```bash
gdb -q -batch \
  -ex "catch syscall read" \
  -ex "run < /dev/zero" \
  -ex "dump memory unpacked.bin 0x1000000 0x1052000" \
  ./empaquetado
```

```python
K = 0x89621231f0843af1
MOD = 1 << 64
code = ((K - 1337) * pow(7, -1, MOD)) % MOD
print(code)  # 1414213562373095048

data = open("unpacked.bin", "rb").read()
table = data[0x1047a80 - 0x1000000 : 0x1047a80 - 0x1000000 + 0x29]
code_bytes = code.to_bytes(8, "little")
flag = bytes(code_bytes[i % 8] ^ table[i] for i in range(0x29))
print(flag.decode())
```

Feeding `1414213562373095048` into the running binary prints the same flag, confirming
the derivation.

## Flag

```
TH{los_programas_tambien_se_comprimen_91}
```
