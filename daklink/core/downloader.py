"""İndirme — ayrı thread'de, ilerlemeyi kuyruğa yazarak.

const.md: İndirme işi ayrı bir worker thread'de çalışır. Worker, Tk
widget'larına asla doğrudan dokunmaz; ilerleme olaylarını bir `queue.Queue`'ya
yazar, UI bunu `root.after()` ile poll eder.

Aşağıdaki olay sınıfları o kuyruğun sözleşmesidir.
"""

from __future__ import annotations

import queue
from dataclasses import dataclass
from pathlib import Path

from daklink.core.formats import FormatOption


@dataclass(frozen=True)
class Progress:
    """İndirme sürüyor."""

    downloaded: int          # bayt
    total: int | None        # bayt, bilinmiyorsa None
    speed: float | None      # bayt/sn
    eta: int | None          # saniye


@dataclass(frozen=True)
class Merging:
    """İndirme bitti, FFmpeg video ve sesi birleştiriyor."""


@dataclass(frozen=True)
class Finished:
    """İndirme başarıyla tamamlandı."""

    path: Path


@dataclass(frozen=True)
class Failed:
    """İndirme başarısız oldu."""

    message: str


Event = Progress | Merging | Finished | Failed


def start(
    url: str,
    option: FormatOption,
    dest_dir: Path,
    events: "queue.Queue[Event]",
) -> None:
    """İndirmeyi worker thread'de başlatır ve hemen döner.

    İlerleme `events` kuyruğuna yukarıdaki olaylar olarak yazılır. Çağıran
    (UI) kuyruğu periyodik olarak boşaltır.
    """
    raise NotImplementedError("downloader.start henüz yazılmadı")
