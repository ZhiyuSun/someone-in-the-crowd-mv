"""0:15 - 1:02  the street, the avenue, the glass-domed dance hall"""

from core import *

# ================= street =================
SX, SY, SR = 2100.0, 900.0, 1.3


def street_tex():
    s, c = canvas(2 * SX, 2 * SY, SR)
    c.translate(SX, SY)
    c.set_source_rgba(*hexc("#a29fae"))
    c.paint()
    rr = random.Random(3)
    for i in range(int(2 * SX / 62) + 1):
        for j in range(int(2 * SY / 62) + 1):
            c.rectangle(-SX + i * 62 + 1, -SY + j * 62 + 1, 60, 60)
            c.set_source_rgba(*shade(hexc("#a29fae"), rr.uniform(-0.09, 0.09)))
            c.fill()
    c.rectangle(-SX, -190, 2 * SX, 380)
    c.set_source_rgba(*hexc("#585a72"))
    c.fill()
    for y in (-199, 190):
        c.rectangle(-SX, y, 2 * SX, 9)
        c.set_source_rgba(*hexc("#c9c8dc"))
        c.fill()
    for i in range(-22, 22):
        if not -3 <= i <= 1:
            c.rectangle(i * 100 + 18, -4, 58, 8)
            c.set_source_rgba(*hexc("#e9d9a8")[:3], 0.85)
            c.fill()
    for k in range(9):
        c.rectangle(-165, -178 + k * 41, 330, 22)
        c.set_source_rgba(*hexc("#eef0fb")[:3], 0.95)
        c.fill()
    for x in (-190, 182):
        c.rectangle(x, -180 if x < 0 else 0, 8, 180)
        c.set_source_rgba(1, 1, 1, 0.8)
        c.fill()
    for i in range(14):
        x, y = rr.uniform(-SX, SX), rr.choice([-1, 1]) * rr.uniform(20, 170)
        c.arc(x, y, 17, 0, TAU)
        c.set_source_rgba(0.25, 0.26, 0.36, 1)
        c.fill()
        c.arc(x, y, 13, 0, TAU)
        c.set_source_rgba(0.42, 0.43, 0.54, 1)
        c.set_line_width(2)
        c.stroke()
    for i in range(-7, 8):  # shop awnings' light and planters
        for sg in (-1, 1):
            c.arc(i * 280 + 90, sg * 455, 26, 0, TAU)
            c.set_source_rgba(*hexc("#7a5a4a"))
            c.fill()
            [
                (
                    c.arc(
                        i * 280 + 90 + rr.uniform(-14, 14), sg * 455 + rr.uniform(-14, 14), rr.uniform(6, 11), 0, TAU
                    ),
                    c.set_source_rgba(*shade(hexc("#3f8f6a"), rr.uniform(-0.3, 0.3))),
                    c.fill(),
                )
                for _ in range(9)
            ]
    return mottled(to_bgr(s), 0.05, 4)


LAMPS = [(k * 560.0 + 140 * (1 if sg < 0 else -1), sg * 216.0) for k in range(-4, 5) for sg in (-1, 1)]


def shad(x, y, LM):
    vx = vy = 0.0
    m = 1e9
    for lx, ly in LM:
        dx, dy = x - lx, y - ly
        d = math.hypot(dx, dy) + 1
        w = 1 / d**3
        vx += dx / d * w
        vy += dy / d * w
        m = min(m, d)
    return math.atan2(vy, vx), 50 + min(m, 420) * 0.27


SB = []
_rr = random.Random(12)
for sg in (-1, 1):
    x = -SX - 200
    while x < SX + 200:
        w = _rr.uniform(260, 420)
        SB.append(
            (
                rect(x + 6, 520, x + w - 6, 900) if sg > 0 else rect(x + 6, -900, x + w - 6, -520),
                _rr.uniform(170, 420),
                _rr.randrange(4),
                _rr.randrange(9999),
            )
        )
        x += w
AWN = [hexc(x) for x in ("#e8432f", "#18a19b", "#f2b632", "#2f62dc", "#ef6a8e")]


