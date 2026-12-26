"""What every act shares: the beat grid, a camera that can travel, light and grade, subtitles, dancers, the heroine,
houses, and the encoder."""

import os
import subprocess

import engine as S
from engine import *
from figures import car as _car
from paths import LYRICS, SCALE, SUBTITLE_FONT, WORK

S.GREYS += [hexc(x) for x in ("#2c376a", "#46355c", "#6b7391", "#7d4f3e", "#35506a")]
BP, B0 = 0.46873, 0.27


def T(k):
    return B0 + k * BP


def beat(t):
    return (t - B0) / BP


def pulse(g, k=3.2):
    return math.exp(-k * (g - math.floor(g)))


def ease(x, a=0.0, b=1.0):
    return ss(x, a, b)


def lerp(a, b, u):
    return a + (b - a) * u


def keyed(keys, log=False):
    f = PchipInterpolator([k[0] for k in keys], [math.log(k[1]) if log else k[1] for k in keys])
    a, b = keys[0][0], keys[-1][0]
    return (lambda t: math.exp(float(f(cl(t, a, b))))) if log else (lambda t: float(f(cl(t, a, b))))


class Cam2:
    close = 0.0

    def __init__(s, x, y, Z, a=0.0):
        s.x, s.y, s.Z, s.a = x, y, Z, a
        s.H = F / Z
        s.c, s.s = math.cos(a), math.sin(a)
        s.oy = y

    def p(s, x, y, z=0.0):
        k = s.H / np.maximum(s.H - z, s.H * 0.03) * s.Z
        X = x - s.x
        Y = y - s.y
        return W / 2 + (X * s.c - Y * s.s) * k, H / 2 + (X * s.s + Y * s.c) * k, k

    def inv(s, X, Y):
        u = (X - W / 2) / s.Z
        v = (Y - H / 2) / s.Z
        return u * s.c + v * s.s + s.x, -u * s.s + v * s.c + s.y

    def sees(s, x, y, m=60.0):
        X, Y, _ = s.p(x, y)
        return -m * s.Z < X < W + m * s.Z and -m * s.Z < Y < H + m * s.Z


