"""Ortam durumu.

Paketlenmiş bir GUI uygulamasında konsol yoktur; bir şey çalışmadığında
"bende çalışıyordu" ile "sende ne var" arasındaki farkı görebilmek için tek
yerden toplanmış bir durum listesi gerekir. Aynı liste hem durum ekranında
hem `python -m daklink --diagnose` çıktısında kullanılır.

const.md: bu katman Tkinter bilmez.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass

from daklink import __version__
from daklink.core import ffmpeg, paths, settings


@dataclass(frozen=True)
class Row:
    """Durum listesinde tek satır."""

    label: str
    value: str
    problem: bool = False


def _package_version(name: str) -> str:
    """Kurulu paketin sürümü.

    Paketlenmiş hâlde dağıtım bilgisi (dist-info) yanımızda gelmeyebilir;
    o durumda sürüm bilinmez ama bu bir sorun değildir.
    """
    try:
        from importlib.metadata import version

        return version(name)
    except Exception:
        return "?"


def _python_version() -> str:
    info = sys.version_info
    return f"{info.major}.{info.minor}.{info.micro}"


def _extractor_count() -> tuple[str, bool]:
    """Yüklenebilen yt-dlp extractor sayısı.

    yt-dlp extractor'larını dinamik import ettiği için paketleyiciler bunları
    gözden kaçırabiliyor. Sayı sıfırsa veya import patlıyorsa hiçbir site
    çözülemez; kütüphanenin varlığı bunu göstermez, saymak gösterir.
    """
    try:
        from yt_dlp.extractor import list_extractors

        count = len(list_extractors())
    except Exception as exc:
        return f"yüklenemedi ({type(exc).__name__})", True
    return f"{count} adet", count == 0


def status_rows() -> list[Row]:
    """Gösterilecek durum satırları."""
    current = settings.load()
    binary = ffmpeg.ffmpeg_path()
    ffmpeg_version = ffmpeg.version()

    if ffmpeg_version:
        ffmpeg_value, ffmpeg_problem = f"{ffmpeg_version} — {binary}", False
    elif binary:
        # Dosya yerinde ama çalışmıyor: paketlemede en çok bu tür hata çıkar.
        ffmpeg_value, ffmpeg_problem = f"çalıştırılamadı — {binary}", True
    else:
        ffmpeg_value, ffmpeg_problem = "bulunamadı", True

    return [
        Row("DakLink", __version__),
        Row("Çalışma biçimi", "paketlenmiş" if paths.is_frozen() else "kaynaktan"),
        Row("Python", _python_version()),
        Row("CustomTkinter", _package_version("customtkinter")),
        Row("yt-dlp", _package_version("yt-dlp")),
        Row("yt-dlp extractor", *_extractor_count()),
        Row("FFmpeg", ffmpeg_value, ffmpeg_problem),
        Row("Kaynak kökü", str(paths.resource_path())),
        Row("İndirme klasörü", str(current.download_dir)),
        Row("Ayarlar", str(settings.settings_path())),
    ]


def as_text() -> str:
    """Durumu düz metin olarak verir (--diagnose çıktısı)."""
    rows = status_rows()
    width = max(len(row.label) for row in rows)
    return "\n".join(
        f"{row.label.ljust(width)} : {row.value}{'  <-- SORUN' if row.problem else ''}"
        for row in rows
    )
