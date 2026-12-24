# El Rompecabezas de Nochebuena

**Category:** Misc  
**Points:** 200  
**Difficulty:** medium  
**Date solved:** 2026-12-24  
**Connection:** Static files only  

## Challenge statement

A bonus that closes the calendar: beyond the 24 daily doors, a final puzzle. Chispa hands over the story's epilogue, but it is locked, and the key is the single 24-word sentence formed by putting the advent pieces in order. Every one of the 24 daily challenges, right where its flag was, also handed out one numbered piece ("Pieza NN/24: <word>"). Gather all 24 words, order them 1 through 24, feed the sentence to the helper, and read how it ends.

## Status

Solved. Full technical write-up below.

## Analysis

The bonus ships two files, `epilogo.enc` and `descifrar.py`. The helper is
honest about the scheme and holds no secret of its own:

- the blob is `salt(16) || nonce(12) || AES-GCM ciphertext+tag`;
- the key is `scrypt(passphrase, salt, n=2**14, r=8, p=1, dklen=32)`;
- the passphrase is the 24-word "meta phrase" built from the 24 advent pieces,
  normalized: lower-cased, accents stripped, and every run of non-alphanumeric
  characters collapsed to a single space.

So the whole puzzle reduces to recovering the 24 words in the right order; the
cryptography then runs itself with no attack needed.

## Collecting the 24 pieces

The pinned event notice spells out the mechanic: besides the flag, every advent
challenge gives you a piece, a numbered word, and "if you already solved day 1,
look again where you found the flag: the piece was right there." Each daily
solution artifact carries, next to the flag, a line `Pieza NN/24: <word>` signed
`-- Los Traviesos`. Re-deriving each day's solution gives the full set:

| #  | Day challenge                    | Word     |
|----|----------------------------------|----------|
| 01 | Tu aguinaldo esta retenido       | Santa    |
| 02 | Una carta de Santa con faltas    | regreso  |
| 03 | La jugueteria clonada            | a        |
| 04 | La receta de galletas de Mama Claus | casa  |
| 05 | Las luces del arbol hablan       | los      |
| 06 | Quien borro la Lista             | regalos  |
| 07 | La USB del establo               | llegaron |
| 08 | Regalo dentro de regalo          | a        |
| 09 | El muneco que llama a casa       | tiempo   |
| 10 | Villancico con tonos             | y        |
| 11 | La posada de Los Traviesos       | la       |
| 12 | Susurros por DNS                 | red      |
| 13 | El alumbrado se volvio loco      | queda    |
| 14 | Rescate en carbon                | cuidada  |
| 15 | La carta de exigencias           | por      |
| 16 | Tres elfos, un mismo mensaje     | quien    |
| 17 | La nariz de Rodolfo              | avanza   |
| 18 | Una foto por radio               | lento    |
| 19 | Llave ajena                      | pero     |
| 20 | Jefe por un dia                  | seguro   |
| 21 | La maquina de carbon             | sin      |
| 22 | El candado del trineo            | saltarse |
| 23 | El sobre lacrado                 | ningun   |
| 24 | Operacion Nochebuena             | log      |

Read 1 through 24, the words form a single coherent sentence (a quiet security
moral to close the story):

> Santa regreso a casa, los regalos llegaron a tiempo, y la red queda cuidada
> por quien avanza lento pero seguro, sin saltarse ningun log.

## Exploitation

Normalization and decryption are both done by the helper, so passing the raw
sentence (accents and punctuation included) is enough:

```
$ python3 descifrar.py "Santa regreso a casa los regalos llegaron a tiempo y la red queda cuidada por quien avanza lento pero seguro sin saltarse ningun log"
```

The scrypt key derives, the GCM tag verifies, and the sealed envelope opens to
the epilogue:

```
EPILOGO - Donde esta Santa?
====================================
Santa volvio a casa sano y salvo. Rodolfo apago la nariz y durmio tres dias.
Resulto que Krampus no queria arruinar la Navidad: solo queria que alguien
se acordara de el y le escribiera una carta. Sloty, lento pero seguro, se la
escribio. Y asi, el 24 por la noche, Krampus termino comiendo tamales en la
mesa del taller, con Chispa sirviendo cafe para todos.

TH{el_rompecabezas_de_nochebuena_24}
Pieza final: el rompecabezas completo
-- Tropical Hunters, feliz Nochebuena
```

A wrong or out-of-order word changes the scrypt key, the GCM tag fails, and the
helper only prints "Frase incorrecta": there is no partial feedback, so all 24
pieces must be exact.

## Flag

```
TH{el_rompecabezas_de_nochebuena_24}
```
