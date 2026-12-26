"""2:28 - 3:40  the colours run out through her footprints; the first face; the angel; one light, then many"""

from core import *
from act2 import PATCH


# ---------- snow that takes a print, worked out on screen ----------
def dents(img, m, Z):
    if m.max() < 0.01:
        return img
    m = cv2.GaussianBlur(m, (0, 0), max(0.7, 0.32 * Z))
    s = max(1.0, 2.2 * Z**0.8)
    q = cv2.GaussianBlur(m, (0, 0), s)
    rim = np.clip(cv2.GaussianBlur(m, (0, 0), s * 2.6) - m, 0, 1)
    h = (-30 * q + 34 * rim * (1 - m)) * max(1, Z**0.75) * 0.62
    gx = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3) / 8
    gy = cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3) / 8
    lit = 1 + np.clip((gx * 0.8 + gy * 0.6) * 0.20, -0.45, 0.16)
    sh = np.clip(1 - lit, 0, 1)[..., None]
    return (
        img.astype(np.float32)
        * lit[..., None]
        * (1 - sh * np.array([0, 0.28, 0.52], np.float32))
        * (1 - 0.12 * q)[..., None]
    )


class Mask:
    def __init__(s, cam):
        s.cam = cam
        s.s = cairo.ImageSurface(cairo.FORMAT_A8, W, H)
        s.c = cairo.Context(s.s)
        s.c.set_source_rgba(1, 1, 1, 1)

    def arr(s):
        return np.ndarray((H, s.s.get_stride()), np.uint8, s.s.get_data())[:, :W].astype(np.float32) / 255

    def world(s):
        x, y, k = s.cam.p(0, 0)
        s.c.translate(x, y)
        s.c.rotate(s.cam.a)
        s.c.scale(k, k)


def foot(c, x, y, a, s=1.0):
    c.save()
    c.translate(x, y)
    c.rotate(a)
    c.save()
    c.translate(3 * s, 0)
    c.scale(1.25, 0.62)
    c.arc(0, 0, 7.4 * s, 0, TAU)
    c.restore()
    c.fill()
    c.arc(-9.5 * s, 0, 3.9 * s, 0, TAU)
    c.fill()
    c.restore()


# ---------- her walk ----------
def curve(u):
    p = ((-1180, 520), (-700, 250), (-420, 330), (0, 26))
    v = 1 - u
    return tuple(v**3 * p[0][k] + 3 * v * v * u * p[1][k] + 3 * v * u * u * p[2][k] + u**3 * p[3][k] for k in (0, 1))


_us = np.linspace(0, 1, 400)
_ps = np.array([curve(u) for u in _us])
_ds = np.r_[0, np.cumsum(np.hypot(*np.diff(_ps, axis=0).T))]
LEN = float(_ds[-1])


def along(d):
    d = cl(d, 0, LEN)
    x = float(np.interp(d, _ds, _ps[:, 0]))
    y = float(np.interp(d, _ds, _ps[:, 1]))
    e = min(LEN, d + 3)
    e0 = e - 6
    return (
        x,
        y,
        math.atan2(
            float(np.interp(e, _ds, _ps[:, 1])) - float(np.interp(e0, _ds, _ps[:, 1])),
            float(np.interp(e, _ds, _ps[:, 0])) - float(np.interp(e0, _ds, _ps[:, 0])),
        ),
    )


SL = 44.0
WALK = keyed([(146.5, -140), (148, 40), (152.5, 640), (156.2, LEN - 90), (157.6, LEN), (158, LEN)])
PR = []
for i in range(int(LEN / SL)):
    x, y, a = along(i * SL + 8)
    s = 1 if i % 2 else -1
    PR.append(
        (
            i * SL + 8,
            x - math.sin(a) * s * 8.5,
            y + math.cos(a) * s * 8.5,
            a,
            PATCH[(i * 5 + 2) % 6][0],
            cl(1.15 - i * SL / (LEN * 0.90)),
        )
    )


def prints(c, d, fill=True):
    for D, x, y, a, col, st in PR:
        if D < d:
            foot(c, x, y, a)


