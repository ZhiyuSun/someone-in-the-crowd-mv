"""The square and the city: sprites, the heroine, the waiting crowd, the snow and the light, all seen from straight above.

World units, heroine at the origin. raw(t) draws one instant between 3:08 and 4:01."""

import math
import os
import random
from functools import lru_cache

import cairocffi as cairo
import cv2
import numpy as np
from scipy.interpolate import PchipInterpolator

from figures import CREAM, HAIR, SKIN, SPEC, hexc, mix, shade, skirt, spec
from paths import SCALE, WORK

cv2.setNumThreads(1)
W, H, FPS = 1920 * SCALE, 1080 * SCALE, 30
TAU = math.tau
STOP, HIT, P = 225.68, 227.325, 0.469  # measured from the track
F = 2400.0 * SCALE  # lens, px
SK_H = hexc("#e6ad84")
HAIR_H = hexc("#33201f")
RED = hexc("#e8562a")


# ---------- helpers ----------
def cl(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ss(x, a=0.0, b=1.0):
    u = cl((x - a) / (b - a))
    return u * u * (3 - 2 * u)


def out(x, k=5.0):
    return (1 - math.exp(-k * cl(x))) / (1 - math.exp(-k))


def nss(x, a, b):
    u = np.clip((x - a) / (b - a), 0, 1)
    return u * u * (3 - 2 * u)


# ---------- timing ----------
_ld = lambda p: np.load(p) if os.path.exists(p) else np.zeros(2)
_A = _ld(WORK / "march.npy")  # distance walked, driven by the music's own attacks (100 Hz from 218 s)


def march(t):
    return float(np.interp((min(t, STOP) - 218) * 100, np.arange(len(_A)), _A))


def groove(t):  # beats since the hit
    return (t - HIT) / P


def stepf(g, k=4.0):  # moves on the beat, settles before the next
    f = np.floor(g)
    return f + (1 - np.exp(-k * (g - f))) / (1 - math.exp(-k))


KEYS_A = [(219, 0.93), (222.6, 1.06), (224.6, 1.28), (STOP, 1.62)]
KEYS_C = [(227.86, 1.36), (229.3, 0.92), (231.6, 0.60), (233.6, 0.475), (235.6, 0.425)]

_za = PchipInterpolator([k[0] for k in KEYS_A], [math.log(k[1]) for k in KEYS_A])
_zc = PchipInterpolator([k[0] for k in KEYS_C], [math.log(k[1]) for k in KEYS_C])
Z_IN = 10.4


def zoom(t):
    if t <= STOP:
        return math.exp(float(_za(t)))
    if t < HIT:
        a = out((t - STOP) / 0.62, 5.5)
        z = math.log(1.62) * (1 - a) + math.log(Z_IN) * a
        return math.exp(z) * (1 + 0.045 * ss(t, STOP + 0.3, 227.1)) * (1 + 0.035 * ss(t, 227.12, HIT))
    if t < KEYS_C[0][0] + 0.0:
        a = out((t - HIT) / (KEYS_C[0][0] - HIT), 5.0)
        return math.exp(math.log(Z_IN * 1.0816) * (1 - a) + math.log(1.36) * a)
    return math.exp(float(_zc(t)))


def roll(t):
    if t <= STOP:
        return -0.05 * (STOP - t) - 0.012 * max(0, t - 223) ** 2 + 0.012 * (STOP - 223) ** 2
    if t < HIT:
        return 0.025 * ss(t, STOP, HIT)
    return 0.025 - 0.42 * out((t - HIT) / 1.1, 4) - 0.045 * (t - HIT)


class Cam:
    def __init__(s, t):
        s.Z = zoom(t)
        s.a = roll(t)
        s.H = F / s.Z
        s.c, s.s = math.cos(s.a), math.sin(s.a)
        close = ss(math.log(s.Z), math.log(1.7), math.log(8.5))
        s.oy = -2.5 * close
        s.close = close

    def k(s, z):
        return s.H / np.maximum(s.H - z, s.H * 0.03)

    def p(s, x, y, z=0.0):
        k = s.k(z) * s.Z
        X = x
        Y = y - s.oy
        return W / 2 + (X * s.c - Y * s.s) * k, H / 2 + (X * s.s + Y * s.c) * k, k

    def ground(s, res):  # texture px -> screen, texture centred on the origin at `res` px per unit
        pass


# ---------- cast ----------
R0, DR, NR = 126.0, 58.0, 18
BAND = "WUWMWWUWMWUWWMUWWU"
PLAZA = R0 + DR * (NR - 1) + 52
NST = 7
ST_W = 118.0
ST_A = np.array([(i + 0.35) / NST * TAU for i in range(NST)])


def ring_time(i):
    return HIT + (0.0 + 0.075 * i if i < 3 else 0.19 + (i - 3) * 0.2)


def build():
    r = np.random.default_rng(12)
    L = dict(r=[], phi=[], ring=[], typ=[], ta=[], arr=[], street=[], off=[])
    for i in range(NR):
        R = R0 + DR * i
        n = int(TAU * R / 64)
        ph = r.random() * TAU
        for j in range(n):
            L["r"].append(R)
            L["phi"].append(ph + j / n * TAU)
            L["ring"].append(i)
            L["typ"].append(BAND[i])
            L["ta"].append(ring_time(i) + r.uniform(0, 0.05))
            L["arr"].append(
                -9 if i < 3 else (219.2 + 0.32 * (i - 3) + r.uniform(0, 1.5) if i < 12 else 218.6 + r.uniform(0, 3.6))
            )
            L["street"].append(-1)
            L["off"].append(0.0)
    tend = ring_time(NR - 1)
    for s in range(NST):
        for row in range(24):
            for lane in range(4):
                R = PLAZA + 34 + row * 62 + (31 if lane % 2 else 0)
                o = (lane - 1.5) * 56
                L["r"].append(math.hypot(R, o))
                L["phi"].append(ST_A[s] + math.atan2(o, R))
                L["ring"].append(NR + row)
                L["typ"].append("WUWM"[(row + lane) % 4] if (row + lane) % 2 else "W")
                L["ta"].append(tend + 0.12 + (R - PLAZA) / 560)
                L["arr"].append(-9)
                L["street"].append(s)
                L["off"].append(o)
    L = {k: np.array(v) for k, v in L.items()}
    n = len(L["r"])
    L["arr"] = np.minimum(L["arr"], 222.95)
    L["dur"] = np.full(n, 2.6)
    L["sx"] = r.random(n)
    L["sy"] = r.random(n)
    L["fem"] = np.where(L["typ"] == "W", True, np.where(L["typ"] == "M", False, r.random(n) < 0.5))
    L["skin"] = r.integers(0, len(SKIN), n)
    L["hair"] = r.integers(0, len(HAIR), n)
    L["grey"] = r.integers(0, 5, n)
    L["sty"] = r.integers(0, 3, n)
    return L


C = build()
N = len(C["r"])
DIRN = np.where(C["ring"] % 2 == 0, 1.0, -1.0)


def pos(t):
    """ground position, heading, for everybody"""
    te = min(t, STOP)
    A = march(te)
    phi = C["phi"] + np.where(C["street"] < 0, DIRN * A / C["r"], 0)
    r = C["r"].copy()
    u = np.clip((te - C["arr"]) / C["dur"], 0, 1)
    e = 1 - (1 - u) ** 2.2
    far = np.where(C["street"] < 0, (1 - e) * (620 + 260 * C["sx"]), 0)
    r = r + far
    if t > HIT:
        g = np.maximum(0, (t - C["ta"]) / P)
        st = np.floor(g) + (1 - np.exp(-4 * (g - np.floor(g)))) / (1 - math.exp(-4))
        phi = phi + np.where(C["street"] < 0, 0.5 * (st * 21 + g * 8) / C["r"], 0)
        sway = np.where(C["street"] >= 0, 7 * np.sin(math.pi * st / 1.0 + C["off"]), 0)
        phi = phi + sway / C["r"]
    if t <= STOP:
        r = r - np.where(C["street"] >= 0, (A * 0.5) % 1 * 0, 0)
    return r, phi, far


FREEZE = None


def heading(t):
    te = min(t, STOP)
    r1, p1, _ = pos(te - 0.05)
    r2, p2, _ = pos(te)
    dx = r2 * np.cos(p2) - r1 * np.cos(p1)
    dy = r2 * np.sin(p2) - r1 * np.sin(p1)
    h = np.arctan2(dy, dx)
    return np.where((C["street"] >= 0) | (np.hypot(dx, dy) < 0.02), p2 + math.pi, h)


HUE = None  # everybody's colour is where the wave found them


def hue():
    global HUE
    if HUE is None:
        _, p, _ = pos(STOP)
        HUE = (np.round(((p / TAU) % 1) * 44 + (C["sx"] - 0.5) * 1.6).astype(int)) % 44
    return HUE


# ---------- sprites ----------
LOD = [r * SCALE for r in (15, 21, 29, 40, 56, 78, 110, 150)]


def lod(px):
    for v in LOD:
        if v >= px * 0.98:
            return v
    return LOD[-1]


def new(sz):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, sz, sz)
    c = cairo.Context(s)
    c.translate(sz / 2, sz / 2)
    return s, c


COL44 = [spec(i / 44 * TAU) for i in range(44)]


@lru_cache(None)
def sp_skirt(R, ci, tw, var):
    s, c = new(int(R * 2.3))
    col = COL44[ci]
    col = (col, shade(col, -0.22), shade(col, 0.14))[var]
    skirt(
        c,
        R,
        col,
        random.Random(ci * 7 + var),
        n=(10 if R < 22 else 14),
        twist=0.62 * tw,
        trim=(CREAM if var != 2 else None) if R > 18 else None,
    )
    # rim light from above-left keeps the pleats from looking stamped
    return s


