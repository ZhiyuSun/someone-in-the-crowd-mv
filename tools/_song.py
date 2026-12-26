"""lets the tools find the song and the film's modules"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "mv"))
from paths import SONG, WORK  # noqa: E402,F401

if SONG is None:
    sys.exit("No song found. Put your own copy in assets/, or set MV_SONG.")
