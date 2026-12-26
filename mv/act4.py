"""3:40 - 4:19  the hit, the city, everybody looks up, the empty angel"""

from core import *
from core import _L
from act3 import Mask, dents, foot, angel_mask  # act3 also starts the square earlier than the engine does
import act1a, act1b

_z1, _r1 = S.zoom, S.roll
ZX = keyed(
    [(233.6, _z1(233.6)), (234.6, _z1(234.6)), (236.6, 0.33), (239.0, 0.175), (241.1, 0.118), (241.6, 0.115)], True
)
S.zoom = lambda t: _z1(t) if t < 234 else ZX(t)
# ---------- a city of squares ----------
SPC = 4350.0
CEN = [(x * SPC + (SPC / 2 if j % 2 else 0), j * SPC * 0.866) for j in range(-3, 4) for x in range(-4, 5)]
CEN = sorted([p for p in CEN if 10 < math.hypot(*p) < 11600], key=lambda p: math.hypot(p[0], p[1] * 1.02) + 0.2 * p[0])
TB = {i: HIT + P * (18.5 + min(i, 6) * 0.80 + max(0, i - 6) * 0.42) for i in range(len(CEN))}
MW, MH, MR = 25000.0, 25000.0, 0.17


def macro():
    s, c = canvas(MW, MH, MR)
    c.translate(MW / 2, MH / 2)
    c.set_source_rgba(*hexc("#7380b2"))
    c.paint()
    rr = random.Random(5)
    for k, (px, py) in enumerate(CEN):
        c.save()
        c.rectangle(-MW / 2, -MH / 2, MW, MH)
        for qx, qy in CEN + [(0.0, 0.0)]:
            if (qx, qy) == (px, py) or math.hypot(qx - px, qy - py) > SPC * 1.6:
                continue
            c.clip()
            mx, my = (px + qx) / 2, (py + qy) / 2
            a = math.atan2(py - qy, px - qx)
            c.save()
            c.translate(mx, my)
            c.rotate(a)
            c.rectangle(40, -9000, 16000, 18000)
            c.restore()
        c.clip()
        c.translate(px, py)
        c.rotate(k * 1.3)
        c.arc(0, 0, S.PLAZA + 20, 0, TAU)
        c.set_source_rgba(*hexc("#c4cce6"))
        c.fill()
        for b in S.CITY:
            q = b["q"]
            col = BRICK[b["col"]]
            ct = q.mean(0)
            c.move_to(*q[0])
            [c.line_to(*p) for p in q[1:]]
            c.close_path()
            c.set_source_rgba(*shade(col, 0.35))
            c.fill()
            w = [((p - ct) * 0.94 + ct * (1.012)) for p in q]
            c.move_to(*w[0])
            [c.line_to(*p) for p in w[1:]]
            c.close_path()
            c.set_source_rgba(*mix(hexc("#a9b3d6"), hexc("#c9d0ea"), rr.random()))
            c.fill()
            for _ in range(5):
                u = q[0] + (q[1] - q[0]) * rr.uniform(0.05, 0.95)
                c.rectangle(u[0] - 9, u[1] - 9, 18, 18)
                c.set_source_rgba(1, 0.82, 0.48, 1)
                c.fill()
        c.restore()
    return mottled(to_bgr(s), 0.05, 5)