def stains(fr, d, k=1.0):
    c, cam = fr.c, fr.cam
    rr = random.Random(4)
    x0, y0, z = cam.p(0, 0)
    c.save()
    c.translate(x0, y0)
    c.rotate(cam.a)
    c.scale(z, z)
    for D, x, y, a, col, st in PR:
        sp = [(rr.uniform(-24, 24), rr.uniform(-22, 22), rr.uniform(1.2, 4.6)) for _ in range(6)]
        if D >= d or st <= 0:
            continue
        gr = min(1, (d - D) / 90)
        R = 13 + 13 * gr
        al = min(1, 1.05 * st) * k
        co = shade(col, -0.12)[:3]
        g = cairo.RadialGradient(x, y, 2, x, y, R)
        g.add_color_stop_rgba(0, *co, al)
        g.add_color_stop_rgba(0.45, *co, al * 0.72)
        g.add_color_stop_rgba(1, *co, 0)
        c.arc(x, y, R, 0, TAU)
        c.set_source(g)
        c.fill()
        for u, v, q in sp:
            c.arc(x + u, y + v, q * gr, 0, TAU)
            c.set_source_rgba(*co, al * 0.55)
            c.fill()
    c.restore()


LAMP = (300.0, -330.0)


def stand(t):
    if t < 157.6:
        x, y, a = along(WALK(t))
        return x, y, a, math.sin(math.pi * WALK(t) / SL)
    a0 = along(LEN)[2]
    return 0.0, 26 * (1 - ss(t, 158.8, 160.4)), lerp(a0, math.pi / 2, ss(t, 158.4, 160.2)), 0.0


# ---------- lying down ----------
def limb(c, p0, p1, w0, w1, bend=0.0, col=None):
    n = 16
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    m = ((p0[0] + p1[0]) / 2 - dy * bend, (p0[1] + p1[1]) / 2 + dx * bend)
    P = [
        (
            (1 - u) ** 2 * p0[0] + 2 * u * (1 - u) * m[0] + u * u * p1[0],
            (1 - u) ** 2 * p0[1] + 2 * u * (1 - u) * m[1] + u * u * p1[1],
        )
        for u in np.linspace(0, 1, n)
    ]
    A, B = [], []
    for i, (x, y) in enumerate(P):
        a, b = P[max(0, i - 1)], P[min(n - 1, i + 1)]
        ex, ey = b[0] - a[0], b[1] - a[1]
        d = math.hypot(ex, ey) or 1
        w = lerp(w0, w1, i / (n - 1))
        A.append((x - ey / d * w, y + ex / d * w))
        B.append((x + ey / d * w, y - ex / d * w))
    c.move_to(*A[0])
    [c.line_to(*p) for p in A[1:]]
    [c.line_to(*p) for p in B[::-1]]
    c.close_path()
    c.set_source_rgba(*(col or mix(SK_H, (1, 0.95, 0.87, 1), 0.12)))
    c.fill()
    return math.atan2(P[-1][1] - P[-2][1], P[-1][0] - P[-2][0])


def hand(c, x, y, a, s, B):
    c.save()
    c.translate(x, y)
    c.rotate(a)
    c.scale(1, s)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_source_rgba(*mix(SK_H, (1, 0.95, 0.87, 1), 0.12))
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


B_ = 47.0
HY = -58.0


def sweep(t):
    """arm angle above the horizontal, leg spread; four strokes of the angel"""
    if t < 176.2:
        return 0.20 + 0.02 * math.sin(t * 0.9), 0.16
    u = cl((t - 176.2) / 5.4)
    w = 0.5 - 0.5 * math.cos(u * 4 * TAU * 0.875 + 0)
    return lerp(0.20, -0.45, 0) + (0.95 * w - 0.42 * math.sin(u * math.pi) * (1 - w)), 0.10 + 0.20 * (1 - w) * ss(
        t, 176.2, 177
    )


def swept(t):
    ts = np.linspace(161.6, max(161.6, min(t, 181.6)), 60)
    v = [sweep(x) for x in ts]
    return min(q[0] for q in v), max(q[0] for q in v), max(q[1] for q in v)


