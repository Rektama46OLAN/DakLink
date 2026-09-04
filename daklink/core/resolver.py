"""Link çözme — yt-dlp ile metadata çekme.

const.md: yt-dlp Python API ile kullanılır, subprocess ile değil.
Bu modül indirme yapmaz; yalnızca `download=False` ile bilgi toplar.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import yt_dlp
from yt_dlp.utils import DownloadError, ExtractorError, UnsupportedError

from daklink.core import net
from daklink.core._ydl import SilentLogger, clean_error


@dataclass(frozen=True)
class VideoInfo:
    """Video kartında gösterilecek bilgiler + ham format tablosu."""

    url: str
    title: str
    duration: int | None
    thumbnail_url: str | None
    uploader: str | None
    raw_formats: list[dict[str, Any]] = field(default_factory=list)

    @property
    def duration_text(self) -> str:
        """Süreyi "12:34" / "1:02:03" biçiminde verir; bilinmiyorsa "?"."""
        if self.duration is None:
            return "?"
        hours, rest = divmod(int(self.duration), 3600)
        minutes, seconds = divmod(rest, 60)
        if hours:
            return f"{hours}:{minutes:02d}:{seconds:02d}"
        return f"{minutes}:{seconds:02d}"


class ResolveError(Exception):
    """Link çözülemedi (geçersiz URL, desteklenmeyen site, ağ hatası...)."""


# Yalnızca metadata çekilirken kullanılan seçenekler.
# noplaylist: const.md gereği kapsam tek video; playlist linki verilse bile
# tek videoya indirgenir.
_RESOLVE_OPTS: dict[str, Any] = {
    "quiet": True,
    "no_warnings": True,
    "noplaylist": True,
    "skip_download": True,
    "logger": SilentLogger(),
}


def _unwrap(info: dict[str, Any]) -> dict[str, Any]:
    """Playlist döndüyse ilk videoyu alır.

    `noplaylist` her siteyi kapsamıyor; playlist sayfası verildiğinde yine de
    `entries` gelebiliyor.
    """
    while info.get("_type") == "playlist":
        entries = [entry for entry in (info.get("entries") or []) if entry]
        if not entries:
            raise ResolveError("Bu linkte video bulunamadı.")
        info = entries[0]
    return info


def resolve(url: str) -> VideoInfo:
    """Linki çözüp video bilgisini döndürür.

    Ağ işi olduğu için UI thread'inden çağrılmaz.

    Raises:
        ResolveError: link çözülemediğinde.
    """
    url = url.strip()
    if not url:
        raise ResolveError("Link boş.")

    net.setup()

    try:
        with yt_dlp.YoutubeDL(_RESOLVE_OPTS) as ydl:
            info = ydl.extract_info(url, download=False)
    except UnsupportedError:
        raise ResolveError("Bu site desteklenmiyor.") from None
    except (DownloadError, ExtractorError) as exc:
        raise ResolveError(clean_error(str(exc))) from None
    except OSError as exc:
        raise ResolveError(f"Bağlantı hatası: {exc}") from None

    if not info:
        raise ResolveError("Video bilgisi alınamadı.")

    info = _unwrap(info)
    duration = info.get("duration")

    return VideoInfo(
        url=info.get("webpage_url") or url,
        title=info.get("title") or "(başlıksız)",
        duration=int(duration) if duration else None,
        thumbnail_url=info.get("thumbnail"),
        uploader=info.get("uploader") or info.get("channel"),
        raw_formats=[fmt for fmt in (info.get("formats") or []) if fmt],
    )