@lru_cache(None)
def sp_umb(R, ci):
    s, c = new(int(R * 2.3))
    col = COL44[ci]
    n = 8
    for i in range(n):
        a0, a1 = i / n * TAU, (i + 1) / n * TAU
        am = (a0 + a1) / 2
        c.move_to(0, 0)
        c.line_to(R * math.cos(a0), R * math.sin(a0))
        q = R * 0.87
        c.curve_to(
            q * math.cos(a0 + 0.22),
            q * math.sin(a0 + 0.22),
            q * math.cos(a1 - 0.22),
            q * math.sin(a1 - 0.22),
            R * math.cos(a1),
            R * math.sin(a1),
        )
        c.close_path()
        base = shade(col, 0.06) if i % 2 else mix(CREAM, col, 0.10)
        k = math.cos(am + 2.3) * 0.16
        g = cairo.RadialGradient(0, 0, 0, 0, 0, R)
        g.add_color_stop_rgba(0, *shade(base, -0.2 - k * 0.5))
        g.add_color_stop_rgba(0.75, *shade(base, 0.04 - k))
        g.add_color_stop_rgba(1, *shade(base, 0.22 - k))
        c.set_source(g)
        c.fill()
    c.set_source_rgba(*shade(col, 0.5)[:3], 0.55)
    c.set_line_width(max(0.7, R * 0.018))
    for i in range(n):
        a = i / n * TAU
        c.move_to(0, 0)
        c.line_to(R * 0.985 * math.cos(a), R * 0.985 * math.sin(a))
        c.stroke()
    c.arc(0, 0, R * 0.06, 0, TAU)
    c.set_source_rgba(*shade(col, 0.55))
    c.fill()
    return s


GREYS = [hexc(x) for x in ("#7f89aa", "#939cb9", "#69739a", "#a5acc4", "#5d668b")]


def suit(ci):
    return GREYS[-ci - 1] if ci < 0 else shade(COL44[ci], 0.62)


def hatc(ci):
    return GREYS[-ci - 1] if ci < 0 else shade(COL44[ci], -0.12)


@lru_cache(None)
def sp_coat(R, ci, fem):  # shoulders, nose along +x. R = half width of the shoulders
    s, c = new(int(R * 2.8))
    col = suit(ci)
    if fem:
        c.save()
        c.scale(0.95, 1.05)
        c.arc(-R * 0.06, 0, R * 1.08, 0, TAU)
        c.restore()
        c.set_source_rgba(*shade(col, 0.24))
        c.fill()
        for i in range(-3, 4):
            c.move_to(-R * 0.1, i * R * 0.12)
            c.line_to(-R * 1.0, i * R * 0.30)
            c.set_line_width(R * 0.05)
            c.set_source_rgba(*shade(col, 0.42)[:3], 0.5)
            c.stroke()
    c.save()
    c.scale(0.56, 1.0)
    c.arc(0, 0, R * (1.0 if not fem else 0.92), 0, TAU)
    c.restore()
    g = cairo.LinearGradient(R * 0.5, 0, -R * 0.5, 0)
    g.add_color_stop_rgba(0, *shade(col, -0.2))
    g.add_color_stop_rgba(1, *shade(col, 0.22))
    c.set_source(g)
    c.fill()
    c.move_to(R * 0.52, 0)
    c.line_to(R * 0.15, -R * 0.24)
    c.line_to(R * 0.15, R * 0.24)
    c.close_path()
    c.set_source_rgba(*(CREAM if ci >= 0 else shade(col, -0.45)))
    c.fill()
    return s


@lru_cache(None)
def sp_hat(R, ci):  # R = brim
    s, c = new(int(R * 2.5))
    col = hatc(ci)
    for rr, sq, co in (
        (1.0, 0.86, shade(col, 0.2)),
        (0.93, 0.8, shade(col, -0.04)),
        (0.66, 0.84, CREAM if ci >= 0 else shade(col, -0.45)),
        (0.59, 0.82, shade(col, 0.02)),
    ):
        c.save()
        c.scale(1.08, sq)
        c.arc(0, 0, R * rr, 0, TAU)
        c.restore()
        c.set_source_rgba(*co)
        c.fill()
    c.save()
    c.scale(1.6, 0.42)
    c.arc(0, 0, R * 0.25, 0, TAU)
    c.restore()
    c.set_source_rgba(*shade(col, 0.42))
    c.fill()
    return s


from figures import head as vhead


@lru_cache(None)
def sp_head(R, hi, sty):
    s, c = new(int(R * 7))
    vhead(c, R, HAIR[hi], ("bun", "tail", "bob")[sty], random.Random(3))
    return s


@lru_cache(None)
def sp_torso(R, ci, sk, var):
    s, c = new(int(R * 2.6))
    col = COL44[ci]
    col = (col, shade(col, -0.22), shade(col, 0.14))[var]
    c.save()
    c.scale(0.62, 1)
    c.arc(0, 0, R, 0, TAU)
    c.restore()
    c.set_source_rgba(*SKIN[sk])
    c.fill()
    c.save()
    c.scale(0.72, 0.72)
    c.arc(-R * 0.1, 0, R, 0, TAU)
    c.restore()
    c.set_source_rgba(*shade(col, 0.2))
    c.fill()
    return s


@lru_cache(None)
def sp_soft(R):
    s, c = new(int(R * 2.6))
    g = cairo.RadialGradient(0, 0, R * 0.62, 0, 0, R * 1.2)
    g.add_color_stop_rgba(0, 0, 0, 0, 1)
    g.add_color_stop_rgba(1, 0, 0, 0, 0)
    c.set_source(g)
    c.paint()
    return s


@lru_cache(None)
def sp_dot(R):
    s, c = new(int(R * 2 + 4))
    g = cairo.RadialGradient(0, 0, 0, 0, 0, R)
    g.add_color_stop_rgba(0, 1, 1, 1, 0.95)
    g.add_color_stop_rgba(0.45, 1, 1, 1, 0.6)
    g.add_color_stop_rgba(1, 1, 1, 1, 0)
    c.set_source(g)
    c.paint()
    return s


def put(c, fn, px, args, x, y, ang, al=1.0):
    if px < 0.8:
        return
    L_ = lod(px)
    s = fn(L_, *args)
    k = px / L_
    w = s.get_width() / 2
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    c.scale(k, k)
    c.set_source_surface(s, -w, -w)
    c.get_source().set_filter(cairo.FILTER_BILINEAR)
    c.paint() if al >= 1 else c.paint_with_alpha(al)
    c.restore()


# ---------- shadows of the waiting crowd: a figure laid on the snow ----------
def sil(c, fem, x, y, L, d, pose, wide=1.0):
    c.save()
    c.translate(x, y)
    c.rotate(d)
    c.scale(L, L * wide)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    if fem:
        c.move_to(0.22, -0.17)
        c.curve_to(0.38, -0.12, 0.5, -0.07, 0.57, -0.055)
        c.line_to(0.77, -0.085)
        c.line_to(0.80, 0)
        c.line_to(0.77, 0.085)
        c.line_to(0.57, 0.055)
        c.curve_to(0.5, 0.07, 0.38, 0.12, 0.22, 0.17)
        c.close_path()
        c.fill()
        c.set_line_width(0.035)
        c.move_to(0.24, -0.05)
        c.line_to(0, -0.05 - 0.09 * pose)
        c.stroke()
        c.move_to(0.24, 0.05)
        c.line_to(0, 0.05 - 0.09 * pose)
        c.stroke()
        c.set_line_width(0.032)
        c.move_to(0.76, -0.08)
        c.line_to(0.60, -0.13)
        c.line_to(0.47, -0.11 + 0.05 * pose)
        c.stroke()
        c.move_to(0.76, 0.08)
        c.line_to(0.60, 0.13)
        c.line_to(0.47, 0.11 + 0.05 * pose)
        c.stroke()
        c.arc(0.885, 0, 0.066, 0, TAU)
        c.fill()
        c.arc(0.955, 0.02, 0.036, 0, TAU)
        c.fill()
    else:
        c.move_to(0.40, -0.085)
        c.line_to(0.79, -0.115)
        c.line_to(0.82, 0)
        c.line_to(0.79, 0.115)
        c.line_to(0.40, 0.085)
        c.close_path()
        c.fill()
        c.set_line_width(0.06)
        c.move_to(0.44, -0.04)
        c.line_to(0, -0.05 - 0.10 * pose)
        c.stroke()
        c.move_to(0.44, 0.04)
        c.line_to(0, 0.05 - 0.10 * pose)
        c.stroke()
        c.set_line_width(0.045)
        c.move_to(0.77, -0.11)
        c.line_to(0.6, -0.16)
        c.line_to(0.46, -0.15 + 0.05 * pose)
        c.stroke()
        c.move_to(0.77, 0.11)
        c.line_to(0.6, 0.16)
        c.line_to(0.46, 0.15 + 0.05 * pose)
        c.stroke()
        c.arc(0.89, 0, 0.06, 0, TAU)
        c.fill()
        c.rectangle(0.925, -0.11, 0.024, 0.22)
        c.fill()
        c.rectangle(0.935, -0.063, 0.07, 0.126)
        c.fill()
    c.restore()


