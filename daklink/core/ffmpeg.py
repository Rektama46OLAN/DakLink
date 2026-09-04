"""FFmpeg'in konumu.

const.md: FFmpeg uygulamayla birlikte paketlenir, kullanıcının ayrıca kurması
gerekmez. Bu modül yalnızca ikilinin nerede olduğunu söyler; birleştirme işini
yt-dlp kendisi yapar (`ffmpeg_location` seçeneğiyle).
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

from daklink.core.paths import resource_path

BUNDLED_DIR = "ffmpeg"

# Windows'ta --windowed paketlenmiş bir uygulamadan subprocess çağrısı, o
# çağrı süresince ekranda siyah bir konsol penceresi açar. Bu bayrak onu
# engeller.
_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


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


def version() -> str | None:
    """FFmpeg'i çalıştırıp sürümünü döndürür; çalıştırılamıyorsa None.

    Yolun doğru olması ikilinin çalıştığı anlamına gelmiyor — paketlenmiş
    hâlde dosya yerinde olup çalışmayabilir. Bunu ancak çağırarak anlarız.
    """
    binary = ffmpeg_path()
    if binary is None:
        return None

    try:
        result = subprocess.run(
            [str(binary), "-version"],
            capture_output=True,
            text=True,
            timeout=10,
            creationflags=_NO_WINDOW,
        )
    except (OSError, subprocess.SubprocessError):
        return None

    if result.returncode != 0:
        return None

    # İlk satır: "ffmpeg version 9.0.1-essentials_build-www.gyan.dev ..."
    first_line = (result.stdout or "").splitlines()[:1]
    if not first_line:
        return None
    parts = first_line[0].split()
    return parts[2] if len(parts) > 2 else first_line[0]