def angel_mask(c, t, soft=1.0):
    lo, hi, sp = swept(t)
    lo -= 0.10
    hi += 0.10
    for s in (-1, 1):
        c.save()
        c.scale(s, 1)
        c.move_to(6, -38)
        c.arc(12, -40, 66, -hi, -lo)
        c.close_path()
        c.fill()
        c.restore()
    w = 46 + 58 * sp
    c.move_to(-12, -10)
    c.line_to(-w, 66)
    c.curve_to(-w * 0.8, 104, w * 0.8, 104, w, 66)
    c.line_to(12, -10)
    c.close_path()
    c.fill()
    c.arc(0, HY, 17, 0, TAU)
    c.fill()
    c.rectangle(-17, -48, 34, 50)
    c.fill()


def lying(fr, t, eye, smile, sway=0.0, tear=0.0):
    cam, c = fr.cam, fr.c
    X, Y, k = cam.p(0, 0, 6.0)
    th, sp = sweep(t)
    sc = fr.sc
    x0, y0, k0 = cam.p(3, 4.5, 0)
    sc.save()
    sc.translate(x0, y0)
    sc.rotate(cam.a)
    sc.scale(k0, k0)
    sc.set_source_rgba(1, 1, 1, 0.85)
    sc.move_to(-11, -12)
    sc.line_to(-46, 62)
    sc.line_to(46, 62)
    sc.line_to(11, -12)
    sc.close_path()
    sc.fill()
    sc.rectangle(-16, -48, 32, 42)
    sc.fill()
    sc.arc(0, HY, 13, 0, TAU)
    sc.fill()
    for s in (-1, 1):
        sc.move_to(s * 14, -42)
        sc.line_to(s * (14 + 50 * math.cos(th)), -42 - 50 * math.sin(th))
        sc.set_line_width(7)
        sc.set_line_cap(cairo.LINE_CAP_ROUND)
        sc.stroke()
    sc.restore()
    sc.set_source_rgba(1, 1, 1, 1)
    c.save()
    c.translate(X, Y)
    c.rotate(cam.a)
    c.scale(k, k)
    for s in (-1, 1):  # legs, shoes
        fx, fy = s * (9 + 60 * sp), 94
        limb(c, (s * 7, 40), (fx, fy), 5.2, 3.2, -s * 0.04, mix(SK_H, (0.7, 0.36, 0.34, 1), 0.10))
        c.save()
        c.translate(fx + s * 1.5, fy + 5)
        c.rotate(-s * (0.2 + sp))
        c.scale(0.56, 1)
        c.arc(0, 0, 7.6, 0, TAU)
        c.restore()
        c.set_source_rgba(*shade(RED, 0.12))
        c.fill()
    for s in (-1, 1):
        e = (s * (14 + 47 * math.cos(th)), -42 - 47 * math.sin(th))
        a = limb(c, (s * 11, -40), e, 4.1, 1.75, -s * 0.07)
        hand(c, *e, a, s, B_)
    n = 13
    hw = lambda i, m, y=0: lerp(-m, m, i / n)  # skirt: a fan of pleats laid flat

    def fan_(m, y1, dep):
        c.move_to(-9.5, -9)
        c.curve_to(-14, 10, -m * 0.8, y1 * 0.55, -m, y1)
        for i in range(n):
            a, b = hw(i, m), hw(i + 1, m)
            yy = lambda x: y1 + 9 * (1 - (x / m) ** 2)
            c.curve_to(lerp(a, b, 0.2), yy(a) + dep, lerp(a, b, 0.8), yy(b) + dep, b, yy(b))
        c.curve_to(m * 0.8, y1 * 0.55, 14, 10, 9.5, -9)
        c.close_path()

    fan_(47, 63, 5)
    c.set_source_rgba(*hexc("#e9c9c4"))
    c.fill()
    fan_(45.5, 60.5, 4.5)
    c.set_source_rgba(*hexc("#d8cdea"))
    c.fill()
    fan_(43.5, 57, 4.2)
    c.set_source_rgba(1, 0.985, 0.96, 1)
    c.fill_preserve()
    c.save()
    c.clip()
    for i in range(n):
        for u0, u1, col, al in ((0.46, 1.0, "#ddd2ea", 0.9), (0.64, 1.0, "#c2b3da", 0.7), (0.84, 1.0, "#9d8cc4", 0.6)):
            a, b = hw(i + u0, 46), hw(i + u1, 46)
            c.move_to(a * 0.20, -9)
            c.curve_to(a * 0.34, 12, a * 0.8, 34, a, 72)
            c.line_to(b, 72)
            c.curve_to(b * 0.8, 34, b * 0.34, 12, b * 0.20, -9)
            c.close_path()
            c.set_source_rgba(*hexc(col)[:3], al)
            c.fill()
    for i in range(n * 2):
        x = hw((i + 0.5) / 2, 40)
        y = 50 + 8.5 * (1 - (x / 41) ** 2)
        q = 0.62
        if i % 2:
            [
                (
                    c.save(),
                    c.translate(x, y),
                    c.rotate(j / 5 * TAU),
                    c.translate(q * 1.05, 0),
                    c.scale(1, 0.62),
                    c.arc(0, 0, q * 0.78, 0, TAU),
                    c.restore(),
                    c.set_source_rgba(*RED),
                    c.fill(),
                )
                for j in range(5)
            ]
            c.arc(x, y, q * 0.5, 0, TAU)
            c.set_source_rgba(*hexc("#f7c04a"))
            c.fill()
        else:
            c.save()
            c.translate(x, y)
            c.rotate(0.6)
            c.scale(1.5, 0.5)
            c.arc(0, 0, q * 0.7, 0, TAU)
            c.restore()
            c.set_source_rgba(*hexc("#4f8f86"))
            c.fill()
    c.restore()
    c.move_to(-14.5, -46)
    c.curve_to(-16, -40, -12, -33, -8, -32)
    c.line_to(8, -32)
    c.curve_to(12, -33, 16, -40, 14.5, -46)
    c.curve_to(6, -50, 5, -52, 4.4, -56)
    c.line_to(-4.4, -56)
    c.curve_to(-5, -52, -6, -50, -14.5, -46)
    c.close_path()
    c.set_source_rgba(*SK_H)
    c.fill()
    c.move_to(-12.6, -41.5)
    c.curve_to(-8, -40.5, -3, -40, 0, -37)
    c.curve_to(3, -40, 8, -40.5, 12.6, -41.5)
    c.curve_to(14.5, -30, 10.5, -20, 9.6, -9)
    c.line_to(-9.6, -9)
    c.curve_to(-10.5, -20, -14.5, -30, -12.6, -41.5)
    c.close_path()
    g = cairo.LinearGradient(-13, 0, 13, 0)
    g.add_color_stop_rgba(0, 1, 0.99, 0.97, 1)
    g.add_color_stop_rgba(0.6, *hexc("#f3ecf4"))
    g.add_color_stop_rgba(1, *hexc("#cfc3df"))
    c.set_source(g)
    c.fill()
    for s in (-1, 1):
        c.move_to(s * 11.6, -40.8)
        c.line_to(s * 11.0, -47)
        c.set_line_width(1.1)
        c.set_source_rgba(1, 0.99, 0.97, 1)
        c.stroke()
    c.move_to(-10, -9.4)
    c.curve_to(-4, -7.6, 4, -7.6, 10, -9.4)
    c.line_to(9.8, -12.2)
    c.curve_to(4, -10.4, -4, -10.4, -9.8, -12.2)
    c.close_path()
    c.set_source_rgba(*RED)
    c.fill()
    c.restore()
    X, Y, k = cam.p(0, HY, 9.0)
    c.save()
    c.translate(X, Y)
    c.rotate(cam.a)
    hr = 10.4 * k
    c.scale(hr, hr)
    nc = mix(SK_H, (0.55, 0.22, 0.26, 1), 0.55)[:3]
    c.save()
    c.translate(0, 0.72)
    c.scale(1.0, 0.8)
    g = cairo.RadialGradient(0, 0, 0.30, 0, 0.02, 0.62)
    g.add_color_stop_rgba(0, *nc, 0.7)
    g.add_color_stop_rgba(1, *nc, 0)
    c.set_source(g)
    c.arc(0, 0, 0.8, 0, TAU)
    c.fill()
    c.restore()
    face(c, 1.0, eye, smile, sway)
    if tear > 0:  # it runs to the side: she is on her back
        for q in range(9):
            u = max(0, tear - q * 0.018)
            p = bez((0.50, 0.075), (0.60, 0.10), (0.70, 0.16), (0.80, 0.30), 40)[int(cl(u) * 39)]
            c.arc(p[0], p[1], 0.030 * (1 - q * 0.085), 0, TAU)
            c.set_source_rgba(0.90, 0.97, 1, 0.85 if q == 0 else 0.30)
            c.fill()
        c.arc(
            p[0] * 0 + bez((0.50, 0.075), (0.60, 0.10), (0.70, 0.16), (0.80, 0.30), 40)[int(cl(tear) * 39)][0] - 0.009,
            bez((0.50, 0.075), (0.60, 0.10), (0.70, 0.16), (0.80, 0.30), 40)[int(cl(tear) * 39)][1] - 0.010,
            0.010,
            0,
            TAU,
        )
        c.set_source_rgba(1, 1, 1, 1)
        c.fill()
    c.restore()


