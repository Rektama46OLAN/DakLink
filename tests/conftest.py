"""Testlerin ortak altyapısı.

`tests/data/` altındaki dosyalar gerçek sitelerden bir kez alınmış format
tablolarıdır. Testler ağa çıkmaz: hata ayıklarken en çok vakit alan şey
sitelerin o anki davranışıydı, testlerin ona bağlı olmasını istemiyoruz.

Tablolar alınırken imzalı/uzun URL alanları çıkarıldı — dosyalar küçük kalsın
ve depoya süresi dolmuş token girmesin diye.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from daklink.core.resolver import VideoInfo

DATA_DIR = Path(__file__).parent / "data"


def load_video(name: str) -> VideoInfo:
    """Kayıtlı tabloyu `VideoInfo` olarak verir."""
    raw = json.loads((DATA_DIR / f"{name}.json").read_text(encoding="utf-8"))
    return VideoInfo(
        url="https://example.invalid/video",
        title=raw["title"],
        duration=raw["duration"],
        thumbnail_url=None,
        uploader=raw["uploader"],
        raw_formats=raw["raw_formats"],
    )


def make_video(formats: list[dict[str, Any]], title: str = "Test videosu") -> VideoInfo:
    """Elle kurulmuş bir format tablosundan `VideoInfo` üretir."""
    return VideoInfo(
        url="https://example.invalid/video",
        title=title,
        duration=42,
        thumbnail_url=None,
        uploader="Test",
        raw_formats=formats,
    )


@pytest.fixture
def youtube_4k() -> VideoInfo:
    """4K/60fps, 53 format: video-only akışlar, HLS kopyaları, -drc sesler."""
    return load_video("youtube_4k")


@pytest.fixture
def youtube_kisa() -> VideoInfo:
    """240p'lik kısa video, 24 format. Dosyalar 1 MB'ın altında."""
    return load_video("youtube_kisa")


@pytest.fixture
def x_twitter() -> VideoInfo:
    """Hazır mp4'ler; codec alanları hiç gelmiyor."""
    return load_video("x_twitter")


@pytest.fixture
def tiktok() -> VideoInfo:
    """h264 birleşik + h265 video-only + mp3 ses + filigranlı `download`."""
    return load_video("tiktok")
