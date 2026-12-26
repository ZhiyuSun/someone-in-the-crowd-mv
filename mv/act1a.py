"""0:00 - 0:15  the house as a floor plan. Invitations slide under every door."""

from core import *

CW, RH, COR, WL = 330.0, 296.0, 112.0, 12.0
NC, ROWS = 7, 4


def ry(r):
    return (0, RH + COR, 2 * RH + COR, 3 * RH + 2 * COR)[r]  # top of each row of rooms


PW, PH = NC * CW, 4 * RH + 2 * COR
RES = 2.2
PAD = 700.0
HER = (1, 2)  # column, row: her attic room


def room(c_, r):
    return c_ * CW, ry(r), (c_ + 1) * CW, ry(r) + RH


def door(c_, r):  # x of the door, y of the corridor wall, side
    x0, y0, x1, y1 = room(c_, r)
    down = r in (0, 2)
    return x0 + (90 if (c_ + r) % 2 else 240), (y1 if down else y0), (1 if down else -1)


def cor_y(r):
    return RH + COR / 2 if r < 2 else 3 * RH + COR + COR / 2


KIND = [
    ["bed", "bath", "music", "kitchen", "dress", "bed", "living"],
    ["kitchen", "living", "dress", "bath", "living", "study", "bed"],
    ["living", "her", "bath", "bed", "kitchen", "music", "dress"],
    ["study", "dress", "living", "bed", "bath", "living", "kitchen"],
]
HUES = [
    [0, 30, 5, 24, 38, 12, 34],
    [20, 9, 41, 27, 2, 36, 16],
    [32, None, 14, 6, 22, 40, 10],
    [8, 25, 18, 43, 1, 29, 37],
]