def puff(fr, t, t0, R=1.0, n=90, seed=3):
    u = (t - t0) / 1.05
    if not 0 <= u < 1:
        return
    rr = random.Random(seed)
    c, cam = fr.c, fr.cam
    for i in range(n):
        a = rr.random() * TAU
        e = out(u, 4.5)
        d = (26 + rr.random() * 100 * e) * R
        s = rr.uniform(9, 26) * (0.7 + 1.1 * e) * R
        z = 20 + 70 * e * rr.random()
        X, Y, k = cam.p(d * math.cos(a), d * math.sin(a) * 1.1 - 6, z)
        put(c, sp_dot, s * k, (), X, Y, 0, (1 - u) ** 2.8 * 0.62)
    for i in range(int(50 * (u < 0.24))):
        a = rr.random() * TAU
        d = rr.random() * 62 * R
        X, Y, k = cam.p(d * math.cos(a), d * math.sin(a) * 1.2, 40)
        put(c, sp_dot, 26 * k * R, (), X, Y, 0, 0.62 * (1 - u / 0.24))


# ---------- 2:28 - 3:08 ----------
ZC = keyed(
    [
        (148, 1.72),
        (153, 1.45),
        (157.3, 1.62),
        (160.5, 2.0),
        (163.2, 2.9),
        (165.6, 10.5),
        (166.6, 16.0),
        (171, 19.0),
        (175.2, 22.5),
        (176.0, 17.5),
        (178.2, 4.9),
        (181.4, 1.55),
        (185.5, 0.56),
        (188.7, 0.60),
    ],
    True,
)
CXk = keyed([(148, -950), (153, -520), (157.3, -60), (160.5, 0), (163, 0), (189, 0)])
CYk = keyed(
    [
        (148, 330),
        (153, 230),
        (157.3, 40),
        (160.5, 0),
        (163.2, -12),
        (165.6, -50),
        (166.4, -55),
        (175.8, -56),
        (178.2, -14),
        (181.4, 0),
        (189, 0),
    ]
)
_ca = keyed(
    [(148, 0.10), (157, 0.02), (161, 0), (166, -0.03), (175.5, 0.05), (180, -0.10), (186, -0.50), (188.7, -0.55)]
)
CAk = lambda t: _ca(t) - TAU * ss(t, 157.2, 165.9)  # the world goes round once, with her at its hub


