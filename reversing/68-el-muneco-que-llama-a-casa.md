# El Muñeco que Llama a Casa

**Category:** Reversing  
**Points:** 100  
**Difficulty:** easy  
**Date solved:** 2026-12-09  
**Connection:** Static files only  

## Challenge statement

Chispa brings a talking doll to the workshop. It plays Christmas phrases when squeezed, but the firewall has seen strange outbound traffic from the test area every night since the new batch arrived. Inspect `MunecoParlante.jar` to find out where the doll would call, where it would call from, what it would say, and who it works for.

## Status

Solved. Full technical write-up below.

## Analysis

`jar tf MunecoParlante.jar` lists two classes under `polo.taller.juguetes`.
The manifest points to `MunecoParlante`, whose `main` prints a greeting and
three randomly selected Christmas phrases. The configuration is stored
separately in `Config`. It is unused by the entry point, and neither class
implements a network connection.

`Config` initializes `DATOS` with six hexadecimal strings. `Config.cargar()`
parses each pair of hex digits as a byte, XORs it with the corresponding byte
of `jojojo_navidad`, and interprets the result as UTF-8. The key starts at
index zero for each string.

## Exploitation

Disassemble both classes with `javap` to read the configuration and its
decoder without running the JAR.

```sh
javap -classpath MunecoParlante.jar -c -p \
  polo.taller.juguetes.MunecoParlante polo.taller.juguetes.Config
```

Apply the same transformation to the six literals from `Config`.

```python
key = b"jojojo_navidad"
data = [
    "095d575d5a5c715e4f4758574f525c555e5b59",
    "0200191b571b2d0f171f0c170e17470c5841060e2b",
    "1000040e504f1c2b2f223b2b20292f3d232c2b",
    "04001e0e504f3a02411b1ca7d00109004a1d0f1f301c1517490700000b4f040009073a4e00560a0512054a42474f26002c4e3504081208011900194f3431",
    "3e27110a0630321b0f130a0b3e08060e070e350e000d0005083b575717",
    "3a060f150b4f6f574e445d5e4110030a071f05",
]

for entry in data:
    decoded = bytes(value ^ key[i % len(key)]
                    for i, value in enumerate(bytes.fromhex(entry)))
    print(decoded.decode("utf-8"))
```

The decoded configuration names `traviesos-c2.lat` and `203.0.113.66:443` as
the destination and gives `CENTROAMERICA` as the zone. The embedded note,
`el muñeco reporta cada noche a casa -- Los Traviesos ^^`, describes nightly
reporting and is signed by Los Traviesos. The remaining entries contain the
flag and the collectible marker `Pieza 09/24: tiempo`.

## Flag

```
TH{el_muneco_llama_a_casa_63}
```