def warp2(tex, res, ox, oy, cam, half=False, border=cv2.BORDER_REPLICATE, flags=cv2.INTER_LINEAR):
    """texture pixel (u,v) sits at world (ox+u/res, oy+v/res)"""
    k = cam.Z / res
    a, b = cam.c * k, cam.s * k
    dx, dy = ox - cam.x, oy - cam.y
    M = np.array(
        [[a, -b, W / 2 + (dx * cam.c - dy * cam.s) * cam.Z], [b, a, H / 2 + (dx * cam.s + dy * cam.c) * cam.Z]],
        np.float32,
    )
    if half:
        M = M * 0.5
    if k < 0.6:
        tex = _mip(tex)
        M = M.copy()
        M[:, :2] *= tex[1]
        tex = tex[0]
    return cv2.warpAffine(tex, M, (W // 2, H // 2) if half else (W, H), flags=flags, borderMode=border)


_M = {}


def _mip(tex):
    if id(tex) not in _M:
        _M[id(tex)] = (cv2.resize(tex, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA), 2.0)
    return _M[id(tex)]


def canvas(w, h, res):
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, int(w * res), int(h * res))
    c = cairo.Context(s)
    c.scale(res, res)
    return s, c


def to_bgr(s):
    return np.ndarray((s.get_height(), s.get_width(), 4), np.uint8, s.get_data())[..., :3].copy()


def cached(name, fn):
    p = WORK / f"{name}.npy"
    if not p.exists():
        q = WORK / f"{name}.{os.getpid()}.tmp"  # written aside, then moved: two workers may want it at once
        with open(q, "wb") as f:
            np.save(f, fn())
        os.replace(q, p)
    return np.load(p)


_L = {}


def tex(name, fn):
    if name not in _L:
        _L[name] = cached(name, fn)
    return _L[name]


def mottled(img, amt=0.05, seed=1, sc=9):
    r = np.random.default_rng(seed)
    h, w = img.shape[:2]
    n = np.zeros((h, w), np.float32)
    for s_, k in ((sc, 1.0), (sc * 5, 1.3)):
        m = max(1, s_ // 2)
        g = cv2.GaussianBlur(r.normal(0, 1, (h // m + 1, w // m + 1)).astype(np.float32), (0, 0), 2)
        n += cv2.resize(g / g.std(), (w, h)) * k
    return np.clip(img * (1 + n[..., None] * amt * 0.16), 0, 255).astype(np.uint8)


class Frame:
    """collects ground, shadows, figures, light for one instant"""

    def __init__(s, cam, ground):
        s.cam = cam
        s.g = ground.astype(np.float32)
        s.fs = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        s.c = cairo.Context(s.fs)
        s.sh = cairo.ImageSurface(cairo.FORMAT_A8, W // 2, H // 2)
        s.sc = cairo.Context(s.sh)
        s.sc.scale(0.5, 0.5)
        s.sc.set_source_rgba(1, 1, 1, 1)
        s.lg = cairo.ImageSurface(cairo.FORMAT_A8, W // 2, H // 2)
        s.lc = cairo.Context(s.lg)
        s.lc.scale(0.5, 0.5)
        s.lc.set_source_rgba(1, 1, 1, 1)
        s.tops = []
        s.hats = []

    def soft(s, x, y, R, d=None, o=12, al=1.0):
        X, Y, k = s.cam.p(x, y)
        if d is not None:
            X += o * k * math.cos(d + s.cam.a)
            Y += o * k * math.sin(d + s.cam.a)
        put(s.sc, sp_soft, R * k, (), X, Y, 0, al)

    def flush(s):
        for z, f_, p_, a_, x, y, an, al in sorted(s.tops, key=lambda q: q[0]):
            put(s.c, f_, p_, a_, x, y, an, al)
        s.tops = []

    def out(s, L, a1=0.55, a2=0.58, col=(0.42, 0.72, 0.86), air=None):
        s.flush()
        q = lambda u, k: cv2.convertScaleAbs(
            cv2.GaussianBlur(
                np.ndarray((H // 2, u.get_stride()), np.uint8, u.get_data())[:, : W // 2],
                (0, 0),
                0.8 + min(3.0, s.cam.Z) * 0.4,
            ),
            alpha=k,
        )
        m = (
            cv2.resize(np.maximum(q(s.sh, a1), q(s.lg, a2)), (W, H), interpolation=cv2.INTER_LINEAR).astype(np.float32)
            / 255
        )
        img = s.g * (1 - m[..., None] * np.array(col, np.float32))
        f = np.ndarray((H, W, 4), np.uint8, s.fs.get_data())
        a = f[..., 3:4].astype(np.float32) / 255
        img = (img * (1 - a) + f[..., :3]) / 255.0 * L
        if air is not None:
            a = air[..., 3:4].astype(np.float32) / 255
            img = img * (1 - a) + air[..., :3].astype(np.float32) / 255 * np.minimum(1.05, 0.45 + 0.65 * L)
        return img


def grid8(cam):
    h, w = H // 8, W // 8
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    return cam.inv(xx * 8 + 4, yy * 8 + 4)


def lights(cam, amb, pools):
    """amb BGR; pools (x, y, radius, BGR, strength)"""
    x, y = grid8(cam)
    L = np.ones(x.shape + (3,), np.float32) * np.array(amb, np.float32)
    for px, py, r, col, k in pools:
        L += (np.exp(-((x - px) ** 2 + (y - py) ** 2) / (r * r) * 1.15) * k)[..., None] * np.array(col, np.float32)
    return cv2.resize(L, (W, H), interpolation=cv2.INTER_LINEAR)


WARM = (0.36, 0.73, 1.0)
GOLD = (0.36, 0.72, 1.0)
COOL = (1.0, 0.78, 0.62)


def mood(t):
    """how clear the air is: (black point, contrast, colour, white point). Clear at the party, soft in the snow, clearest when it blooms"""
    party, snow, bloom, last = (
        np.array(v)
        for v in (
            (0.052, 0.60, 1.20, 0.965),
            (0.030, 0.26, 1.05, 1.085),
            (0.056, 0.64, 1.24, 1.01),
            (0.040, 0.42, 1.12, 1.04),
        )
    )
    if t < S.HIT:
        return party + (snow - party) * ss(t, 143.5, 148.6)
    return snow + (bloom - snow) * ss(t, S.HIT, S.HIT + 0.22) if t < 255.1 else last


def grade(x, t):
    """real blacks, clean whites, colour kept in the mid-tones"""
    blk, con, sat, wht = (float(v) for v in mood(t))
    luma = lambda x: x[..., :1] * 0.114 + x[..., 1:2] * 0.587 + x[..., 2:3] * 0.299
    x = np.clip((x - blk) / (wht - blk), 0, None)
    k = np.clip(luma(x), 0, 1)
    x = x * (1 + con * (k - 0.42) * (1 - k))
    y = luma(x)
    return np.clip(y + (x - y) * sat, 0, None)


ENDS = {
    61.44: 63.30,
    87.99: 92.4,
    149.18: 156.6,
    157.30: 164.6,
    165.66: 174.2,
    175.59: 181.6,
    247.07: 254.7,
}  # held notes; everything else runs to the next line


def cues():
    """timing and words both come from your own .lrc file; no lyrics are kept in this repository"""
    import re

    L = []
    for ln in open(LYRICS, encoding="utf-8").read().splitlines():
        m = re.match(r"\[(\d+):(\d+\.\d+)\](.*)", ln.strip())
        if m:
            L.append((int(m[1]) * 60 + float(m[2]), m[3].strip()))
    return [
        (a, ENDS.get(round(a, 2), min(b - 0.04, a + 5.2)), s) for (a, s), (b, _) in zip(L, L[1:] + [(1e9, "")]) if s
    ]


def caption(im, n):
    t = n / FPS
    if "cue" not in _L:
        _L["cue"] = cues() if LYRICS and SCALE == 1 else []
    for i, (a, b, s) in enumerate(_L["cue"]):
        if not a - 0.10 <= t < b + 0.16:
            continue
        nxt = _L["cue"][i + 1][0] if i + 1 < len(_L["cue"]) else 1e9
        al = ss(t, a - 0.10, a + 0.10) * (1 - ss(t, min(b, nxt - 0.22), min(b + 0.16, nxt - 0.10)))
        if al <= 0.01:
            continue
        if ("sub", i) not in _L:
            from PIL import Image, ImageDraw, ImageFont

            f = ImageFont.truetype(str(SUBTITLE_FONT), 50)
            I = Image.new("L", (W, 150), 0)
            ImageDraw.Draw(I).text((W / 2, 78), s.replace("'", "\u2019"), font=f, fill=255, anchor="mm")
            q = np.asarray(I).astype(np.float32) / 255
            sh = np.clip(cv2.GaussianBlur(q, (0, 0), 3) * 1.5 + cv2.GaussianBlur(q, (0, 0), 14) * 1.5, 0, 1)
            _L[("sub", i)] = (q[..., None], sh[..., None])
        q, sh = _L[("sub", i)]
        y0 = 908
        p = im[y0 : y0 + 150].astype(np.float32)
        bg = float((p.mean(2, keepdims=True) * sh).sum() / sh.sum()) / 255
        p = p * (1 - (0.66 + 0.28 * ss(bg, 0.35, 0.75)) * al * sh)
        im = im.copy()
        im[y0 : y0 + 150] = np.clip(p * (1 - q * al) + q * al * np.array([236, 247, 255], np.float32), 0, 255).astype(
            np.uint8
        )
    return im


def finish2(x, n, flash=0.0, fade=1.0, vig=1.0):
    q = cv2.resize(x, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    q = np.clip(q - 0.62, 0, None)
    q = cv2.GaussianBlur(q, (0, 0), 5) * 0.55 + cv2.GaussianBlur(q, (0, 0), 20) * 0.75
    x = x + 0.34 * cv2.resize(q, (W, H), interpolation=cv2.INTER_LINEAR)
    if flash:
        x = x + np.array([0.80, 0.93, 1.0], np.float32) * flash
    x = x / (1 + np.clip(x - 0.88, 0, None) * 0.34)
    x = grade(x, n / FPS)
    if "vg" not in _L:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        d = np.hypot((xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2))
        _L["vg"] = (1 - 0.24 * np.clip(d - 0.60, 0, 1) ** 1.5)[..., None]
    load()
    rr = random.Random(n)
    i, j = rr.randrange(64), rr.randrange(64)
    x = x * _L["vg"] * 255 + S.GR[i : i + H, j : j + W, None]
    return caption(np.clip(x * fade, 0, 255).astype(np.uint8), n)


# ---------- people ----------
def cast(n, seed):
    r = np.random.default_rng(seed)
    return dict(
        sx=r.random(n),
        sy=r.random(n),
        sz=r.random(n),
        skin=r.integers(0, len(SKIN), n),
        hair=r.integers(0, len(HAIR), n),
        sty=r.integers(0, 3, n),
        fem=r.random(n) < 0.58,
        col=r.integers(0, 44, n),
        grey=r.integers(0, len(S.GREYS), n),
    )


def who(Q, i, **k):
    d = {q: Q[q][i] for q in Q}
    d.update(k)
    return d


def armline(c, x, y, k, ca, sa, s, w, hx, hy, bx, by, lw, col):
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_width(lw * k)
    c.set_source_rgba(*col)
    c.move_to(x - sa * s * w * k, y + ca * s * w * k)
    f = lambda u, v: (x + (ca * u - sa * v) * k, y + (sa * u + ca * v) * k)
    c.curve_to(*f(bx, by), *f(bx, by), *f(hx, hy))
    c.stroke()


def walker(fr, x, y, a, q, step, coat=False, sh=None, R=27.0, bob=0.0):
    """a strolling figure. step in [-1,1]; sh = (direction, length) of the cast shadow, or None"""
    cam, c = fr.cam, fr.c
    a2 = a + cam.a
    ca, sa = math.cos(a2), math.sin(a2)
    fem = bool(q["fem"])
    X0, Y0, k0 = cam.p(x, y, 10.0)
    if sh:
        X, Y, k = cam.p(x, y)
        sil(fr.lc, fem, X, Y, sh[1] * k, sh[0] + cam.a, step)
    else:
        fr.soft(x, y, (R * 0.9 if fem and not coat else 20), 0.8, 9)
    if k0 > 0.55:
        c.set_source_rgba(0.10, 0.09, 0.20, 1)
        for s in (-1, 1):
            f = s * step * (13 if not fem or coat else R * 0.9)
            c.save()
            c.translate(X0 + (ca * f - sa * s * 6) * k0, Y0 + (sa * f + ca * s * 6) * k0)
            c.rotate(a2)
            c.scale(1, 0.45)
            c.arc(0, 0, 8 * k0, 0, TAU)
            c.restore()
            c.fill()
    xt, yt, kt = cam.p(x, y, 64.0)
    xh, yh, kh = cam.p(x, y, 88.0)
    if fem and not coat:
        xs, ys, ks = cam.p(x, y, 36.0)
        put(
            c,
            sp_skirt,
            R * (1 + 0.05 * step + 0.10 * bob) * ks,
            (int(q["col"]), 1 if q["sy"] > 0.5 else -1, int(q["sx"] * 3)),
            xs,
            ys,
            a2 + 0.22 * step + q["sx"] * TAU,
        )
        for s in (-1, 1):
            armline(
                c, xt, yt, kt, ca, sa, s, 8, -s * step * 13, s * 17, -s * step * 4, s * 17, 4.4, SKIN[int(q["skin"])]
            )
        put(c, sp_torso, 12.0 * kt, (int(q["col"]), int(q["skin"]), int(q["sx"] * 3)), xt, yt, a2 + 0.10 * step)
        put(c, sp_head, 8.8 * kh, (int(q["hair"]), int(q["sty"])), xh, yh, a2)
    else:
        gr = -int(q["grey"]) - 1
        w_ = 17.5 if fem else 20.0
        for s in (-1, 1):
            armline(
                c,
                xt,
                yt,
                kt,
                ca,
                sa,
                s,
                w_ * 0.8,
                -s * step * 12,
                s * (w_ + 3),
                -s * step * 5,
                s * (w_ + 3),
                7.6,
                shade(S.suit(gr), 0.2),
            )
        put(c, sp_coat, w_ * kt, (gr, fem), xt, yt, a2 + 0.10 * step)
        if fem and q["sty"] != 2:
            put(c, sp_head, 9 * kh, (int(q["hair"]), int(q["sty"])), xh, yh, a2)
        else:
            put(c, sp_hat, 15 * kh, (gr,), xh, yh, a2)


def relax(P, fixed=(), R=50.0, it=7):
    """nudge a crowd apart so nobody stands on anybody; depends only on where they are, so it stays smooth in time"""
    if len(P) < 2:
        return P
    X = np.array(P, float)
    for _ in range(it):
        d = X[:, None] - X[None]
        r = np.sqrt((d**2).sum(2)) + 1e-6
        np.fill_diagonal(r, 1e9)
        w = np.clip(R - r, 0, None) / r * 0.36
        X = X + np.clip((d * w[..., None]).sum(1), -14, 14)
        for fx, fy, fr_ in fixed:
            e = X - np.array([fx, fy])
            q = np.hypot(*e.T) + 1e-6
            X += e / q[:, None] * np.clip(fr_ - q, 0, None)[:, None] * 0.8
    return X


class Recorded(Exception):
    pass


REC = None


def crowd(fr, L, fixed=(), R=50.0, shot=None, scene=None, t=0.0):
    """L of (key, x, y, heading, who, step, shadow function). How far each one steps aside is worked out for the whole shot
    first and smoothed over time, so people drift round each other instead of twitching. shot = (name, first frame, last frame)
    """
    global REC
    if REC is not None:
        P = [l[1:3] for l in L]
        X = relax(P, fixed, R) if L else []
        REC.append({l[0]: (x[0] - p[0], x[1] - p[1]) for l, p, x in zip(L, P, X)})
        raise Recorded
    name, a, b = shot
    if ("off", name) not in _L:
        import pickle

        f = WORK / f"off_{name}.pkl"
        if not os.path.exists(f):
            from scipy.ndimage import gaussian_filter1d

            REC = []
            for n in range(a - 30, b + 30):
                try:
                    scene(n / FPS)
                except Recorded:
                    pass
            tab = REC
            REC = None
            keys = sorted({k for d in tab for k in d})
            A = np.zeros((len(tab), len(keys), 2), np.float32)
            for i, d in enumerate(tab):
                for j, k in enumerate(keys):
                    A[i, j] = d.get(k, (0, 0))
            tmp = WORK / f"off_{name}.{os.getpid()}.tmp"
            with open(tmp, "wb") as fh:
                pickle.dump((keys, gaussian_filter1d(A, 9.0, axis=0, mode="nearest")), fh)
            os.replace(tmp, f)
        keys, A = pickle.load(open(f, "rb"))
        _L[("off", name)] = ({k: j for j, k in enumerate(keys)}, A, a - 30)
    ix, A, n0 = _L[("off", name)]
    u = cl(t * FPS - n0, 0, len(A) - 1.001)
    i = int(u)
    O = A[i] * (1 - u + i) + A[i + 1] * (u - i)
    for k, x, y, ang, q, st, sh in L:
        if k in ix:
            x, y = x + float(O[ix[k], 0]), y + float(O[ix[k], 1])
        walker(fr, x, y, ang, q, st, sh=sh(x, y) if sh else None)


def dancerW(fr, x, y, rot, ci, q, flare=1.0, R=35.5, arm=33.0, tw=1, trimvar=None, a2=None, sh=True, ao=5.0, head=True):
    cam, c = fr.cam, fr.c
    var = int(q["sx"] * 3) if trimvar is None else trimvar
    X, Y, k = cam.p(x, y, 38.0)
    put(c, sp_skirt, R * flare * k, (int(ci) % 44, tw, var), X, Y, rot + cam.a)
    if sh:
        fr.soft(x, y, R * flare * 0.96, 0.8, 13)
    X, Y, k = cam.p(x, y, 66.0)
    a = (rot if a2 is None else a2) + cam.a
    ca, sa = math.cos(a), math.sin(a)
    sk = SKIN[int(q["skin"])]
    if arm:
        for s in (-1, 1):
            armline(c, X, Y, k, ca, sa, s, 8, ao, s * arm, -4, s * arm * 0.55, 4.0, sk)
    put(c, sp_torso, 12.6 * k, (int(ci) % 44, int(q["skin"]), var), X, Y, a)
    X, Y, k = cam.p(x, y, 88.0)
    head and put(c, sp_head, 8.8 * k, (int(q["hair"]), int(q["sty"])), X, Y, a)


def dancerM(fr, x, y, a, ci, q, arm=31.0, hat=True, hz=0.0, sh=True, grey=False, head=True):
    cam, c = fr.cam, fr.c
    X, Y, k = cam.p(x, y, 62.0)
    a_ = a + cam.a
    ca, sa = math.cos(a_), math.sin(a_)
    ci = -int(q["grey"]) - 1 if grey else int(ci) % 44
    if sh:
        fr.soft(x, y, 22, 0.8, 13)
    for s in (-1, 1):
        armline(c, X, Y, k, ca, sa, s, 15, 11, s * (arm - 2), 0, s * arm * 0.8, 7.6, shade(S.suit(ci), 0.05))
        hx, hy = 13, s * arm
        c.arc(X + (ca * hx - sa * hy) * k, Y + (sa * hx + ca * hy) * k, 3.6 * k, 0, TAU)
        c.set_source_rgba(*SKIN[int(q["skin"])])
        c.fill()
    put(c, sp_coat, 20 * k, (ci, False), X, Y, a_)
    X, Y, k = cam.p(x, y, 88.0)
    head and put(c, sp_head, 8.8 * k, (int(q["hair"]), 2), X, Y, a_)
    if hat:
        X, Y, k = cam.p(x, y, 92.0 + hz)
        fr.tops.append((92 + hz, sp_hat, 16 * k, (ci,), X, Y, a_ + hz * 0.03, 1.0))


def umbrella(fr, x, y, rot, ci, sc=1.0, R=37.5, z=104.0):
    X, Y, k = fr.cam.p(x, y, z)
    fr.tops.append((z, sp_umb, R * sc * k, (int(ci) % 44,), X, Y, rot + fr.cam.a, 1.0))
    fr.soft(x, y, R * sc, 0.8, 26)


# ---------- the heroine, anywhere, in any colour ----------
def star(
    fr,
    x,
    y,
    ang,
    R=30.0,
    dye=None,
    step=0.0,
    tilt=0.0,
    eye=0.0,
    smile=0.0,
    arms=None,
    sway=0.0,
    B=None,
    sh=None,
    lift=None,
):
    """dye: list of (rgb, amount 0..1, a0, a1) sectors soaking in from the hem"""
    cam, c = fr.cam, fr.c
    B = B or 30.0 + min(1, max(0, (R - 30) / 20)) * 17
    a = ang + cam.a - math.pi / 2  # ang = the way she faces; the figure is drawn facing +y
    if sh:
        X, Y, k = cam.p(x, y)
        sil(fr.lc, True, X, Y, sh[1] * k, sh[0] + cam.a, step)
    fr.soft(x, y, R * 1.0, 0.8, 8)
    if step:
        X0, Y0, k0 = cam.p(x, y, 8.0)
        c.set_source_rgba(*shade(RED, 0.2))
        for s in (-1, 1):
            f = s * step * R * 0.95
            c.save()
            c.translate(X0, Y0)
            c.rotate(a)
            c.translate(s * 6 * k0, f * k0)
            c.scale(0.45, 1)
            c.arc(0, 0, 8 * k0, 0, TAU)
            c.restore()
            c.fill()
    X, Y, k = cam.p(x, y, 34.0)
    c.save()
    c.translate(X, Y)
    c.rotate(a + 0.16 * step)
    hero_skirt(c, R * k, B * k)
    if dye:
        c.push_group()
        for col, amt, a0, a1 in dye:
            if amt <= 0.003:
                continue
            Rk = R * 1.08 * k
            g = cairo.RadialGradient(0, 0, Rk * max(0, 1 - 1.35 * amt), 0, 0, Rk * max(0.02, 1.18 - 1.35 * amt))
            g.add_color_stop_rgba(0, *col[:3], 0 if amt < 0.95 else 0.9)
            g.add_color_stop_rgba(1, *col[:3], 0.92)
            c.move_to(0, 0)
            c.arc(0, 0, Rk, a0, a1)
            c.close_path()
            c.set_source(g)
            c.fill()
        c.pop_group_to_source()
        c.set_operator(cairo.OPERATOR_MULTIPLY)
        S_rim(c, R * 1.03 * k)
        c.clip()
        c.paint()
        c.set_operator(cairo.OPERATOR_OVER)
    c.restore()
    X, Y, k = cam.p(x, y, 60.0)
    b = B * k
    c.save()
    c.translate(X, Y)
    c.rotate(a)
    if arms == "walk":
        for s in (-1, 1):
            c.save()
            armline(
                c,
                0,
                0,
                1,
                0.0,
                1.0,
                s,
                0.26 * b,
                -s * step * 0.5 * b,
                -s * 0.42 * b,
                -s * step * 0.2 * b,
                -s * 0.46 * b,
                0.13 * b,
                SK_H,
            )
            c.restore()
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
    if arms != "walk":
        for s in (-1, 1):
            hero_limb(c, s, b, (0.5 + 0.5 * tilt) if lift is None else lift)
    u = lambda v: (v + 0.095 * tilt) * b
    c.move_to(-0.315 * b, u(0.02))
    c.curve_to(-0.24 * b, u(0.05), -0.10 * b, u(0.07), 0, u(0.125))
    c.curve_to(0.10 * b, u(0.07), 0.24 * b, u(0.05), 0.315 * b, u(0.02))
    c.curve_to(0.36 * b, u(0.17), 0.21 * b, u(0.27), 0, u(0.27))
    c.curve_to(-0.21 * b, u(0.27), -0.36 * b, u(0.17), -0.315 * b, u(0.02))
    c.close_path()
    c.set_source_rgba(1, 0.985, 0.96, 1)
    c.fill()
    for s in (-1, 1):
        c.move_to(s * 0.300 * b, u(0.035))
        c.curve_to(s * 0.31 * b, u(-0.05), s * 0.28 * b, u(-0.12), s * 0.25 * b, u(-0.19))
        c.set_line_width(0.022 * b)
        c.stroke()
    c.move_to(-0.24 * b, u(0.235))
    c.curve_to(-0.12 * b, u(0.285), 0.12 * b, u(0.285), 0.24 * b, u(0.235))
    c.set_line_width(0.022 * b)
    c.set_source_rgba(*RED)
    c.stroke()
    c.restore()
    X, Y, k = cam.p(x, y, 86.0)
    c.save()
    c.translate(X, Y)
    c.rotate(a)
    hr = 0.222 * max(B, 42) * k
    c.translate(0, -0.20 * B * k * tilt * 0.55)
    c.scale(hr, hr)
    face(c, tilt, eye, smile, sway)
    c.restore()


def S_rim(c, R):
    c.new_path()
    c.arc(0, 0, R, 0, TAU)


# ---------- boxes: walls, houses ----------
def poly(c, P, col):
    c.move_to(*P[0][:2])
    [c.line_to(*p[:2]) for p in P[1:]]
    c.close_path()
    c.set_source_rgba(*col)
    c.fill()


def box(fr, q, h, col, top, z0=0.0, win=None, sh=(0.5, 0.38, 0.30, 0.45)):
    """q 4x2 corners; walls that face the lens axis show by themselves"""
    cam, c = fr.cam, fr.c
    bx, by, _ = cam.p(q[:, 0], q[:, 1], z0)
    tx, ty, _ = cam.p(q[:, 0], q[:, 1], h)
    if (
        tx.max() < -20
        and bx.max() < -20
        or tx.min() > W + 20
        and bx.min() > W + 20
        or ty.max() < -20
        and by.max() < -20
        or ty.min() > H + 20
        and by.min() > H + 20
    ):
        return False
    ctr = np.array([cam.x, cam.y])
    for i in range(4):
        j = (i + 1) % 4
        e = q[j] - q[i]
        nrm = np.array([e[1], -e[0]])
        vis = np.dot(ctr - q[i], nrm) > 0
        if not vis:
            continue
        poly(c, [(bx[i], by[i]), (bx[j], by[j]), (tx[j], ty[j]), (tx[i], ty[i])], shade(col, sh[i]))
        if win:
            win(i, q[i], q[j], h)
    poly(c, list(zip(tx, ty)), top)
    return True


def rect(x0, y0, x1, y1):
    return np.array([[x0, y0], [x1, y0], [x1, y1], [x0, y1]], float)


def windows(fr, seed, frac, dz=46, dw=36):
    cam, c = fr.cam, fr.c

    def f(i, a, b, h):
        rr = random.Random(seed * 7 + i)
        L = float(np.hypot(*(b - a)))
        n = int(L / dw)
        m = int(h / dz)
        for v in range(m):
            for u in range(n):
                on = rr.random() < frac
                P0 = a + (b - a) * ((u + 0.25) / n)
                P1 = a + (b - a) * ((u + 0.75) / n)
                z0, z1 = 14 + v * dz, 14 + v * dz + 26
                poly(
                    c,
                    [
                        cam.p(P0[0], P0[1], z0),
                        cam.p(P1[0], P1[1], z0),
                        cam.p(P1[0], P1[1], z1),
                        cam.p(P0[0], P0[1], z1),
                    ],
                    (1.0, 0.84, 0.50, 1) if on else (0.13, 0.13, 0.27, 1),
                )

    return f


def beams(fr, x, y, a, L):
    cam, c = fr.cam, fr.c
    X, Y, k = cam.p(x, y, 20.0)
    c.save()
    c.translate(X, Y)
    c.rotate(a + cam.a)
    c.scale(k, k)
    for s in (-1, 1):
        g = cairo.RadialGradient(L * 0.47, s * L * 0.13, 4, L * 0.9, s * L * 0.17, L * 0.75)
        g.add_color_stop_rgba(0, 1, 0.93, 0.70, 0.55)
        g.add_color_stop_rgba(1, 1, 0.93, 0.70, 0)
        c.move_to(L * 0.47, s * L * 0.13)
        c.line_to(L * 1.6, s * L * 0.13 - L * 0.24)
        c.line_to(L * 1.6, s * L * 0.13 + L * 0.24)
        c.close_path()
        c.set_source(g)
        c.fill()
    c.restore()


def S_carat(fr, x, y, a, L, col):
    X, Y, k = fr.cam.p(x, y, 20.0)
    fr.soft(x - L * 0.18 * math.cos(a), y - L * 0.18 * math.sin(a), L * 0.30, 0.8, 8)
    fr.soft(x + L * 0.18 * math.cos(a), y + L * 0.18 * math.sin(a), L * 0.30, 0.8, 8)
    _car(fr.c, X, Y, L * k, a + fr.cam.a, col)


# ---------- running a shot list ----------
def encode(fn, a, b, o):
    """frames a..b (30 fps film frame numbers) -> one file"""
    p = subprocess.Popen(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            f"{W}x{H}",
            "-r",
            str(FPS),
            "-i",
            "-",
            "-c:v",
            "libx264",
            "-crf",
            "20",
            "-preset",
            "veryfast",
            "-pix_fmt",
            "yuv420p",
            "-colorspace",
            "bt709",
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            "-vf",
            "scale=out_color_matrix=bt709",
            o + ".tmp.mp4",
        ],
        stdin=subprocess.PIPE,
    )
    for n in range(a, b):
        p.stdin.write(fn(n)[..., ::-1].tobytes())
    p.stdin.close()
    assert p.wait() == 0
    os.rename(o + ".tmp.mp4", o)
    print("done", o, flush=True)