def houses(fr, L, frac=0.62, snow=False):
    c = fr.c
    cx, cy = fr.cam.x, fr.cam.y
    for q, h, ci, seed in sorted(L, key=lambda b: -abs(b[0][:, 1].mean() - cy) - 0.2 * abs(b[0][:, 0].mean() - cx)):
        col = BRICK[ci]
        if not box(
            fr, q, h, col, shade(hexc("#5d6494"), 0.0) if not snow else hexc("#c3cbe6"), win=windows(fr, seed, frac)
        ):
            continue
        x0, y0 = q[0]
        x1, y1 = q[2]
        ny = y0 if y0 > 0 else y1
        rr = random.Random(seed)  # awning towards the pavement
        sg = 1 if ny > 0 else -1
        n = 8
        xa, xb = x0 + 30, x1 - 30
        for i in range(n):
            a, b = lerp(xa, xb, i / n), lerp(xa, xb, (i + 1) / n)
            poly(
                c,
                [
                    fr.cam.p(a, ny, 74),
                    fr.cam.p(b, ny, 74),
                    fr.cam.p(b, ny - sg * 46, 56),
                    fr.cam.p(a, ny - sg * 46, 56),
                ],
                AWN[seed % 5] if i % 2 else CREAM,
            )
        m = 18
        poly(
            c,
            [
                fr.cam.p(x0 + m, y0 + m, h - 3),
                fr.cam.p(x1 - m, y0 + m, h - 3),
                fr.cam.p(x1 - m, y1 - m, h - 3),
                fr.cam.p(x0 + m, y1 - m, h - 3),
            ],
            hexc("#7c84b4") if not snow else hexc("#dfe4f4"),
        )
        for _ in range(3):
            u, v = rr.uniform(x0 + 40, x1 - 90), rr.uniform(y0 + 40, y1 - 90)
            box(
                fr,
                rect(u, v, u + rr.uniform(24, 60), v + rr.uniform(24, 60)),
                h + rr.uniform(16, 50),
                col,
                hexc("#aab0d2"),
                z0=h,
            )


def lampheads(fr, LM, on=1.0):
    c = fr.c
    for lx, ly in LM:
        if not fr.cam.sees(lx, ly, 260):
            continue
        sg = -1 if ly > 0 else 1
        a, b = fr.cam.p(lx, ly, 0.0), fr.cam.p(lx, ly, 215.0)
        e = fr.cam.p(lx, ly + sg * 13, 222.0)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.set_source_rgba(0.13, 0.12, 0.24, 1)
        c.move_to(*a[:2])
        c.line_to(*b[:2])
        c.set_line_width(7 * b[2])
        c.stroke()
        c.move_to(*b[:2])
        c.line_to(*e[:2])
        c.set_line_width(5 * b[2])
        c.stroke()
        g = cairo.RadialGradient(e[0], e[1], 0, e[0], e[1], 46 * e[2])
        g.add_color_stop_rgba(0, 1, 0.97, 0.82, 1)
        g.add_color_stop_rgba(0.22, 1, 0.93, 0.66, 0.95)
        g.add_color_stop_rgba(0.4, 1, 0.85, 0.5, 0.28)
        g.add_color_stop_rgba(1, 1, 0.8, 0.4, 0)
        c.arc(e[0], e[1], 46 * e[2], 0, TAU)
        c.set_source(g)
        c.fill()


