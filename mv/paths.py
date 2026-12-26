"""Where things live. Everything is relative to the repository, or set through an environment variable."""

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
WORK = Path(os.environ.get("MV_WORK", ROOT / "work"))
OUT = ROOT / "out"
WORK.mkdir(parents=True, exist_ok=True)

# 1 = 1920x1080. 2 is only meant for the last chord, from which the covers are cut.
SCALE = int(os.environ.get("MV_SCALE", "1"))


def _asset(variable, *suffixes):
    if variable in os.environ:  # set but empty means "none": MV_LRC= draws the film without subtitles
        return Path(os.environ[variable]) if os.environ[variable] else None
    found = sorted(p for p in ASSETS.glob("*") if p.suffix.lower() in suffixes)
    return found[0] if found else None


SONG = _asset("MV_SONG", ".mp3", ".flac", ".wav", ".m4a")
LYRICS = _asset("MV_LRC", ".lrc")  # optional: without it the film simply has no subtitles
SUBTITLE_FONT = ROOT / "fonts" / "josefin-sans-latin-600-normal.woff2"
TITLE_FONT = ROOT / "fonts" / "josefin-sans-latin-700-normal.woff2"
