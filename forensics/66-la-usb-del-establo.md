# La USB del Establo

**Category:** Forensics  
**Points:** 100  
**Difficulty:** easy  
**Date solved:** 2026-12-07  
**Connection:** Static files only  

## Challenge statement

A USB drive used by the reindeer keepers for veterinary photos was found abandoned in the stable, apparently used overnight by someone else through the back door, around the same time a temporary worker went missing. An exact image of the drive, `usb_establo.img`, is provided to reconstruct what happened on it before it was left behind.

## Status

Solved. Full technical write-up below.

## Analysis

`fdisk` and `file` identify the image as a raw FAT16 volume (no partition table).
Mounting/listing it with `mdir` shows only three visible entries, but the root
directory region of a FAT volume keeps deleted entries around (marked with the
`0xE5` tombstone byte in the first filename byte) until the space is reused, and
deletion only clears the file's FAT cluster chain, not its actual cluster data.

## Exploitation

```python
import struct
data = open("usb_establo.img", "rb").read()
bps, spc, reserved, nfats, root_entries, spf = 512, 4, 4, 2, 512, 32
root_start = (reserved + nfats * spf) * bps
data_start = root_start + root_entries * 32
root = data[root_start:root_start + root_entries * 32]

def cluster_offset(n):
    return data_start + (n - 2) * spc * bps

for i in range(0, len(root), 32):
    e = root[i:i + 32]
    if e[0] == 0xE5:
        size = struct.unpack("<I", e[28:32])[0]
        cluster = struct.unpack("<H", e[26:28])[0]
        nclusters = (size + spc * bps - 1) // (spc * bps)
        buf = b"".join(
            data[cluster_offset(cluster + j):cluster_offset(cluster + j) + spc * bps]
            for j in range(nclusters)
        )[:size]
        open(f"recovered_{cluster}.bin", "wb").write(buf)
```

Even though the FAT table entries for those clusters were already zeroed (marking
them free), the underlying cluster bytes were never overwritten. One of the two
deleted files recovers intact as a PNG image containing the flag.

## Flag

```
TH{la_usb_recuerda_lo_borrado_67}
```
