# Frecuencia Perdida

**Category:** Misc  
**Points:** 100  
**Difficulty:** easy  
**Date solved:** 2026-12-06  
**Connection:** Static files only  

## Challenge statement

The radio operator of Operacion Eclipse disappeared the same night the signal was lost, leaving behind only a recording, `ultima_transmision.wav`, full of static and high-pitched chirps. Recover the final message hidden in the transmission.

## Status

Solved. Full technical write-up below.

## Analysis

The "static and chirps" in the recording are not noise: plotting the signal's
spectrogram (frequency content over time) reveals text drawn directly into the audio
spectrum, a common technique for hiding messages that are invisible in the waveform
but immediately visible once the frequency domain is rendered.

## Exploitation

```python
import wave, numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

w = wave.open("ultima_transmision.wav", "rb")
fr = w.getframerate()
sig = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(float)
plt.specgram(sig, Fs=fr, NFFT=1024, noverlap=512, cmap="inferno")
plt.savefig("spectrogram.png", dpi=150)
```

The rendered spectrogram spells out the flag directly.

## Flag

```
TH{ondas_visibles_88}
```
