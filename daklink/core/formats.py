"""Format listesinin kullanıcıya gösterilecek hâle getirilmesi.

notes.md: Dropdown'da videoya göre gerçekten mevcut olan formatlar listelenir
(sabit liste değil). "Daha fazla" ile yt-dlp'nin sunduğu tüm formatlar açılır.

Ayrım bilinçli olarak burada yapılır; UI aptal kalır, seçim mantığı bilmez.
"""

from __future__ import annotations

from dataclasses import dataclass

from daklink.core.resolver import VideoInfo


@dataclass(frozen=True)
class FormatOption:
    """Dropdown'daki tek bir seçenek."""

    selector: str          # yt-dlp'ye verilecek seçici, örn. "137+bestaudio"
    label: str             # kullanıcıya görünen metin, örn. "1080p · mp4 · 45 MB"
    height: int | None     # çözünürlük (sıralama için)
    ext: str | None
    filesize: int | None   # bilinmiyorsa None
    needs_merge: bool      # video + ses ayrıysa FFmpeg gerekir


def short_options(info: VideoInfo) -> list[FormatOption]:
    """Kısa liste: her çözünürlük için en iyi video + en iyi ses eşleşmesi.

    Amaç kullanıcıyı 40 satırlık ham tabloyla boğmamak.
    """
    raise NotImplementedError("formats.short_options henüz yazılmadı")


def all_options(info: VideoInfo) -> list[FormatOption]:
    """"Daha fazla": yt-dlp'nin sunduğu tüm formatlar, filtresiz."""
    raise NotImplementedError("formats.all_options henüz yazılmadı")