def eyes(t):
    e = ss(t, 163.7, 164.6)
    for b in (167.9, 171.3, 173.4):
        e *= 1 - math.exp(-(((t - b) / 0.085) ** 4))
    return e * (1 - ss(t, 181, 181.8))


def scene(t):
    load()
    cam = Cam2(CXk(t), CYk(t), ZC(t), CAk(t))
    g = warp2(tex("ground0", lambda: None), S.TR, -S.TEX / 2 / S.TR, -S.TEX / 2 / S.TR, cam, border=cv2.BORDER_REFLECT)
    M = Mask(cam)
    M.world()
    d = WALK(t)
    prints(M.c, d)
    if t > 161.55:
        angel_mask(M.c, t)
    fr = Frame(cam, dents(g, M.arr(), cam.Z))
    lampk = 1 - ss(t, 181.75, 182.6)
    x, y, a, st = stand(t)
    wash = cl(d / (LEN * 0.94))
    stains(fr, d, 1 - 0.5 * ss(t, 170, 186))
    if t < 161.62:
        dye = [
            (co, cl((1.06 - wash) * 1.25 - 0.16 * ((k * 0.61) % 1) * 2 * wash), a0, a1)
            for k, (co, a0, a1) in enumerate(PATCH)
        ]
        tl = ss(t, 160.2, 161.0)
        dx, dy = x - LAMP[0], y - LAMP[1]
        dd = math.hypot(dx, dy)
        star(
            fr,
            x,
            y,
            a,
            32 + 6 * ss(t, 160.4, 161.5),
            dye=dye,
            step=st,
            arms="walk" if t < 160.2 else None,
            lift=ss(t, 160.2, 161.4),
            tilt=tl,
            eye=0,
            smile=0,
            B=33,
            sh=(math.atan2(dy, dx), min(230, 70 + 0.26 * dd)),
        )
    else:
        lying(
            fr,
            t,
            eyes(t),
            0.15 * ss(t, 172, 174) + 0.55 * ss(t, 173.8, 175.2),
            0.06 * math.sin(t * 0.8),
            tear=ss(t, 169.2, 172.8) if t < 177 else 0,
        )
    puff(fr, t, 161.46)
    close = ss(math.log(cam.Z), math.log(3), math.log(9))
    wd = ss(t, 178, 184)
    L = lights(
        cam,
        tuple(np.array([0.62, 0.39, 0.30]) * (1 - 0.10 * (1 - lampk))),
        [
            (LAMP[0] * 0.6, LAMP[1] * 0.6, 470, (0.50, 0.72, 0.92), 0.56 * lampk * (1 - 0.62 * close)),
            (
                x if t < 161.6 else 0,
                y if t < 161.6 else -40 * close,
                170,
                (0.74, 0.86, 0.96),
                (0.32 + 0.20 * close) * (lampk * 0.55 + 0.45 * (1 - ss(t, 187.2, 188.7) * 0.3)) * (1 - 0.25 * wd),
            ),
        ],
    )
    if t > 178.5:
        S.buildings(fr.c, cam, t, 0.0)
    air_ = S.air(cam, t)
    return fr.out(L, a1=0.55, a2=0.55, air=air_)


