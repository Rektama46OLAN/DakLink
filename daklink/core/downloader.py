"""İndirme — ayrı thread'de, ilerlemeyi kuyruğa yazarak.

const.md: İndirme işi ayrı bir worker thread'de çalışır. Worker, Tk
widget'larına asla doğrudan dokunmaz; ilerleme olaylarını bir `queue.Queue`'ya
yazar, UI bunu `root.after()` ile poll eder.

Aşağıdaki olay sınıfları o kuyruğun sözleşmesidir.
"""

from __future__ import annotations

import queue
import threading
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yt_dlp

from daklink.core import ffmpeg, net
from daklink.core._ydl import SilentLogger, clean_error
from daklink.core.formats import FormatOption

# Progress hook saniyede onlarca kez tetikleniyor. Kuyruğu boş yere
# şişirmemek için ilerleme olayları bu aralıkla gönderilir; UI zaten daha
# seyrek çiziyor.
_EVENT_INTERVAL = 0.1


@dataclass(frozen=True)
class Progress:
    """İndirme sürüyor."""

    downloaded: int          # bayt
    total: int | None        # bayt, bilinmiyorsa None
    speed: float | None      # bayt/sn
    eta: int | None          # saniye

    @property
    def ratio(self) -> float | None:
        """0.0-1.0 arası oran; toplam bilinmiyorsa None."""
        if not self.total:
            return None
        return min(self.downloaded / self.total, 1.0)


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


class _Reporter:
    """yt-dlp hook'larını olaylara çevirir.

    Video ve ses ayrı indirildiği için progress hook iki kez 0'dan 100'e
    çıkar. Kullanıcıya tek bir ilerleme göstermek adına biten akışların
    boyutu biriktirilip üstüne mevcut akışın ilerlemesi ekleniyor.
    """

    def __init__(self, events: "queue.Queue[Event]", expected_total: int | None) -> None:
        self._events = events
        self._expected_total = expected_total
        self._completed = 0
        self._last_sent = 0.0

    def progress(self, data: dict[str, Any]) -> None:
        status = data.get("status")

        if status == "downloading":
            self._on_downloading(data)
        elif status == "finished":
            # Bu akış bitti; boyutunu sabit paya ekle.
            self._completed += self._stream_total(data) or 0
            self._last_sent = 0.0
            # Kısıtlama yüzünden son ilerleme yutulmuş olabilir. Çubuk bu
            # akışın gerçek bitiş değerinde dursun ki iki akışlı indirmede
            # video bitip ses başlarken geriye zıplamasın.
            self._events.put(
                Progress(
                    downloaded=self._completed,
                    total=self._expected_total or self._completed,
                    speed=None,
                    eta=None,
                )
            )

    def postprocess(self, data: dict[str, Any]) -> None:
        if data.get("postprocessor") == "Merger" and data.get("status") == "started":
            self._events.put(Merging())

    def _on_downloading(self, data: dict[str, Any]) -> None:
        now = time.monotonic()
        if now - self._last_sent < _EVENT_INTERVAL:
            return
        self._last_sent = now

        downloaded = self._completed + (data.get("downloaded_bytes") or 0)
        # Formattan gelen toplam daha güvenilir; yoksa akış tahminleriyle
        # idare ediyoruz.
        total = self._expected_total
        if not total:
            stream_total = self._stream_total(data)
            total = self._completed + stream_total if stream_total else None

        self._events.put(
            Progress(
                downloaded=downloaded,
                total=total,
                speed=data.get("speed"),
                eta=data.get("eta"),
            )
        )

    @staticmethod
    def _stream_total(data: dict[str, Any]) -> int | None:
        total = (
            data.get("total_bytes")
            or data.get("total_bytes_estimate")
            or data.get("downloaded_bytes")
        )
        return int(total) if total else None


def _build_opts(
    option: FormatOption, dest_dir: Path, reporter: _Reporter
) -> dict[str, Any]:
    opts: dict[str, Any] = {
        "quiet": True,
        "no_warnings": True,
        "noplaylist": True,
        "logger": SilentLogger(),
        "format": option.selector,
        "outtmpl": str(dest_dir / "%(title)s.%(ext)s"),
        # Windows'ta dosya adında kullanılamayan karakterleri temizler.
        # restrictfilenames kullanmıyoruz; o Türkçe harfleri de siliyor.
        "windowsfilenames": True,
        "progress_hooks": [reporter.progress],
        "postprocessor_hooks": [reporter.postprocess],
    }

    if option.needs_merge and option.ext:
        opts["merge_output_format"] = option.ext

    binary = ffmpeg.ffmpeg_path()
    if binary:
        opts["ffmpeg_location"] = str(binary)

    return opts


def _resulting_path(info: dict[str, Any], dest_dir: Path) -> Path:
    """İndirme sonrası dosyanın gerçek yolu.

    Birleştirme yapıldığında dosya adı ve uzantısı değişebildiği için
    yt-dlp'nin kendi bildirdiği yolu kullanıyoruz.
    """
    downloads = info.get("requested_downloads") or []
    for entry in downloads:
        path = entry.get("filepath") or entry.get("_filename")
        if path:
            return Path(path)

    path = info.get("filepath") or info.get("_filename")
    return Path(path) if path else dest_dir


def _run(
    url: str,
    option: FormatOption,
    dest_dir: Path,
    events: "queue.Queue[Event]",
) -> None:
    """Worker thread'in gövdesi. Buradan asla exception kaçmaz."""
    try:
        net.setup()
        dest_dir.mkdir(parents=True, exist_ok=True)

        if option.needs_merge and not ffmpeg.is_available():
            events.put(
                Failed(
                    "Bu format video ve sesi ayrı indiriyor, birleştirmek için "
                    "FFmpeg gerekiyor ama bulunamadı."
                )
            )
            return

        reporter = _Reporter(events, option.filesize)
        with yt_dlp.YoutubeDL(_build_opts(option, dest_dir, reporter)) as ydl:
            info = ydl.extract_info(url, download=True)

        if not info:
            events.put(Failed("İndirme tamamlanamadı."))
            return

        events.put(Finished(_resulting_path(info, dest_dir)))

    except Exception as exc:  # worker'da yakalanmayan hata UI'ı sessizce öldürür
        events.put(Failed(clean_error(str(exc))))


def start(
    url: str,
    option: FormatOption,
    dest_dir: Path,
    events: "queue.Queue[Event]",
) -> threading.Thread:
    """İndirmeyi worker thread'de başlatır ve hemen döner.

    İlerleme `events` kuyruğuna yukarıdaki olaylar olarak yazılır; çağıran
    (UI) kuyruğu periyodik olarak boşaltır. Akış her hâlükârda `Finished`
    veya `Failed` ile biter.

    Döndürülen thread daemon'dır: pencere kapatılınca uygulama asılı kalmaz.
    """
    thread = threading.Thread(
        target=_run,
        args=(url, option, dest_dir, events),
        name="daklink-download",
        daemon=True,
    )
    thread.start()
    return thread
