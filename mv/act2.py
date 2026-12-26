"""1:02 - 2:28  she goes in, takes on everybody's colour, and disappears"""

from core import *
from act1b import ring, floor_tex

Q2 = cast(1700, 91)
FT = lambda cam: warp2(tex("floor", floor_tex), 1.2, -1300, -1300, cam, border=cv2.BORDER_REFLECT)
# ================= foyer =================
GP = [(-430, -90, 0), (330, -260, 28), (470, 330, 11)] + [
    (-480, 420, 20),
    (-60, -640, 36),
    (900, -20, 40),
    (-960, -330, 24),
    (-950, 260, 8),
    (20, 760, 32),
    (860, -640, 16),
    (-560, -760, 12),
    (980, 700, 4),
    (-1040, 860, 28),
    (1450, -330, 36),
    (-1500, 0, 0),
    (1480, 330, 20),
]
GR_ = 120.0


def foyer_tex():
    w, h = 4400, 3000
    s, c = canvas(w, h, 1.0)
    c.translate(w / 2, h / 2)
    n = 100
    rr = random.Random(2)
    for i in range(-w // n, w // n):
        for j in range(-h // n, h // n):
            c.rectangle(i * n, j * n, n, n)
            c.set_source_rgba(*shade(hexc("#5a5488") if (i + j) % 2 else hexc("#7a74a8"), rr.uniform(-0.05, 0.05)))
            c.fill()
    for x, y, hu in GP:
        for r, co in (
            (205, hexc("#e8b65a")),
            (195, hexc("#3d3668")),
            (182, shade(COL44[hu], 0.45)),
            (60, hexc("#e8b65a")),
            (52, hexc("#3d3668")),
        ):
            c.arc(x, y, r, 0, TAU)
            c.set_source_rgba(*co)
            c.fill()
        for a in range(12):
            c.save()
            c.translate(x, y)
            c.rotate(a * TAU / 12)
            c.move_to(64, 0)
            c.line_to(120, -11)
            c.line_to(176, 0)
            c.line_to(120, 11)
            c.close_path()
            c.set_source_rgba(*hexc("#e8b65a")[:3], 0.75)
            c.fill()
            c.restore()
    return mottled(to_bgr(s), 0.05, 5)


G_ON = [64.01, 64.72, 65.43] + [81.84 + 0.255 * i for i in range(13)]
ST0 = (0.0, 262.0)
IN = [(70.57, 73.40), (75.28, 78.09), (79.49, 81.84)]
TH = [math.atan2(262 + 90, 430), math.atan2(90 - 0 + 80, -760 + 0), math.atan2(-590, -140)]


def rot_(i, t):
    a, b = IN[i]
    g = beat(min(t, b)) - beat(a)
    return (stepf(g) * TAU / 20 if g > 0 else 0) * (1 if i != 1 else -1)


def slot(i, t):
    a = TH[i] + rot_(i, t)
    return GP[i][0] + GR_ * math.cos(a), GP[i][1] + GR_ * math.sin(a), a + math.pi


def her_foyer(t):
    st = math.sin(math.pi * beat(t))
    w = [(66.95, 70.4), (73.45, 75.25), (78.1, 79.45), (81.9, 84.2)]
    if t < w[0][0]:
        return (
            ST0[0],
            ST0[1] + 40 * (1 - ss(t, 62.3, 63.4)),
            -math.pi / 2
            + 0.7
            * (ss(t, 64.1, 64.35) * -1 + ss(t, 64.8, 65.05) * 1.9 + ss(t, 65.5, 65.8) * 0.7 - ss(t, 66.3, 66.8) * 2.4),
            st * (t < 63.2),
        )
    P = [ST0, slot(0, 99), slot(1, 99), slot(2, 99), (0.0, 0.0)]
    D = [slot(0, 70.5), slot(1, 75.2), slot(2, 79.4), (0.0, 0.0)]
    for i, (a, b) in enumerate(w):
        if a <= t < b:
            u = ss(t, a, b)
            p, d = P[i], D[i]
            return (
                lerp(p[0], d[0], u),
                lerp(p[1], d[1], u),
                math.atan2(d[1] - p[1], d[0] - p[0]),
                st * (1 - abs(2 * u - 1) ** 6),
            )
        if t < a:
            x, y, an = slot(i - 1, t)
            return x, y, an, 0.0
    return 0.0, 0.0, -math.pi / 2 + (t - 84.2) * 5, 0.0


RED_, BLU_, YEL_ = COL44[0], COL44[28], COL44[11]


def dye_foyer(t):
    return [
        (RED_, ss(t, 70.7, 73.0), 0, TAU),
        (BLU_, ss(t, 75.4, 77.7), 0.6, 0.6 + TAU * 0.64),
        (YEL_, ss(t, 79.6, 81.5), 2.2, 2.2 + TAU * 0.32),
    ]


ZF = keyed(
    [
        (62.3, 1.75),
        (64.0, 1.30),
        (66.8, 1.08),
        (70.6, 1.52),
        (74, 1.34),
        (77, 1.46),
        (79.2, 1.34),
        (81.8, 1.18),
        (84.4, 0.52),
        (85.2, 0.50),
    ],
    True,
)
XF = keyed(
    [
        (62.3, 0),
        (64, 0),
        (66.8, -10),
        (70.6, -330),
        (72.8, -340),
        (76, 200),
        (78, 260),
        (80.4, 350),
        (82, 250),
        (84.5, 0),
    ]
)
YF = keyed(
    [
        (62.3, 230),
        (64, 130),
        (66.8, 40),
        (70.6, -20),
        (73, -40),
        (76, -180),
        (78, -120),
        (80.4, 200),
        (82, 160),
        (84.5, 0),
    ]
)


def foyer(t):
    g = beat(t)
    cam = Cam2(XF(t), YF(t), ZF(t), 0.03 * math.sin(t * 0.3) + 0.9 * ss(t, 82, 85.3) ** 2)
    fr = Frame(cam, warp2(tex("foyer", foyer_tex), 1.0, -2200, -1500, cam, border=cv2.BORDER_REFLECT))
    P = []
    hx, hy, ha, hs = her_foyer(t)
    for i, (cx, cy, hu) in enumerate(GP):
        on = ss(t, G_ON[i] - 0.02, G_ON[i] + 0.10) * (1 + 0.6 * math.exp(-6 * max(0, t - G_ON[i])))
        if on <= 0.01:
            continue
        P.append((cx, cy, 215, tuple(np.clip(np.array(COL44[hu][:3][::-1]) * 0.45 + 0.55, 0, 1)), 0.88 * on))
        if i < 3:
            a, b = IN[i]
            op = ss(t, a - 1.3, a - 0.5) * (1 - ss(t, b, b + 0.7))
            act = ss(t, a - 0.2, a + 0.5) * (1 - ss(t, b, b + 0.6))
            ro = rot_(i, t) + TH[i]
        else:
            op = 0
            act = 1.0
            ro = i + stepf(g * 1.0) * TAU / 18 * (1 if i % 2 else -1)
        act = max(act, ss(t, 81.9, 82.6))
        if i < 3:
            ro += ss(t, 81.9, 85.2) * 2.2 * (1 if i != 1 else -1)
        for j in range(9):
            a_ = ro + (j + 0.5 + 0.5 * op) / (9 + op) * TAU
            x, y = cx + GR_ * math.cos(a_), cy + GR_ * math.sin(a_)
            if not cam.sees(x, y, 90):
                continue
            q = who(Q2, i * 9 + j)
            idle = 0.05 * math.sin(g * math.pi + j)
            col = (hu + (j % 3) - 1) % 44
            if j % 3 == 2:
                dancerM(fr, x, y, a_ + math.pi + idle, col, q, 20 + 10 * act)
            else:
                dancerW(
                    fr,
                    x,
                    y,
                    a_ + math.pi + idle + act * stepf(g / 2) * math.pi * (1 if j % 2 else -1),
                    col,
                    q,
                    0.80 + 0.22 * act * (0.6 + 0.4 * pulse(g)),
                    a2=a_ + math.pi + idle,
                    arm=24 + 9 * act,
                    ao=6,
                )
    star(
        fr,
        hx,
        hy,
        ha,
        32 + 4 * ss(t, 83, 85),
        dye=dye_foyer(t),
        step=hs,
        arms="walk" if hs or t < 66.9 else None,
        lift=0.4,
    )
    P.append((hx, hy, 150, (0.80, 0.92, 1.0), 0.80 if t < 81.9 else 0.5))
    am = 0.78 + 0.22 * ss(t, 81.9, 85)
    return fr.out(lights(cam, (0.44 * am, 0.27 * am, 0.24 * am), P), a1=0.6)


# ================= rings =================
RG = [
    (118, 6, 8),
    (232, 12, 11),
    (366, 18, 0),
    (506, 26, 40),
    (630, 60, 20),
    (756, 38, 28),
    (894, 45, 34),
    (1012, 96, 16),
    (1132, 57, 38),
    (1270, 63, 4),
]


def chandelier(fr, t, g, z=470.0, s=1.0):
    c, cam = fr.c, fr.cam
    for r, n, zz, sz in ((150, 16, z, 20), (92, 10, z + 70, 17), (40, 6, z + 130, 15)):
        X, Y, k = cam.p(0, 0, zz)
        c.arc(X, Y, r * k * s, 0, TAU)
        c.set_line_width(9 * k * s)
        c.set_source_rgba(*hexc("#7a4f28"))
        c.stroke_preserve()
        c.set_line_width(5 * k * s)
        c.set_source_rgba(*hexc("#f0c060"))
        c.stroke()
        for i in range(n):
            a = i / n * TAU + t * 0.12 * (1 if n % 3 else -1)
            X, Y, k = cam.p(r * s * math.cos(a), r * s * math.sin(a), zz)
            put(c, sp_dot, sz * 2.2 * k * s * (0.9 + 0.25 * pulse(g + i * 0.5)), (), X, Y, 0, 0.26)
            c.arc(X, Y, sz * 0.42 * k * s, 0, TAU)
            c.set_source_rgba(1, 0.97, 0.84, 1)
            c.fill()
    for i in range(8):
        a = i / 8 * TAU + t * 0.12
        A, B_ = cam.p(150 * s * math.cos(a), 150 * s * math.sin(a), z), cam.p(
            40 * s * math.cos(a), 40 * s * math.sin(a), z + 130
        )
        c.move_to(*A[:2])
        c.line_to(*B_[:2])
        c.set_line_width(4 * A[2] * s)
        c.set_source_rgba(*hexc("#e8b65a"))
        c.stroke()


def rings(fr, t, g, hslot=None, spd=1.0, shift=0, men=True):
    """returns the heroine's place in her ring"""
    per = 8.0
    u = g / per
    sgn = lambda j: 1 if (j + int(u)) % 2 else -1
    place = None
    for j, (r, n, hu) in enumerate(RG):
        base = 0.0
        for b in range(int(g // per) + 1):
            base += min(1.0, (g - b * per) / per) * (1 if (j + b) % 2 else -1) if g >= b * per else 0
        w = base * per
        st = (math.floor(w) + (1 - math.exp(-4 * (w - math.floor(w)))) / (1 - math.exp(-4))) * 0.55 * 62 / r * spd * 2
        br = 20 * math.sin(g * math.pi / 4 - j * 0.7)
        rr = r + br * (j > 0)
        f = g / 2 - j * 0.13
        fl = 0.95 + 0.14 * pulse(f, 3.0)
        col = (hu + shift) % 44
        if men and j in (4, 7):
            for i in range(n):
                a = i / n * TAU + st
                x, y = rr * math.cos(a), rr * math.sin(a)
                if fr.cam.sees(x, y, 140):
                    hz = 0
                else:
                    continue
                for t0 in (12 * 8 / 8.0, 24.0):
                    v = (g - t0) / 4
                    hz = max(hz, 4 * 330 * v * (1 - v)) if 0 < v < 1 else hz
                dancerM(fr, x, y, a + math.pi, col, who(Q2, 300 + j * 60 + i), 33, hz=hz)
        else:
            ring(fr, rr, n, st, col, 300 + j * 70, Q2, g, tw=sgn(j), alt=2, fl=fl, R=min(62, rr * TAU / n / 2 * 1.03))
        if hslot and j == hslot:
            place = (rr, st, n, col)
    return place


AMB = (0.80, 0.50, 0.52)


def ballroom_light(cam, t, g, extra=(), k=1.0):
    P = [(0, 0, 780, (0.66, 0.86, 1.0), (0.62 + 0.10 * pulse(g)) * k)] + [
        (
            900 * math.cos(i * TAU / 5 + t * 0.35),
            900 * math.sin(i * TAU / 5 + t * 0.35),
            330,
            tuple(np.array(COL44[(i * 9) % 44][:3][::-1]) * 0.6 + 0.4),
            0.38 * k,
        )
        for i in range(5)
    ]
    return lights(cam, tuple(a * (0.75 + 0.25 * k) for a in AMB), P + list(extra))


ZR = keyed([(85.0, 3.0), (85.75, 1.55), (87.3, 0.86), (92.5, 0.74), (96.5, 0.90), (100.2, 1.15)], True)


def partA(t):
    g = (t - T(181)) / BP
    hj = 1 + min(3, int(g // 8))
    r, n, hu = RG[hj]
    u = ss(t, 85.11, 86.6)
    hc = COL44[hu]

    class Q0:
        cam = type("c", (), dict(sees=staticmethod(lambda *a: False)))

    pl = rings(Q0, t, g, hj)
    a = pl[1] + 0.0
    x, y = pl[0] * math.cos(a), pl[0] * math.sin(a)
    cam = Cam2(x * (1 - u), y * (1 - u), ZR(t), 0.35 - 0.055 * (t - 85) - 0.5 * (1 - out((t - 85.1) / 1.2, 4)))
    fr = Frame(cam, FT(cam))
    rings(fr, t, g)
    f = (g / 8) % 1
    star(
        fr,
        x,
        y,
        a + math.pi,
        62 * min(1, pl[0] * TAU / pl[2] / 62 / 2 * 1.0),
        dye=[(COL44[RG[max(1, hj - 1)][2]] if hj > 1 else YEL_, 1.0, 0, TAU), (hc, ss(f, 0, 0.16), 0, TAU)],
        B=34,
        lift=0.5,
    )
    P = [(x, y, 105, (0.86, 0.95, 1.0), 0.42)]
    fr.flush()
    chandelier(fr, t, g)
    return fr.out(ballroom_light(cam, t, g, P), a1=0.62), 0.30 * math.exp(-9 * (t - 85.11))


# ================= kaleidoscope =================
_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
RHO = np.hypot(_xx - W / 2, _yy - H / 2)
PHI = np.arctan2(_yy - H / 2, _xx - W / 2)


def fold(img, N, rot, src=(170.0, H / 2), sc=1.0):
    w = math.pi / N
    p = np.abs(np.mod(PHI + rot, 2 * w) - w) - w / 2
    r = RHO * sc
    return cv2.remap(
        img, src[0] + r * np.cos(p), src[1] + r * np.sin(p), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT
    )


KN = [6, 6, 8, 8, 12, 12, 5, 10]


def partB(t):
    g = (t - T(213)) / BP
    bar = int(g // 4)
    fb = g / 4 - bar
    N = KN[min(7, bar)]
    pun = math.exp(-5 * fb * 4 * BP)
    wx = [(300, 60), (520, -200), (150, -420), (700, 260), (360, 500), (900, 80), (60, 300), (560, -560)][min(7, bar)]
    an = bar * 1.1 + 0.22 * (g / 4)
    cam = Cam2(wx[0] + 45 * g / 4, wx[1] + 30 * math.sin(g * 0.4), 1.42 + 0.12 * pun + 0.05 * fb, an)
    fr = Frame(cam, FT(cam))
    rings(fr, t, g + 32, spd=1.15, shift=(bar * 6) % 44, men=bar % 2 == 0)
    img = fold(
        fr.out(ballroom_light(cam, t, g, k=1.05) + 0.05, a1=0.62),
        N,
        0.10 * g * (1 if bar % 2 else -1) * 0.5 + bar * 0.3,
        sc=1 - 0.10 * pun,
    )
    c0 = Cam2(0, 0, 1.55 + 0.10 * pun, 0.0)
    top = Frame(c0, img * 255.0)
    co = COL44[(bar * 7 + int(g) % 4 * 11) % 44]
    star(
        top,
        0,
        0,
        -math.pi / 2 + stepf(g / 2) * math.pi,
        60 + 8 * pulse(g),
        dye=[(co, 1.0, 0, TAU)],
        B=40,
        lift=0.6,
        tilt=0.0,
    )
    return top.out(np.ones((1, 1, 3), np.float32) * 1.0, a1=0.55), 0.16 * pun


# ================= a crowd used as pixels =================
SP = 66.0
NX, NY = 25, 14
HC = (-3, 2)


def pat(m, i, j):
    r = math.hypot(i, j)
    R, O, Y, T_, B, V, M, K = 0, 6, 11, 21, 28, 32, 36, 41
    if m < 0:
        return None
    m = min(m, 15)
    if m == 0:
        return R
    if m == 1:
        return R if (i // 2) % 2 else Y
    if m == 2:
        return B if (j // 2) % 2 else T_
    if m == 3:
        return M if ((i + j) // 3) % 2 else O
    if m == 4:
        return V if ((i // 2) + (j // 2)) % 2 else K
    if m == 5:
        return (R, Y, B)[(abs(i) + abs(j)) // 3 % 3]
    if m in (6, 7):
        s = 1 if m == 6 else -1
        q = i * s
        head = 0 <= q <= 9 and abs(j) <= 9 - q
        tail = -11 <= q < 0 and abs(j) <= 3
        return Y if head or tail else B
    if m in (8, 9, 10):
        if m == 9:
            return V if abs(j - 1.4 * math.cos(i / 13 * 1.5) * 1.0) > 1.2 else K  # it blinks
        lid = 7.6 * (1 - (i / 16) ** 2) if abs(i) < 16 else -1
        if abs(j) > lid:
            return V
        return B if 2.2 < r < 5.3 else (R if r <= 2.2 else Y)
    if m == 11:
        return (
            Y
            if ((i + 4.5) / 4.6) ** 2 + ((j - 6) / 3.2) ** 2 < 1
            or (-2 <= i <= 0 and -10 <= j <= 6)
            or (0 <= i <= 8 and abs(j - (-8.4 + i * 0.62)) <= 2.1 - 0.10 * i)
            else M
        )  # an eighth note
    if m == 12:
        a = math.atan2(j, i) + TAU / 4
        q = abs((a / TAU * 5) % 1 - 0.5) * 2
        return Y if r < 4.2 + 7 * q**1.6 else B
    if m == 13:
        x, y = i / 9.0, -(j - 1) / 7.6
        return R if (x * x + y * y - 1) ** 3 - x * x * y**3 < 0 else K
    return (O, 9, Y)[int(r // 2.6) % 3] if m == 14 else 10


ZG = keyed([(115.0, 3.6), (117.0, 2.6), (120.5, 1.25), (124.5, 0.92), (130.2, 0.70)], True)
GX = keyed([(115, HC[0] * SP), (117, HC[0] * SP), (122, 0), (131, 0)])
GY = keyed([(115, HC[1] * SP), (117, HC[1] * SP), (122, 0), (131, 0)])


def partC(t):
    g = (t - T(245)) / BP
    m = int(g // 2)
    cam = Cam2(GX(t), GY(t), ZG(t), 0.14 * math.sin((t - 115) * 0.35))
    fr = Frame(cam, FT(cam))
    hP = None
    for j in range(-NY, NY + 1):
        for i in range(-NX, NX + 1):
            x, y = i * SP, j * SP
            if not cam.sees(x, y, 60):
                continue
            her = (i, j) == HC
            late = (2.0 if m < 5 else 1.0 if m < 9 else 0.45 if m < 12 else 0) if her else 0
            u = (g - late - math.hypot(i, j) * 0.022) / 2
            k = math.floor(u)
            f = (u - k) * 2
            tw = ss(f, 0, 0.8)
            b_, a_ = pat(k - 1, i, j), pat(k, i, j)
            ci = a_ if f > 0.4 else b_
            sc = 1 - 0.42 * math.sin(math.pi * min(1, f / 0.8))
            ro = (k + tw) * math.pi * (1 if (i + j) % 2 else -1)
            q = who(Q2, (i * 31 + j * 57) % 1700)
            if her:
                hP = (x, y, ci, sc, ro)
                continue
            dancerW(
                fr,
                x,
                y,
                ro,
                0 if ci is None else ci,
                q,
                sc * (0.97 + 0.05 * pulse(g)),
                R=35.5,
                arm=30,
                tw=1 if (i + j) % 2 else -1,
                trimvar=0,
                a2=ro,
            )
    x, y, ci, sc, ro = hP
    star(fr, x, y, ro, 34 * sc, dye=[] if ci is None else [(COL44[ci], 1.0, 0, TAU)], B=33, lift=0.35)
    P = [(x, y, 90, (0.86, 0.95, 1.0), 0.40 * (1 - ss(t, 121, 127)))]
    return (
        fr.out(
            lights(cam, (0.74, 0.60, 0.62), [(0, 0, 1100, (0.60, 0.78, 0.95), 0.38 + 0.08 * pulse(g))] + P), a1=0.62
        ),
        0.0,
    )


# ================= gold, and then nobody =================
class Confetti:
    def __init__(s, n, R, t0, spread, seed, vz=(500, 1500)):
        r = np.random.default_rng(seed)
        s.r = np.sqrt(r.uniform(0, 1, n)) * R
        s.a = r.uniform(0, TAU, n)
        s.t = t0 + r.uniform(0, spread, n)
        s.vz = r.uniform(*vz, n)
        s.s = r.uniform(6.5, 13, n)
        s.f = r.uniform(4, 11, n)
        s.p = r.uniform(0, TAU, n)
        s.w = r.uniform(0.45, 1, n)
        s.h = r.integers(0, 12, n)
        s.vt = r.uniform(120, 230, n)

    def draw(s, c, cam, t, white=0.0, slow=None, wind=0.0):
        tau = t - s.t
        ok = tau > 0
        tau = np.where(ok, tau, 0)
        d = 1.7
        z = 60 + (s.vz + s.vt) / d * (1 - np.exp(-d * tau)) - s.vt * tau
        land = z < 2
        th = np.minimum(tau, (60 + (s.vz + s.vt) / d) / s.vt)
        z = np.maximum(z, 2.0)
        x = s.r * np.cos(s.a) + 18 * np.sin(th * 2.4 + s.p)
        y = s.r * np.sin(s.a) + 18 * np.cos(th * 2.1 + s.p)
        X, Y, K = cam.p(x, y, z)
        sz = s.s * K
        fl = np.where(land, 0.8, np.maximum(0.14, np.abs(np.cos(th * s.f + s.p))))
        an = th * s.f * 0.4 + s.p
        vis = ok & (z < cam.H * 0.88) & (X > -40) & (X < W + 40) & (Y > -40) & (Y < H + 40) & (sz < 90)
        for h_ in range(12):
            for lo, hi_, al in ((0, 24, 0.96), (24, 95, 0.5)):
                m = vis & (s.h == h_) & (sz >= lo) & (sz < hi_)
                if not m.any():
                    continue
                u = sz[m] * 0.5
                v = u * fl[m] * s.w[m] * 1.3
                ca, sa = np.cos(an[m]), np.sin(an[m])
                xs, ys = X[m], Y[m]
                for i in range(len(xs)):
                    ax, ay, bx, by = ca[i] * u[i], sa[i] * u[i], -sa[i] * v[i], ca[i] * v[i]
                    c.move_to(xs[i] + ax + bx, ys[i] + ay + by)
                    c.line_to(xs[i] - ax + bx, ys[i] - ay + by)
                    c.line_to(xs[i] - ax - bx, ys[i] - ay - by)
                    c.line_to(xs[i] + ax - bx, ys[i] + ay - by)
                    c.close_path()
                col = CREAM if h_ == 11 else shade(SPEC[h_], -0.12)
                c.set_source_rgba(*mix(col, (0.96, 0.97, 1, 1), white)[:3], al)
                c.fill()


CF = Confetti(3000, 1500, T(277), 0.9, 5)
CF2 = Confetti(1500, 1100, T(293), 0.3, 6, (900, 2100))
CF3 = Confetti(620, 900, 139.0, 2.2, 7, (1300, 2300))
CF3.vt *= 0.55
NG = 2500
_k = np.arange(1, NG + 1)
GRr = 36 * np.sqrt(_k + 3.2)
GRa = _k * math.pi * (3 - math.sqrt(5))
PATCH = [
    (COL44[0], 0, 0.95),
    (COL44[28], 0.95, 2.15),
    (COL44[11], 2.15, 3.05),
    (COL44[20], 3.05, 4.1),
    (COL44[40], 4.1, 5.15),
    (COL44[33], 5.15, TAU),
]
ZD = keyed([(130.0, 0.84), (133.5, 0.60), (138.5, 0.66), (141.0, 0.74), (146.5, 1.75), (148.1, 1.95)], True)
HP = (118.0, -64.0)


def partD(t):
    g = (t - T(277)) / BP
    lv = max(0.0, t - 139.42)
    foc = ss(t, 139.8, 145.5)
    cam = Cam2(
        HP[0] * foc,
        HP[1] * foc,
        ZD(t),
        -0.10 * (t - 130) * (1 - 0.0 * foc) if t < 139.4 else -0.94 - 0.012 * (t - 139.4),
    )
    fr = Frame(cam, FT(cam))
    st = stepf(min(g, 20))
    for n in range(NG):
        r = GRr[n]
        a = GRa[n] + st * 0.030 * (700 / (r + 260))
        q = who(Q2, n % 1700)
        if lv > 0:
            dl = 0.15 + q["sx"] * 0.9
            m = max(0, lv - dl)
            r = r + 230 * m + 190 * m * m
        x, y = r * math.cos(a), r * math.sin(a)
        if math.hypot(x - HP[0], y - HP[1]) < 62 or not cam.sees(x, y, 70):
            continue
        f = g / 2 - r / 900
        b = pulse(f, 3.0)
        hu = 9 + int(3 * q["sy"])
        if lv > 0 and m > 0:
            walker(fr, x, y, a, q | dict(col=hu, fem=n % 4 != 0, grey=q["grey"]), math.sin(t * 9 + n), R=30)
        elif n % 4 == 0:
            umbrella(fr, x, y, q["sx"] * TAU + st * 0.4, hu, 0.94 + 0.06 * b)
        else:
            dancerW(
                fr,
                x,
                y,
                stepf(f) * math.pi * (1 if n % 2 else -1),
                hu,
                q,
                0.90 + 0.14 * b,
                arm=30,
                tw=1 if n % 2 else -1,
                trimvar=n % 2,
            )
    gold = 1 - ss(t, 139.6, 142.0)
    D = [(co, 1.0, a0, a1) for co, a0, a1 in PATCH] + ([(COL44[10], gold, 0, TAU)] if gold > 0.01 else [])
    star(
        fr,
        *HP,
        -math.pi / 2 + stepf(min(g, 20) / 2) * math.pi + 0.25 * ss(t, 141, 144),
        36,
        dye=D,
        B=33,
        lift=0.35 * (1 - ss(t, 139.6, 141))
    )
    fr.flush()
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    wh = ss(t, 143.8, 147.2)
    for F_ in (CF, CF2, CF3):
        F_.draw(c, cam, t, white=wh)
    air = np.ndarray((H, W, 4), np.uint8, s.get_data()).copy()
    dk = ss(t, 139.4, 143.5)
    nt = ss(t, 143.5, 147.3)
    k = 1 - dk
    amb = np.array([0.66, 0.56, 0.60]) * k + np.array([0.44, 0.27, 0.22]) * (1 - k)
    amb = amb * (1 - 0.55 * nt)
    L = lights(
        cam,
        tuple(amb),
        [
            (0, 0, 1000, (0.40, 0.74, 1.0), (0.60 + 0.10 * pulse(g)) * k),
            (*HP, 210 - 60 * nt, (0.74, 0.88, 1.0), 0.80 * dk * (1 - 0.72 * nt)),
        ],
    )
    return fr.out(L, a1=0.6, air=air), 0.28 * math.exp(-9 * (t - T(277)))


def frame(n):
    t = n / FPS
    if t < T(181):
        im = foyer(t)
        return finish2(im, n, flash=0.55 * math.exp(-9 * (t - 62.33)))
    if t > 146.35:  # the paper is still falling when the floor turns to snow
        import act3

        im, f = partD(t)
        a = ss(t, 146.4, 147.95)
        return finish2(im * (1 - a) + act3.scene(t) * a, n)
    im, f = partA(t) if t < T(213) else partB(t) if t < T(245) else partC(t) if t < T(277) else partD(t)
    return finish2(im, n, flash=f, fade=1)
