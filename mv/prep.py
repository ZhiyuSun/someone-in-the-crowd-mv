"""Everything that is worked out once: the crowd's pace, taken from the song, and the snow it walks on."""

import cv2
import librosa
import numpy as np

import engine
from paths import SONG, WORK

HIT = engine.HIT


def smooth(x, sigma):
    return cv2.GaussianBlur(x.astype(np.float32).reshape(1, -1), (0, 0), sigma).ravel()


def check_song():
    """the cuts are pinned to one particular master, so say so if this is another one"""
    y, sr = librosa.load(SONG, sr=22050)
    seconds = len(y) / sr
    rms = librosa.feature.rms(y=y, frame_length=512, hop_length=110)[0]
    at = lambda t: int(t * sr / 110)
    window = rms[at(HIT - 1.0) : at(HIT + 1.0)]
    k = 12
    rise = [window[i : i + k].mean() - window[i - k : i].mean() for i in range(k, len(window) - k)]
    hit = HIT - 1.0 + (int(np.argmax(rise)) + k) * 110 / sr
    print(f"song: {seconds:.2f} s (film: 259.60 s), the big hit at {hit:.2f} s (film: {HIT:.2f} s)")
    if abs(seconds - 259.6) > 1.5 or abs(hit - HIT) > 0.06:
        print("WARNING: this recording is timed differently from the one the film was cut to; expect it to drift")


def pace():
    """100 values a second from 218 s: how far the crowd has walked, and how loud it is"""
    n = 1840
    y, sr = librosa.load(SONG, sr=22050, offset=218, duration=18.5)
    t = 218 + np.arange(n) / 100
    resample = lambda x: np.interp(np.arange(n), np.arange(len(x)) * 220 / sr * 100, x)

    attack = smooth(resample(librosa.onset.onset_strength(y=y, sr=sr, hop_length=220)), 3)
    attack /= np.percentile(attack[:760], 90)
    speed = np.interp(t, [218, 222, 224.5, 225.7], [46, 62, 100, 150]) * (0.45 + 0.8 * np.clip(attack, 0, 1.6))
    np.save(WORK / "march.npy", np.cumsum(speed) / 100)

    loud = smooth(resample(librosa.feature.rms(y=y, hop_length=220)[0]), 4)
    np.save(WORK / "env.npy", loud / loud.max())


def main():
    check_song()
    pace()
    engine.make_ground()  # trodden snow, and the colours the square blooms into
    engine.make_ground(False, WORK / "ground0.npy")  # the same snow before anybody has walked on it
    print("prepared", WORK)


if __name__ == "__main__":
    main()
