#!/usr/bin/env python3
"""Fit a beat grid to stretches of the song, and list its strongest attacks.

This is where the numbers in mv/core.py (T(k) = 0.27 + 0.46873 k) and mv/engine.py (STOP, HIT, P) come from:
trackers wander on a big-band recording, so every 8 s window is fitted with one period and one phase instead.
"""

import librosa
import numpy as np
from _song import SONG
from scipy.signal import find_peaks

HOP = 220
y, sr = librosa.load(SONG, sr=44100)
spectrum = np.abs(librosa.stft(y, n_fft=2048, hop_length=HOP))
freqs = librosa.fft_frequencies(sr=sr, n_fft=2048)
rate = sr / HOP


def flux(lo, hi):
    x = np.log1p(spectrum[(freqs >= lo) & (freqs < hi)] * 3)
    d = np.r_[np.zeros(3), np.maximum(0, x[:, 3:] - x[:, :-3]).sum(0)]
    return d / d.std()


def widen(x):
    return np.maximum.reduce([np.roll(x, k) for k in range(-2, 3)])


low, high = flux(30, 140), flux(150, 8000)
low_wide, high_wide = widen(low), widen(high)


def fit(a, b):
    best = (-1.0, 0.0, 0.0)
    for period in np.arange(0.450, 0.486, 0.0005):
        for phase in np.arange(0, period, 0.006):
            i = np.minimum((np.arange(a + phase, b, period) * rate).astype(int), len(low) - 1)
            score = low_wide[i].mean() + 0.35 * high_wide[i].mean()
            if score > best[0]:
                best = (score, period, a + phase)
    return best


print("from    score  period   first beat")
for a in [*range(0, 60, 6), *range(84, 140, 6), 227, 233, 239, 245, 250]:
    score, period, first = fit(a, a + 8)
    print(f"{a:>4} s  {score:5.2f}  {period:.4f}  {first:.3f}")
total = low + high
peaks, _ = find_peaks(total, height=6.5, distance=int(0.2 * rate))
print("\nstrongest attacks:", " ".join(f"{i / rate:.2f}" for i in peaks))
