# Una Carta de Santa... con Faltas

**Category:** Forensics  
**Points:** 50  
**Difficulty:** very easy  
**Date solved:** 2026-12-02  
**Connection:** Static files only  

## Challenge statement

Right after Santa's disappearance, every elf received a letter claiming to be from Santa, asking them to reset their passwords before midnight, full of typos Santa would never make. Analyze the full email, `correo_santa.eml`, to find who really sent it, where it came from, and what its authors left hidden inside.

## Status

Solved. Full technical write-up below.

## Analysis

The email claims to be from Santa but was sent from `taIlerdesanta.lat`, a homograph
of the real `tallerdesanta.lat` domain using a capital `I` in place of a lowercase
`l`, a classic phishing technique. The attached HTML page, meant to harvest the
recipient's current and new password, carries the flag in an HTML comment left by
its authors.

## Exploitation

```bash
grep -i "From:" correo_santa.eml
# From: "Santa Claus" <santa@taIlerdesanta.lat>
```

```python
import base64, email
msg = email.message_from_file(open("correo_santa.eml"))
for part in msg.walk():
    if part.get_filename() == "Reinicio_Clave.html":
        print(base64.b64decode(part.get_payload()).decode())
```

The decoded attachment contains:

```html
<!--
  nota interna (no borrar):
  lote de diciembre listo, mandar las claves al jefe.
  kit: TH{santa_no_escribe_con_i_mayuscula_46}
  ...
-->
```

## Flag

```
TH{santa_no_escribe_con_i_mayuscula_46}
```
