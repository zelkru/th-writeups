# El Sobre Lacrado

**Category:** Crypto  
**Points:** 350  
**Difficulty:** hard  
**Date solved:** 2026-12-23  
**Connection:** Static files only  

## Challenge statement

Two of Krampus' orders were intercepted, both signed so no one would doubt they came from him, and a sealed envelope supposedly holding the plan for the last night arrived along with them. The envelope is locked and the key seems out of reach, but those two signatures smell odd, as if whoever signed them carelessly repeated something they should not have. Look closely at both signatures: if that gives up a way to open the envelope, read what they plan to do with the sleigh at midnight.

## Status

Solved. Full technical write-up below.

## Analysis

`ordenes.txt` spells out the whole scheme up front: both orders are signed
with ECDSA over P-256 (secp256r1, SHA-256), and the AES-256 key that opens
`sobre.bin` (AES-GCM, no AAD, `nonce (12) || ciphertext || tag (16)`, no
header) is `SHA-256(d)`, with `d` the signer's private key written as a
32-byte big-endian integer. Each signature covers the exact quoted message
bytes (ASCII, no accents, no quotes, no trailing newline).

The two signatures:

```
r1 = 0x4ce7b6f3e3b804d15a2eb35c3da4bca5e48d15ee26f30195d90d1d721d5f529a
s1 = 0xded58c304f8c75fae521130eb1b95802802d60d85ce71b0ce846a9f3231f43d6

r2 = 0x4ce7b6f3e3b804d15a2eb35c3da4bca5e48d15ee26f30195d90d1d721d5f529a
s2 = 0x2946771437869269b3cbe8d9259df3c8c54d2db1ea582e21eead68fc6bc4eb70
```

`r1 == r2`. For ECDSA, `r` is derived only from the nonce `k` (the x
coordinate of `k*G` mod n), so an identical `r` across two different
messages, signed with the same key, means the exact same `k` was reused for
both: "the signer carelessly repeated something they should not have," as
the note puts it. That is the textbook ECDSA nonce-reuse break, and it
recovers the private key directly, no need to touch the public point at
all.

With `z1 = SHA-256(msg1)`, `z2 = SHA-256(msg2)` as integers and `n` the
P-256 group order:

```
k = (z1 - z2) * inverse(s1 - s2, n)  mod n
d = (s1*k - z1) * inverse(r, n)      mod n
```

(`d` comes out identical whether computed from signature 1 or 2, confirming
the recovery.)

## Exploitation

```python
import hashlib
from Crypto.Cipher import AES

n = 0xffffffff00000000ffffffffffffffffbce6faada7179e84f3b9cac2fc632551  # secp256r1 order

msg1 = b"Orden Traviesos #1: cambiar los regalos de la zona norte por carbon"
msg2 = b"Orden Traviesos #2: mantener el trineo en la cabana de las antenas"

r = 0x4ce7b6f3e3b804d15a2eb35c3da4bca5e48d15ee26f30195d90d1d721d5f529a
s1 = 0xded58c304f8c75fae521130eb1b95802802d60d85ce71b0ce846a9f3231f43d6
s2 = 0x2946771437869269b3cbe8d9259df3c8c54d2db1ea582e21eead68fc6bc4eb70

z1 = int.from_bytes(hashlib.sha256(msg1).digest(), "big")
z2 = int.from_bytes(hashlib.sha256(msg2).digest(), "big")

k = ((z1 - z2) * pow((s1 - s2) % n, -1, n)) % n
d = ((s1 * k - z1) * pow(r, -1, n)) % n

key = hashlib.sha256(d.to_bytes(32, "big")).digest()

data = open("sobre.bin", "rb").read()
nonce, ct, tag = data[:12], data[12:-16], data[-16:]
plaintext = AES.new(key, AES.MODE_GCM, nonce=nonce).decrypt_and_verify(ct, tag)
print(plaintext.decode())
```

The GCM tag verifies and the envelope opens:

```
PLAN FINAL - solo para el jefe peludo
A medianoche del 24 Krampus manejara el trineo desde la cabana de
Buenavista. Si para entonces nadie ha escrito la carta, el reparto se
cancela y todo queda en carbon.
TH{dos_firmas_un_mismo_nonce_40}
```

## Flag

```
TH{dos_firmas_un_mismo_nonce_40}
```
