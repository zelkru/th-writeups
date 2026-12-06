# Login del Cliente

**Category:** Reversing  
**Points:** 50  
**Difficulty:** very easy  
**Date solved:** 2026-12-06  
**Connection:** Static files only  

## Challenge statement

Cafetal Cloud, a Costa Rican cloud billing startup, just launched its customer portal, advertising that passwords never leave the browser since there is no server-side check. A customer forgot their password and sent over a copy of the login page, `login.html`. Get into the portal; the password that triggers the Access granted message is the flag.

## Status

Solved. Full technical write-up below.

## Analysis

`login.html` validates the password entirely client-side with a JavaScript function,
`validarClave`, that checks the length and then a series of `substring` comparisons
against fixed fragments of the real password. Since the whole check runs in the browser
and the fragments are plain string literals, reassembling them in order reveals the
password outright, no bypass needed.

## Exploitation

```python
parts = {
    (0, 2): "TH", (2, 7): "{el_n", (7, 12): "avega", (12, 17): "dor_n",
    (17, 22): "o_gua", (22, 26): "rda_", (26, 30): "secr", (30, 34): "etos",
    (34, 38): "_52}",
}
flag = "".join(v for k, v in sorted(parts.items()))
print(flag)
```

## Flag

```
TH{el_navegador_no_guarda_secretos_52}
```
