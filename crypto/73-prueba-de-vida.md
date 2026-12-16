# Prueba de Vida

**Category:** Crypto  
**Points:** 100  
**Difficulty:** easy  
**Date solved:** 2026-12-15  
**Connection:** Static files only  

## Challenge statement

A ransom note arrives at the workshop's mailbox claiming Santa is being held, with a 'proof of life' photo attached. The kidnappers boast that the picture was run through their own 9-letter cipher, the same one they use for everything, and that nobody has ever broken it. Open `prueba_de_vida.png.carbon` and see for yourself.

## Status

Solved. Full technical write-up below.

## Analysis

The ransom note claims the proof-of-life photo was run through "our 9-letter
cipher, the one we always use, never broken." `prueba_de_vida.png.carbon` is
otherwise opaque, but every PNG begins with the same fixed 16 bytes: the
8-byte signature, the 4-byte length of the first chunk (always `0x0D` for
`IHDR`), and the ASCII marker `IHDR` itself. XORing those known plaintext
bytes against the ciphertext recovers the keystream, which repeats every 9
bytes, exactly the length the kidnappers bragged about.

## Exploitation

```python
data = open("prueba_de_vida.png.carbon", "rb").read()
known = bytes.fromhex("89504e470d0a1a0a0000000d") + b"IHDR"
keystream = bytes(c ^ k for c, k in zip(data, known))
print(keystream)
```

The keystream is `CARBONITO` repeating, a 9-letter pun on the `.carbon`
extension. XOR-ing the whole file with that key restores a valid PNG.

```python
key = b"CARBONITO"
plain = bytes(b ^ key[i % len(key)] for i, b in enumerate(data))
open("prueba_de_vida.png", "wb").write(plain)
```

The image shows Santa's hat through a window, the location clue "cobija,
agua dulce, niebla y robles", and the flag.

## Flag

```
TH{rescate_sin_pagar_65}
```