# ---------- the heroine ----------
def lock(c, pts, w, col, line=None):
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    n = len(pts)
    L_, R_ = [], []
    for i, (x, y) in enumerate(pts):
        a = pts[max(0, i - 1)]
        b = pts[min(n - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        d = math.hypot(dx, dy) or 1
        q = i / (n - 1)
        ww = w * (math.sin(math.pi * (0.18 + 0.80 * q)) ** 0.8) * (1 - 0.55 * q) + 0.002
        L_.append((x - dy / d * ww, y + dx / d * ww))
        R_.append((x + dy / d * ww, y - dx / d * ww))
    c.move_to(*L_[0])
    [c.line_to(*p) for p in L_[1:]]
    [c.line_to(*p) for p in R_[::-1]]
    c.close_path()
    c.set_source_rgba(*col)
    c.fill()
    if line:
        c.move_to(*pts[1])
        [c.line_to(*p) for p in pts[2:-2]]
        c.set_line_width(w * 0.10)
        c.set_source_rgba(*line)
        c.stroke()


def bez(p0, p1, p2, p3, n=22):
    o = []
    for i in range(n):
        t = i / (n - 1)
        u = 1 - t
        o.append(tuple(u**3 * p0[k] + 3 * u * u * t * p1[k] + 3 * u * t * t * p2[k] + t**3 * p3[k] for k in (0, 1)))
    return o


TAIL, MALE = True, False


def face(c, tilt, eye, smile, sway=0.0):
    """head radius 1, chin towards +y. tilt 0 = crown only, 1 = looking straight up at us. eye 0 shut .. 1 open"""
    hi = shade(HAIR_H, -0.22)
    dk = shade(HAIR_H, 0.45)
    sk = SK_H
    rr = random.Random(8)
    # ponytail and ribbon caught mid swing
    b = (0.10, -0.92)
    for i in range(13 if TAIL else 0):
        u = (i - 6) / 6
        e = (1.75 + 0.10 * u + rr.uniform(-0.14, 0.14) + 0.25 * sway, -1.80 + 0.22 * u + rr.uniform(-0.05, 0.05))
        pts = bez(b, (b[0] + 0.10 + 0.10 * u, -1.62 + 0.22 * u), (0.95 + 0.12 * u, -1.72 + 0.55 * u), e)
        lock(c, pts, 0.15, shade(HAIR_H, 0.10 + 0.12 * (i % 3 - 1)), (*hi[:3], 0.55))
    for x1, y1, x2, y2, x3, y3 in (
        ((-0.5, -1.55, -1.05, -1.05, -1.75, -1.60), (-0.25, -1.7, -0.85, -1.65, -1.25, -2.30)) if TAIL else ()
    ):
        lock(c, bez((0.02, -1.0), (x1, y1), (x2, y2), (x3, y3)), 0.085, RED, (*shade(RED, 0.4)[:3], 0.5))
    # head of hair
    lo = 1.02 - 0.50 * tilt
    wd = 1.10 - 0.02 * tilt
    c.new_path()
    c.arc(0, -0.10, 1.10, math.pi, TAU)
    c.curve_to(wd, 0.30 - 0.02 * tilt, 0.86 - 0.10 * tilt, lo * 0.80, 0.55 - 0.05 * tilt, lo * 0.92 + 0.0 * tilt)
    c.curve_to(0.25, lo, -0.25, lo, -0.55 + 0.05 * tilt, lo * 0.92)
    c.curve_to(-0.86 + 0.10 * tilt, lo * 0.80, -wd, 0.30 - 0.02 * tilt, -1.10, -0.10)
    c.close_path()
    g = cairo.RadialGradient(-0.25, -0.5, 0.1, 0, -0.1, 1.15)
    g.add_color_stop_rgba(0, *shade(HAIR_H, -0.12))
    g.add_color_stop_rgba(1, *dk)
    c.set_source(g)
    c.fill()
    if tilt > 0.02:
        c.save()
        if tilt < 0.98:
            c.arc(0, -0.05, 1.10, 0, TAU)
            c.clip()
        fy = 1.75 * (1 - tilt)
        sq = 0.45 + 0.55 * tilt
        c.translate(0, fy)
        c.scale(1, sq)
        # ears, face
        for s in (-1, 1):
            c.save()
            c.translate(s * 0.80, 0.10)
            c.rotate(-s * 0.12)
            c.scale(0.55, 1)
            c.arc(0, 0, 0.19, 0, TAU)
            c.restore()
            c.set_source_rgba(*shade(sk, 0.16))
            c.fill()

        def oval():
            c.move_to(-0.78, -0.12)
            c.curve_to(-0.80, -0.86, 0.80, -0.86, 0.78, -0.12)
            c.curve_to(0.78, 0.38, 0.52, 0.74, 0.20, 0.93)
            c.curve_to(0.08, 0.99, -0.08, 0.99, -0.20, 0.93)
            c.curve_to(-0.52, 0.74, -0.78, 0.38, -0.78, -0.12)
            c.close_path()

        oval()
        g = cairo.RadialGradient(-0.10, -0.02, 0.15, 0, 0.05, 1.02)
        g.add_color_stop_rgba(0, *mix(sk, (1, 0.95, 0.87, 1), 0.45))
        g.add_color_stop_rgba(0.62, *sk)
        g.add_color_stop_rgba(1, *mix(sk, (0.70, 0.36, 0.34, 1), 0.42))
        c.set_source(g)
        c.fill_preserve()
        c.save()
        c.clip()
        for s in (-1, 1):
            g = cairo.RadialGradient(s * 0.47, 0.33, 0, s * 0.47, 0.33, 0.30)
            g.add_color_stop_rgba(0, 0.92, 0.36, 0.33, 0.36)
            g.add_color_stop_rgba(1, 0.92, 0.36, 0.33, 0)
            c.set_source(g)
            c.paint()
            g = cairo.RadialGradient(s * 0.33, 0.02, 0.02, s * 0.33, 0.04, 0.25)
            g.add_color_stop_rgba(0, 0.72, 0.38, 0.36, 0.26)
            g.add_color_stop_rgba(1, 0.72, 0.38, 0.36, 0)
            c.set_source(g)
            c.paint()
        # nose: one soft side plane, two nostrils, a light on the tip
        c.move_to(0.045, -0.05)
        c.curve_to(0.09, 0.15, 0.12, 0.26, 0.125, 0.34)
        c.curve_to(0.10, 0.43, 0.03, 0.43, 0, 0.42)
        c.curve_to(0.05, 0.30, 0.05, 0.10, 0.045, -0.05)
        c.set_source_rgba(0.74, 0.40, 0.34, 0.30)
        c.fill()
        for s in (-1, 1):
            c.save()
            c.translate(s * 0.058, 0.402)
            c.rotate(s * 0.35)
            c.scale(1, 0.5)
            c.arc(0, 0, 0.030, 0, TAU)
            c.restore()
            c.set_source_rgba(0.50, 0.22, 0.22, 0.75)
            c.fill()
        g = cairo.RadialGradient(-0.02, 0.30, 0, -0.02, 0.30, 0.09)
        g.add_color_stop_rgba(0, 1, 0.97, 0.92, 0.75)
        g.add_color_stop_rgba(1, 1, 0.97, 0.92, 0)
        c.set_source(g)
        c.paint()
        for x, y in (
            (-0.36, 0.24),
            (-0.28, 0.30),
            (-0.44, 0.30),
            (-0.20, 0.25),
            (0.34, 0.25),
            (0.42, 0.31),
            (0.26, 0.30),
            (0.19, 0.24),
            (-0.05, 0.19),
        ):
            c.arc(x, y, 0.0135, 0, TAU)
            c.set_source_rgba(0.66, 0.34, 0.26, 0.5)
            c.fill()
        c.restore()
        # eyes
        for s in (-1, 1):
            ex, ey = s * 0.325, 0.06
            w = 0.185
            o = eye
            up = 0.135 * o
            lo = 0.062 * (0.35 + 0.65 * o)
            c.save()
            c.translate(ex, ey)
            c.scale(s, 1)  # +x is the outer corner
            if o > 0.06:
                c.move_to(-w, 0.025)
                c.curve_to(-w * 0.55, -up * 1.25 + 0.02, w * 0.45, -up * 1.45, w, -0.035)
                c.curve_to(w * 0.6, lo * 1.35, -w * 0.35, lo * 1.5, -w, 0.025)
                c.close_path()
                c.set_source_rgba(1, 0.985, 0.95, 1)
                c.fill_preserve()
                c.save()
                c.clip()
                g = cairo.RadialGradient(0, -0.012, 0.03, 0, -0.012, 0.112)
                g.add_color_stop_rgba(0, *hexc("#5b3420"))
                g.add_color_stop_rgba(0.62, *hexc("#6e4226"))
                g.add_color_stop_rgba(1, *hexc("#2a1512"))
                c.arc(0, -0.012, 0.108, 0, TAU)
                c.set_source(g)
                c.fill()
                c.arc(0, -0.012, 0.050, 0, TAU)
                c.set_source_rgba(0.06, 0.03, 0.05, 1)
                c.fill()
                c.save()
                c.scale(1, 0.5)
                c.arc(0, 0.11, 0.062, 0, TAU)
                c.restore()
                c.set_source_rgba(0.86, 0.56, 0.32, 0.55)
                c.fill()
                c.move_to(-w, -0.2)
                c.line_to(w, -0.2)
                c.line_to(w, -up * 0.55)
                c.curve_to(w * 0.4, -up * 0.95, -w * 0.4, -up * 0.8, -w, 0.0)
                c.close_path()
                c.set_source_rgba(0.25, 0.12, 0.22, 0.26)
                c.fill()
                c.arc(-s * 0.036, -0.052, 0.028, 0, TAU)
                c.set_source_rgba(1, 1, 1, 1)
                c.fill()
                c.arc(s * 0.038, 0.024, 0.013, 0, TAU)
                c.set_source_rgba(1, 1, 1, 0.85)
                c.fill()
                c.restore()
            yo = (
                lambda q: -(up * 1.05 * 4 * q * (1 - q)) * 1.0
                + (0.025 * (1 - q) - 0.035 * q)
                + (1 - o) * 0.055 * 4 * q * (1 - q)
            )
            qs = [i / 16 for i in range(17)]
            top = [(-w + 2 * w * q, yo(q)) for q in qs]  # lash line, thick to the outside
            c.move_to(*top[0])
            [c.line_to(*p) for p in top]
            c.line_to(w * 1.20, -0.075 + 0.05 * (1 - o))
            [c.line_to(p[0], p[1] - 0.012 - 0.034 * q) for p, q in list(zip(top, qs))[::-1]]
            c.close_path()
            c.set_source_rgba(*shade(HAIR_H, 0.3))
            c.fill()
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.set_line_width(0.013)
            for q in () if MALE else ((0.72, 0.84, 0.95) if o > 0.3 else (0.4, 0.55, 0.7, 0.85, 0.97)):
                x, y = -w + 2 * w * q, yo(q)
                d = 1 if o > 0.3 else -1
                c.move_to(x, y)
                c.line_to(x + 0.030 + 0.030 * q, y - d * (0.038 + 0.006 * q))
                c.stroke()
            if o > 0.3:
                c.move_to(-w * 0.8, -up * 1.05 - 0.022)
                c.curve_to(-w * 0.3, -up * 1.55 - 0.05, w * 0.5, -up * 1.6 - 0.05, w * 0.98, -0.115)
                c.set_line_width(0.011)
                c.set_source_rgba(0.62, 0.30, 0.28, 0.55)
                c.stroke()
            by = -0.245 - 0.02 * smile  # brow
            c.move_to(-w * 0.90, by + 0.020)
            c.curve_to(-w * 0.80, by - 0.022, -w * 0.2, by - 0.062, w * 0.1, by - 0.052)
            c.curve_to(w * 0.35, by - 0.046, w * 0.75, by - 0.02, w * 1.22, by + 0.062)
            c.curve_to(w * 0.5, by + 0.002, -w * 0.2, by - 0.008, -w * 0.90, by + 0.020)
            c.close_path()
            c.set_source_rgba(*HAIR_H[:3], 0.88)
            c.fill()
            c.restore()
        # mouth
        m = 0.60
        w = 0.165 + 0.060 * smile
        up = 0.052 * smile
        c.move_to(-w, m - up)
        c.curve_to(-w * 0.55, m - 0.060, -0.05, m - 0.070, 0, m - 0.042)
        c.curve_to(0.05, m - 0.070, w * 0.55, m - 0.060, w, m - up)
        c.curve_to(w * 0.5, m + 0.030, -w * 0.5, m + 0.030, -w, m - up)
        c.set_source_rgba(*(shade(sk, 0.42) if MALE else hexc("#b52f35")))
        c.fill()
        c.move_to(-w, m - up)
        c.curve_to(-w * 0.5, m + 0.018 + 0.02 * smile, w * 0.5, m + 0.018 + 0.02 * smile, w, m - up)
        c.curve_to(w * 0.55, m + 0.120, -w * 0.55, m + 0.120, -w, m - up)
        c.set_source_rgba(*(mix(sk, (0.72, 0.30, 0.28, 1), 0.45) if MALE else hexc("#d64b48")))
        c.fill()
        c.save()
        c.translate(-0.02, m + 0.055)
        c.scale(1, 0.32)
        c.arc(0, 0, 0.065, 0, TAU)
        c.restore()
        c.set_source_rgba(1, 0.84, 0.78, 0.5)
        c.fill()
        for s in (-1, 1):
            c.move_to(s * (w + 0.012), m - up - 0.018)
            c.curve_to(s * (w + 0.03), m - up, s * (w + 0.028), m - up + 0.012, s * (w + 0.015), m - up + 0.022)
            c.set_line_width(0.010)
            c.set_source_rgba(0.62, 0.27, 0.25, 0.45)
            c.stroke()
        c.save()
        c.translate(0, m + 0.165)
        c.scale(1, 0.35)
        c.arc(0, 0, 0.08, 0, TAU)
        c.restore()
        c.set_source_rgba(0.75, 0.40, 0.34, 0.22)
        c.fill()
        c.restore()
        # hair swept back from a side parting
        hl = lambda y: fy + y * sq
        c.save()
        c.new_path()
        c.arc(0, -0.10, 1.13, 0, TAU)
        c.clip()
        for s, x0 in ((-1, -0.16), (1, -0.16)):
            for i in range(9):
                q = i / 8
                ex = s * (0.98 - 0.05 * q)
                lock(
                    c,
                    bez(
                        (x0 + s * 0.02 * i, hl(-0.80) - 0.10 * q),
                        (x0 + s * (0.30 + 0.25 * q), hl(-0.74) - 0.02 * q),
                        (s * (0.74 + 0.14 * q), hl(-0.62 + 0.05 * q)),
                        (ex, hl(0.02 + 0.36 * (1 - q) * tilt)),
                        18,
                    ),
                    0.115,
                    shade(HAIR_H, (0.16, -0.02, 0.08)[i % 3]),
                    (*hi[:3], 0.55),
                )
        c.save()
        c.arc(0, -0.10, 1.105, 0, TAU)
        c.clip()
        c.rectangle(-1.3, -1.3, 2.6, 1.3 + hl(-0.74))
        c.set_source_rgba(*shade(HAIR_H, 0.06))
        c.fill()
        c.restore()
        if tilt > 0.6:
            al = ss(tilt, 0.6, 1)
            for x0, y0, x1, y1, x2, y2, x3, y3 in (
                (-0.55, -0.62, -1.0, -0.3, -1.05, 0.15, -0.80, 0.52),
                (0.50, -0.62, 1.02, -0.25, 1.02, 0.20, 0.84, 0.46),
                (-0.2, -0.78, -0.55, -0.62, -0.72, -0.4, -0.70, -0.18),
            ):
                lock(c, bez((x0, hl(y0)), (x1, hl(y1)), (x2, hl(y2)), (x3, hl(y3))), 0.035, (*HAIR_H[:3], al))
        c.restore()
    # combed strands over the crown
    c.save()
    c.arc(0, -0.10, 1.10, 0, TAU)
    c.clip()
    lim = 1.75 * (1 - tilt) - 0.74 * (0.45 + 0.55 * tilt)
    c.set_line_width(0.022)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(-9, 10):
        u = i / 9
        c.move_to(u * 1.05, min(1.0, lim + 0.10 * abs(u) + 0.02))
        c.curve_to(u * 1.02, lim * 0.5 - 0.35, u * 0.55, -0.85, 0.08 + u * 0.12, -0.98)
        c.set_source_rgba(*hi[:3], 0.50 if i % 2 else 0.25)
        c.stroke()
    c.restore()
    if tilt > 0.5:  # loose fringe
        al = ss(tilt, 0.5, 1)
        for x0, x1, y1, x2, y2, x3, y3, w in (
            (-0.12, -0.30, -0.70, -0.48, -0.55, -0.62, -0.24, 0.085),
            (-0.10, -0.20, -0.68, -0.30, -0.52, -0.40, -0.33, 0.075),
            (-0.08, -0.06, -0.66, -0.10, -0.50, -0.17, -0.37, 0.070),
            (-0.06, 0.10, -0.68, 0.20, -0.54, 0.24, -0.36, 0.075),
            (-0.04, 0.28, -0.72, 0.46, -0.58, 0.58, -0.26, 0.085),
        ):
            lock(
                c,
                bez((x0, -0.90), (x1, y1), (x2, y2), (x3, y3)),
                w,
                (*shade(HAIR_H, 0.05)[:3], al),
                (*hi[:3], 0.5 * al),
            )
    if not TAIL:
        return
    c.save()
    c.translate(b[0] + 0.03, b[1] - 0.10)
    c.rotate(0.35)
    c.scale(1, 0.55)
    c.arc(0, 0, 0.22, 0, TAU)
    c.restore()
    c.set_source_rgba(*RED)
    c.fill()
    c.save()
    c.translate(b[0] + 0.02, b[1] - 0.13)
    c.rotate(0.35)
    c.scale(1, 0.5)
    c.arc(0, 0, 0.15, 0, TAU)
    c.restore()
    c.set_source_rgba(*shade(RED, -0.2))
    c.fill()


def hero_limb(c, s, B, lift):
    """tapered arm and hand in body units; s = side"""
    sh = (s * 0.27 * B, 0.02 * B)
    el = (s * 0.78 * B, (0.10 - 0.05 * lift) * B)
    wr = (s * 1.10 * B, (-0.10 - 0.14 * lift) * B)
    pts = bez(sh, (s * 0.55 * B, 0.06 * B), (el[0] + s * 0.08 * B, el[1]), wr, 20)
    L_, R_ = [], []
    for i, (x, y) in enumerate(pts):
        a = pts[max(0, i - 1)]
        b = pts[min(19, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        d = math.hypot(dx, dy)
        w = B * (0.092 - 0.062 * (i / 19) ** 0.75)
        L_.append((x - dy / d * w, y + dx / d * w))
        R_.append((x + dy / d * w, y - dx / d * w))
    c.move_to(*L_[0])
    [c.line_to(*p) for p in L_[1:]]
    [c.line_to(*p) for p in R_[::-1]]
    c.close_path()
    g = cairo.LinearGradient(0, -0.12 * B, 0, 0.12 * B)
    g.add_color_stop_rgba(0, *mix(SK_H, (1, 0.95, 0.87, 1), 0.35))
    g.add_color_stop_rgba(1, *mix(SK_H, (0.7, 0.36, 0.34, 1), 0.25))
    c.set_source(g)
    c.fill()
    c.save()
    c.translate(*wr)
    c.scale(s, 1)
    c.rotate(-0.55 - 0.28 * lift)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_source_rgba(*mix(SK_H, (1, 0.95, 0.87, 1), 0.10))
    c.save()
    c.scale(1.5, 0.74)
    c.arc(0.024 * B, 0, 0.044 * B, 0, TAU)
    c.restore()
    c.fill()
    for dy, ln, an in ((-0.022, 0.098, -0.5), (-0.007, 0.112, 0.1), (0.009, 0.106, 0.9), (0.023, 0.086, 1.9)):
        c.move_to(0.062 * B, dy * B)
        c.curve_to(
            (0.062 + ln * 0.4) * B,
            dy * B,
            (0.062 + ln * 0.7) * B,
            (dy + an * 0.006) * B,
            (0.062 + ln) * B,
            (dy + an * 0.016) * B,
        )
        c.set_line_width(0.0195 * B)
        c.stroke()
    c.move_to(0.025 * B, -0.022 * B)
    c.curve_to(0.05 * B, -0.05 * B, 0.07 * B, -0.058 * B, 0.092 * B, -0.060 * B)
    c.set_line_width(0.021 * B)
    c.stroke()
    c.restore()


def hero_skirt(c, R, B):
    n = 26
    TW = 0.50

    def rim(R_, amp, ph, m):
        for i in range(m * 14 + 1):
            a = i / (m * 14) * TAU
            r = R_ * (1 + amp * (abs(math.sin(m * a / 2 + ph)) - 0.6))
            (c.line_to if i else c.move_to)(r * math.cos(a), r * math.sin(a))
        c.close_path()

    rim(R * 1.075, 0.050, 0.4, 34)
    c.set_source_rgba(*hexc("#e9c9c4")[:3], 0.85)
    c.fill()
    rim(R * 1.045, 0.045, 0, 30)
    c.set_source_rgba(*hexc("#d8cdea"))
    c.fill()
    rim(R, 0.055, 0, n)
    c.save()
    c.set_source_rgba(1, 0.985, 0.96, 1)
    c.fill_preserve()
    c.clip()
    tw = lambda r: TW * max(0.0, 1 - r / R) ** 1.3
    edge = lambda q, r: (r * math.cos(q - tw(r)), r * math.sin(q - tw(r)))
    rs = [R * x / 20 for x in range(2, 23)]
    for i in range(n):
        q0 = i / n * TAU
        w_ = TAU / n
        for u0, u1, col, al in (
            (0.46, 1.0, "#ddd2ea", 0.90),
            (0.62, 1.0, "#c2b3da", 0.70),
            (0.82, 1.0, "#9d8cc4", 0.60),
            (0.08, 0.30, "#ffffff", 0.95),
        ):
            A = [edge(q0 + w_ * u0 * (1 - 0.25 * (1 - r / R)), r) for r in rs]
            Z_ = [edge(q0 + w_ * u1, r) for r in rs]
            c.move_to(*A[0])
            [c.line_to(*p) for p in A[1:]]
            [c.line_to(*p) for p in Z_[::-1]]
            c.close_path()
            g = cairo.RadialGradient(0, 0, R * 0.15, 0, 0, R * 1.05)
            k = hexc(col)[:3]
            g.add_color_stop_rgba(0, *k, al)
            g.add_color_stop_rgba(0.8, *k, al * 0.75)
            g.add_color_stop_rgba(1, *k, al * 0.35)
            c.set_source(g)
            c.fill()
    g = cairo.RadialGradient(0, 0, B * 0.30, 0, 0.10 * B, B * 0.72)
    g.add_color_stop_rgba(0, 0.36, 0.27, 0.52, 0.62)
    g.add_color_stop_rgba(1, 0.36, 0.27, 0.52, 0)
    c.set_source(g)
    c.paint()
    c.restore()
    if R > 150:  # embroidery, only there for the close shot
        for i in range(n * 3):
            q = (i + 0.5) / (n * 3) * TAU
            x, y = R * 0.885 * math.cos(q), R * 0.885 * math.sin(q)
            c.save()
            c.translate(x, y)
            c.rotate(q)
            k = R * 0.0125
            if i % 3 == 1:
                for j in range(5):
                    c.save()
                    c.rotate(j / 5 * TAU)
                    c.translate(k * 1.05, 0)
                    c.scale(1, 0.62)
                    c.arc(0, 0, k * 0.75, 0, TAU)
                    c.restore()
                    c.set_source_rgba(*RED)
                    c.fill()
                c.arc(0, 0, k * 0.5, 0, TAU)
                c.set_source_rgba(*hexc("#f7c04a"))
                c.fill()
            else:
                c.save()
                c.rotate(0.7 if i % 3 else -0.7)
                c.scale(1.5, 0.5)
                c.arc(0, 0, k * 0.7, 0, TAU)
                c.restore()
                c.set_source_rgba(*hexc("#4f8f86"))
                c.fill()
            c.restore()


def hero(c, cam, t):
    B = 47.0
    if t <= STOP:
        ang = math.pi * 0 - (march(STOP) - march(t)) * 0.021 - max(0, 206.76 - t) * 0.30
        R = 50 + 3 * math.sin(march(t) * 0.03)
        tilt, eye, smile = 0, 0, 0
    elif t < HIT:
        ang = 0
        R = 52.0
        tilt = ss(t, STOP + 0.16, STOP + 0.62)
        eye = ss(t, STOP + 0.80, STOP + 1.02) * (1 - 0.0 * t)
        smile = 0.25 * ss(t, STOP + 1.0, STOP + 1.4) + 0.75 * ss(t, 226.78, 227.22)
    else:
        tau = t - HIT
        R = 80 - 28 * math.exp(-7 * tau) * math.cos(11 * tau)
        g = groove(t)
        f = g / 2 - math.floor(g / 2)
        R *= 1 + 0.07 * math.exp(-3.2 * f) * (tau > 0.5)
        ang = 3.2 * (1 - math.exp(-2.2 * tau)) + 1.5 * tau
        tilt = eye = 1.0
        smile = 1.0
    a = ang + cam.a
    x, y, k = cam.p(0, 0, 34.0)
    c.save()
    c.translate(x, y)
    c.rotate(a)
    hero_skirt(c, R * k, B * k)
    c.restore()
    x, y, k = cam.p(0, 0, 60.0)
    c.save()
    c.translate(x, y)
    c.rotate(a)
    b = B * k  # torso
    dn = 0.06 * b * tilt
    c.save()
    c.translate(0, dn)
    c.scale(1, 0.56)
    c.arc(0, 0, 0.39 * b, 0, TAU)
    c.restore()
    g = cairo.RadialGradient(0, dn, 0, 0, dn, 0.42 * b)
    g.add_color_stop_rgba(0, *mix(SK_H, (0.7, 0.36, 0.34, 1), 0.16))
    g.add_color_stop_rgba(1, *SK_H)
    c.set_source(g)
    c.fill()
    for s in (-1, 1):
        hero_limb(c, s, b, 0.5 + 0.5 * tilt)
    u = lambda y: (y + 0.095 * tilt) * b  # bodice: sweetheart neckline, thin straps
    c.move_to(-0.315 * b, u(0.02))
    c.curve_to(-0.24 * b, u(0.05), -0.10 * b, u(0.07), 0, u(0.125))
    c.curve_to(0.10 * b, u(0.07), 0.24 * b, u(0.05), 0.315 * b, u(0.02))
    c.curve_to(0.36 * b, u(0.17), 0.21 * b, u(0.27), 0, u(0.27))
    c.curve_to(-0.21 * b, u(0.27), -0.36 * b, u(0.17), -0.315 * b, u(0.02))
    c.close_path()
    g = cairo.LinearGradient(0, u(0), 0, u(0.28))
    g.add_color_stop_rgba(0, 1, 0.99, 0.97, 1)
    g.add_color_stop_rgba(0.7, *hexc("#ece3f0"))
    g.add_color_stop_rgba(1, *hexc("#c9bbdb"))
    c.set_source(g)
    c.fill()
    for s in (-1, 1):
        c.move_to(s * 0.300 * b, u(0.035))
        c.curve_to(s * 0.31 * b, u(-0.05), s * 0.28 * b, u(-0.12), s * 0.25 * b, u(-0.19))
        c.set_line_width(0.022 * b)
        c.set_source_rgba(1, 0.99, 0.97, 1)
        c.stroke()
    c.move_to(-0.24 * b, u(0.235))
    c.curve_to(-0.12 * b, u(0.285), 0.12 * b, u(0.285), 0.24 * b, u(0.235))
    c.set_line_width(0.022 * b)
    c.set_source_rgba(*RED)
    c.stroke()
    c.restore()
    x, y, k = cam.p(0, 0, 86.0)
    c.save()
    c.translate(x, y)
    c.rotate(a)
    hr = 0.222 * B * k
    c.translate(0, -0.20 * B * k * tilt * 0.55)
    c.scale(hr, hr)
    if tilt > 0.3:
        nc = mix(SK_H, (0.55, 0.22, 0.26, 1), 0.55)[:3]
        c.save()
        c.translate(0, 0.62)
        c.scale(1.18, 1)
        g = cairo.RadialGradient(0, 0, 0.30, 0, 0.02, 0.66)
        g.add_color_stop_rgba(0, *nc, 0.85 * tilt)
        g.add_color_stop_rgba(0.45, *nc, 0.60 * tilt)
        g.add_color_stop_rgba(1, *nc, 0)
        c.set_source(g)
        c.arc(0, 0, 0.8, 0, TAU)
        c.fill()
        c.restore()
    face(c, tilt, eye, smile, 0.1 * math.sin(3 * t) if t > HIT else 0)
    c.restore()


# ---------- city ----------
def city():
    r = np.random.default_rng(7)
    B = []
    for r0, r1 in ((PLAZA + 26, PLAZA + 430), (PLAZA + 600, PLAZA + 1080), (PLAZA + 1240, PLAZA + 1700)):
        for s in range(NST):
            a0, a1 = ST_A[s], ST_A[s] + TAU / NST
            rm = (r0 + r1) / 2
            span = (a1 - a0) * rm - 2 * (ST_W + 22)
            n = max(2, round(span / 330))
            cuts = np.linspace(0, 1, n + 1) + np.r_[0, r.uniform(-0.06, 0.06, n - 1) * 2 / n, 0]
            for q0, q1 in zip(cuts, cuts[1:]):

                def ang(R, q):
                    m = (ST_W + 22) / R
                    return a0 + m + (a1 - a0 - 2 * m) * q

                g = 9
                rr0, rr1 = r0 + r.uniform(0, 14), r1 - r.uniform(0, 60)
                A0, A1, A2, A3 = (
                    ang(rr0, q0) + g / rr0,
                    ang(rr0, q1) - g / rr0,
                    ang(rr1, q1) - g / rr1,
                    ang(rr1, q0) + g / rr1,
                )
                h = r.uniform(150, 390)
                B.append(
                    dict(
                        q=np.array(
                            [
                                [rr0 * math.cos(A0), rr0 * math.sin(A0)],
                                [rr0 * math.cos(A1), rr0 * math.sin(A1)],
                                [rr1 * math.cos(A2), rr1 * math.sin(A2)],
                                [rr1 * math.cos(A3), rr1 * math.sin(A3)],
                            ]
                        ),
                        h=h,
                        r=rr0,
                        col=r.integers(0, 4),
                        seed=int(r.integers(1e6)),
                    )
                )
    B.sort(key=lambda b: -b["r"])
    return B


CITY = city()
BRICK = [hexc(x) for x in ("#4b4a78", "#5a4a72", "#3f5080", "#66506e")]


def buildings(c, cam, t, wave):
    half = math.hypot(W, H) / 2 / cam.Z
    if half < PLAZA:
        return
    for b in CITY:
        if b["r"] - 60 > half:
            continue
        q, h = b["q"], b["h"]
        bx, by, _ = cam.p(q[:, 0], q[:, 1], 0.0)
        tx, ty, tk = cam.p(q[:, 0], q[:, 1], h)
        col = BRICK[b["col"]]
        rr = random.Random(b["seed"])
        lit = ss(wave, b["r"] - 120, b["r"] + 160)
        for i, sh in ((2, 0.5), (1, 0.38), (3, 0.30), (0, 0.0)):
            j = (i + 1) % 4
            c.move_to(bx[i], by[i])
            c.line_to(bx[j], by[j])
            c.line_to(tx[j], ty[j])
            c.line_to(tx[i], ty[i])
            c.close_path()
            c.set_source_rgba(*shade(col, sh))
            c.fill()
        fl = int(h / 46)
        nw = int(np.hypot(*(q[1] - q[0])) / 34)  # windows on the wall that faces the square
        for i, n_ in ((0, nw),):
            j = 1
            P0, P1 = q[i], q[j]
            for f_ in range(fl):
                z0, z1 = 14 + f_ * 46, 14 + f_ * 46 + 26
                for w_ in range(n_):
                    on = rr.random() < 0.16 + 0.70 * lit
                    u0, u1 = (w_ + 0.25) / n_, (w_ + 0.75) / n_
                    a = P0 + (P1 - P0) * u0
                    d = P0 + (P1 - P0) * u1
                    xa, ya, _ = cam.p(a[0], a[1], z0)
                    xb, yb, _ = cam.p(d[0], d[1], z0)
                    xc, yc, _ = cam.p(d[0], d[1], z1)
                    xd, yd, _ = cam.p(a[0], a[1], z1)
                    c.move_to(xa, ya)
                    c.line_to(xb, yb)
                    c.line_to(xc, yc)
                    c.line_to(xd, yd)
                    c.close_path()
                    c.set_source_rgba(*((1.0, 0.84, 0.50, 1) if on else shade(col, 0.55)))
                    c.fill()
        # roof: parapet, snow, clutter
        c.move_to(tx[0], ty[0])
        [c.line_to(tx[i], ty[i]) for i in (1, 2, 3)]
        c.close_path()
        c.set_source_rgba(*shade(col, -0.25))
        c.fill()
        cx, cy = q.mean(0)
        inn = [((x - cx) * 0.94 + cx, (y - cy) * 0.94 + cy) for x, y in q]
        pp = [cam.p(x, y, h - 3) for x, y in inn]
        c.move_to(*pp[0][:2])
        [c.line_to(*p[:2]) for p in pp[1:]]
        c.close_path()
        c.set_source_rgba(*hexc("#c3cbe6"))
        c.fill()
        ux = q[1] - q[0]
        vx = q[3] - q[0]
        for _ in range(rr.randint(2, 5)):
            u, v = rr.uniform(0.15, 0.75), rr.uniform(0.12, 0.75)
            kind = rr.random()
            o = q[0] + ux * u + vx * v
            du = ux / np.linalg.norm(ux)
            dv = vx / np.linalg.norm(vx)
            a_, b_ = rr.uniform(22, 60), rr.uniform(22, 60)
            if kind < 0.3:
                X, Y, K = cam.p(o[0], o[1], h + 45)
                X0, Y0, K0 = cam.p(o[0] + 8, o[1] + 10, h)
                c.arc(X0, Y0, 28 * K0, 0, TAU)
                c.set_source_rgba(0.25, 0.28, 0.5, 0.5)
                c.fill()
                c.arc(X, Y, 25 * K, 0, TAU)
                c.set_source_rgba(*hexc("#8a6a78"))
                c.fill()
                c.arc(X, Y, 21 * K, 0, TAU)
                c.set_source_rgba(*hexc("#dfe4f4"))
                c.fill()
            else:
                hz = h + rr.uniform(10, 40)
                pts = [o, o + du * a_, o + du * a_ + dv * b_, o + dv * b_]
                P0 = [cam.p(p[0] + 9, p[1] + 11, h) for p in pts]
                P1 = [cam.p(p[0], p[1], hz) for p in pts]
                c.move_to(*P0[0][:2])
                [c.line_to(*p[:2]) for p in P0[1:]]
                c.close_path()
                c.set_source_rgba(0.25, 0.28, 0.5, 0.5)
                c.fill()
                c.move_to(*P1[0][:2])
                [c.line_to(*p[:2]) for p in P1[1:]]
                c.close_path()
                c.set_source_rgba(*((1, 0.80, 0.45, 1) if kind > 0.75 and lit > 0.3 else hexc("#e6eaf7")))
                c.fill()


# ---------- ground ----------
TEX, TR = 4400, 0.80  # texture px, px per unit


def make_ground(trod=True, out=WORK / "ground.npy"):
    r = np.random.default_rng(5)
    n = TEX
    hgt = np.zeros((n, n), np.float32)
    for sc, k in ((2.2, 0.8), (7, 1.7), (24, 3.2), (80, 6.0)):
        m = max(1, int(sc / 2))
        g = cv2.GaussianBlur(r.normal(0, 1, (n // m, n // m)).astype(np.float32), (0, 0), sc / m)
        hgt += cv2.resize(g / g.std(), (n, n), interpolation=cv2.INTER_CUBIC) * k * 0.5
    s = cairo.ImageSurface(cairo.FORMAT_A8, n, n)
    c = cairo.Context(s)
    c.translate(n / 2, n / 2)
    c.scale(TR, TR)
    rr = random.Random(2)
    for i in range(NR if trod else 0):  # trodden rings
        R = R0 + DR * i
        for lap in range(2):
            m = int(TAU * R / 27)
            for j in range(m):
                a = j / m * TAU + rr.uniform(-0.01, 0.01) + lap * 0.3
                q = R + (6 if j % 2 else -6) + rr.uniform(-7, 7)
                c.save()
                c.translate(q * math.cos(a), q * math.sin(a))
                c.rotate(a + TAU / 4 + rr.uniform(-0.2, 0.2))
                c.scale(1, 0.42)
                c.arc(0, 0, 8.5, 0, TAU)
                c.restore()
                c.set_source_rgba(1, 1, 1, rr.uniform(0.35, 0.9))
                c.fill()
    for a in (ST_A if trod else ()):  # wheel ruts down the streets
        for o in (-62, -34, 34, 62):
            c.move_to((PLAZA) * math.cos(a) - o * math.sin(a), PLAZA * math.sin(a) + o * math.cos(a))
            c.line_to(3000 * math.cos(a) - o * math.sin(a), 3000 * math.sin(a) + o * math.cos(a))
            c.set_line_width(11)
            c.set_source_rgba(1, 1, 1, 0.5)
            c.stroke()
    m = np.ndarray((n, s.get_stride()), np.uint8, bytearray(s.get_data()))[:, :n].astype(np.float32) / 255
    m = cv2.GaussianBlur(m, (0, 0), 1.1)
    hgt -= m * 9
    gx = cv2.Sobel(hgt, cv2.CV_32F, 1, 0, ksize=3) / 8
    gy = cv2.Sobel(hgt, cv2.CV_32F, 0, 1, ksize=3) / 8
    lit = 1 + np.clip((gx * 0.8 + gy * 0.6) * 0.20, -0.38, 0.12)
    sh = np.clip(1 - lit, 0, 1)
    img = np.empty((n, n, 3), np.uint8)
    base = (250, 238, 232)
    for ch, kk in enumerate((0.0, 0.28, 0.5)):
        img[..., ch] = np.clip(base[ch] * lit * (1 - sh * kk) * (1 - 0.10 * m), 0, 255)
    np.save(out, img)
    if not trod:
        return
    q = 1024
    yy, xx = np.mgrid[0:q, 0:q].astype(np.float32)
    xx -= q / 2
    yy -= q / 2
    a = np.arctan2(yy, xx) % TAU
    rad = np.hypot(xx, yy)
    nz = cv2.GaussianBlur(r.normal(0, 1, (q, q)).astype(np.float32), (0, 0), 16)
    nz /= nz.std()
    lut = np.array([shade(spec(i / 720 * TAU), 0.20)[:3][::-1] for i in range(720)], np.float32) * 255
    t = lut[((a + nz * 0.09) / TAU * 720).astype(int) % 720]
    white = np.clip(1 - rad / (rad.max() * 0.06), 0, 1)[..., None]
    t = t * (1 - white) + np.array([120, 205, 255], np.float32) * white
    np.save(WORK / "tint.npy", t.astype(np.uint8))


G = TI = GR = None


def load():
    global G, TI, GR
    if G is None:
        G = np.load(WORK / "ground.npy")
        TI = np.load(WORK / "tint.npy")
        r = np.random.default_rng(3)
        n = r.normal(0, 1, (H + 64, W + 64)).astype(np.float32)
        GR = n * 1.7


def warp(tex, res, cam, half):
    n = tex.shape[0]
    k = cam.Z / res
    a, b = cam.c * k, cam.s * k
    oy = cam.oy
    M = np.array(
        [[a, -b, W / 2 - (a - b) * n / 2 + b * oy * res], [b, a, H / 2 - (b + a) * n / 2 - a * oy * res]], np.float32
    )
    if half:
        M = M * 0.5
    return cv2.warpAffine(
        tex, M, (W // 2, H // 2) if half else (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT
    )


# ---------- things in the air ----------
_r = np.random.default_rng(31)
NS = 2600
S_ = dict(
    x=_r.uniform(-1500, 1500, NS),
    y=_r.uniform(-1100, 1100, NS),
    z=_r.uniform(0, 1500, NS),
    s=_r.uniform(1.6, 3.4, NS),
    v=_r.uniform(95, 150, NS),
    p=_r.uniform(0, TAU, NS),
)
NC = 70
_a = _r.uniform(0, TAU, NC)
_q = np.sqrt(_r.uniform(0.05, 1, NC)) * 150  # the few that hang around her face
S2 = dict(x=_q * np.cos(_a), y=_q * np.sin(_a) * 0.7, z=_r.uniform(40, 232, NC), s=_r.uniform(0.55, 1.25, NC))
NK = 3400
_kr = np.sqrt(_r.uniform(0, 1, NK)) * PLAZA
_ka = _r.uniform(0, TAU, NK)
K_ = dict(
    r=_kr,
    a=_ka,
    t=np.interp(_kr, R0 + DR * np.arange(NR), [ring_time(i) for i in range(NR)]) + _r.uniform(-0.02, 0.12, NK),
    vz=_r.uniform(620, 1500, NK),
    vr=_r.uniform(20, 170, NK),
    s=_r.uniform(6, 12, NK),
    f=_r.uniform(5, 13, NK),
    p=_r.uniform(0, TAU, NK),
    w=_r.uniform(0.45, 1, NK),
)
K_["hue"] = ((np.round((_ka / TAU % 1) * 11).astype(int)) + _r.integers(-1, 2, NK)) % 11
K_["cream"] = _r.random(NK) < 0.16


def air(cam, t):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    ts = min(t, STOP) + max(0, t - HIT)
    z = (S_["z"] - S_["v"] * (ts - 215)) % 1500
    x = S_["x"] + 14 * np.sin(ts * 1.1 + S_["p"])
    y = S_["y"] + 12 * np.cos(ts * 0.9 + S_["p"])
    if t > HIT:
        q = 1 + 0.55 * (1 - math.exp(-2.5 * (t - HIT)))
        x = x * q
        y = y * q
    ok = z < cam.H * 0.90
    X, Y, K = cam.p(x[ok], y[ok], z[ok])
    R = S_["s"][ok] * K * 0.62
    al = np.clip(1.5 - R / 26, 0.16, 1) * 0.92
    fade = 1 - 0.55 * ss(t, HIT, HIT + 2.5)
    m = (X > -40) & (X < W + 40) & (Y > -40) & (Y < H + 40) & (R < 60)
    small = m & (R < 3.2)
    c.set_source_rgba(0.97, 0.98, 1, 0.9 * fade)
    for a, b, r in zip(X[small], Y[small], R[small]):
        c.new_sub_path()
        c.arc(a, b, max(0.8, r), 0, TAU)
    c.fill()
    for a, b, r, l in zip(X[m & ~small], Y[m & ~small], R[m & ~small], al[m & ~small]):
        put(c, sp_dot, r * 1.5, (), a, b, 0, l * fade)
    if cam.Z > 2.2:
        zz = S2["z"] if t < HIT else S2["z"] + 500 * (t - HIT)
        ok = zz < cam.H * 0.93
        X, Y, K = cam.p(S2["x"][ok], S2["y"][ok], zz[ok])
        R = S2["s"][ok] * K * 0.62
        vis = ss(cam.Z, 2.2, 5)
        for a, b, r, zq in zip(X, Y, R, zz[ok]):
            if math.hypot(a - W / 2, b - H / 2) < 210 and r > 9:
                continue
            put(c, sp_dot, min(r * 1.4, 70), (), a, b, 0, vis * cl(1.35 - r / 45, 0.22, 0.95))
    if t > HIT:
        tau = t - K_["t"]
        ok = tau > 0
        tau = tau[ok]
        vz, d = K_["vz"][ok], 1.9  # drag, then flutter down
        z = 60 + (vz + 260) / d * (1 - np.exp(-d * tau)) - 260 * tau * 0.62
        z = np.maximum(z, 2)
        rr = K_["r"][ok] + K_["vr"][ok] * (1 - np.exp(-1.5 * tau)) / 1.5
        a = K_["a"][ok] + 0.03 * np.sin(tau * 2 + K_["p"][ok])
        x = rr * np.cos(a) + 16 * np.sin(tau * 2.6 + K_["p"][ok])
        y = rr * np.sin(a) + 16 * np.cos(tau * 2.2 + K_["p"][ok])
        vis = z < cam.H * 0.88
        X, Y, K = cam.p(x, y, z)
        sz = K_["s"][ok] * K
        th = tau * K_["f"][ok] * 0.4 + K_["p"][ok]
        fl = np.maximum(0.12, np.abs(np.cos(tau * K_["f"][ok] + K_["p"][ok])))
        vis &= (X > -40) & (X < W + 40) & (Y > -40) & (Y < H + 40) & (sz < 80)
        hu = np.where(K_["cream"][ok], 11, K_["hue"][ok])
        for h_ in range(12):
            for lo, hi_, al in ((0, 26, 0.96), (26, 90, 0.55)):
                m = vis & (hu == h_) & (sz >= lo) & (sz < hi_)
                if not m.any():
                    continue
                ca, sa = np.cos(th[m]), np.sin(th[m])
                u = sz[m] * 0.5
                v = u * fl[m] * K_["w"][ok][m] * 1.3
                xs, ys = X[m], Y[m]
                for i in range(len(xs)):
                    ax, ay, bx, by = ca[i] * u[i], sa[i] * u[i], -sa[i] * v[i], ca[i] * v[i]
                    c.move_to(xs[i] + ax + bx, ys[i] + ay + by)
                    c.line_to(xs[i] - ax + bx, ys[i] - ay + by)
                    c.line_to(xs[i] - ax - bx, ys[i] - ay - by)
                    c.line_to(xs[i] + ax - bx, ys[i] + ay - by)
                    c.close_path()
                c.set_source_rgba(*(CREAM if h_ == 11 else shade(SPEC[h_], -0.12))[:3], al)
                c.fill()
    return np.ndarray((H, W, 4), np.uint8, s.get_data()).copy()


# ---------- light ----------
def wave_r(t):
    if t < HIT:
        return 0.0
    ts = [HIT - 0.02] + [ring_time(i) for i in range(NR)] + [ring_time(NR - 1) + 0.12 + q / 560 for q in (100, 1700)]
    rs = [40.0] + [R0 + DR * i + 30 for i in range(NR)] + [PLAZA + 100, PLAZA + 1700]
    return float(np.interp(t, ts, rs))


def light(cam, t, wv, env):
    h, w = H // 8, W // 8
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    X = (xx * 8 + 4 - W / 2) / cam.Z
    Y = (yy * 8 + 4 - H / 2) / cam.Z
    x = X * cam.c + Y * cam.s
    y = -X * cam.s + Y * cam.c + cam.oy
    r = np.hypot(x, y)
    if t < HIT:
        amb = np.array([0.66, 0.40, 0.30], np.float32)
        g = ss(t, 220, STOP)
        dim = 0.0
        rad = 330 + 420 * g + 60 * env
        k = 0.50 + 0.20 * g + 0.16 * env
        if t > STOP:
            dim = ss(t, STOP, STOP + 0.35)
            amb = amb * (1 - 0.40 * dim)
            rad = rad * (1 - dim) + 118 * dim
            k = k * (1 - dim) + 0.92 * dim
            sw = ss(t, 227.08, HIT)
            k += 0.16 * sw
            rad += 40 * sw
        m = np.exp(-((r / rad) ** 2) * 1.15) * k
        warm = np.array([0.30, 0.68, 0.97], np.float32)
        warm = warm * (1 - dim) + np.array([0.66, 0.84, 0.98], np.float32) * dim
        L = amb[None, None] * (1 - (0.62 - 0.40 * dim) * np.minimum(m, 1)[..., None]) + m[..., None] * warm
        if t > STOP:
            L = L * (1 - 0.0 * r[..., None])
        return cv2.resize(L.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)
    amb = np.array([0.60, 0.36, 0.28], np.float32)
    edge = nss(wv - r, -90.0, 60.0)
    a = np.arctan2(y, x)
    inst = np.zeros_like(r)
    for s in ST_A:
        d = np.abs((a - s + math.pi) % TAU - math.pi)
        inst = np.maximum(inst, nss(-(np.sin(np.minimum(d, 1.5)) * r), -175.0, -95.0) * (d < 1.5))
    zone = np.maximum(nss(-r, -(PLAZA + 60), -(PLAZA - 40)), inst * (r > PLAZA - 60) * nss(-r, -2560.0, -1500.0))
    m = edge * zone
    m = cv2.GaussianBlur(m, (0, 0), 1 + 30 * cam.Z / 8)
    spill = edge * np.exp(-np.maximum(0, r - PLAZA) / 420) * 0.20
    g = groove(t)
    f = (g / 2 - math.floor(g / 2)) * 2 * P
    rp = f * 950
    ring = np.exp(-(((r - rp) / 75) ** 2)) * 0.30 * math.exp(-f * 1.5) * m * np.clip((r - 90) / 260, 0, 1)
    front = np.exp(-(((r - wv) / 46) ** 2)) * 0.26 * zone * np.clip((r - 60) / 120, 0, 1)
    fall = 0.90 + 0.10 * np.exp(-((r / 420) ** 2))
    L = amb[None, None] + (m * fall * 0.72 + spill + ring + front)[..., None] * np.array([0.80, 0.93, 1.0], np.float32)
    L += np.exp(-((r / 120) ** 2))[..., None] * np.array([0.06, 0.05, 0.04], np.float32)
    return cv2.resize(L.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)


# ---------- a frame ----------
_E = _ld(WORK / "env.npy")


def env(t):
    return float(np.interp((t - 218) * 100, np.arange(len(_E)), _E))


def raw(t, ground=None):
    load()
    cam = Cam(t)
    wv = wave_r(t)
    hue()
    g = warp(G, TR, cam, False) if ground is None else ground(cam, t)
    r, phi, far = pos(t)
    px, py = r * np.cos(phi), r * np.sin(phi)
    X, Y, _ = cam.p(px, py, 0.0)
    lit = t >= C["ta"]
    tau = np.where(lit, t - C["ta"], 0.0)
    pad = 120 * cam.Z + 40
    vis = (X > -pad) & (X < W + pad) & (Y > -pad) & (Y < H + pad)
    vis &= ~((C["street"] >= 0) & (t < HIT))
    vis &= ~((C["street"] >= 0) & (C["sx"] > (2560 - C["r"]) / 800))  # the streets thin out, they do not stop dead
    if t < 209:
        vis &= t >= C["arr"]
    if cam.Z > 3:
        vis &= r * cam.Z < 1500
    idx = np.where(vis)[0]
    idx = idx[np.argsort(-r[idx])]
    hd = heading(t) + cam.a
    A = march(t)
    step = np.sin(A / 13.0 + C["sx"] * TAU)
    # shadows
    sh = cairo.ImageSurface(cairo.FORMAT_A8, W // 2, H // 2)
    sc = cairo.Context(sh)
    sc.scale(0.5, 0.5)
    sc.set_source_rgba(1, 1, 1, 1)
    long = cairo.ImageSurface(cairo.FORMAT_A8, W // 2, H // 2)
    lc = cairo.Context(long)
    lc.scale(0.5, 0.5)
    lc.set_source_rgba(1, 1, 1, 1)
    for i in idx:
        d = phi[i] + cam.a
        if not lit[i]:
            sil(lc, C["fem"][i], X[i], Y[i], min(60 + 0.20 * r[i], 190) * cam.Z, d, step[i])
        elif C["typ"][i] == "U":
            o = 30 * cam.Z
            put(
                sc,
                sp_soft,
                37 * cam.Z * (1 - 0.5 * math.exp(-7 * tau[i])),
                (),
                X[i] + o * math.cos(d),
                Y[i] + o * math.sin(d),
                0,
            )
        else:
            o = 15 * cam.Z
            put(
                sc,
                sp_soft,
                (34 if C["typ"][i] == "W" else 21) * cam.Z,
                (),
                X[i] + o * math.cos(d),
                Y[i] + o * math.sin(d),
                0,
            )
    hR = (52 if t < HIT else 80) * cam.Z
    hx, hy, _ = cam.p(0, 0, 0)
    put(sc, sp_soft, hR * 1.03, (), hx + 5 * cam.Z, hy + 8 * cam.Z, 0)
    b = lambda s: cv2.GaussianBlur(
        np.ndarray((H // 2, s.get_stride()), np.uint8, s.get_data())[:, : W // 2], (0, 0), 0.8 + cam.Z * 0.35
    )
    S = np.maximum(cv2.convertScaleAbs(b(sh), alpha=0.62), cv2.convertScaleAbs(b(long), alpha=0.60))
    S = cv2.resize(S, (W, H), interpolation=cv2.INTER_LINEAR).astype(np.float32) / 255
    img = g.astype(np.float32)
    if t > HIT:  # colour soaking into the snow behind the wave
        ti = cv2.resize(warp(TI, 1024 / (2 * 2650.0), cam, True), (W, H), interpolation=cv2.INTER_LINEAR).astype(
            np.float32
        )
        h_, w_ = H // 4, W // 4
        yy, xx = np.mgrid[0:h_, 0:w_].astype(np.float32)
        rad = np.hypot((xx * 4 + 2 - W / 2) / cam.Z, (yy * 4 + 2 - H / 2) / cam.Z)
        m = nss(wv - rad, -10.0, 78.0) * 0.86
        m = cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
        img = img * (1 - m) + img * ti / 255.0 * m * 1.06
    img *= 1 - S[..., None] * np.array([0.42, 0.72, 0.86], np.float32)
    # people
    fs = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(fs)
    buildings(c, cam, t, wv)
    H_ = HUE
    LX = {z: cam.p(px, py, float(z)) for z in (12, 38, 62, 66, 88, 104)}
    grv = groove(t) - r / (950 * P)
    fr = grv / 2 - np.floor(grv / 2)
    bump = np.exp(-3.4 * fr) * (t > HIT + 0.6)
    turn = (np.floor(grv / 2) + (1 - np.exp(-4 * fr)) / (1 - math.exp(-4))) * math.pi
    hats, tops = [], []
    for i in idx:
        ty = C["typ"][i]
        col = int(H_[i])
        sgn = 1 if C["ring"][i] % 2 else -1
        if not lit[i]:  # waiting: grey coat, walking
            z0 = LX[12]
            k = z0[2]
            a = hd[i]
            ca, sa = math.cos(a), math.sin(a)
            gr = -int(C["grey"][i]) - 1
            fem = bool(C["fem"][i])
            w_ = 17.5 if fem else 20.0
            if cam.Z > 0.7:
                c.set_source_rgba(0.10, 0.10, 0.22, 1)
                for s in (-1, 1):
                    f = s * step[i] * 13
                    fx, fy = z0[0][i] + (ca * f - sa * s * 6) * k, z0[1][i] + (sa * f + ca * s * 6) * k
                    c.save()
                    c.translate(fx, fy)
                    c.rotate(a)
                    c.scale(1, 0.45)
                    c.arc(0, 0, 8 * k, 0, TAU)
                    c.restore()
                    c.fill()
            x, y, k = LX[62][0][i], LX[62][1][i], LX[62][2]
            co = shade(suit(gr), 0.2)
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.set_line_width(7.6 * k)
            c.set_source_rgba(*co)
            for s in (-1, 1):
                f = -s * step[i] * 12
                c.move_to(x - sa * s * w_ * 0.8 * k, y + ca * s * w_ * 0.8 * k)
                c.line_to(x + (ca * f - sa * s * (w_ + 3)) * k, y + (sa * f + ca * s * (w_ + 3)) * k)
                c.stroke()
            put(c, sp_coat, w_ * k, (gr, fem), x, y, a + 0.10 * step[i])
            x, y, k = LX[88][0][i], LX[88][1][i], LX[88][2]
            if fem and C["sty"][i] != 2:
                put(c, sp_head, 9.0 * k, (int(C["hair"][i]), int(C["sty"][i])), x, y, a)
            else:
                put(c, sp_hat, 15 * k, (gr,), x, y, a)
            continue
        T = tau[i]
        spr = 1 - 0.55 * math.exp(-7 * T) * math.cos(12 * T)
        burst = 4.2 * (1 - math.exp(-2.6 * T)) * sgn
        if ty == "U":
            x, y, k = LX[104][0][i], LX[104][1][i], LX[104][2]
            tops.append(
                (
                    sp_umb,
                    37.5 * spr * (1 + 0.05 * bump[i]) * k,
                    (col,),
                    x,
                    y,
                    cam.a + C["sx"][i] * TAU + burst + (0.35 * T + 0.22 * turn[i]) * sgn,
                )
            )
        elif ty == "W":
            var = int(C["sx"][i] * 3)
            fl = spr * (0.88 + 0.16 * bump[i])
            a = phi[i] + cam.a + math.pi + burst + turn[i] * sgn
            put(c, sp_skirt, 35.5 * fl * LX[38][2], (col, sgn, var), LX[38][0][i], LX[38][1][i], a)
            x, y, k = LX[66][0][i], LX[66][1][i], LX[66][2]
            sk = int(C["skin"][i])
            a2 = phi[i] + cam.a + math.pi + 0.5 * math.sin(turn[i]) * sgn + burst
            ca, sa = math.cos(a2), math.sin(a2)
            rc = 33.0 * (0.80 + 0.20 * min(1, T * 4)) * (1 - 0.12 * bump[i])
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.set_line_width(4.0 * k)
            c.set_source_rgba(*SKIN[sk])
            for s in (-1, 1):
                hx_, hy_ = 5, s * rc
                c.move_to(x - sa * s * 8 * k, y + ca * s * 8 * k)
                mx, my = -4, s * rc * 0.55
                c.curve_to(
                    x + (ca * mx - sa * my) * k,
                    y + (sa * mx + ca * my) * k,
                    x + (ca * mx - sa * my) * k,
                    y + (sa * mx + ca * my) * k,
                    x + (ca * hx_ - sa * hy_) * k,
                    y + (sa * hx_ + ca * hy_) * k,
                )
            c.stroke()
            put(c, sp_torso, 12.6 * k, (col, sk, var), x, y, a2)
            x, y, k = LX[88][0][i], LX[88][1][i], LX[88][2]
            put(c, sp_head, 8.8 * k, (int(C["hair"][i]), int(C["sty"][i])), x, y, a2)
        else:
            x, y, k = LX[62][0][i], LX[62][1][i], LX[62][2]
            a = phi[i] + cam.a + math.pi + 0.22 * math.sin(turn[i])
            ca, sa = math.cos(a), math.sin(a)
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.set_line_width(7.6 * k)
            c.set_source_rgba(*shade(suit(col), 0.05))
            for s in (-1, 1):
                c.move_to(x - sa * s * 15 * k, y + ca * s * 15 * k)
                hx_, hy_ = 11, s * 29
                c.line_to(x + (ca * hx_ - sa * hy_) * k, y + (sa * hx_ + ca * hy_) * k)
            c.stroke()
            c.set_source_rgba(*SKIN[int(C["skin"][i])])
            for s in (-1, 1):
                hx_, hy_ = 13, s * 31
                c.new_sub_path()
                c.arc(x + (ca * hx_ - sa * hy_) * k, y + (sa * hx_ + ca * hy_) * k, 3.6 * k, 0, TAU)
            c.fill()
            put(c, sp_coat, 20 * k * min(1.12, 0.7 + 0.4 * spr), (col, False), x, y, a)
            xh, yh, kh = LX[88][0][i], LX[88][1][i], LX[88][2]
            put(c, sp_head, 8.8 * kh, (int(C["hair"][i]), 2), xh, yh, a)
            z = 92.0
            sp = 0
            for t0 in (C["ta"][i] + 0.02, HIT + 12 * P):
                u = (t - t0) / (4 * P)
                if 0 < u < 1:
                    z = 92 + 4 * (300 + 150 * C["sx"][i]) * u * (1 - u)
                    sp = u * TAU * 2
            xx_, yy_, kk = cam.p(px[i], py[i], z)
            hats.append((z, 16 * kk, col, xx_, yy_, a + sp, abs(math.cos(sp * 1.0)) * 0.35 + 0.65))
        if ty != "U" and T < 0.5:  # the coat, thrown off
            u = T / 0.5
            q = r[i] + 70 * out(u, 3)
            xx_, yy_, kk = cam.p(q * math.cos(phi[i]), q * math.sin(phi[i]), 70 + 150 * out(u, 3))
            put(
                c,
                sp_coat,
                19 * kk * (1 + 0.5 * u),
                (-int(C["grey"][i]) - 1, True),
                xx_,
                yy_,
                hd[i] + 3 * u * sgn,
                (1 - u) ** 1.3,
            )
    for f_, s_, a_, x, y, an in tops:
        put(c, f_, s_, a_, x, y, an)
    hero(c, cam, t)
    for z, s_, co, x, y, an, sq in sorted(hats):
        put(c, sp_hat, s_, (co,), x, y, an)
    fg = np.ndarray((H, W, 4), np.uint8, fs.get_data())
    a = fg[..., 3:4].astype(np.float32) / 255
    img = img * (1 - a) + fg[..., :3]
    L = light(cam, t, wv, env(t))
    img = img / 255.0 * L
    af = air(cam, t)
    a = af[..., 3:4].astype(np.float32) / 255
    dim = np.minimum(1, 0.52 + 0.55 * L) if t < HIT else np.minimum(1.05, 0.45 + 0.65 * L)
    img = img * (1 - a) + af[..., :3].astype(np.float32) / 255 * dim
    return img
