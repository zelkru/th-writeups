# La Nariz de Rodolfo

**Category:** Reversing  
**Points:** 200  
**Difficulty:** medium  
**Date solved:** 2026-12-17  
**Connection:** Static files only  

## Challenge statement

Rodolfo's beacon kept logging its position even after the sleigh went off the grid. Chispa brings two files: the little program the beacon uses to encrypt its logs, and the last entry it managed to write before it stopped. The reindeer say it encrypts with something 'almost normal', with one small change that breaks it if treated like the usual cipher. Work out the algorithm and the key, and read that last log from `bitacora.log.enc`.

## Status

Solved. Full technical write-up below.

## Analysis

`baliza` is a stripped, statically linked x86-64 ELF that takes two arguments,
`<entrada> <salida>`, reads the input file, and writes an encrypted copy. Static
disassembly from the entry point finds `main` at `0x1013870`, which opens both
files and calls an encryption routine at `0x1013a30` with a hardcoded 20-byte
key pointer (`0x1048560`), the key length, the input buffer, the output buffer
and the size.

That routine is RC4, almost. The key scheduling (KSA) is textbook: `S[i] = i`
for `i` in `0..255`, then `j = (j + S[i] + key[i % keylen]) & 0xff` with a swap,
exactly as usual. The pseudo-random generation (PRGA) loop is where the hint
("almost normal, with a small change that breaks it if treated the usual way")
shows up: instead of the standard `j = (j + S[i]) & 0xff`, the disassembly at
`0x1013bb2` computes `j = (j + S[i] + i) & 0xff`, folding the running index `i`
into `j` as well. The keystream byte selection (`S[(S[i] + S[j]) & 0xff]`) and
the final XOR against the plaintext are unchanged. Feeding this ciphertext into
a stock RC4 implementation decrypts to garbage, since the keystream diverges
from the very first byte.

The key itself lives in the binary's `.data` segment. Program headers show a
`LOAD` segment starting at virtual address `0x1048560` mapped from file offset
`0x46560` with no intervening sections, so the key bytes sit at that exact file
offset:

```
$ readelf -l baliza | grep -A1 RW
  LOAD  0x0000000000046560 0x0000000001048560 ... RW
```

```python
with open("baliza", "rb") as f:
    f.seek(0x46560)
    key = f.read(20)
# b'r0d0lf0_n4r1z_r0j4!!'
```

## Exploitation

Reimplement the KSA unmodified and the PRGA with the `+ i` tweak, then XOR the
keystream against `bitacora.log.enc`:

```python
key = b"r0d0lf0_n4r1z_r0j4!!"

def ksa(key):
    S = list(range(256))
    j = 0
    for i in range(256):
        j = (j + S[i] + key[i % len(key)]) & 0xff
        S[i], S[j] = S[j], S[i]
    return S

def decrypt(key, data):
    S = ksa(key)
    i = j = 0
    out = bytearray()
    for byte in data:
        i = (i + 1) & 0xff
        j = (j + S[i] + i) & 0xff  # the tweak: standard RC4 omits "+ i"
        S[i], S[j] = S[j], S[i]
        k = S[(S[i] + S[j]) & 0xff]
        out.append(byte ^ k)
    return bytes(out)

with open("bitacora.log.enc", "rb") as f:
    print(decrypt(key, f.read()).decode())
```

The recovered log confirms Rodolfo's beacon went off-route the night of
December 1st, heading south toward the tropics, with a deliberately truncated
last position, followed by the flag.

## Flag

```
TH{rc4_con_la_nariz_roja_87}
```
