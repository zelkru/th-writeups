# Llave Ajena

**Category:** Forensics  
**Points:** 200  
**Difficulty:** medium  
**Date solved:** 2026-12-19  
**Connection:** Static files only  

## Challenge statement

One of the delivery servers is acting up: every ten minutes, since the night Santa left, it wakes up on its own and does something nobody scheduled. Chispa pulled a partial disk image: access keys, system configuration, and a few logs. Work out how the intruder kept their access, what they leave running to stay in, and whether they hid a message for their boss, from `servidor_reparto.tar.gz`.

## Status

Solved. Full technical write-up below.

## Analysis

`servidor_reparto.tar.gz` unpacks to a partial filesystem image rooted at
`servidor_reparto/`: `etc/passwd`, `home/reparto/.ssh/authorized_keys`,
`etc/systemd/system/rutas-sync.{service,timer}`, `usr/local/sbin/rutas-sync.sh`,
`var/log/syslog`, and `var/spool/cron/crontabs/reparto`.

`authorized_keys` has two entries: the legitimate `reparto@taller` key, and a
second, foreign one, `krampus@cabana-buenavista` - the intruder's own key,
added to keep SSH access without ever needing a password. The cron file only
has an unrelated `0 6 * * *` inventory job, but `rutas-sync.timer` is the real
persistence mechanism: `OnBootSec=2min` / `OnUnitActiveSec=10min` fires
`rutas-sync.service` every ten minutes, exactly the "wakes up on its own"
behavior Chispa noticed. `syslog` confirms the intruder's own SSH login
(`Accepted publickey for reparto from 203.0.113.66`) immediately followed by
the first `rutas-sync` run.

`rutas-sync.sh` is the dropped payload: on every timer tick it base64-decodes
and gunzips an embedded blob into `/etc/traviesos/beacon.conf`. Decoding that
blob reveals a small beacon config (C2 host, C2 IP, callback interval) and one
more field, `nota`, that is explicitly marked as XOR-encrypted, with a very
specific key hint: "la clave es solo el nombre del host de la llave: lo que va
despues de la arroba, sin usuario ni arroba" - i.e. use the hostname part of
the foreign key's comment, `krampus@cabana-buenavista`, without the `krampus@`
prefix.

## Exploitation

```python
import base64
import gzip

lines = open("usr/local/sbin/rutas-sync.sh").read().splitlines()
start = lines.index("cat <<'B64' | base64 -d | gunzip > \"$CONF\"") + 1
end = lines.index("B64", start)
beacon_conf = gzip.decompress(base64.b64decode("".join(lines[start:end]))).decode()
print(beacon_conf)

nota_b64 = beacon_conf.split("nota = ")[1].strip()
data = base64.b64decode(nota_b64)

key = b"cabana-buenavista"  # host part of krampus@cabana-buenavista
plain = bytes(b ^ key[i % len(key)] for i, b in enumerate(data))
print(plain.decode())
```

The decrypted note is addressed to "el jefe peludo" ("the hairy boss"):
the cabin is ready, the north door is open, the antennas are on - followed by
the flag.

## Flag

```
TH{persistencia_con_llave_ajena_94}
```
