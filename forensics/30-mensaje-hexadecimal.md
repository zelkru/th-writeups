# Mensaje Hexadecimal

**Category:** Forensics  
**Points:** 50  
**Difficulty:** very easy  
**Date solved:** 2026-12-01  
**Connection:** Static files only  

## Challenge statement

A note found on a researcher's desk during the review of room 2B of Operation Eclipse is mostly plain text, except for a block of characters at the bottom that mean nothing at first glance. Find out what that block says and recover the key written there.

## Status

Solved. Full technical write-up below.

## Analysis

The note is a short cover text followed by a block of space-separated hexadecimal
byte pairs. Decoding that block directly yields the hidden sentence written in the
margin.

## Exploitation

```python
lines = open("nota_hex.txt").read().splitlines()[4:]
hexstr = "".join("".join(l.split()) for l in lines)
print(bytes.fromhex(hexstr).decode())
```

## Flag

```
TH{hex_es_solo_otra_forma_de_escribir_16}
```
