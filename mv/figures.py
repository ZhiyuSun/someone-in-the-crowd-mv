"""Colours, and the few things drawn straight in cairo: a pleated skirt seen from above, a car seen from above."""

import math

import cairocffi as cairo

TAU = math.tau


def hexc(h, a=1.0):
    h = h.lstrip("#")
    return tuple(int(h[i : i + 2], 16) / 255 for i in (0, 2, 4)) + (a,)


def mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3)) + (1.0,)


def shade(c, k):
    return mix(c, (0.04, 0.05, 0.16, 1), k) if k > 0 else mix(c, (1, 0.97, 0.9, 1), -k)


INK = hexc("#141a3c")
CREAM = hexc("#fff4df")
SKIN = [hexc(x) for x in ("#f3c7a2", "#e0a67c", "#b97a52", "#8a5638", "#f7d6b8")]
HAIR = [hexc(x) for x in ("#2a1a1c", "#4a2a1e", "#7a3f22", "#1b1a26", "#c98a3e", "#5a2030")]


def fan(c, R, n, twist, wob, ph):
    pts = []
    N = 220
    for i in range(N):
        a = i / N * TAU
        r = R * (1 + wob * math.sin(n * a + ph) + wob * 0.35 * math.sin(3 * a + ph * 1.7))
        pts.append((r * math.cos(a), r * math.sin(a)))
    c.move_to(*pts[0])
    [c.line_to(*p) for p in pts[1:]]
    c.close_path()


def skirt(c, R, col, rng, n=14, twist=0.55, trim=None):
    ph = rng.random() * TAU
    wob = 0.045
    c.save()
    fan(c, R, n, twist, wob, ph)
    g = cairo.RadialGradient(0, 0, R * 0.1, 0, 0, R * 1.05)
    g.add_color_stop_rgba(0, *shade(col, 0.42))
    g.add_color_stop_rgba(0.55, *col)
    g.add_color_stop_rgba(1, *shade(col, -0.16))
    c.set_source(g)
    c.fill_preserve()
    c.clip()
    # folds: curved wedges, darker one side and lit on the other
    for i in range(n):
        a0 = (i - 0.25) / n * TAU - ph / n
        for w_, colr, al in ((0.40, shade(col, 0.55), 0.50), (-0.22, shade(col, -0.55), 0.42)):
            a1 = a0 + w_ / n * TAU * 1.0
            c.move_to(0, 0)
            c.curve_to(
                R * 0.4 * math.cos(a0 - twist * 0.6),
                R * 0.4 * math.sin(a0 - twist * 0.6),
                R * 0.75 * math.cos(a0 - twist * 0.2),
                R * 0.75 * math.sin(a0 - twist * 0.2),
                R * 1.1 * math.cos(a0),
                R * 1.1 * math.sin(a0),
            )
            c.line_to(R * 1.1 * math.cos(a1), R * 1.1 * math.sin(a1))
            c.curve_to(
                R * 0.75 * math.cos(a1 - twist * 0.2),
                R * 0.75 * math.sin(a1 - twist * 0.2),
                R * 0.4 * math.cos(a0 - twist * 0.6),
                R * 0.4 * math.sin(a0 - twist * 0.6),
                0,
                0,
            )
            c.set_source_rgba(*colr[:3], al)
            c.fill()
    if trim:
        fan(c, R * 0.93, n, twist, wob, ph)
        c.set_source_rgba(*trim[:3], 0.9)
        c.set_line_width(R * 0.045)
        c.stroke()
    c.restore()


