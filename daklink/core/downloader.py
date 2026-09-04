"""İndirme — ayrı thread'de, ilerlemeyi kuyruğa yazarak.

const.md: İndirme işi ayrı bir worker thread'de çalışır. Worker, Tk
widget'larına asla doğrudan dokunmaz; ilerleme olaylarını bir `queue.Queue`'ya
yazar, UI bunu `root.after()` ile poll eder.

Aşağıdaki olay sınıfları o kuyruğun sözleşmesidir.
"""

from __future__ import annotations

import glob
import queue
import threading
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yt_dlp
from yt_dlp.utils import sanitize_filename

from daklink.core import ffmpeg, net
from daklink.core._ydl import ATTEMPTS, RETRY_DELAY, SilentLogger, clean_error, is_retryable
from daklink.core.formats import FormatOption

DEFAULT_EXT = "mp4"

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
        # Tek bayt bile indiyse baştan denemek anlamsız; yeniden deneme
        # kararı buna bakıyor.
        self.started = False

    def progress(self, data: dict[str, Any]) -> None:
        status = data.get("status")

        if status == "downloading":
            self.started = True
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


def target_path(
    title: str, option: FormatOption, dest_dir: Path, name: str | None = None
) -> Path:
    """İndirme sonucunda oluşacak dosyanın yolu.

    Çağıran bu yolla çakışma kontrolü yapar (const.md: var olan dosyanın
    üzerine yazılmaz), sonra aynı yolu `start()`'a verir. Böylece kontrol
    edilen yol ile yazılan yol aynı olur.

    `name` verilirse başlık yerine o kullanılır — kullanıcı çakışmayı
    yeniden adlandırarak çözdüğünde bu devreye girer.
    """
    ext = option.ext or DEFAULT_EXT
    base = (name or title).strip() or "video"

    # Kullanıcı uzantıyı da yazdıysa iki kez eklemeyelim.
    if base.lower().endswith(f".{ext.lower()}"):
        base = base[: -(len(ext) + 1)]

    return dest_dir / f"{sanitize_filename(base)}.{ext}"


def has_partial(target: Path) -> bool:
    """Bu hedef için yarım kalmış bir indirme var mı?

    yt-dlp yarım kalan akışları `<ad>.f<format>.<uzanti>.part` olarak
    bırakıyor ve aynı indirme tekrar başlatılınca kaldığı yerden devam
    ediyor — ölçüldü: 20 MB'ta kesilen indirme ikinci denemede sıfırdan
    değil 20 MB'tan sürdü. Bu yüzden o dosyalar silinmez; çağıran yalnızca
    kullanıcıyı bilgilendirmek için bunu sorar.
    """
    if not target.parent.is_dir():
        return False
    return any(target.parent.glob(f"{glob.escape(target.stem)}*.part"))


def _build_opts(
    option: FormatOption, target: Path, reporter: _Reporter
) -> dict[str, Any]:
    opts: dict[str, Any] = {
        "quiet": True,
        "no_warnings": True,
        "noplaylist": True,
        "logger": SilentLogger(),
        "format": option.selector,
        # Dosya adı çağıran tarafından belirlendi; yt-dlp yalnızca uzantıyı
        # koyuyor (birleştirmede ara dosyalar da bu adı taban alıyor).
        "outtmpl": str(target.parent / f"{target.stem}.%(ext)s"),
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


def _resulting_path(info: dict[str, Any], target: Path) -> Path:
    """İndirme sonrası dosyanın gerçek yolu.

    Birleştirmede uzantı beklediğimizden farklı çıkabildiği için yt-dlp'nin
    kendi bildirdiği yolu tercih ediyoruz; bildirmezse hedefe düşüyoruz.
    """
    downloads = info.get("requested_downloads") or []
    for entry in downloads:
        path = entry.get("filepath") or entry.get("_filename")
        if path:
            return Path(path)

    path = info.get("filepath") or info.get("_filename")
    return Path(path) if path else target


def _run(
    url: str,
    option: FormatOption,
    target: Path,
    events: "queue.Queue[Event]",
) -> None:
    """Worker thread'in gövdesi. Buradan asla exception kaçmaz."""
    try:
        net.setup()
        target.parent.mkdir(parents=True, exist_ok=True)

        if option.needs_merge and not ffmpeg.is_available():
            events.put(
                Failed(
                    "Bu format video ve sesi ayrı indiriyor, birleştirmek için "
                    "FFmpeg gerekiyor ama bulunamadı."
                )
            )
            return

        # const.md: var olan dosyanın üzerine yazılmaz. Çağıran bunu zaten
        # kontrol etti; buradaki kontrol araya bir şey girerse diye. Aksi
        # hâlde yt-dlp indirmeyi sessizce atlar ve kullanıcı eski dosyayı
        # yeni indirdiğini sanır.
        if target.exists():
            events.put(Failed(f"Bu dosya zaten var: {target.name}"))
            return

        events.put(_attempt_download(url, option, target, events))

    except Exception as exc:  # worker'da yakalanmayan hata UI'ı sessizce öldürür
        events.put(Failed(clean_error(str(exc))))


def _attempt_download(
    url: str,
    option: FormatOption,
    target: Path,
    events: "queue.Queue[Event]",
) -> Finished | Failed:
    """İndirmeyi dener; geçici hatalarda baştan alır.

    İndirme de sayfayı yeniden çekiyor, dolayısıyla link çözmede görülen
    geçici hatalar (sitenin sayfayı eksik göndermesi vb.) burada da çıkıyor.
    Yeniden deneme yalnızca henüz hiç veri inmemişse yapılır; yarım kalmış
    bir indirmeyi baştan almak kullanıcının indirdiğini çöpe atardı.
    """
    for attempt in range(1, ATTEMPTS + 1):
        reporter = _Reporter(events, option.filesize)
        try:
            with yt_dlp.YoutubeDL(_build_opts(option, target, reporter)) as ydl:
                info = ydl.extract_info(url, download=True)
        except Exception as exc:
            message = clean_error(str(exc))
            if attempt < ATTEMPTS and not reporter.started and is_retryable(message):
                time.sleep(RETRY_DELAY * attempt)
                continue
            return Failed(message)

        if not info:
            return Failed("İndirme tamamlanamadı.")

        return Finished(_resulting_path(info, target))

    return Failed("İndirme tamamlanamadı.")  # buraya düşülmez


def start(
    url: str,
    option: FormatOption,
    target: Path,
    events: "queue.Queue[Event]",
) -> threading.Thread:
    """İndirmeyi worker thread'de başlatır ve hemen döner.

    `target`, `target_path()` ile hesaplanmış tam dosya yoludur — çağıran
    çakışma kontrolünü onunla yaptığı için aynı yolu buraya vermelidir.

    İlerleme `events` kuyruğuna yukarıdaki olaylar olarak yazılır; çağıran
    (UI) kuyruğu periyodik olarak boşaltır. Akış her hâlükârda `Finished`
    veya `Failed` ile biter.

    Döndürülen thread daemon'dır: pencere kapatılınca uygulama asılı kalmaz.
    """
    thread = threading.Thread(
        target=_run,
        args=(url, option, target, events),
        name="daklink-download",
        daemon=True,
    )
    thread.start()
    return thread