QS = cast(420, 21)
NF = 300
FL = []  # pavements: (x0, y, dir, v)
for i in range(NF):
    ln = i % 8
    sg = -1 if ln < 5 else 1
    FL.append(
        (
            ((i // 8) * 96 + (ln * 37) % 96 + QS["sx"][i] * 18),
            sg * (238 + (ln if ln < 5 else ln - 5) * 47 + QS["sy"][i] * 10),
            1,
            92 + 6 * (ln % 3),
        )
    )
CARC = [hexc(x) for x in ("#c43b3b", "#e7c46a", "#2c8f8d", "#6c78b8", "#d9d4e4", "#b85a86", "#3f4a86")]


def cars(fr, t):
    L = []
    carat = lambda fr, x, y, a, l, col: L.append((x, y, a, l, col))
    V = 640.0
    te, D = 29.55, 0.9
    for lane, sg in ((-95.0, 1), (95.0, -1)):
        if t < 22.7:  # held at the light, then away
            for j in range(6):
                x = -(330 + j * 285)
                go = 22.1 + j * 0.22
                x += 0.5 * 620 * max(0, t - go) ** 2
                carat(fr, sg * x, lane, 0 if sg > 0 else math.pi, 236, CARC[(j * 3 + (sg > 0)) % 7])
        else:
            j = 0
            for i in range(40):
                tp = 22.95 + i * BP + (0 if sg > 0 else BP * 0.5)
                if tp < 28.95:
                    x = V * (t - tp)
                else:
                    st = -(330 + j * 285)
                    j += 1
                    r = te + 0.10 * j - t
                    x = st - (0 if r <= 0 else V * r * r / (2 * D) if r < D else V * (r - D / 2))
                if abs(x) < 1900:
                    carat(fr, sg * x, lane, 0 if sg > 0 else math.pi, 236, CARC[(i * 3 + (sg > 0) * 2) % 7])
    for q in L:
        beams(fr, *q[:4])
    for q in L:
        S_carat(fr, *q)


DOOR = (-430.0, 520.0)


def her_street(t):
    a, b, d = (DOOR[0], 520.0), (-250.0, 330.0), (0.0, 240.0)
    if t < 19.6:
        return a[0], a[1] + 40, -math.pi / 2, 0.0, False
    if t < 22.6:
        u = ss(t, 19.6, 22.6)
        p = [(1 - u) ** 2 * a[k] + 2 * u * (1 - u) * b[k] + u * u * d[k] for k in (0, 1)]
        q = [2 * (1 - u) * (b[k] - a[k]) + 2 * u * (d[k] - b[k]) for k in (0, 1)]
        return p[0], p[1], math.atan2(q[1], q[0]), math.sin(math.pi * beat(t)) * (1 - u**6), True
    u = max(0, t - T(63))
    return 0.0, 240.0 - u * 100, -math.pi / 2, math.sin(math.pi * beat(t)) * (u > 0), True


Z1 = keyed([(15.2, 1.45), (18.5, 1.02), (20.2, 1.0), (22.8, 1.35)], True)
X1 = keyed([(15.2, -760), (18.6, -150), (20.4, -200), (22.8, -60)])
Y1 = keyed([(15.2, -300), (18.6, -60), (20.4, 60), (22.8, 90)])
Z2 = keyed([(22.7, 1.95), (26.5, 1.72), (30.4, 1.5)], True)
Y2 = keyed([(22.7, 170), (27, 105), (30.4, 60)])


def street(t, one=None):
    one = t < T(48) if one is None else one  # which of the two set-ups
    g = beat(t)
    cam = (
        Cam2(X1(t), Y1(t), Z1(t), -0.14 + 0.01 * (t - 15)) if one else Cam2(0.0, Y2(t), Z2(t), 0.05 - 0.012 * (t - 22))
    )
    fr = Frame(cam, warp2(tex("street", street_tex), SR, -SX, -SY, cam))
    hx, hy, ha, hs, hv = her_street(t)
    WK = []
    SH = lambda x, y: shad(x, y, LAMPS)
    for i in range(NF):
        x0, y, d, v = FL[i]
        x = (x0 + v * (t - 15) + 1800) % 3600 - 1800
        if not one and y > 0 and i % 3:
            continue
        if cam.sees(x, y, 170):
            WK.append((i, x, y, 0.0, who(QS, i), math.sin(math.pi * g + i * 2.4), SH))
    if t < 24.6:  # over the crossing, then right with everybody else
        for i in range(-20, 30):
            q = who(QS, 320 + i)
            s = 118 * (t - 13.0) - (i // 5) * 70 - q["sx"] * 22
            ox = -128 + (i % 5) * 62 + q["sy"] * 12
            y = 470 - s
            lim = -245 - (i % 5) * 40
            if y > lim:
                x, a = ox, -math.pi / 2
            else:
                x, y, a = ox + (lim - y), lim, 0.0
            if s > 0 and cam.sees(x, y, 170):
                WK.append((1000 + i, x, y, a, q, math.sin(math.pi * g + i * 2.4), SH))
    crowd(
        fr,
        WK,
        [(hx, hy, 66.0)] if hv else [],
        52.0,
        ("street1", 459, 684) if one else ("street2", 684, 909),
        lambda u: street(u, one),
        t,
    )
    if hv:
        star(fr, hx, hy, ha, 31, step=hs, arms="walk", sh=(shad(hx, hy, LAMPS)[0], 150))
    cars(fr, t)
    fr.flush()
    houses(fr, SB)
    lampheads(fr, LAMPS)
    P = [(x, y * 0.93, 300, WARM, 0.84) for x, y in LAMPS] + [
        (hx, hy, 105, (0.80, 0.92, 1.0), 0.30 * hv),
        (DOOR[0], 500, 130, GOLD, 0.8 * ss(t, 19.2, 19.7) * (1 - ss(t, 20.6, 21.6))),
    ]
    return fr.out(lights(cam, (0.50, 0.26, 0.17), P), a1=0.6, a2=0.62)


# ================= avenue =================
MOD, V_, HW = 1180.0, 122.0, 330.0
QA = cast(1600, 33)


def ave_tex():  # one module, tiled
    s, c = canvas(MOD, 2400, 1.3)
    rr = random.Random(9)
    c.set_source_rgba(*hexc("#a7a2b2"))
    c.paint()
    for j in range(40):
        for i in range(20):
            c.rectangle(i * 59 + 1 + (j % 2) * 29, j * 60 + 1, 57, 58)
            c.set_source_rgba(*shade(hexc("#a7a2b2"), rr.uniform(-0.08, 0.08)))
            c.fill()
    for y in (1200 - 150, 1200 + 150):
        c.rectangle(0, y - 4, MOD, 8)
        c.set_source_rgba(*hexc("#d9b36a")[:3], 0.8)
        c.fill()
    for i in range(6):
        c.save()
        c.translate(i * MOD / 6 + 98, 1200)
        c.rotate(TAU / 8)
        c.rectangle(-40, -40, 80, 80)
        c.set_source_rgba(*hexc("#d9b36a")[:3], 0.7)
        c.set_line_width(7)
        c.stroke()
        c.rectangle(-22, -22, 44, 44)
        c.set_source_rgba(*hexc("#7f7a96")[:3], 0.8)
        c.fill()
        c.restore()
    return np.tile(mottled(to_bgr(s), 0.045, 6), (1, 6, 1))


AB = []
_rr = random.Random(77)
for m in range(-4, 9):
    for sg in (-1, 1):
        x = m * MOD + 125
        for w in (330, 300, 300):
            AB.append(
                (
                    rect(x + 5, HW, x + w - 5, HW + 420) if sg > 0 else rect(x + 5, -HW - 420, x + w - 5, -HW),
                    _rr.uniform(170, 430),
                    _rr.randrange(4),
                    _rr.randrange(9999),
                )
            )
            AB.append(
                (
                    (
                        rect(x + 5, HW + 520, x + w - 5, HW + 900)
                        if sg > 0
                        else rect(x + 5, -HW - 900, x + w - 5, -HW - 520)
                    ),
                    _rr.uniform(170, 400),
                    _rr.randrange(4),
                    _rr.randrange(9999),
                )
            )
            x += w


def hx_(t):
    return 230 + 150 * (t - T(64))


def hy_(t):
    return 62 * math.sin((t - 30) * 0.62)


@lru_cache(None)
def sp_ball(R, ci):
    s, c = new(int(R * 2.4))
    col = COL44[ci]
    g = cairo.RadialGradient(-R * 0.32, -R * 0.36, R * 0.05, 0, 0, R)
    g.add_color_stop_rgba(0, *shade(col, -0.65))
    g.add_color_stop_rgba(0.35, *shade(col, -0.12))
    g.add_color_stop_rgba(1, *shade(col, 0.30))
    c.arc(0, 0, R, 0, TAU)
    c.set_source(g)
    c.fill()
    return s


Z3 = keyed([(30.2, 1.75), (33.5, 0.95), (38.5, 0.50), (41.5, 0.52), (45.4, 1.05)], True)


def avenue(t):
    g = beat(t)
    hx, hy = hx_(t), hy_(t)
    Z = Z3(t)
    cam = Cam2(hx + 120 / Z * 0.4 + 90 * ss(t, 41, 45), hy * 0.4, Z, -0.10 + 0.20 * ss(t, 30, 45))
    k0 = math.floor((cam.x - 1500 / 1) / MOD) - 1
    fr = Frame(cam, warp2(tex("ave", ave_tex), 1.3, (k0) * MOD, -1200, cam))
    c = fr.c
    LM = [(m * MOD / 2 + 300, sg * (HW - 34)) for m in range(-4, 16) for sg in (-1, 1)]
    n = 0
    lam = [l for l in LM if abs(l[0] - cam.x) < 1100 / Z + 500]
    for m in range(-3, 8):
        for si, sg in enumerate((-1, 1)):
            gx = m * MOD + 10
            hue = ((m + 4) * 13 + si * 22) % 44
            dt = 0.37
            j0 = int((t + 2 - 24) / dt)
            for j in range(j0, j0 - 92, -1):
                i = (j * 7 + m * 131 + si * 577) % 1600
                s = V_ * (t - j * dt + 24 - (m * 0.13) % 0.37 - 20)
                off = -60 + ((j % 3) * 60)
                lane = 26 + (((m % 3) * 2 + (j % 2)) % 6) * 47 + QA["sy"][i] * 9
                s1 = 1180 - lane
                if s < 0:
                    continue
                if s < s1:
                    x, y, a = gx + off, sg * (1180 - s), -sg * math.pi / 2
                else:
                    x, y, a = gx + off + (s - s1), sg * lane, 0.0
                d = math.hypot(x - hx, y - hy)
                if d < 80:
                    y += (1 if y > hy else -1) * (80 - d) * 0.8
                if not cam.sees(x, y, 110):
                    continue
                q = who(QA, i, col=(hue + (j % 5) - 2) % 44)
                st = math.sin(math.pi * g + j * 2.4)
                walker(fr, x, y, a, q, st, sh=shad(x, y, lam) if Z > 0.75 else None)
                n += 1
                if j % 6 == 0:  # a balloon, let go on the high note
                    u = max(0, t - T(71) - 1.1 * QA["sz"][i])
                    z = 185 + 260 * u + 60 * u * u
                    X, Y, k = cam.p(x + 18 + 10 * math.sin(t + i), y + 22 * u * math.sin(i), z)
                    al = 1 - ss(z, cam.H * 0.30, cam.H * 0.70)  # thins out as it reaches the lens
                    if al > 0.01:
                        fr.tops.append((z, sp_ball, 25 * k, (int(q["col"]),), X, Y, 0, al))
                    if u == 0:
                        xh, yh, _ = cam.p(x, y, 70)
                        c.move_to(xh, yh)
                        c.line_to(X, Y)
                        c.set_line_width(max(0.6, 1.2 * k))
                        c.set_source_rgba(1, 1, 1, 0.6)
                        c.stroke()
    star(
        fr,
        hx,
        hy,
        math.atan2(62 * 0.62 * math.cos((t - 30) * 0.62), 150),
        31,
        step=math.sin(math.pi * g),
        arms="walk",
        sh=(shad(hx, hy, lam)[0], 130),
    )
    T_ = fr.tops
    fr.tops = []
    houses(fr, [b for b in AB if abs(b[0][:, 0].mean() - cam.x) < 1150 / Z + 420])
    lampheads(fr, lam)
    fr.tops = T_
    P = (
        [(x, y * 0.9, 310, WARM, 0.82) for x, y in lam]
        + [(hx, hy, 120, (0.80, 0.92, 1.0), 0.34)]
        + [
            (m * MOD + 10, sg * 700, 330, (0.70, 0.52, 0.62), 0.5)
            for m in range(-3, 8)
            for sg in (-1, 1)
            if abs(m * MOD - cam.x) < 1100 / Z + 500
        ]
    )
    return fr.out(lights(cam, (0.50, 0.27, 0.19), P), a1=0.6, a2=0.6)


# ================= the hall =================
RD = 520.0


def plaza_tex():
    n = 3400
    s, c = canvas(n, n, 1.0)
    c.translate(n / 2, n / 2)
    rr = random.Random(4)
    c.set_source_rgba(*hexc("#8f8ca6"))
    c.paint()
    r = 1690
    while r > 560:
        m = max(24, int(TAU * r / 78))
        for i in range(m):
            a0, a1 = i / m * TAU + (r % 3) * 0.1, (i + 0.95) / m * TAU + (r % 3) * 0.1
            c.arc(0, 0, r, a0, a1)
            c.arc_negative(0, 0, r - 43, a1, a0)
            c.close_path()
            c.set_source_rgba(*shade(hexc("#a7a3b8"), rr.uniform(-0.10, 0.12)))
            c.fill()
        r -= 46
    for i in range(16):
        c.save()
        c.rotate(i / 16 * TAU + TAU / 32)
        c.move_to(570, -9)
        c.line_to(1690, -30)
        c.line_to(1690, 30)
        c.line_to(570, 9)
        c.close_path()
        c.set_source_rgba(*hexc("#d9b36a")[:3], 0.55)
        c.fill()
        c.restore()
    for r in (820, 1180, 1500):
        c.arc(0, 0, r, 0, TAU)
        c.set_line_width(10)
        c.set_source_rgba(*hexc("#d9b36a")[:3], 0.6)
        c.stroke()
    c.rectangle(-74, 540, 148, 1200)
    c.set_source_rgba(*hexc("#b5323c"))
    c.fill()
    for x in (-66, 60):
        c.rectangle(x, 540, 6, 1200)
        c.set_source_rgba(*hexc("#f0c674"))
        c.fill()
    return mottled(to_bgr(s), 0.05, 8)


def floor_tex():  # the ballroom's sunburst, 2600 across
    n = 2600
    s, c = canvas(n, n, 1.2)
    c.translate(n / 2, n / 2)
    m = 48
    for i in range(m):
        c.move_to(0, 0)
        c.arc(0, 0, 1900, i / m * TAU, (i + 1) / m * TAU)
        c.close_path()
        c.set_source_rgba(*(hexc("#4a3888") if i % 2 else hexc("#33276a")))
        c.fill()
    for r in (150, 292, 440, 600, 770, 950, 1140):
        c.arc(0, 0, r, 0, TAU)
        c.set_line_width(6)
        c.set_source_rgba(*hexc("#e8b65a")[:3], 0.85)
        c.stroke()
        c.arc(0, 0, r + 10, 0, TAU)
        c.set_line_width(2)
        c.stroke()
    for i in range(16):
        c.save()
        c.rotate(i / 16 * TAU)
        c.move_to(60, 0)
        c.line_to(100, -14)
        c.line_to(142, 0)
        c.line_to(100, 14)
        c.close_path()
        c.set_source_rgba(*hexc("#e8b65a"))
        c.fill()
        c.restore()
    return mottled(to_bgr(s), 0.05, 9)


def ring(fr, r, n, ang, ci, q0, Q_, g, tw=1, alt=0, fl=1.0, linked=True, R=62.0, hue=None, **k):
    """a ring of dancers holding hands"""
    st = r * TAU / n / 2
    for i in range(n):
        a = i / n * TAU + ang
        x, y = r * math.cos(a), r * math.sin(a)
        if fr.cam.sees(x, y, 90):
            col = ci if hue is None else hue(i, a)
            q = who(Q_, (q0 + i) % len(Q_["sx"]))
            dancerW(
                fr,
                x,
                y,
                a + math.pi,
                (col + (alt if i % 2 else 0)) % 44,
                q,
                fl,
                R=R,
                arm=min(st, 60),
                tw=tw,
                trimvar=i % 2,
                a2=a + math.pi,
                ao=1.0,
                **k
            )


PLB = []
_rr = random.Random(5)
for i in range(22):
    a0, a1 = i / 22 * TAU + 0.02, (i + 1) / 22 * TAU - 0.02
    if abs((a0 + a1) / 2 - TAU / 4) < 0.16:
        continue
    PLB.append(
        (
            np.array(
                [
                    [1560 * math.cos(a0), 1560 * math.sin(a0)],
                    [1560 * math.cos(a1), 1560 * math.sin(a1)],
                    [2100 * math.cos(a1), 2100 * math.sin(a1)],
                    [2100 * math.cos(a0), 2100 * math.sin(a0)],
                ]
            ),
            _rr.uniform(180, 420),
            _rr.randrange(4),
            _rr.randrange(9999),
        )
    )


def dome(fr, t, g):
    c, cam = fr.c, fr.cam
    n = 24
    FR = [(1.0, 0.0), (1.0, 66.0)] + [
        (f, 66 + 290 * math.sqrt(max(0, 1 - f * f))) for f in (0.96, 0.86, 0.70, 0.48, 0.24)
    ]
    P = [
        [
            cam.p(RD * f * math.cos(i / n * TAU + TAU / 48), RD * f * math.sin(i / n * TAU + TAU / 48), z)
            for i in range(n)
        ]
        for f, z in FR
    ]
    pl = 0.5 + 0.5 * pulse(g)
    for lv in range(1, len(P) - 1):
        for i in range(n):
            j = (i + 1) % n
            a = [P[lv][i], P[lv][j], P[lv + 1][j], P[lv + 1][i]]
            lit = max(0, math.cos((i + 0.5) / n * TAU + TAU / 48 + 2.2))
            poly(
                c, a, (1.0, 0.90, 0.66, 0.10 + 0.07 * pl + (0.10 if (i + lv) % 2 else 0) * 0.6 + 0.16 * lit * (lv / 5))
            )
    poly(c, P[-1], (1.0, 0.93, 0.74, 0.55))
    for i in range(n):  # parapet
        j = (i + 1) % n
        if abs((i + 1) / n * TAU - TAU / 4) > 0.14:
            poly(c, [P[0][i], P[0][j], P[1][j], P[1][i]], shade(hexc("#c9a77c"), 0.25 if i % 2 else 0.32))
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    k = cam.Z
    for i in range(n):
        c.move_to(*P[1][i][:2])
        [c.line_to(*P[l][i][:2]) for l in range(2, len(P))]
    c.set_line_width(5.5 * k)
    c.set_source_rgba(*hexc("#8a5f35"))
    c.stroke_preserve()
    c.set_line_width(2.4 * k)
    c.set_source_rgba(*hexc("#ffd98a"))
    c.stroke()
    for l in range(1, len(P)):
        c.move_to(*P[l][0][:2])
        [c.line_to(*p[:2]) for p in P[l][1:]]
        c.close_path()
    c.set_line_width((5.5) * k)
    c.set_source_rgba(*hexc("#8a5f35"))
    c.stroke_preserve()
    c.set_line_width(2.4 * k)
    c.set_source_rgba(*hexc("#ffd98a"))
    c.stroke()
    for i in range(48):  # bulbs round the rim chase the beat
        a = i / 48 * TAU
        X, Y, kk = cam.p(RD * 1.03 * math.cos(a), RD * 1.03 * math.sin(a), 70)
        on = (i + int(g * 2)) % 3 == 0
        put(c, sp_dot, (17 if on else 8) * kk, (), X, Y, 0, 1.0)


QD = cast(700, 44)
ARM = [-2.75, -1.75, -0.85, 0.80, 1.7, 2.7]


def her_hall(t):
    if t < 53.9:
        u = ss(t, 44.5, 53.9)
        return lerp(-900, -185, u), lerp(1420, 960, u), math.atan2(-460, 715), math.sin(math.pi * beat(t)) * (1 - u**8)
    if t < 60.1:
        return (
            -185.0,
            960.0,
            lerp(math.atan2(-460, 715), -math.pi / 2 + 0.25, ss(t, 54, 55.2))
            + 0.5 * ss(t, 57.2, 58)
            - 0.5 * ss(t, 59.2, 59.9),
            0.0,
        )
    u = (t - 60.1) / 2.25
    u = u * u * (1.6 - 0.6 * u) if u < 1 else 1
    p = [(1 - u) ** 2 * a + 2 * u * (1 - u) * b + u * u * d for a, b, d in ((-185, 0, 0), (960, 880, 540))]
    return (
        p[0],
        p[1],
        math.atan2(2 * (1 - u) * (-80) + 2 * u * (-340), 2 * (1 - u) * 185 + 1e-6),
        math.sin(math.pi * 2 * beat(t)),
    )


Z4 = keyed([(45.2, 0.56), (49.5, 0.70), (54.2, 1.12), (58.2, 1.30), (60.4, 1.35), (62.4, 2.7)], True)
X4 = keyed([(45.2, 0), (50, -20), (54.5, -150), (60.2, -130), (62.4, 0)])
Y4 = keyed([(45.2, 60), (50, 200), (54.5, 860), (60.2, 850), (62.4, 610)])


def hall(t):
    g = beat(t)
    cam = Cam2(X4(t), Y4(t), Z4(t), 0.16 - 0.02 * (t - 45))
    fr = Frame(cam, warp2(tex("plaza", plaza_tex), 1.0, -1700, -1700, cam))
    c = fr.c
    X, Y, k = cam.p(0, 0)
    c.save()
    c.arc(X, Y, (RD - 4) * k, 0, TAU)
    c.clip()
    if abs(Y - H / 2) < H / 2 + RD * k:  # what is going on under the glass
        c.save()
        c.translate(X, Y)
        c.rotate(cam.a)
        c.scale(k, k)
        for i in range(48):
            c.move_to(0, 0)
            c.arc(0, 0, RD, i / 48 * TAU, (i + 1) / 48 * TAU)
            c.close_path()
            c.set_source_rgba(*(hexc("#6a4fa8") if i % 2 else hexc("#4c3a8c")))
            c.fill()
        c.restore()
        st = stepf(g) * 0.13
        for r, n, col, d in ((95, 5, 4, 1), (215, 11, 0, -1), (340, 17, 40, 1), (455, 23, 27, -1)):
            ring(fr, r, n, d * st, col, r, QD, g, tw=d, fl=0.92 + 0.10 * pulse(g), R=58, sh=False)
    c.restore()
    hx, hy, ha, hs = her_hall(t)
    WK = []
    for i in range(330):
        q = who(QD, i)
        A = ARM[i % 6]
        s = (t - (23.0 + (i // 6) * 0.40 + q["sx"] * 0.12)) / 15.5
        if not 0 < s < 1:
            continue
        rad = lambda s: lerp(1500, 505, s**0.85)
        th = lambda s: math.pi / 2 + A * (1 - s) ** 1.25
        w = (q["sy"] - 0.5) * 46
        x, y = (rad(s) + w) * math.cos(th(s)), (rad(s) + w) * math.sin(th(s))
        s2 = min(1.0, s + 0.004)
        x2, y2 = (rad(s2) + w) * math.cos(th(s2)), (rad(s2) + w) * math.sin(th(s2))
        WK.append(
            (
                i,
                x,
                y,
                math.atan2(y2 - y, x2 - x),
                q | dict(col=((i % 6) * 7 + int(q["sz"] * 5)) % 44),
                math.sin(math.pi * g + i * 2.4),
                lambda x, y: (math.atan2(y, x), 60 + 0.055 * math.hypot(x, y)),
            )
        )
    crowd(fr, [w for w in WK if cam.sees(w[1], w[2], 200)], [(hx, hy, 70.0)], 46.0, ("hall", 1359, 1871), hall, t)
    dl = math.atan2(hy - 540, hx)
    star(fr, hx, hy, ha, 31, step=hs, arms="walk", sh=(dl, 120 + 120 * ss(t, 55.5, 58.5) * (1 - ss(t, 60.2, 62))))
    T_ = fr.tops
    fr.tops = []
    dome(fr, t, g)
    houses(fr, PLB)
    fr.tops = T_
    dim = 1 - 0.45 * ss(t, 55.5, 58.5)
    P = [
        (0, 0, 560, (0.62, 0.84, 1.0), 0.72 + 0.10 * pulse(g)),
        (0, 640, 300, GOLD, 0.95),
        (0, 0, 1050, WARM, 0.42 * dim),
        (hx, hy, 110, (0.80, 0.92, 1.0), 0.22),
    ] + [
        (1240 * math.cos(i / 8 * TAU + 0.4), 1240 * math.sin(i / 8 * TAU + 0.4), 300, WARM, 0.55 * dim)
        for i in range(8)
    ]
    return fr.out(lights(cam, (0.48, 0.26, 0.18), P), a1=0.6, a2=0.62)


def frame(n):
    t = n / FPS
    if t < T(64):
        return finish2(street(t), n)
    if t < T(96):
        return finish2(avenue(t), n)
    return finish2(hall(t), n, flash=0.55 * ss(t, 61.7, 62.33), fade=1.0)
