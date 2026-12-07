# Carne de Socio

**Category:** Web  
**Points:** 200  
**Difficulty:** medium  
**Date solved:** 2026-12-07  
**Connection:** http://chals.tropicalhunters.com:9013  

## Challenge statement

Soda La Negra launched its online membership club. Anyone can enter with a guest card, but only the owner, Dona Chepa, can see the club's reward. Membership cards are signed with RSA, so supposedly nobody can forge one. Obtain a card in the name of Dona Chepa.

## Status

Solved. Full technical write-up below.

## Summary

Soda La Negra's membership club issues RSA-signed membership cards and publishes the
public key through a JWKS endpoint (the `n` and `e` values of the RSA key). The server
verifies incoming JWTs without pinning the expected algorithm; it simply trusts the
`alg` field in the token header. That omission enables the classic RS256 to HS256
algorithm confusion attack.

## Exploitation

1. Retrieve the JWKS and the `n` and `e` values of the RSA public key.
2. Reconstruct that public key in PEM format (building the DER/SPKI structure by hand
   from the `n` and `e` bytes, in Python, since no convenience library was available for
   this step).
3. Build a new JWT with header `{"alg":"HS256","kid":...}` and the desired payload
   (in this case, membership in the name of Dona Chepa).
4. Sign `header.payload` with HMAC-SHA256, using the RSA public key's PEM text as if it
   were the HMAC secret.
5. The server, when verifying the token, reuses that same public key as the HMAC
   secret. Since it is the same key used to sign the forged token, the HMAC matches and
   the token is accepted as valid.

## Flag

```
TH{bienvenida_dona_chepa_23}
```