def plan():
    s, c = canvas(PW + 2 * PAD, PH + 2 * PAD, RES)
    c.translate(PAD, PAD)
    c.set_source_rgba(*hexc("#39406e"))
    c.paint()
    rr = random.Random(5)
    for i in range(120):
        c.rectangle(rr.uniform(-PAD, PW + PAD), rr.uniform(-PAD, PH + PAD), rr.uniform(60, 220), 7)
        c.set_source_rgba(0.17, 0.19, 0.36, 0.5)
        c.fill()  # roof tiles of the neighbours

    def rr_(x, y, w, h, r):
        c.new_sub_path()
        c.arc(x + w - r, y + r, r, -TAU / 4, 0)
        c.arc(x + w - r, y + h - r, r, 0, TAU / 4)
        c.arc(x + r, y + h - r, r, TAU / 4, TAU / 2)
        c.arc(x + r, y + r, r, TAU / 2, TAU * 0.75)
        c.close_path()

    def ob(x, y, w, h, col, r=6, sh=9, line=None):
        rr_(x + sh, y + sh, w, h, r)
        c.set_source_rgba(0.10, 0.08, 0.22, 0.30)
        c.fill()
        rr_(x, y, w, h, r)
        g = cairo.LinearGradient(x, y, x + w, y + h)
        g.add_color_stop_rgba(0, *shade(col, -0.15))
        g.add_color_stop_rgba(1, *shade(col, 0.14))
        c.set_source(g)
        c.fill()
        if line:
            rr_(x + 4, y + 4, w - 8, h - 8, max(1, r - 3))
            c.set_source_rgba(*line)
            c.set_line_width(2)
            c.stroke()

    def disc(x, y, r, col, sh=7):
        c.arc(x + sh, y + sh, r, 0, TAU)
        c.set_source_rgba(0.10, 0.08, 0.22, 0.30)
        c.fill()
        c.arc(x, y, r, 0, TAU)
        c.set_source_rgba(*col)
        c.fill()

    def wood(x0, y0, x1, y1, col, vert=False):
        c.rectangle(x0, y0, x1 - x0, y1 - y0)
        c.set_source_rgba(*col)
        c.fill()
        n = int(((x1 - x0) if vert else (y1 - y0)) / 22)
        for i in range(n):
            k = rr.uniform(-0.10, 0.10)
            if vert:
                c.rectangle(x0 + i * 22, y0, 21, y1 - y0)
            else:
                c.rectangle(x0, y0 + i * 22, x1 - x0, 21)
            c.set_source_rgba(*shade(col, k))
            c.fill()
            for _ in range(2):
                u = rr.random()
                if vert:
                    c.rectangle(x0 + i * 22, lerp(y0, y1, u), 21, 1.6)
                else:
                    c.rectangle(lerp(x0, x1, u), y0 + i * 22, 1.6, 21)
                c.set_source_rgba(*shade(col, 0.35))
                c.fill()

    def tiles(x0, y0, x1, y1, a, b, n=30):
        for i in range(int((x1 - x0) / n) + 1):
            for j in range(int((y1 - y0) / n) + 1):
                c.rectangle(x0 + i * n, y0 + j * n, min(n, x1 - x0 - i * n), min(n, y1 - y0 - j * n))
                c.set_source_rgba(*(a if (i + j) % 2 else b))
                c.fill()

    for r in (0, 1):  # corridors: runner carpet
        y = cor_y(0 if r == 0 else 2)
        wood(0, y - COR / 2, PW, y + COR / 2, hexc("#a97f63"))
        c.rectangle(0, y - 30, PW, 60)
        c.set_source_rgba(*hexc("#b5454a"))
        c.fill()
        for o in (-24, 24):
            c.rectangle(0, y + o - 1.5, PW, 3)
            c.set_source_rgba(*hexc("#f0c674"))
            c.fill()
        for i in range(int(PW / 60)):
            c.save()
            c.translate(i * 60 + 30, y)
            c.rotate(TAU / 8)
            c.rectangle(-7, -7, 14, 14)
            c.restore()
            c.set_source_rgba(*hexc("#f0c674"))
            c.fill()
    for r in range(ROWS):
        for q in range(NC):
            x0, y0, x1, y1 = room(q, r)
            kd = KIND[r][q]
            col = COL44[HUES[r][q]] if HUES[r][q] is not None else hexc("#e8e0ea")
            dx, dy, sd = door(q, r)
            up = sd == 1
            far = y0 + WL if up else y1 - WL  # far = wall opposite the door
            Y = lambda v, h=0: (y0 + WL + v if up else y1 - WL - v - h)  # v measured from the far wall
            c.save()
            c.rectangle(x0, y0, CW, RH)
            c.clip()
            if kd == "bath":
                tiles(x0, y0, x1, y1, hexc("#d9ecec"), shade(col, -0.35), 27)
            elif kd == "kitchen":
                tiles(x0, y0, x1, y1, hexc("#f3e6cf"), shade(col, -0.25), 33)
            else:
                wood(
                    x0,
                    y0,
                    x1,
                    y1,
                    hexc(("#c79a6e", "#b98a63", "#d2a87a", "#a97d5c")[(q * 3 + r) % 4]),
                    (q + r) % 2 == 0,
                )
            if kd in ("bed", "her"):
                rx = x0 + 190
                c.save()
                c.translate(rx, (y0 + y1) / 2 + sd * 20)
                c.scale(1, 0.7)
                for i, k in enumerate((72, 60, 46, 30)):
                    c.arc(0, 0, k, 0, TAU)
                    c.set_source_rgba(*(shade(col, 0.1) if i % 2 else shade(col, -0.5)))
                    c.fill()
                c.restore()
                bh = 150
                by = Y(8, bh)
                ob(x0 + WL + 8, by, 96, bh, hexc("#7a4a3a"), 6)
                ob(x0 + WL + 13, by + 5, 86, bh - 10, CREAM, 8, 0)
                qy = by + 48 if up else by + 5
                ob(x0 + WL + 13, qy, 86, bh - 53, shade(col, 0.02), 8, 0)
                for i in range(3):
                    for j in range(3):
                        c.rectangle(x0 + WL + 20 + i * 27, qy + 7 + j * 30, 20, 22)
                        c.set_source_rgba(*((shade(col, -0.4), shade(col, 0.25))[(i + j) % 2]))
                        c.fill()
                ob(x0 + WL + 24, by + 10 if up else by + bh - 40, 64, 30, hexc("#ffffff"), 12, 0)
                ob(x0 + WL + 110, Y(10, 34), 36, 34, hexc("#8a5a44"))
                disc(x0 + WL + 128, Y(27), 12, hexc("#ffe3a0"), 0)
                if kd == "her":
                    ob(x1 - WL - 134, Y(8, 58), 126, 58, hexc("#8d5c46"))
                    ob(x1 - WL - 104, Y(20, 32), 44, 32, CREAM, 2, 2)
                    disc(x1 - WL - 30, Y(28), 14, hexc("#ffe9b0"), 3)
                    ob(x1 - WL - 44, Y(150, 90), 36, 90, hexc("#6e4a5e"))
                    disc(x1 - WL - 70, Y(170), 10, hexc("#4f8f86"))
                    c.rectangle(x1 - WL - 120, far - (6 if up else -0), 100, 8)
                    c.set_source_rgba(*hexc("#a9c4ee"))
                    c.fill()
                else:
                    ob(x1 - WL - 72, Y(30, 44), 62, 44, shade(col, 0.25))
                    ob(x1 - WL - 58, Y(200, 40), 50, 40, hexc("#8a5a44"))
            elif kd == "bath":
                ob(x0 + WL + 12, Y(12, 84), 176, 84, hexc("#ffffff"), 40)
                ob(x0 + WL + 22, Y(22, 64), 156, 64, hexc("#8fd0dd"), 32, 0)
                for i in range(40):
                    c.arc(
                        x0 + WL + 30 + rr.random() * 140,
                        Y(28) + (rr.random() * 50) * (1 if up else -1),
                        rr.uniform(4, 12),
                        0,
                        TAU,
                    )
                    c.set_source_rgba(1, 1, 1, 0.8)
                    c.fill()
                ob(x1 - WL - 74, Y(16, 50), 58, 50, hexc("#ffffff"), 20)
                disc(x1 - WL - 45, Y(41), 15, hexc("#bfe0e8"), 0)
                ob(x0 + 140, Y(130, 60), 90, 60, shade(col, -0.1), 6, 3)
                disc(x0 + WL + 165, Y(54), 8, hexc("#f7c83a"), 0)
            elif kd == "kitchen":
                ob(x0 + WL, Y(0, 48), CW - 2 * WL, 48, hexc("#e9dcc8"), 2)
                for i in range(4):
                    disc(x0 + WL + 40 + (i % 2) * 32, Y(13 if i < 2 else 35), 11, hexc("#3a3650"), 0)
                ob(x0 + 190, Y(8, 32), 60, 32, hexc("#b9c6d2"), 6, 0)
                disc(x0 + 165, Y(165), 56, hexc("#f6efe2"))
                disc(x0 + 165, Y(165), 46, shade(col, -0.45), 0)
                for a in range(4):
                    disc(
                        x0 + 165 + 78 * math.cos(a * TAU / 4 + 0.7),
                        Y(165) + 78 * math.sin(a * TAU / 4 + 0.7),
                        19,
                        shade(col, 0.1),
                    )
                for a in range(3):
                    disc(x0 + 165 + 24 * math.cos(a * 2.1), Y(165) + 24 * math.sin(a * 2.1), 11, hexc("#ffffff"), 2)
            elif kd == "living":
                c.save()
                c.translate(x0 + 170, Y(150))
                for i, k in enumerate((98, 86, 70, 52, 30)):
                    c.arc(0, 0, k, 0, TAU)
                    c.set_source_rgba(*((shade(col, 0.22), CREAM, shade(col, -0.05))[i % 3]))
                    c.fill()
                c.restore()
                ob(x0 + 70, Y(8, 62), 190, 62, shade(col, 0.12), 16)
                for i in range(3):
                    ob(x0 + 82 + i * 56, Y(24, 42), 52, 42, shade(col, -0.18), 10, 0)
                ob(x1 - WL - 60, Y(100, 60), 50, 60, hexc("#8a5a44"))
                disc(x1 - WL - 35, Y(130), 21, hexc("#1f1b2c"), 0)
                disc(x1 - WL - 35, Y(130), 7, RED, 0)
                ob(x0 + WL + 6, Y(90, 90), 40, 90, shade(col, 0.12), 14)
            elif kd == "dress":
                ob(x0 + WL + 6, Y(6, 52), 190, 52, hexc("#7a4a3a"))
                for i in range(11):
                    c.rectangle(x0 + WL + 14 + i * 16, Y(10, 44), 12, 44)
                    c.set_source_rgba(*COL44[(i * 7 + q * 5) % 44])
                    c.fill()
                ob(x1 - WL - 88, Y(8, 40), 80, 40, hexc("#e2b9a0"))
                ob(x1 - WL - 78, Y(5, 7), 60, 7, hexc("#cfe4f0"), 2, 0)
                disc(x1 - WL - 48, Y(76), 16, shade(col, 0.1))
                c.save()
                c.translate(x0 + 165, Y(170))
                c.scale(1, 0.72)
                c.arc(0, 0, 86, 0, TAU)
                c.set_source_rgba(*shade(col, -0.35))
                c.fill()
                c.arc(0, 0, 70, 0, TAU)
                c.set_source_rgba(*shade(col, 0.05))
                c.set_line_width(7)
                c.stroke()
                c.restore()
            elif kd == "music":
                gx, gy = x0 + 110, Y(86)
                c.save()
                c.translate(gx, gy)
                c.scale(1, 1 if up else -1)
                for o, co in ((9, (0.10, 0.08, 0.22, 0.3)), (0, hexc("#22202f"))):
                    c.move_to(-88 + o, -70 + o)
                    c.line_to(70 + o, -70 + o)
                    c.curve_to(96 + o, -10 + o, 40 + o, 0 + o, 30 + o, 40 + o)
                    c.curve_to(20 + o, 86 + o, -50 + o, 84 + o, -88 + o, 50 + o)
                    c.close_path()
                    c.set_source_rgba(*co)
                    c.fill()
                c.rectangle(-88, -86, 158, 20)
                c.set_source_rgba(*CREAM)
                c.fill()
                for i in range(15):
                    c.rectangle(-84 + i * 10.4, -86, 5, 12)
                    c.set_source_rgba(*hexc("#22202f"))
                    c.fill()
                c.restore()
                ob(x1 - WL - 60, Y(20, 120), 50, 120, hexc("#8a5a44"))
                for i in range(9):
                    c.rectangle(x1 - WL - 56, Y(26 + i * 12, 9), 42, 9)
                    c.set_source_rgba(*COL44[(i * 9 + 3) % 44])
                    c.fill()
            elif kd == "study":
                for w_ in range(2):
                    ob(x0 + WL + 6 + w_ * 150, Y(4, 38), 140, 38, hexc("#7a4a3a"), 2)
                    for i in range(13):
                        c.rectangle(x0 + WL + 12 + w_ * 150 + i * 10, Y(8, 30), 8, 30)
                        c.set_source_rgba(*COL44[(i * 11 + w_ * 5) % 44])
                        c.fill()
                ob(x0 + 90, Y(130, 70), 150, 70, hexc("#8d5c46"))
                ob(x0 + 140, Y(145, 40), 40, 40, CREAM, 2, 2)
                disc(x0 + 220, Y(150), 13, hexc("#ffe9b0"), 2)
                disc(x0 + 165, Y(225), 22, shade(col, 0.1))
            ob(dx - 26, (y1 - WL - 30 if up else y0 + WL + 6), 52, 24, shade(col, 0.18), 3, 0)
            c.restore()
    return mottled(to_bgr(s), 0.045, 3)


