#!/usr/bin/env python3
"""List the moments where the picture jumps, so that only the intended cuts are on the list.

python tools/check_cuts.py out/someone-in-the-crowd-mv.mp4
"""

import sys

import cv2
import numpy as np

if len(sys.argv) != 2:
    sys.exit(__doc__)
video = cv2.VideoCapture(sys.argv[1])
fps = video.get(cv2.CAP_PROP_FPS)
if not fps:
    sys.exit(f"Cannot open {sys.argv[1]}")
last, change = None, []
while True:
    ok, frame = video.read()
    if not ok:
        break
    small = cv2.resize(frame, (240, 135), interpolation=cv2.INTER_AREA).astype(np.float32)
    change.append(0.0 if last is None else float(np.abs(small - last).mean()))
    last = small
change = np.array(change)
usual = np.array([np.median(change[max(0, i - 7) : i + 8]) for i in range(len(change))])
ratio = change / (usual + 0.4)
print(f"{len(change)} frames, mean change {change.mean():.2f}")
for i in np.where((ratio > 1.9) & (change > 3))[0]:
    print(f"{i / fps:7.2f} s   change {change[i]:5.1f}   {ratio[i]:4.1f} times its surroundings")
