# Common Pass

**Category:** Crypto  
**Points:** 200  
**Difficulty:** medium  
**Date solved:** 2026-12-04  
**Connection:** Static files only  

## Challenge statement

AES-256-CBC. The key is 32 bytes of SHA-256 entropy, derived from a password the admin knew by heart.

## Status

Solved. Full technical write-up below.

## Analysis

The vault uses AES-256-CBC with the key derived as `sha256(password)`. The challenge
states the password is one "everyone knows" and "nobody would guess" as a strong
password, which points directly at the most common leaked password of all,
`iloveyou`, rather than at brute-forcing the key space.

## Exploitation

```python
import base64, hashlib
from Crypto.Cipher import AES

iv = base64.b64decode("3YvfDb5Z0jaFjYCDSfjgnw==")
ct = base64.b64decode("3LiGvUVdR2A5FTwSj2qLBmyVxfI5Rug9k9RG1Zs2cvw=")

for pw in ["123456", "password", "iloveyou", "qwerty", ...]:
    key = hashlib.sha256(pw.encode()).digest()
    pt = AES.new(key, AES.MODE_CBC, iv).decrypt(ct)
    pad = pt[-1]
    if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
        print(pw, pt[:-pad])
```

The password `iloveyou` produces a block with valid PKCS#7 padding and reveals the
flag.

## Flag

```
TH{r0cky0u_knows_y0ur_s3cr3ts}
```
