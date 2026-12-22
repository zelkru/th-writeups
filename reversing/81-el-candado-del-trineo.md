# El Candado del Trineo

**Category:** Reversing  
**Points:** 350  
**Difficulty:** hard  
**Date solved:** 2026-12-22  
**Connection:** Static files only  

## Challenge statement

Krampus locked the sleigh with a small device that asks for a password and gives up no hint if you get it wrong. The reindeer say that inside it builds a kind of little machine that chews the password with odd steps, named after frost and mist, and only opens if everything lines up. Take that machine apart, work out the password it expects, and read what it keeps inside.

## Status

Solved. Full technical write-up below.

## Analysis

`candado` is a statically linked, stripped, Clang/musl x86-64 ELF with no
network service, just a local password check. It is not a PIE, so every
address in the disassembly is an absolute virtual address, and the file
offset for any of them is simply `vaddr - 0x1000000` (the first `LOAD`
segment starts at file offset 0, vaddr `0x1000000`).

Tracing `main` (`objdump -d`, no symbols but straightforward control flow):

```c
read(0, buf, 1024);
strip_trailing_newline(buf);          // drops \n / \r\n
if (strlen(buf) != 16) { puts("Candado cerrado."); exit(1); }
if (!check(buf)) { puts("Candado cerrado."); exit(1); }
for (i = 0; i < 0x77; i++)
    putchar(ciphertext[i] ^ buf[i % 16]);   // flag, repeating-XOR with the password
```

So the flag is 0x77 (119) bytes, stored at rodata offset `0x200`, XORed with
the 16-byte password repeated over its length, and only printed once
`check()` (at `0x1013860`) approves the input: no flag bytes leak on a wrong
guess.

`check()` is the "little machine with frost and mist steps" from the
statement: a tiny bytecode interpreter. Its rodata layout:

- `0x1000277`: the program, a sequence of opcode bytes ending in `0xff`:
  `10 11 12 13 14 ff`, i.e. 5 steps, opcodes `0x10..0x14`.
- a 5-entry jump table at `0x10001d0` dispatches `opcode - 0x10` (0..4) to 5
  handlers.
- four 16-byte tables, one per password byte index `i` (0..15), each used by
  one handler: `table_xor1` at `0x1000280`, `table_add` at `0x1000290`,
  `table_xor2` at `0x10002a0`, `table_expected` at `0x10002b0`.

For every password byte `i`, the same 5-step program runs on `c = password[i]`:

```c
c ^= table_xor1[i];
c  = (c + table_add[i]) & 0xff;
c  = rol8(c, 3);             // (c<<3 | c>>5) & 0xff, byte rotate left 3
c ^= table_xor2[i];
result &= (c == table_expected[i]);
```

`result` starts at 1 and is AND-ed across all 16 positions, so the final
answer only needs `check()` to return nonzero, which means every position
must independently hit its expected byte. Each step (XOR, modular add,
8-bit rotate) is trivially invertible and each password byte depends only on
its own index, with no cross-byte mixing, so the whole password can be
recovered directly, no brute force needed:

```python
def ror8(v, n):
    v &= 0xff
    return ((v >> n) | (v << (8 - n))) & 0xff

password = bytearray(16)
for i in range(16):
    v = table_expected[i] ^ table_xor2[i]
    v = ror8(v, 3)
    v = (v - table_add[i]) & 0xff
    v = v ^ table_xor1[i]
    password[i] = v
```

## Exploitation

```python
table_xor1 = [0xf5,0x94,0x1b,0x21,0x10,0x8c,0x79,0xe6,0x15,0xc0,0x57,0xff,0x7f,0xc9,0x6c,0x24]
table_add  = [0xa8,0xbe,0x8f,0x22,0x7c,0x0a,0x30,0x21,0x04,0x74,0x77,0x35,0xd4,0xab,0x0b,0xa4]
table_xor2 = [0x16,0xf3,0xe8,0x3b,0xb3,0x96,0xd5,0x60,0x86,0x52,0x28,0x78,0x6e,0x62,0xe3,0x5c]
table_expected = [0x7c,0x0f,0x80,0x90,0xb4,0x29,0xee,0x35,0xdd,0x13,0x65,0xd6,0x67,0x27,0xa0,0x89]

def ror8(v, n):
    v &= 0xff
    return ((v >> n) | (v << (8 - n))) & 0xff

password = bytearray(16)
for i in range(16):
    v = table_expected[i] ^ table_xor2[i]
    v = ror8(v, 3)
    v = (v - table_add[i]) & 0xff
    v = v ^ table_xor1[i]
    password[i] = v

print(bytes(password))   # b'PuertaNorte_2412'
```

Feeding that password to the binary both passes `check()` and, since the
flag is XORed with the exact same bytes, decrypts correctly:

```
$ ./candado
Llave del candado: PuertaNorte_2412
CANDADO ABIERTO - puerta norte de la cabana
TH{vm_de_opcodes_de_escarcha_99}
```

## Flag

```
TH{vm_de_opcodes_de_escarcha_99}
```
