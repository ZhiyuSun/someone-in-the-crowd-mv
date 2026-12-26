#!/usr/bin/env python3
"""Do the people in the crowd twitch, or stand on each other? Follows everybody through the two street shots and the
dance hall, without drawing them, and measures the frame-to-frame change of speed and the distance to the nearest
neighbour (world units; a person is about 40 wide).
"""

import math

import numpy as np
from _song import WORK  # noqa: F401

import act1b
import core

positions = {}


def note(fr, x, y, ang, q, *rest, **more):
    positions[round(float(q["sx"]), 7)] = (x, y)


nothing = lambda *a, **k: None
core.walker = note
for name in ("star", "houses", "lampheads", "cars", "dome", "ring"):
    assert hasattr(act1b, name), name
    setattr(act1b, name, nothing)


def measure(label, scene, a, b):
    track = []
    for n in range(a, b):
        positions.clear()
        scene(n / 30)
        track.append(dict(positions))
    twitch, gaps = [], []
    for i, (p, q, r) in enumerate(zip(track, track[1:], track[2:])):
        for k in p.keys() & q.keys() & r.keys():
            twitch.append(math.hypot(r[k][0] - 2 * q[k][0] + p[k][0], r[k][1] - 2 * q[k][1] + p[k][1]))
        if i % 10 == 0 and len(q) > 2:
            x = np.array(list(q.values()))
            d = np.sqrt(((x[:, None] - x[None]) ** 2).sum(2))
            np.fill_diagonal(d, 1e9)
            gaps += list(d.min(1))
    p95, p99 = np.percentile(twitch, [95, 99])
    near, middle = np.percentile(gaps, [5, 50])
    print(f"{label:<9} twitch 95% {p95:.2f}  99% {p99:.2f}   nearest neighbour 5% {near:.0f}  median {middle:.0f}")


measure("street 1", act1b.street, 459, 684)
measure("street 2", act1b.street, 684, 909)
measure("hall", act1b.hall, 1359, 1871)
