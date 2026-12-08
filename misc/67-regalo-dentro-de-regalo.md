# Regalo Dentro de Regalo

**Category:** Misc  
**Points:** 100  
**Difficulty:** easy  
**Date solved:** 2026-12-08  
**Connection:** Static files only  

## Challenge statement

An unmarked box showed up in the returns mailbox. Nobody ordered it, nobody wants it, and nobody dares open it. Inside there is another thing, and inside that another, and so on. Someone also locked the last layers. The file `caja_sospechosa.zip` is provided to reach the bottom of the box and recover the route some mischievous elves planned.

## Status

Solved. Full technical write-up below.

## Analysis

The provided `caja_sospechosa.zip` is a chain of nested archives, each layer wrapping
the next in a different format (gzip, tar, bzip2, xz, tar, zip), simulating a "box
inside a box". Partway through the chain, a note (`nota.txt`) left behind by whoever
packed the box explains the password scheme for the remaining layers: every password
is a reindeer name followed by `2412`, capitalized as the name is normally written,
and the first lock uses the most famous reindeer, the one with the glowing nose.

## Exploitation

Unwrapping the chain format by format (`file` identifies each layer) leads to a
password-protected zip containing `renos.txt` (the closed list of reindeer names) and
`caja_b.zip` (locked with the next name in the list). Brute-forcing each lock with
`name + "2412"` against the closed list from `renos.txt` recovers the remaining
layers:

```python
import subprocess

renos = ["Rodolfo", "Bromista", "Bailarin", "Pompon", "Juguetón",
         "Cometa", "Cupido", "Trueno", "Relampago"]

for nombre in renos:
    pwd = f"{nombre}2412"
    r = subprocess.run(["unzip", "-P", pwd, "-o", "caja_a.zip", "-d", "out"],
                        capture_output=True, text=True)
    if "incorrect password" not in r.stdout:
        print("password:", pwd)
```

The first lock opens with `Rodolfo2412` (Rudolph, the red-nosed reindeer) and yields
`renos.txt` plus `caja_b.zip`. The second lock opens with `Cometa2412` and yields the
final file, `premio.txt`, a fake delivery route map with the flag and a progress
marker for a separate collectible mechanic (not required to solve the challenge).

## Flag

```
TH{los_renos_abren_todas_las_cajas_93}
```
