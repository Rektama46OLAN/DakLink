"""Link çözme — yt-dlp ile metadata çekme.

const.md: yt-dlp Python API ile kullanılır, subprocess ile değil.
Bu modül indirme yapmaz; yalnızca `download=False` ile bilgi toplar.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class VideoInfo:
    """Video kartında gösterilecek bilgiler + ham format tablosu."""

    url: str
    title: str
    duration: int | None
    thumbnail_url: str | None
    uploader: str | None
    raw_formats: list[dict[str, Any]] = field(default_factory=list)


class ResolveError(Exception):
    """Link çözülemedi (geçersiz URL, desteklenmeyen site, ağ hatası...)."""


def resolve(url: str) -> VideoInfo:
    """Linki çözüp video bilgisini döndürür.

    yt-dlp `extract_info(url, download=False)` çağrılır. Ağ işi olduğu için
    UI thread'inden çağrılmaz.

    Raises:
        ResolveError: link çözülemediğinde.
    """
    raise NotImplementedError("resolver.resolve henüz yazılmadı")