# ---------- 3:08 - 3:40: the sample's own scene, begun earlier ----------
PUL = np.array(
    [
        205.9,
        206.76,
        207.51,
        208.21,
        208.73,
        209.49,
        210.12,
        210.81,
        211.46,
        212.08,
        212.72,
        213.33,
        213.93,
        214.54,
        215.16,
        215.75,
        216.35,
        216.94,
        217.52,
        218.07,
    ]
)
_m0 = S.march
_z0 = S.zoom
_r0 = S.roll
_l0 = S.light


def march2(t):
    if t >= 218:
        return _m0(t)
    i = np.interp(t, PUL, np.arange(len(PUL)))
    f = i - math.floor(i)
    i = math.floor(i) + (1 - math.exp(-3 * f)) / (1 - math.exp(-3))
    e = np.interp(218, PUL, np.arange(len(PUL)))
    f = e - math.floor(e)
    e = math.floor(e) + (1 - math.exp(-3 * f)) / (1 - math.exp(-3))
    return float(_m0(218) - (e - i) * 24)


ZE = keyed(
    [
        (188.7, 0.60),
        (192.5, 1.22),
        (199, 1.50),
        (206, 1.42),
        (213, 1.10),
        (219, _z0(219)),
        (220, _z0(220)),
        (221, _z0(221)),
    ],
    True,
)
AE = keyed([(188.7, -0.55), (199, -0.50), (212, -0.40), (219, _r0(219)), (220, _r0(220)), (221, _r0(221))])