WALLS = []
for r in range(ROWS):
    for q in range(NC + 1):
        x = q * CW
        WALLS.append(rect(x - WL / 2, ry(r), x + WL / 2, ry(r) + RH))
    up = r in (0, 2)
    yf = ry(r) if up else ry(r) + RH
    yd = ry(r) + RH if up else ry(r)
    WALLS.append(rect(-WL / 2, yf - WL / 2, PW + WL / 2, yf + WL / 2))
    xs = 0.0
    for q in range(NC):
        dx = door(q, r)[0]
        WALLS.append(rect(xs, yd - WL / 2, dx - 27, yd + WL / 2))
        xs = dx + 27
    WALLS.append(rect(xs, yd - WL / 2, PW, yd + WL / 2))
# ---- who lives here, and when their envelope lands (in beats)
ORDER = sorted(
    [(q, r) for r in range(ROWS) for q in range(NC) if (q, r) != HER],
    key=lambda a: math.hypot((a[0] - HER[0]) * 1.0, (a[1] - HER[1]) * 1.3) + 0.3 * ((a[0] * 7 + a[1] * 5) % 3),
)
LAND = {HER: 3.0}
LAND.update({a: 8 + i * 0.40 for i, a in enumerate(ORDER)})
Q = cast(60, 8)
P_ = []
for i, (q, r) in enumerate(ORDER):
    x0, y0, x1, y1 = room(q, r)
    n = 2 if (q * 3 + r) % 4 == 0 else 1
    for m in range(n):
        P_.append(
            dict(
                room=(q, r),
                x=x0 + 185 + m * 54 - (n - 1) * 20,
                y=(y0 + y1) / 2 + (18 - m * 30) * (1 if r in (0, 2) else -1),
                fem=(m == 0 and KIND[r][q] != "study") or m == 1,
                col=(HUES[r][q] + m * 4) % 44,
                id=len(P_),
                go=20.5 + 0.33 * abs(q - 3) + (i % 4) * 0.55 + m * 0.8,
                tw=1 if i % 2 else -1,
            )
        )