def head(c, r, hair, style, rng):
    c.save()
    if style == "tail":
        c.move_to(-r * 0.3, -r * 0.4)
        c.curve_to(-r * 2.4, -r * 1.1, -r * 2.6, r * 0.6, -r * 3.0, r * 0.2)
        c.curve_to(-r * 2.4, r * 1.0, -r * 1.2, r * 0.7, -r * 0.3, r * 0.5)
        c.close_path()
        c.set_source_rgba(*shade(hair, 0.1))
        c.fill()
    c.arc(0, 0, r, 0, TAU)
    g = cairo.RadialGradient(r * 0.3, -r * 0.35, r * 0.05, 0, 0, r)
    g.add_color_stop_rgba(0, *shade(hair, -0.32))
    g.add_color_stop_rgba(0.7, *hair)
    g.add_color_stop_rgba(1, *shade(hair, 0.35))
    c.set_source(g)
    c.fill()
    c.set_line_width(r * 0.07)
    c.set_source_rgba(*shade(hair, -0.35)[:3], 0.5)
    for k in range(-3, 4):
        c.move_to(r * 0.85, 0)
        c.curve_to(r * 0.3, k * r * 0.3, -r * 0.3, k * r * 0.3, -r * 0.8, k * r * 0.12)
        c.stroke()
    if style == "bun":
        c.arc(-r * 0.55, 0, r * 0.52, 0, TAU)
        c.set_source_rgba(*shade(hair, 0.2))
        c.fill()
        c.arc(-r * 0.5, -r * 0.05, r * 0.36, 0, TAU)
        c.set_source_rgba(*shade(hair, -0.12))
        c.fill()
    c.restore()


def car(c, x, y, L, ang, col):
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    w = L * 0.42

    def rr(a, b, ww, hh, r):
        c.new_sub_path()
        c.arc(a + ww - r, b + r, r, -TAU / 4, 0)
        c.arc(a + ww - r, b + hh - r, r, 0, TAU / 4)
        c.arc(a + r, b + hh - r, r, TAU / 4, TAU / 2)
        c.arc(a + r, b + r, r, TAU / 2, TAU * 0.75)
        c.close_path()

    rr(-L / 2 + 8, -w / 2 + 14, L, w, w * 0.36)
    c.set_source_rgba(0.02, 0.03, 0.1, 0.55)
    c.fill()
    rr(-L / 2, -w / 2, L, w, w * 0.34)
    g = cairo.LinearGradient(0, -w / 2, 0, w / 2)
    g.add_color_stop_rgba(0, *shade(col, 0.25))
    g.add_color_stop_rgba(0.35, *shade(col, -0.15))
    g.add_color_stop_rgba(1, *shade(col, 0.35))
    c.set_source(g)
    c.fill()
    rr(-L * 0.24, -w * 0.40, L * 0.42, w * 0.80, w * 0.2)
    c.set_source_rgba(*hexc("#1a2347"))
    c.fill()
    rr(-L * 0.15, -w * 0.36, L * 0.24, w * 0.72, w * 0.14)
    c.set_source_rgba(*shade(col, -0.22))
    c.fill()
    c.set_source_rgba(*shade(col, 0.3)[:3], 0.7)
    c.set_line_width(2)
    c.move_to(L * 0.24, -w * 0.12)
    c.line_to(L * 0.46, -w * 0.09)
    c.stroke()
    c.move_to(L * 0.24, w * 0.12)
    c.line_to(L * 0.46, w * 0.09)
    c.stroke()
    for s in (-1, 1):
        c.arc(L * 0.47, s * w * 0.32, w * 0.075, 0, TAU)
        c.set_source_rgba(1, 0.96, 0.8, 1)
        c.fill()
        c.arc(-L * 0.48, s * w * 0.34, w * 0.055, 0, TAU)
        c.set_source_rgba(1, 0.2, 0.15, 1)
        c.fill()
    c.restore()


SPEC = [
    hexc(x)
    for x in (
        "#e8432f",
        "#f4712a",
        "#f7a62b",
        "#f5cf3f",
        "#8fc24a",
        "#1fa88f",
        "#1f8fc4",
        "#3560dc",
        "#6a46c0",
        "#a83c9c",
        "#e24a86",
    )
]


def spec(a):
    u = (a / TAU % 1) * len(SPEC)
    i = int(u)
    return mix(SPEC[i], SPEC[(i + 1) % len(SPEC)], u - i)
