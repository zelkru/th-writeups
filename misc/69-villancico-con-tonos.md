# Villancico con Tonos

**Category:** Misc  
**Points:** 100  
**Difficulty:** easy  
**Date solved:** 2026-12-10  
**Connection:** Static files only  

## Challenge statement

The North Pole radio played Silent Night at three in the morning, when the station was supposed to be off the air. Chispa recorded the broadcast and noticed beeps mixed into the carol. Analyze `radio_polo.wav` to recover the hidden message and find out where they plan to take Santa.

## Status

Solved. Full technical write-up below.

## Analysis

`radio_polo.wav` is a mono, 16-bit PCM recording at 22,050 Hz. A short-time
FFT shows the carol's strongest notes below 500 Hz and pairs of higher tones
near 697, 770, 852, and 941 Hz in one band and 1209, 1336, and 1477 Hz in
another. These are DTMF frequencies. Every beep combines one row frequency
and one column frequency from a telephone keypad.

The recovered keypad sequence starts with `#078*111*115*032` and ends with
`#`. The asterisks separate three-digit ASCII values. The first four
values decode to `Nos` followed by a space.

## Exploitation

Use NumPy to measure each DTMF frequency in 35 ms Hann windows with a
5 ms hop. Keep the strongest frequency in each band when both clear
the amplitude threshold. Group consecutive readings of the same key,
keeping the gaps so that repeated digits stay distinct.

```python
from itertools import groupby
import wave

import numpy as np

with wave.open("radio_polo.wav", "rb") as wav:
    rate = wav.getframerate()
    samples = np.frombuffer(wav.readframes(wav.getnframes()), dtype="<i2")

frequencies = np.array([697, 770, 852, 941, 1209, 1336, 1477, 1633])
keypad = ("123A", "456B", "789C", "*0#D")
window = round(0.035 * rate)
hop = round(0.005 * rate)
times = np.arange(window) / rate
kernel = np.exp(-2j * np.pi * times[:, None] * frequencies)
kernel *= np.hanning(window)[:, None]

frames = np.lib.stride_tricks.sliding_window_view(samples, window)[::hop]
magnitudes = np.abs(frames @ kernel)
keys = []
for frame in magnitudes:
    row = int(np.argmax(frame[:4]))
    column = int(np.argmax(frame[4:]))
    strength = min(frame[row], frame[column + 4])
    keys.append(keypad[row][column] if strength > 400_000 else " ")

digits = []
for key, run in groupby(keys):
    if key != " " and sum(1 for _ in run) >= 8:
        digits.append(key)

stream = "".join(digits)
assert stream.startswith("#") and stream.endswith("#")
codes = stream[1:-1].split("*")
print(bytes(int(code) for code in codes).decode("ascii"))
```

```text
Nos vemos donde hace frio en el tropico | TH{tonos_del_villancico_59} | Pieza 10/24: y
```

The phrase about cold weather in the tropics is the only clue to Santa's
destination in the broadcast. The collector's piece for day 10 is `y`.

## Flag

```
TH{tonos_del_villancico_59}
```