OFF = {rm: max(p["go"] for p in P_ if p["room"] == rm) + 2.2 for rm in ORDER}
PASS = [
    dict(id=i, go=24.2 + i * 0.47, y=cor_y(HER[1]) + (i % 3 - 1) * 27, fem=i % 3 != 1, col=(i * 17 + 4) % 44)
    for i in range(20)
]


def path(p, d):
    """out of the door, along the corridor, towards the stairs on the right"""
    q, r = p["room"]
    dx, dy, sd = door(q, r)
    cy = cor_y(r) + (p["id"] % 3 - 1) * 24
    pts = [(p["x"], p["y"]), (dx, dy - sd * 46), (dx, dy + sd * 18), (dx + 34, cy), (PW + 900, cy)]
    for a, b in zip(pts, pts[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        if d <= L:
            u = d / L
            return lerp(a[0], b[0], u), lerp(a[1], b[1], u), math.atan2(b[1] - a[1], b[0] - a[0])
        d -= L
    return pts[-1][0], pts[-1][1], 0.0


Zk = keyed([(0, 2.85), (3.6, 2.55), (8.4, 0.92), (11.6, 0.755), (12.6, 0.77), (15.4, 1.75)], True)
hx0, hy0, hx1, hy1 = room(*HER)
hd = door(*HER)
Xk = keyed(
    [
        (0, (hx0 + hx1) / 2 + 4),
        (3.6, (hx0 + hx1) / 2 + 4),
        (8.6, PW / 2 - 150),
        (11.8, PW / 2),
        (12.6, PW / 2 - 60),
        (15.4, hd[0] + 120),
    ]
)
Yk = keyed([(0, (hy0 + hy1) / 2 + 4), (3.6, (hy0 + hy1) / 2 + 8), (8.6, PH / 2), (12.6, PH / 2), (15.4, hd[1] + 30)])
Ak = keyed([(0, -0.05), (4, 0.02), (12, -0.015), (15.4, 0.05)])


def light_a(cam, g, party=False):
    h, w = H // 4, W // 4
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    x, y = cam.inv(xx * 4 + 2, yy * 4 + 2)
    L = np.ones((h, w, 3), np.float32) * np.array([0.42, 0.27, 0.21], np.float32)
    for r in range(ROWS):
        for q in range(NC):
            x0, y0, x1, y1 = room(q, r)
            on = (
                1.0
                if (q, r) == HER
                else ss(g, LAND[(q, r)] - 0.1, LAND[(q, r)] + 0.35)
                * (1 - 0.0 if party else 1 - ss(g, OFF[(q, r)], OFF[(q, r)] + 0.3))
            )
            fl = 1 + 0.10 * pulse(g) * on
            m = nss(x, x0, x0 + 7) * nss(-x, -x1, -x1 + 7) * nss(y, y0, y0 + 7) * nss(-y, -y1, -y1 + 7)
            if on > 0 and m.max() > 0:
                d = np.exp(-(((x - (x0 + x1) / 2) / 210) ** 2 + ((y - (y0 + y1) / 2) / 190) ** 2))
                c_ = np.array(WARM if (q, r) != HER else (0.78, 0.90, 1.0), np.float32)
                L += (m * on * fl * (0.28 + 0.55 * d))[..., None] * c_
    for r in (0, 2):
        cy = cor_y(r)
        on = ss(g, 6.5, 8)
        m = nss(y, cy - COR / 2, cy - COR / 2 + 8) * nss(-y, -cy - COR / 2, -cy - COR / 2 + 8) * (x > 0) * (x < PW)
        L += (m * on * (0.38 + 0.28 * np.cos((x - 165) / 330 * TAU) ** 2))[..., None] * np.array(GOLD, np.float32)
    return cv2.resize(cv2.GaussianBlur(L, (0, 0), 0.7), (W, H), interpolation=cv2.INTER_LINEAR)


def envelope(fr, x, y, a, s=1.0):
    c = fr.c
    X, Y, k = fr.cam.p(x, y, 4.0)
    fr.soft(x, y, 13, 0.8, 4)
    c.save()
    c.translate(X, Y)
    c.rotate(a + fr.cam.a)
    c.scale(k * s, k * s)
    c.rectangle(-15, -10, 30, 20)
    c.set_source_rgba(*CREAM)
    c.fill()
    c.move_to(-15, -10)
    c.line_to(0, 3)
    c.line_to(15, -10)
    c.set_line_width(1.4)
    c.set_source_rgba(0.70, 0.52, 0.40, 1)
    c.stroke()
    c.arc(0, 2, 4, 0, TAU)
    c.set_source_rgba(*RED)
    c.fill()
    c.restore()


def walls(fr):
    ctr = np.array([fr.cam.x, fr.cam.y])
    for q in sorted(WALLS, key=lambda q: -np.abs(q.mean(0) - ctr).max()):
        box(fr, q, 78.0, hexc("#c9b6b4"), hexc("#4a3f63"), sh=(0.32, 0.22, 0.15, 0.28))


def scene(t):
    g = beat(t)
    cam = Cam2(Xk(t), Yk(t), Zk(t), Ak(t))
    fr = Frame(cam, warp2(tex("plan", plan), RES, -PAD, -PAD, cam))

    def slide(rm, L, gone):
        q, r = rm
        dx, dy, sd = door(q, r)
        u = g - L
        if u < -3 or u > gone:
            return
        cy = cor_y(r)
        a = (PW + 200, cy)
        d1 = dx + 0
        if u < -0.7:
            v = 1 - (1 - (u + 3) / 2.3) ** 2
            x, y, an = lerp(a[0] if rm != HER else dx + 420, d1, v), cy + 10, v * 7
        else:
            v = out((u + 0.7) / 1.1, 4)
            x, y, an = dx + 8 * v, lerp(cy + 10, dy - sd * 82, v), 7 + 0.9 * v
        envelope(fr, x, y, an)

    for rm in LAND:
        if rm != HER:
            slide(rm, LAND[rm], 2.6)
    slide(HER, LAND[HER], 6.0)
    if g > 9.0:
        envelope(fr, hd[0] + 8, hd[1] - hd[2] * 82, 7.9)
    for p in P_:
        q = who(Q, p["id"], fem=p["fem"], col=p["col"])
        L = LAND[p["room"]]
        u = g - L
        d = max(0.0, (g - p["go"])) * BP * 205
        if d > 0:
            x, y, a = path(p, d)
            if cam.sees(x, y, 90):
                walker(fr, x, y, a, q, math.sin(d / 15.0), R=28)
        else:
            if not cam.sees(p["x"], p["y"], 90):
                continue
            joy = ss(u, 0.5, 1.6)
            if p["fem"]:
                st = stepf(g / 2) * math.pi * p["tw"] * joy
                dancerW(
                    fr,
                    p["x"],
                    p["y"],
                    st + p["id"],
                    p["col"],
                    q,
                    0.72 + 0.30 * joy * (0.6 + 0.4 * pulse(g / 2)),
                    arm=20 + 13 * joy,
                )
            else:
                dancerM(
                    fr,
                    p["x"] + 6 * math.sin(g * math.pi / 1) * joy,
                    p["y"],
                    0.3 * math.sin(g * math.pi) * joy + (math.pi / 2 if p["room"][1] in (1, 3) else -math.pi / 2),
                    p["col"],
                    q,
                    22 + 9 * joy,
                    grey=True,
                    hat=joy > 0.5,
                )
    for p in PASS:  # the rest of the wing goes by her door
        d = (g - p["go"]) * BP * 215
        if d > 0 and cam.sees(-380 + d, p["y"], 90):
            walker(
                fr, -380 + d, p["y"], 0.0, who(Q, p["id"] + 30, fem=p["fem"], col=p["col"]), math.sin(d / 15.0), R=28
            )
    # her: at the desk; hears it land; goes to it; then only as far as the doorway
    desk = (hx1 - 88, hy0 + 92)
    env = (hd[0] + 8, hd[1] - hd[2] * 82 - 26)
    dr = (hd[0], hd[1] - 2)
    if g < 5.4:
        x, y, a, st = *desk, lerp(-math.pi / 2, math.atan2(env[1] - desk[1], env[0] - desk[0]), ss(g, 3.5, 4.4)), 0
    elif g < 8.6:
        u = ss(g, 5.4, 8.4)
        x, y = lerp(desk[0], env[0], u), lerp(desk[1], env[1], u)
        a = math.atan2(env[1] - desk[1], env[0] - desk[0]) - (ss(g, 7.6, 8.5)) * 0.6
        st = math.sin(g * math.pi * 1.0) * (1 - u * u)
    elif g < 27:
        x, y, a, st = *env, math.pi / 2, 0
    else:
        u = ss(g, 27, 29.5)
        x, y = lerp(env[0], dr[0], u), lerp(env[1], dr[1], u)
        a = math.pi / 2
        st = math.sin(g * math.pi) * (1 - u) * (u > 0)
    star(fr, x, y, a, 30, step=st, arms="walk")
    fr.flush()
    walls(fr)
    for x0, x1 in ((-690, -7), (PW + 7, PW + 690)):
        box(fr, rect(x0, -60, x1, PH + 60), 82, hexc("#39406e"), hexc("#434b7c"))
    return fr.out(light_a(cam, g), a1=0.5)


def frame(n):
    t = n / FPS
    return finish2(scene(t), n, fade=ss(t, -0.05, 0.5))