def light2(cam, t, wv, env):
    if t >= 220:
        return _l0(cam, t, wv, env)
    g = ss(t, 188.7, 200) * 0.55 + 0.45 * ss(t, 204, 220)
    h, w = H // 8, W // 8
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    X = (xx * 8 + 4 - W / 2) / cam.Z
    Y = (yy * 8 + 4 - H / 2) / cam.Z
    r = np.hypot(X, Y)
    amb = np.array([0.66, 0.40, 0.30], np.float32) * lerp(0.85, 1.0, ss(t, 196, 219))
    br = 1 + 0.10 * math.sin(t * 1.5) * (1 - ss(t, 205, 210))
    m = (
        np.exp(-((r / lerp(80, 330 + 60 * env * g, g)) ** 2) * 1.15)
        * lerp(0.24, 0.50 + 0.16 * env, min(1, g * 1.25))
        * br
    )
    q = ss(t, 205, 219)
    warm = np.array([0.60, 0.82, 0.98], np.float32) * (1 - q) + np.array([0.30, 0.68, 0.97], np.float32) * q
    L = amb[None, None] * (1 - 0.62 * q * np.minimum(m, 1)[..., None]) + m[..., None] * warm
    L += (np.exp(-((r / 64) ** 2)) * 0.24 * (1 - q))[..., None] * np.array([0.8, 0.9, 1.0], np.float32)
    return cv2.resize(L.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)


def install():
    S.march, S.light = march2, light2
    S.zoom = lambda t: ZE(t) if t < 220 else _z0(t)
    S.roll = lambda t: AE(t) if t < 220 else _r0(t)
    r = np.random.default_rng(6)
    idx = np.where(S.C["ring"] < 3)[0]
    o = np.r_[r.permutation(idx[S.C["ring"][idx] == 0]), r.permutation(idx[S.C["ring"][idx] > 0])]
    S.C["arr"][o[0]], S.C["dur"][o[0]] = 192.2, 7.0
    S.C["arr"][o[1]], S.C["dur"][o[1]] = 198.8, 5.4
    S.C["fem"][o[0]] = False
    for k, i in enumerate(o[2:]):
        S.C["arr"][i] = 202.6 + 13.7 * math.log(1 + k) / math.log(51)
        S.C["dur"][i] = 3.4


install()


def ground2(cam, t):
    a = ss(t, 207, 219.4)
    g0 = S.warp(tex("ground0", lambda: None), S.TR, cam, False)
    M = Mask(cam)
    M.world()
    prints(M.c, 1e9)
    angel_mask(M.c, 185)
    g0 = dents(g0, M.arr() * (1 - 0.75 * ss(t, 208, 219)), cam.Z).astype(np.float32)
    fr = Frame(cam, g0)
    fd = (0.5 - 0.35 * ss(t, 192, 206)) * (1 - ss(t, 206, 214))
    if fd > 0.01:
        stains(fr, 1e9, fd)
        f = np.ndarray((H, W, 4), np.uint8, fr.fs.get_data())
        al = f[..., 3:4].astype(np.float32) / 255
        g0 = g0 * (1 - al) + f[..., :3]
    return g0 if a <= 0 else g0 * (1 - a) + S.warp(S.G, S.TR, cam, False).astype(np.float32) * a


def gather(t):
    im = S.raw(t, ground2)
    if t < 190.6:  # up on her feet, shaking off the snow
        cam = S.Cam(t)
        fr = Frame(cam, im * 0)
        puff(fr, t, 188.62, 0.75, 70)
        f = np.ndarray((H, W, 4), np.uint8, fr.fs.get_data())
        a = f[..., 3:4].astype(np.float32) / 255
        im = im * (1 - a) + f[..., :3].astype(np.float32) / 255 * np.array([0.75, 0.55, 0.47], np.float32)
    return im


def frame(n):
    t = n / FPS
    im = scene(t) if t < 188.7 else gather(t)
    return finish2(im, n)