def wheel():
    """a lit square, taken from the film itself"""
    z, r = S.zoom, S.roll
    S.zoom, S.roll = (lambda t: 0.415), (lambda t: 0.0)
    im = S.raw(232.2)
    S.zoom, S.roll = z, r
    im = (np.clip(im, 0, 1.25) * 200).astype(np.uint8)
    n = 1840
    k = 0.415
    out_ = np.zeros((n, n, 4), np.uint8)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    X, Y = (xx - n / 2) / k, (yy - n / 2) / k
    a3 = S.ST_A[3]
    hs = cv2.cvtColor(im, cv2.COLOR_BGR2HSV_FULL)
    for i in range(S.NST):  # one whole street is in frame: turn it, and its hue, into seven
        d = S.ST_A[i] - a3
        ca, sa = math.cos(-d), math.sin(-d)
        h = hs.copy()
        src = np.array(shade(spec(a3), 0)[:3][::-1])[None, None] * 255
        dst = np.array(shade(spec(S.ST_A[i]), 0)[:3][::-1])[None, None] * 255
        f = lambda c_: int(cv2.cvtColor(c_.astype(np.uint8), cv2.COLOR_BGR2HSV_FULL)[0, 0, 0])
        h[..., 0] = h[..., 0] + np.uint8((f(dst) - f(src)) % 256)
        st = cv2.cvtColor(h, cv2.COLOR_HSV2BGR_FULL)
        w = cv2.remap(st, (X * ca - Y * sa) * k + W / 2, (X * sa + Y * ca) * k + H / 2, cv2.INTER_LINEAR)
        along_, acr = X * math.cos(S.ST_A[i]) + Y * math.sin(S.ST_A[i]), -X * math.sin(S.ST_A[i]) + Y * math.cos(
            S.ST_A[i]
        )
        m = nss(-np.abs(acr), -128, -108) * (along_ > 1150) * nss(-along_, -2130, -1500)
        out_[..., :3] = np.where((m > 0.004)[..., None], w, out_[..., :3])
        out_[..., 3] = np.maximum(out_[..., 3], (m * 255).astype(np.uint8))
    q = im[:, (W - H) // 2 : (W + H) // 2]
    o = (n - H) // 2
    r = np.hypot(X, Y)
    m = nss(-r, -1225, -1165)
    c_ = np.zeros((n, n, 3), np.uint8)
    c_[o : o + H, o : o + H] = q
    out_[..., :3] = (c_ * m[..., None] + out_[..., :3] * (1 - m[..., None])).astype(np.uint8)
    out_[..., 3] = np.maximum(out_[..., 3], (m * 255).astype(np.uint8))
    return out_


def ground4(cam, t):
    g = S.warp(S.G, S.TR, cam, False)
    if cam.Z > 0.43:
        return g
    c2 = Cam2(0, 0, cam.Z, cam.a)
    m = warp2(tex("macro", macro), MR, -MW / 2, -MH / 2, c2).astype(np.float32)
    x, y = grid8(c2)
    r = cv2.resize(np.hypot(x, y), (W, H), interpolation=cv2.INTER_LINEAR)
    a = nss(r, 2560, 2760)[..., None]
    return g * (1 - a) + m * a


def squares(im, t):
    """the other squares catch it, one to a beat"""
    cam = S.Cam(t)
    if cam.Z > 0.43:
        return im
    c2 = Cam2(0, 0, cam.Z, cam.a)
    wh = tex("wheel", wheel)
    n = wh.shape[0]
    res = 0.415
    im = im.copy()
    for i, (px, py) in enumerate(CEN):
        u = t - TB[i]
        if u <= 0 or not c2.sees(px, py, 2300):
            continue
        X, Y, k = c2.p(px, py)
        rot = 0.05 * (t - 227) * (1 if i % 2 else -1) + i * 1.1 + cam.a
        s = cam.Z / res
        co, si = math.cos(rot) * s, math.sin(rot) * s
        M = np.array([[co, -si, X - (co - si) * n / 2], [si, co, Y - (si + co) * n / 2]], np.float32)
        x0, x1, y0, y1 = [
            int(cl(v, 0, l)) for v, l in ((X - 2210 * k, W), (X + 2210 * k, W), (Y - 2210 * k, H), (Y + 2210 * k, H))
        ]
        if x1 - x0 < 4 or y1 - y0 < 4:
            continue
        M[:, 2] -= (x0, y0)
        src = wh if s > 0.55 else S_half(wh)
        M2 = M.copy()
        M2[:, :2] *= 1 if s > 0.55 else 2
        w = cv2.warpAffine(src, M2, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR).astype(np.float32)
        wa = w[..., 3] / 255
        w = w[..., :3] / 200
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        r = np.hypot(xx - X, yy - Y) / k
        wr = 60 + 2700 * out(u / 2.6, 2.6)
        a = nss(wr - r, 0, 130) * wa
        fr_ = np.exp(-(((r - wr) / 90) ** 2)) * 0.55 * (1 - ss(u, 0.5, 1.1))
        gl = np.exp(-np.maximum(0, r - 1150) / 420) * 0.22 * ss(u, 0.3, 1.2) * (r > 1150)
        p = im[y0:y1, x0:x1]
        im[y0:y1, x0:x1] = (
            p * (1 - a[..., None]) + w * a[..., None] + (fr_ + gl)[..., None] * np.array([0.8, 0.93, 1.0], np.float32)
        )
    return im


def S_half(w):
    if "wh2" not in _L:
        _L["wh2"] = cv2.resize(w, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA)
    return _L["wh2"]


def core_shot(n):
    t = n / FPS
    f = abs(math.log(S.zoom(t + 1 / 60) / S.zoom(t - 1 / 60))) if S.STOP < t < 229 else 0
    m = 1 if f < 0.03 else min(18, 3 + int(f * 46))
    acc = 0
    for i in range(m):
        tt = t + ((i + 0.5) / m - 0.5) * 0.5 / FPS if m > 1 else t
        acc = acc + S.raw(tt, None if tt < 234 else ground4)
    im = acc / m
    im = squares(im, t) if t > 234 else im
    return finish2(im, n, flash=0.26 * math.exp(-(t - HIT) * 14) if t >= HIT else 0)


# ---------- everyone, everywhere ----------
G4 = lambda t: groove(t)
SNOWT = lambda name, fn: (
    lambda img: np.clip(img.astype(np.float32) * 0.42 + np.array([246, 234, 228], np.float32) * 0.58, 0, 255).astype(
        np.uint8
    )
)(cached(name, fn))
Q4 = cast(900, 404)
CONF = [act_c for act_c in ()]
from act2 import Confetti


def confet(fr_or_cam, t, F_):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    F_.draw(cairo.Context(s), fr_or_cam, t)
    return np.ndarray((H, W, 4), np.uint8, s.get_data()).copy()


def dstreet(t):
    g = G4(t)
    u = (t - 241.42) / 2.45
    cam = Cam2(lerp(-520, 260, u), 30, lerp(1.12, 0.90, u), -0.14 + 0.05 * u)
    k = "street_snow"
    if k not in _L:
        _L[k] = SNOWT("street", act1b.street_tex)
    fr = Frame(cam, warp2(_L[k], act1b.SR, -act1b.SX, -act1b.SY, cam))
    st = stepf(g)
    for i in range(-20, 21):
        for j in range(-6, 7):
            x = i * 88 + (44 if j % 2 else 0) + 26 * math.sin(math.pi * st * 0.5 + j) * 1.0
            y = j * 76
            if abs(y) > 470 or not cam.sees(x, y, 90):
                continue
            n = (i * 13 + j * 41) % 900
            q = who(Q4, n)
            hu = int((i * 1.6 + j * 1.1 + g * 1.2) % 44)
            f = g / 2 - i * 0.05
            w = i + j
            if w % 5 == 0:
                umbrella(fr, x, y, st * 0.5 * (1 if j % 2 else -1) + n, hu, 0.94 + 0.08 * pulse(f))
            elif w % 5 == 3:
                dancerM(
                    fr,
                    x,
                    y,
                    0.5 * math.sin(math.pi * st) + math.pi / 2,
                    hu,
                    q,
                    31,
                    hz=max(0, 240 * math.sin(math.pi * (g % 4) / 2.0)) if (g % 4) < 2 else 0,
                )
            else:
                dancerW(
                    fr,
                    x,
                    y,
                    stepf(f) * math.pi * (1 if j % 2 else -1),
                    hu,
                    q,
                    0.92 + 0.14 * pulse(f),
                    arm=30,
                    tw=1 if j % 2 else -1,
                )
    fr.flush()
    act1b.houses(fr, act1b.SB, 0.9, True)
    act1b.lampheads(fr, act1b.LAMPS)
    return fr.out(
        lights(cam, (0.66, 0.50, 0.46), [(x, y * 0.9, 330, WARM, 0.60) for x, y in act1b.LAMPS]),
        a1=0.6,
        air=confet(cam, t, CO1),
    )


CO1 = Confetti(1500, 1500, 240.6, 1.6, 61)
CO2 = Confetti(1700, 1700, 244.6, 1.3, 62, (900, 1900))
CO3 = Confetti(1500, 620, 253.55, 0.25, 63, (700, 1700))


def dplan(t):
    g = G4(t)
    u = (t - 243.87) / 1.78
    z = lerp(0.84, 0.70, u)
    cam = Cam2(act1a.PW / 2, act1a.PH / 2, z, 0.06 - 0.10 * u)
    fr = Frame(cam, warp2(tex("plan", act1a.plan), act1a.RES, -act1a.PAD, -act1a.PAD, cam))
    st = stepf(g)
    for r in range(4):
        for q in range(7):
            x0, y0, x1, y1 = act1a.room(q, r)
            hu = act1a.HUES[r][q]
            hu = 38 if hu is None else hu
            cx, cy = x0 + 180, (y0 + y1) / 2 + (16 if r in (0, 2) else -16)
            n = 3 + (q + r) % 3
            for i in range(n):
                a = i / n * TAU + st * 0.5 * (1 if (q + r) % 2 else -1)
                w = who(Q4, (q * 31 + r * 77 + i * 9) % 900)
                x, y = cx + 62 * math.cos(a), cy + 56 * math.sin(a)
                (
                    dancerM(fr, x, y, a + math.pi, hu + i * 3, w, 27)
                    if i == 2
                    else dancerW(
                        fr, x, y, a + math.pi, hu + i * 4, w, 0.86 + 0.12 * pulse(g), arm=29, tw=1 if i % 2 else -1
                    )
                )
    for r in (0, 2):
        y = act1a.cor_y(r)
        for i in range(-24, 64):
            x = i * 62 + st * 62 * (1 if r else -1) * 0.5 - 60
            w = who(Q4, (i * 17 + r * 5) % 900)
            (
                dancerW(
                    fr,
                    x,
                    y + 13 * math.sin(math.pi * st + i * math.pi),
                    (0 if r else math.pi) + 0.3 * math.sin(math.pi * st + i),
                    i * 5 + int(g) * 2,
                    w,
                    0.86,
                    arm=27,
                )
                if 0 < x < act1a.PW
                else None
            )
    fr.flush()
    act1a.walls(fr)
    [
        box(fr, rect(x0, -60, x1, act1a.PH + 60), 82, hexc("#39406e"), hexc("#cdd5ec"))
        for x0, x1 in ((-690, -7), (act1a.PW + 7, act1a.PW + 690))
    ]
    return fr.out(act1a.light_a(cam, 1e3, True) * 1.05, a1=0.5)


class Up:  # the same lens, looking at something h higher
    def __init__(s, cam, h):
        s.cam, s.h = cam, h
        s.Z, s.a, s.H, s.c, s.s, s.x, s.y = cam.Z, cam.a, cam.H, cam.c, cam.s, cam.x, cam.y

    def p(s, x, y, z=0.0):
        return s.cam.p(x, y, z + s.h)

    def sees(s, x, y, m=60.0):
        X, Y, _ = s.p(x, y)
        return -m * s.Z < X < W + m * s.Z and -m * s.Z < Y < H + m * s.Z


def droofs(t):
    g = G4(t)
    u = (t - 245.65) / 1.42
    cam = Cam2(1500 + 420 * u, 0, lerp(0.66, 0.56, u), 0.05 + 0.08 * u)
    k = "ave_snow"
    if k not in _L:
        _L[k] = SNOWT("ave", act1b.ave_tex)
    k0 = math.floor((cam.x - 1900) / act1b.MOD) - 1
    fr = Frame(cam, warp2(_L[k], 1.3, k0 * act1b.MOD, -1200, cam))
    st = stepf(g)
    for i in range(-30, 70):
        for j in range(-4, 5):
            x, y = i * 72 + (36 if j % 2 else 0) + st * 36 * (1 if j % 2 else -1), j * 70
            if cam.sees(x, y, 60):
                n = (i * 7 + j * 53) % 900
                hu = int(i * 1.1 + j * 2 + g) % 44
                (
                    umbrella(fr, x, y, st * 0.4 + n, hu, 0.95)
                    if (i + j) % 4 == 0
                    else dancerW(
                        fr,
                        x,
                        y,
                        stepf(g / 2) * math.pi + n,
                        hu,
                        who(Q4, n),
                        0.92 + 0.12 * pulse(g / 2 - i * 0.05),
                        arm=30,
                    )
                )
    fr.flush()
    LB = [b for b in act1b.AB if abs(b[0][:, 0].mean() - cam.x) < 1150 / cam.Z + 420]
    act1b.houses(fr, LB, 0.9, True)
    sc = fr.sc
    dummy = cairo.Context(cairo.ImageSurface(cairo.FORMAT_A8, 8, 8))
    for q, h, ci, seed in LB:
        fr.cam = Up(cam, h)
        fr.sc = dummy
        x0, y0 = q[0]
        x1, y1 = q[2]
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        n = 7
        if not fr.cam.sees(cx, cy, 300):
            continue
        for i in range(n + 1):
            a = i / n * TAU + st * 0.45 * (1 if seed % 2 else -1)
            r = 92 if i < n else 0
            x, y = cx + r * math.cos(a), cy + r * 1.12 * math.sin(a)
            X, Y, k_ = fr.cam.p(x + 7, y + 10)
            put(fr.c, sp_soft, 33 * k_, (), X, Y, 0, 0.35)
            w = who(Q4, (seed + i * 13) % 900)
            hu = (seed + i * 2) % 44
            if i % 3 == 2:
                umbrella(fr, x, y, a, hu)
            else:
                dancerW(fr, x, y, a + math.pi, hu, w, 0.92 + 0.12 * pulse(g), arm=31, sh=False)
        fr.flush()
    fr.cam = cam
    fr.sc = sc
    LM = [(m * act1b.MOD / 2 + 300, sg * 290) for m in range(-4, 16) for sg in (-1, 1) if abs(m * 590 - cam.x) < 2600]
    return fr.out(
        lights(cam, (0.72, 0.56, 0.52), [(x, y, 420, WARM, 0.42) for x, y in LM]), a1=0.6, air=confet(cam, t, CO2)
    )


# ---------- the last chord ----------
RR = [(118 + 84 * j, int(TAU * (118 + 84 * j) / 87)) for j in range(15)]
Z5 = keyed([(247.0, 0.86), (249.0, 0.96), (251.5, 1.50), (253.35, 2.95), (253.7, 3.05), (255.2, 2.72)], True)


def person_up(fr, x, y, hu, q, fem, tilt, face_dir, g, ph, hz):
    """a dancer who may tip the head right back"""
    c, cam = fr.c, fr.cam
    a = face_dir + cam.a
    if fem:
        dancerW(
            fr,
            x,
            y,
            face_dir,
            hu,
            q,
            0.95 + 0.12 * pulse(g / 2 - ph),
            R=39,
            arm=36,
            tw=1 if q["sx"] > 0.5 else -1,
            a2=face_dir,
            head=tilt < 0.3,
        )
    else:
        dancerM(fr, x, y, face_dir, hu, q, 34, hat=True, hz=hz, head=tilt < 0.3)
    if tilt <= 0.01:
        return
    X, Y, k = cam.p(x, y, 86.0)
    hr = 11.6 * k
    c.save()
    c.translate(X, Y)
    c.rotate(a - math.pi / 2)
    c.translate(0, -5.5 * tilt * k)
    c.scale(hr, hr)
    sv = (S.SK_H, S.HAIR_H, S.RED, S.TAIL, S.MALE)
    S.SK_H, S.HAIR_H, S.RED, S.TAIL, S.MALE = (
        SKIN[int(q["skin"])],
        HAIR[int(q["hair"])],
        COL44[(hu + 20) % 44],
        fem and q["sty"] == 1,
        not fem,
    )
    S.face(c, tilt, 1.0 if q["sz"] > 0.06 else 0.0, 0.7 + 0.3 * q["sy"], 0.0)
    S.SK_H, S.HAIR_H, S.RED, S.TAIL, S.MALE = sv
    c.restore()


def chord(t):
    load()
    g = G4(t)
    Z = Z5(t) * SCALE
    a = -0.9 * (1 - out((t - 247.0) / 6.4, 2.2))
    cam = Cam2(0, 0, Z, a)
    c1 = type("C", (), dict(Z=Z, c=cam.c, s=cam.s, oy=0.0))
    gr = S.warp(S.G, S.TR, c1, False).astype(np.float32)
    ti = cv2.resize(S.warp(S.TI, 1024 / (2 * 2650.0), c1, True), (W, H), interpolation=cv2.INTER_LINEAR).astype(
        np.float32
    )
    gr = gr * (0.16 + 0.84 * ti / 255 * 1.05)
    fr = Frame(cam, gr)
    up = ss(t, 253.50, 253.80)
    turn = ss(t, 252.9, 253.5)
    st = stepf(min(g, (253.0 - HIT) / P))
    half = math.hypot(W, H) / 2 / Z + 80
    for j in range(len(RR) - 1, -1, -1):
        r, n = RR[j]
        if r > half:
            continue
        for i in range(n):
            ph = i / n * TAU + (1 if j % 2 else -1) * (st * 0.20 * 118 / r * 1.6) + j * 0.4
            x, y = r * math.cos(ph), r * math.sin(ph)
            if not cam.sees(x, y, 80):
                continue
            q = who(Q4, (j * 61 + i * 7) % 900)
            base = i / n * TAU + j * 0.4
            hu = int(round((base / TAU % 1) * 44)) % 44
            fem = (i + j) % 3 != 2
            inn = ph + math.pi + stepf(g / 2 - j * 0.1) * math.pi * (1 if i % 2 else -1) * (1 - turn)
            d = math.pi / 2 - cam.a
            e = (d - inn + math.pi) % TAU - math.pi
            fd = inn + e * turn
            dl = min(0.12, j * 0.02)
            hz = 0.0
            v = (t - 253.55 - dl) / 1.9
            if v > 0:
                hz = 420 * v * (1.7 - v) * 1.4
            elif not fem and 0 < ((g - 4) % 16) / 4 < 1 and t < 252.5:
                v = ((g - 4) % 16) / 4
                hz = 4 * 260 * v * (1 - v)
            person_up(fr, x, y, hu, q, fem, ss(t, 253.52 + dl, 253.80 + dl), fd, g, j * 0.13, hz)
    sp = 3.4 * (253.2 - t) if t < 253.2 else 0
    sp = sp - 0 if sp < 1 else sp
    e = 1 - out((t - 247) / 6.3, 1.6)
    star(
        fr,
        0,
        0,
        math.pi / 2 - cam.a - e * 9.0,
        64 + 4 * pulse(g / 2) * (t < 253),
        tilt=1.0,
        eye=1.0,
        smile=1.0,
        B=47,
        lift=0.75 + 0.25 * up,
    )
    T_ = fr.tops
    fr.tops = T_
    L = lights(cam, (0.86, 0.84, 0.86), [(0, 0, 420, (0.8, 0.93, 1.0), 0.20 + 0.10 * pulse(g))])
    return fr.out(L, a1=0.62, air=confet(cam, t, CO3) if t > 253.5 else S.air(cam, t))


# ---------- what is left ----------
TRK = []
for k in range(9):
    rr = random.Random(k * 7 + 1)
    a0 = -0.40 + (k - 4) * 0.17 + rr.uniform(-0.02, 0.02)
    hu = (k * 5 + 3) % 44
    TRK.append(
        (
            a0,
            rr.uniform(-0.0004, 0.0004),
            hu,
            0 if k == 4 else 70 + abs(k - 4) * 42 + rr.uniform(0, 26),
            rr.uniform(0, 12),
        )
    )


def angel(t):
    load()
    u = (t - 255.1) / 4.5
    cam = Cam2(lerp(26, 60, ss(u)), lerp(-4, -22, ss(u)), lerp(3.3, 2.05, 1 - (1 - cl(u)) ** 1.8), -0.06 + 0.05 * u)
    g = warp2(tex("ground0", lambda: None), S.TR, -S.TEX / 2 / S.TR, -S.TEX / 2 / S.TR, cam, border=cv2.BORDER_REFLECT)
    M = Mask(cam)
    M.world()
    angel_mask(M.c, 185)
    m0 = M.arr().copy()
    nz = warp2(tex("nz", noise), 0.6, -900, -900, cam, border=cv2.BORDER_REFLECT)
    nz2 = warp2(tex("nz2", lambda: noise(2, 5)), 0.6, -900, -900, cam, border=cv2.BORDER_REFLECT)
    b0 = cv2.GaussianBlur(m0, (0, 0), 2.6 * cam.Z)
    m0 = np.clip((b0 - 0.5 + nz * 0.10) * 3.2 + 0.5, 0, 1) * np.clip(b0 * 12, 0, 1)
    fr = Frame(cam, g * 0)
    c = fr.c
    F2 = []
    MF = Mask(cam)
    MF.world()
    for a0, cv_, hu, st0, ph in TRK:
        for i in range(34):
            d = 66 + ph + i * 27 + st0
            aa = a0 + cv_ * d
            s = 1 if i % 2 else -1
            x, y = 20 + d * math.cos(aa) - math.sin(aa) * s * 7, -30 + d * math.sin(aa) + math.cos(aa) * s * 7
            foot(MF.c, x, y, aa, 0.92)
            F2.append((x, y, aa, hu))
    m = np.maximum(MF.arr(), m0)
    im = dents(g, m, cam.Z)
    h_, w_ = H // 4, W // 4
    yy, xx = np.mgrid[0:h_, 0:w_].astype(np.float32)
    x, y = cam.inv(xx * 4 + 2, yy * 4 + 2)
    lut = np.array([spec(i / 360 * TAU)[:3][::-1] for i in range(361)], np.float32) * 255
    ang = (
        np.arctan2(y + 14, x) / TAU
        + 0.085 * cv2.resize(nz2, (w_, h_))
        + 0.010 * np.sin(x * 0.09 + t)
        + 0.012 * np.cos(y * 0.08 - t * 0.8)
        + 0.015 * t
    ) % 1
    col = cv2.resize(lut[(ang * 360).astype(int)], (W, H), interpolation=cv2.INTER_LINEAR)
    rad = cv2.resize(np.hypot(x, y + 12), (W, H), interpolation=cv2.INTER_LINEAR)
    br = 0.84 + 0.10 * math.sin(t * 2.2)
    k = cv2.GaussianBlur(m0, (0, 0), 1.6 * cam.Z)
    al = (k * np.clip(0.55 + rad / 150, 0, 1) * 0.88)[..., None]
    im = im.astype(np.float32)
    lum = im.mean(2, keepdims=True) / 255
    al = al * (0.80 + 0.13 * nz[..., None])
    im = (
        im * (1 - al)
        + (col * (0.40 + 0.66 * lum**1.5) * (1 + 0.10 * nz[..., None]) + 46 * (1 - np.clip(rad / 60, 0, 1))[..., None])
        * al
    )
    fr.g = im.astype(np.float32)
    X, Y, z = cam.p(0, 0)
    c.save()
    c.translate(X, Y)
    c.rotate(cam.a)
    c.scale(z, z)
    for x, y, aa, hu in F2:
        co = COL44[hu]
        gg = cairo.RadialGradient(x, y, 1, x, y, 15)
        gg.add_color_stop_rgba(0, *shade(co, -0.08)[:3], 0.80)
        gg.add_color_stop_rgba(0.5, *co[:3], 0.45)
        gg.add_color_stop_rgba(1, *co[:3], 0)
        c.arc(x, y, 15, 0, TAU)
        c.set_source(gg)
        c.fill()
    c.save()
    c.translate(-40, -116)
    c.rotate(-0.35)
    fr.sc.save()
    a_, b_, z_ = cam.p(-38, -113.5)
    fr.sc.translate(a_, b_)
    fr.sc.rotate(cam.a - 0.5)
    fr.sc.scale(z_, z_)
    fr.sc.set_line_width(4.0)
    fr.sc.set_source_rgba(1, 1, 1, 0.8)
    fr.sc.move_to(-24, 6)
    fr.sc.curve_to(-10, -16, 6, 16, 26, -4)
    fr.sc.stroke()
    fr.sc.restore()
    fr.sc.set_source_rgba(1, 1, 1, 1)
    S.lock(c, bez((-1, 0), (8, 14), (16, 6), (27, -6)), 3.0, RED, (*shade(RED, 0.4)[:3], 0.5))
    S.lock(c, bez((1, 0), (-8, -15), (-15, 2), (-26, 6)), 3.0, shade(RED, 0.06), (*shade(RED, 0.4)[:3], 0.5))
    c.save()
    c.scale(1, 0.7)
    c.arc(0, 0, 4.0, 0, TAU)
    c.restore()
    c.set_source_rgba(*shade(RED, -0.15))
    c.fill()
    c.restore()
    c.restore()
    L = lights(
        cam, (0.72, 0.50, 0.40), [(0, -10, 150, (0.62, 0.78, 0.92), 0.46 * br / 0.84), (260, -200, 420, WARM, 0.22)]
    )
    return fr.out(L, a1=0.5, air=S.air(cam, t - 50))


def noise(seed=1, s=7.0):
    r = np.random.default_rng(seed)
    g = cv2.GaussianBlur(r.normal(0, 1, (1080, 1080)).astype(np.float32), (0, 0), s)
    return g / g.std()


def frame(n):
    t = n / FPS
    if t < 241.42:
        return core_shot(n)
    if t < 243.87:
        return finish2(dstreet(t), n, flash=0.18 * math.exp(-9 * (t - 241.42)))
    if t < 245.65:
        return finish2(dplan(t), n, flash=0.18 * math.exp(-9 * (t - 243.87)))
    if t < 247.07:
        return finish2(droofs(t), n, flash=0.18 * math.exp(-9 * (t - 245.65)))
    if t < 255.1:
        return finish2(
            chord(t),
            n,
            flash=0.18 * math.exp(-9 * (t - 247.07))
            + 0.16 * max(0, 1 - abs(t - 253.62) / 0.12)
            + 0.9 * ss(t, 254.86, 255.1),
        )
    return finish2(angel(t), n, flash=0.95 * math.exp(-2.6 * (t - 255.1)), fade=1 - ss(t, 258.75, 259.5))
