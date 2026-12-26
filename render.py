#!/usr/bin/env python3
"""One entry point for the whole film.

python render.py prep                   listen to the song, make the snow (once, about a minute)
python render.py still 36 122 227.4     look at single moments, in seconds
python render.py clip 224 232           a short stretch, with sound
python render.py film                   everything: 18 segments, then joined and given its sound
"""

import argparse
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "mv"))
from paths import OUT, SONG, WORK  # noqa: E402

FPS = 30
# (act, first frame, last frame + 1). Every boundary is a cut, or a moment that carries straight on.
SEGMENTS = [
    ("act1a", 0, 459),
    ("act1b", 459, 909),
    ("act1b", 909, 1359),
    ("act1b", 1359, 1871),
    ("act2", 1871, 2554),
    ("act2", 2554, 3004),
    ("act2", 3004, 3454),
    ("act2", 3454, 3904),
    ("act2", 3904, 4180),
    ("act2", 4180, 4440),
    ("act3", 4440, 5000),
    ("act3", 5000, 5661),
    ("act3", 5661, 6130),
    ("act3", 6130, 6600),
    ("act4", 6600, 6905),
    ("act4", 6905, 7243),
    ("act4", 7243, 7412),
    ("act4", 7412, 7788),
]
END = SEGMENTS[-1][2]
BT709 = ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"]


def ffmpeg(*args):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, args)], check=True)


def need_song():
    if SONG is None or not SONG.exists():
        sys.exit("No song found. Put your own copy in assets/ (mp3, flac, wav or m4a), or set MV_SONG.")


def need_prep():
    need_song()
    if not all((WORK / f"{n}.npy").exists() for n in ("march", "env", "ground", "tint", "ground0")):
        prep()


def prep(_=None):
    need_song()
    subprocess.run([sys.executable, ROOT / "mv" / "prep.py"], check=True)


def act_of(n):
    return next(act for act, a, b in SEGMENTS if a <= n < b)


def draw(n):
    return __import__(act_of(n)).frame(n)


def still(opt):
    import cv2

    need_prep()
    OUT.mkdir(exist_ok=True)
    for t in opt.seconds:
        path = OUT / f"still_{t:07.2f}.jpg"
        cv2.imwrite(str(path), draw(min(END - 1, max(0, round(t * FPS)))), [cv2.IMWRITE_JPEG_QUALITY, 93])
        print(path)


def clip(opt):
    need_prep()
    OUT.mkdir(exist_ok=True)
    a, b = max(0, round(opt.start * FPS)), min(END, round(opt.end * FPS))
    if a >= b:
        sys.exit(f"Nothing to draw: the film runs from 0 to {END / FPS:.1f} s and the end must come after the start.")
    from core import encode

    silent, path = WORK / "clip.mp4", OUT / f"clip_{opt.start:g}-{opt.end:g}.mp4"
    encode(draw, a, b, str(silent))
    ffmpeg(
        "-i",
        silent,
        "-ss",
        a / FPS,
        "-t",
        (b - a) / FPS,
        "-i",
        SONG,
        "-map",
        "0:v",
        "-map",
        "1:a",
        "-c:v",
        "copy",
        "-c:a",
        "aac",
        "-b:a",
        "256k",
        path,
    )
    print(path)


def segment(job):
    """one segment in its own process; finished ones are kept, so an interrupted render picks up where it stopped"""
    i, (act, a, b) = job
    path = WORK / "segments" / f"s{i + 1:02d}.mp4"
    if not path.exists():
        code = f"import sys; sys.path.insert(0, {str(ROOT / 'mv')!r}); import {act}, core; core.encode({act}.frame, {a}, {b}, {str(path)!r})"
        subprocess.run([sys.executable, "-c", code], check=True)
    return path


def film(opt):
    need_prep()
    (WORK / "segments").mkdir(exist_ok=True)
    OUT.mkdir(exist_ok=True)
    if opt.fresh:
        for p in (WORK / "segments").glob("*.mp4"):
            p.unlink()
    with ThreadPoolExecutor(opt.jobs) as pool:
        parts = list(pool.map(segment, enumerate(SEGMENTS)))
    listing, joined, path = WORK / "segments.txt", WORK / "joined.mp4", OUT / "someone-in-the-crowd-mv.mp4"
    listing.write_text("".join(f"file '{p.as_posix()}'\n" for p in parts))
    ffmpeg("-f", "concat", "-safe", 0, "-i", listing, "-c", "copy", joined)
    # the delivery encode: small enough for upload limits, with the sound decoded in full so it cannot drift
    ffmpeg(
        "-i",
        joined,
        "-i",
        SONG,
        "-map",
        "0:v",
        "-map",
        "1:a",
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        22,
        "-maxrate",
        "13M",
        "-bufsize",
        "26M",
        "-pix_fmt",
        "yuv420p",
        *BT709,
        "-c:a",
        "aac",
        "-b:a",
        "320k",
        "-ar",
        48000,
        "-t",
        END / FPS,
        "-movflags",
        "+faststart",
        path,
    )
    print(path)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="command", required=True)
    s.add_parser("prep").set_defaults(run=prep)
    q = s.add_parser("still")
    q.add_argument("seconds", type=float, nargs="+")
    q.set_defaults(run=still)
    q = s.add_parser("clip")
    q.add_argument("start", type=float)
    q.add_argument("end", type=float)
    q.set_defaults(run=clip)
    q = s.add_parser("film")
    q.add_argument(
        "-j", "--jobs", type=int, default=max(1, (os.cpu_count() or 2)), help="segments drawn at the same time"
    )
    q.add_argument("--fresh", action="store_true", help="forget the segments already drawn")
    q.set_defaults(run=film)
    opt = p.parse_args()
    opt.run(opt)


if __name__ == "__main__":
    main()
