"""FFmpeg'in konumu.

const.md: FFmpeg uygulamayla birlikte paketlenir, kullanıcının ayrıca kurması
gerekmez. Bu modül yalnızca ikilinin nerede olduğunu söyler; birleştirme işini
yt-dlp kendisi yapar (`ffmpeg_location` seçeneğiyle).
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

from daklink.core.paths import resource_path

BUNDLED_DIR = "ffmpeg"


def _binary_name(stem: str) -> str:
    return f"{stem}.exe" if sys.platform == "win32" else stem


def ffmpeg_path() -> Path | None:
    """Kullanılacak ffmpeg ikilisi. Bulunamazsa None.

    Önce uygulamayla gelen kopyaya, sonra sistemin PATH'ine bakılır.
    """
    bundled = resource_path(BUNDLED_DIR, _binary_name("ffmpeg"))
    if bundled.is_file():
        return bundled

    found = shutil.which("ffmpeg")
    return Path(found) if found else None


def is_available() -> bool:
    return ffmpeg_path() is not None
