# Una Foto por Radio

**Category:** Misc  
**Points:** 200  
**Difficulty:** medium  
**Date solved:** 2026-12-18  
**Connection:** Static files only  

## Challenge statement

The Troublemakers are broadcasting something over the pole's radio again: first a little carol-like tune, then a weird noise, half beep, half buzz, that is clearly not music. The old reindeer say that's how radio amateurs used to send postcards: hiding pictures inside sound. Chispa recorded the whole broadcast. Find the image hidden in that strange stretch of `radio_polo_2.wav`.

## Status

Solved. Full technical write-up below.

## Analysis

`radio_polo_2.wav` is a 40-second, 44.1 kHz mono recording. A spectrogram shows
ordinary music for the first ~3.3 seconds, followed by roughly 37 seconds of
narrowband tones confined to the 1000-2400 Hz range, the classic footprint of
an SSTV (Slow-Scan TV) transmission: amateur radio operators have long used
exactly this trick to hide a picture inside audio. The duration (~37 s) and
the fact that a VIS header precedes it both point at a specific SSTV mode.

To identify it without any SSTV-specific tooling, band-pass filter the signal
to 1000-2400 Hz and take its instantaneous frequency via a Hilbert transform
(`scipy.signal.hilbert`, phase derivative). The resulting frequency trace shows
the calibration header exactly as the SSTV spec defines it: a 300 ms leader
tone at 1900 Hz, a 10 ms break at 1200 Hz, a second 300 ms leader at 1900 Hz,
then the VIS code itself (a 30 ms 1200 Hz start bit, seven 30 ms data bits at
1300 Hz = 0 / 1100 Hz = 1, a parity bit, and a 30 ms 1200 Hz stop bit).
Decoding those seven bits gives VIS code `8`, which identifies the mode as
**Robot36** (color), a 320x240 image transmitted in exactly 36 seconds -
matching the measured length of the tone segment.

## Exploitation

Robot36 encodes, for every scanline, a sync pulse (9 ms @ 1200 Hz), a porch
(3 ms @ 1500 Hz), a 320-sample luminance (Y) scan over 88 ms (1500-2300 Hz maps
linearly to 0-255), a separator pulse (4.5 ms @ 1500 Hz), a short porch
(1.5 ms), and a 160-sample chrominance scan over 44 ms using the same
1500-2300 Hz mapping. Even-numbered lines carry V (R-Y) and odd-numbered lines
carry U (B-Y); each chrominance pair shares its color across both lines. With
the VIS end time as line 0's start, every subsequent line starts exactly
150 ms later, so each pixel's sampling instant is computed directly from fixed
offsets, no PLL or clock recovery needed for a clean synthetic recording like
this one.

```python
import numpy as np
from scipy.signal import butter, filtfilt, hilbert
from scipy.io import wavfile
from PIL import Image

rate, data = wavfile.read("radio_polo_2.wav")
data = data.astype(np.float64) / np.max(np.abs(data))

b, a = butter(4, [1000 / (rate / 2), 2400 / (rate / 2)], btype="band")
analytic = hilbert(filtfilt(b, a, data))
inst_freq = np.diff(np.unwrap(np.angle(analytic))) / (2 * np.pi) * rate
freq = np.convolve(inst_freq, np.ones(30) / 30, mode="same")

def f_at(t):
    return freq[max(0, min(int(t * rate), len(freq) - 1))]

# find the leader tones (1900 Hz), then the VIS start bit: the first drop
# below 1600 Hz that does not bounce back above 1700 Hz within 100 ms.
i = int(3.0 * rate)
while freq[i] < 1700:
    i += 1
while True:
    while freq[i] >= 1700:
        i += 1
    if freq[i:i + int(0.1 * rate)].max() < 1700:
        break
    while freq[i] < 1700:
        i += 1
t_start_bit = i / rate

bits = [1 if f_at(t_start_bit + 0.030 * (k + 0.5)) < 1200 else 0 for k in range(1, 8)]
vis = sum(b << i for i, b in enumerate(bits))
assert vis == 8  # Robot36, 320x240 color

WIDTH, HEIGHT = 320, 240
SYNC, PORCH, Y_SCAN, SEP, PORCH2, CHROMA = 0.009, 0.003, 0.088, 0.0045, 0.0015, 0.044
LINE = SYNC + PORCH + Y_SCAN + SEP + PORCH2 + CHROMA  # 0.150 s

def freq_to_level(f):
    return np.clip((f - 1500) / 800 * 255, 0, 255)

def decode_scan(t0, duration, n):
    dt = duration / n
    return np.array([freq_to_level(f_at(t0 + dt * (k + 0.5))) for k in range(n)])

t_image = t_start_bit + 0.300
Y = np.zeros((HEIGHT, WIDTH))
chroma_lines = [None] * HEIGHT
for y in range(HEIGHT):
    t_line = t_image + y * LINE
    Y[y] = decode_scan(t_line + SYNC + PORCH, Y_SCAN, WIDTH)
    t_c = t_line + SYNC + PORCH + Y_SCAN + SEP + PORCH2
    chroma_lines[y] = np.repeat(decode_scan(t_c, CHROMA, WIDTH // 2), 2)

img = np.zeros((HEIGHT, WIDTH, 3), dtype=np.uint8)
for k in range(HEIGHT // 2):
    v, u = chroma_lines[2 * k], chroma_lines[2 * k + 1]  # R-Y, B-Y pair
    for y in (2 * k, 2 * k + 1):
        r = Y[y] + 1.402 * (v - 128)
        g = Y[y] - 0.344136 * (u - 128) - 0.714136 * (v - 128)
        b_ = Y[y] + 1.772 * (u - 128)
        img[y, :, 0], img[y, :, 1], img[y, :, 2] = (np.clip(c, 0, 255) for c in (r, g, b_))

Image.fromarray(img).save("decoded.png")
```

Rendering the result straight away shows mountains, a cabin with a lit
window, and the flag written directly into the image as text, along with the
puzzle piece note.

## Flag

```
TH{una_foto_viajo_por_radio_18}
```
