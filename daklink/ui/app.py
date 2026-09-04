"""Uygulama penceresi.

notes.md akışı: link ekranı -> video kartı -> format seçimi -> indirme.

const.md: ağ işleri worker thread'de yapılır, sonuçları `queue.Queue`'ya
düşer, bu pencere kuyrukları `after()` ile boşaltır. Tk widget'larına yalnızca
buradan dokunulur.
"""

from __future__ import annotations

import queue
import re
from dataclasses import replace
from pathlib import Path

import customtkinter as ctk

from daklink import __version__
from daklink.core import (
    downloader, ffmpeg, formats, net, resolver, reveal, settings, tasks, thumbnail
)
from daklink.core.formats import FormatOption
from daklink.core.resolver import VideoInfo
from daklink.ui import dialogs, icon
from daklink.ui.video_card import VideoCard

WINDOW_TITLE = "DakLink"
WINDOW_SIZE = "720x560"
POLL_MS = 100

MUTED_COLOR = "gray60"
ERROR_COLOR = "#d97757"
OK_COLOR = "#5aa469"


def _size_text(size: float | None) -> str:
    if not size:
        return "?"
    megabytes = size / 1_048_576
    if megabytes >= 1024:
        return f"{megabytes / 1024:.1f} GB"
    if megabytes >= 1:
        return f"{megabytes:.0f} MB"
    return f"{size / 1024:.0f} KB"


def _duration_text(seconds: float | None) -> str:
    if seconds is None:
        return "?"
    minutes, secs = divmod(int(seconds), 60)
    if minutes >= 60:
        hours, minutes = divmod(minutes, 60)
        return f"{hours}sa {minutes:02d}dk"
    return f"{minutes}:{secs:02d}"


def usable_geometry(geometry: str | None, screen_w: int, screen_h: int) -> str | None:
    """Kayıtlı pencere geometrisi bu ekranda kullanılabilir mi?

    Monitör değişince eski konum ekran dışında kalabiliyor ve pencere
    görünmez oluyor. Konum ekrana sığmıyorsa yalnızca boyutu koruyoruz.
    """
    if not geometry:
        return None

    match = re.fullmatch(r"(\d+)x(\d+)([+-]\d+)([+-]\d+)", geometry)
    if not match:
        return None

    width, height, x, y = (int(part) for part in match.groups())

    # Pencerenin en azından bir kısmı ekranda kalsın.
    if -width + 100 < x < screen_w - 100 and 0 <= y < screen_h - 100:
        return geometry
    return f"{width}x{height}"


def _suggest_name(target: Path) -> str:
    """Çakışmayan bir ad önerir: "video (2)", "video (3)", ..."""
    counter = 2
    while True:
        candidate = target.with_name(f"{target.stem} ({counter}){target.suffix}")
        if not candidate.exists():
            return candidate.stem
        counter += 1


class App(ctk.CTk):
    def __init__(self) -> None:
        super().__init__()

        self.title(WINDOW_TITLE)
        self.minsize(620, 480)

        self._settings = settings.load()
        self.geometry(
            usable_geometry(
                self._settings.window_geometry,
                self.winfo_screenwidth(),
                self.winfo_screenheight(),
            )
            or WINDOW_SIZE
        )
        self.protocol("WM_DELETE_WINDOW", self._on_close)
        self._info: VideoInfo | None = None
        self._busy = False

        self._resolve_events: "queue.Queue[tasks.Result]" = queue.Queue()
        self._thumb_events: "queue.Queue[tasks.Result]" = queue.Queue()
        self._download_events: "queue.Queue[downloader.Event]" = queue.Queue()
        # Worker thread Tk'ye dokunamaz; haberler buradan geçiyor.
        self._notices: "queue.Queue[str]" = queue.Queue()

        icon.apply(self)
        self._build()
        self._poll_id: str | None = self.after(POLL_MS, self._poll)

    # --- kurulum ---------------------------------------------------------

    def _build(self) -> None:
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=24, pady=(20, 0))

        ctk.CTkLabel(
            header, text="DakLink", font=ctk.CTkFont(size=24, weight="bold")
        ).pack(side="left")

        ctk.CTkLabel(
            header, text=f"v{__version__}", font=ctk.CTkFont(size=12),
            text_color=MUTED_COLOR,
        ).pack(side="left", padx=(8, 0), pady=(8, 0))

        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.pack(fill="x", padx=24, pady=(14, 0))
        bar.grid_columnconfigure(0, weight=1)

        self._link = ctk.CTkEntry(bar, placeholder_text="Video linkini yapıştır", height=38)
        self._link.grid(row=0, column=0, sticky="ew")
        self._link.bind("<Return>", lambda _event: self._resolve())

        self._go = ctk.CTkButton(bar, text="Git", width=90, height=38, command=self._resolve)
        self._go.grid(row=0, column=1, padx=(10, 0))

        self._status = ctk.CTkLabel(
            self, text="", font=ctk.CTkFont(size=12),
            text_color=MUTED_COLOR, anchor="w", justify="left", wraplength=650,
        )
        self._status.pack(fill="x", padx=26, pady=(10, 0))

        self._card = VideoCard(self, self._start_download, self._change_folder)
        self._card.set_folder(self._settings.download_dir)

        self._progress_frame = ctk.CTkFrame(self)
        self._progress = ctk.CTkProgressBar(self._progress_frame)
        self._progress.set(0)
        self._progress.pack(fill="x", padx=14, pady=(14, 8))

        self._progress_text = ctk.CTkLabel(
            self._progress_frame, text="", font=ctk.CTkFont(size=12),
            text_color=MUTED_COLOR,
        )
        self._progress_text.pack(padx=14, pady=(0, 10))

        # İndirme bitene kadar gizli.
        self._reveal_button = ctk.CTkButton(
            self._progress_frame, text="Klasörü aç", width=120, height=28,
            font=ctk.CTkFont(size=12), fg_color="gray40", hover_color="gray30",
            command=self._reveal_finished,
        )
        self._finished_path: Path | None = None

        if not ffmpeg.is_available():
            ctk.CTkLabel(
                self,
                text=(
                    "FFmpeg bulunamadı. 360p üstü videolar video ve sesi ayrı "
                    "verdiği için indirilemez — kurulum için README'ye bak."
                ),
                font=ctk.CTkFont(size=11), text_color=ERROR_COLOR,
                wraplength=650, justify="left",
            ).pack(fill="x", padx=26, pady=(12, 0))

    # --- link çözme ------------------------------------------------------

    def _resolve(self) -> None:
        if self._busy:
            return

        url = self._link.get().strip()
        if not url:
            self._say("Önce bir link yapıştır.", error=True)
            return

        self._card.pack_forget()
        self._progress_frame.pack_forget()
        self._info = None

        self._set_resolving(True)
        self._say("Link çözülüyor...")
        tasks.run(resolver.resolve, self._resolve_events, url, self._on_retry)

    def _on_retry(self, attempt: int, total: int) -> None:
        """Worker thread'den çağrılır; yalnızca kuyruğa yazar."""
        self._notices.put(
            f"Site yanıt vermedi, tekrar deneniyor ({attempt}/{total})..."
        )

    def _set_resolving(self, resolving: bool) -> None:
        self._busy = resolving
        self._go.configure(state="disabled" if resolving else "normal",
                           text="..." if resolving else "Git")
        self._link.configure(state="disabled" if resolving else "normal")

    def _on_resolved(self, info: VideoInfo) -> None:
        self._info = info

        short = formats.short_options(info)
        everything = formats.all_options(info)

        self._card.show(info, short, everything)
        self._card.set_folder(self._settings.download_dir)
        self._card.pack(fill="x", padx=24, pady=(14, 0))

        if not short:
            self._say("Bu videoda indirilebilir bir format bulunamadı.", error=True)
        else:
            self._say(f"{len(short)} format hazır. Tümü için \"Daha fazla\" işaretle.")

        if info.thumbnail_url:
            tasks.run(thumbnail.fetch, self._thumb_events, info.thumbnail_url)

    # --- indirme ---------------------------------------------------------

    def _start_download(self, option: FormatOption) -> None:
        if self._busy or self._info is None:
            return

        target = downloader.target_path(self._info.title, option, self._settings.download_dir)

        # const.md: var olan dosyanın üzerine yazılmaz. Kullanıcı ya yeni bir
        # ad verir ya vazgeçer; verdiği ad da doluysa tekrar sorulur.
        while target.exists():
            new_name = dialogs.ask_new_name(self, target.name, _suggest_name(target))
            if new_name is None:
                self._say("İndirme iptal edildi.")
                return
            target = downloader.target_path(self._info.title, option, self._settings.download_dir, new_name)

        self._busy = True
        self._card.set_busy(True)
        self._go.configure(state="disabled")

        self._progress.set(0)
        self._reveal_button.pack_forget()
        self._finished_path = None
        self._progress_text.configure(text="Başlıyor...", text_color=MUTED_COLOR)
        self._progress_frame.pack(fill="x", padx=24, pady=(14, 0))
        if downloader.has_partial(target):
            self._say(f"Yarım kalmış indirme bulundu, kaldığı yerden devam ediliyor: {target.name}")
        else:
            self._say(f"İniyor: {target.name}")

        downloader.start(self._info.url, option, target, self._download_events)

    def _reveal_finished(self) -> None:
        if self._finished_path and not reveal.reveal(self._finished_path):
            self._say("Klasör açılamadı.", error=True)

    def _finish_download(self) -> None:
        self._busy = False
        self._card.set_busy(False)
        self._go.configure(state="normal")

    def _on_close(self) -> None:
        """Pencere boyutu ve konumu bir sonraki açılışta korunsun."""
        # Sıradaki poll iptal edilmezse pencere yok olduktan sonra tetiklenip
        # Tcl hatası basıyor.
        if self._poll_id is not None:
            self.after_cancel(self._poll_id)
            self._poll_id = None

        try:
            settings.save(replace(self._settings, window_geometry=self.geometry()))
        except OSError:
            pass  # ayar yazılamadıysa kapanışı engellemeyelim
        self.destroy()

    def _change_folder(self) -> None:
        chosen = ctk.filedialog.askdirectory(
            title="İndirme klasörü", initialdir=str(self._settings.download_dir)
        )
        if not chosen:
            return

        self._settings = replace(self._settings, download_dir=Path(chosen))
        settings.save(self._settings)
        self._card.set_folder(self._settings.download_dir)

    # --- kuyruk boşaltma -------------------------------------------------

    def _poll(self) -> None:
        self._drain_notices()
        self._drain_resolve()
        self._drain_thumbnail()
        self._drain_download()
        self._poll_id = self.after(POLL_MS, self._poll)

    def _drain_notices(self) -> None:
        while True:
            try:
                message = self._notices.get_nowait()
            except queue.Empty:
                return
            self._say(message)

    def _drain_resolve(self) -> None:
        while True:
            try:
                result = self._resolve_events.get_nowait()
            except queue.Empty:
                return

            self._set_resolving(False)
            if isinstance(result, tasks.Ok):
                self._on_resolved(result.value)
            else:
                self._say(result.message, error=True)

    def _drain_thumbnail(self) -> None:
        while True:
            try:
                result = self._thumb_events.get_nowait()
            except queue.Empty:
                return
            # Görsel gelmezse kart görselsiz kalır, akışı bozmaz.
            if isinstance(result, tasks.Ok):
                self._card.set_thumbnail(result.value)

    def _drain_download(self) -> None:
        while True:
            try:
                event = self._download_events.get_nowait()
            except queue.Empty:
                return

            if isinstance(event, downloader.Progress):
                self._show_progress(event)
            elif isinstance(event, downloader.Merging):
                self._progress.set(1)
                self._progress_text.configure(text="Video ve ses birleştiriliyor...")
            elif isinstance(event, downloader.Finished):
                self._progress.set(1)
                self._progress_text.configure(text=f"Bitti: {event.path}", text_color=OK_COLOR)
                self._say("İndirme tamamlandı.")
                self._finished_path = event.path
                self._reveal_button.pack(pady=(0, 14))
                self._finish_download()
            elif isinstance(event, downloader.Failed):
                self._progress_text.configure(text=event.message, text_color=ERROR_COLOR)
                self._say("İndirme başarısız.", error=True)
                self._finish_download()

    def _show_progress(self, event: downloader.Progress) -> None:
        ratio = event.ratio
        if ratio is None:
            self._progress.configure(mode="indeterminate")
            self._progress_text.configure(text=f"{_size_text(event.downloaded)} indi")
            return

        self._progress.configure(mode="determinate")
        self._progress.set(ratio)

        parts = [f"%{ratio * 100:.0f}", f"{_size_text(event.downloaded)} / {_size_text(event.total)}"]
        if event.speed:
            parts.append(f"{_size_text(event.speed)}/sn")
        if event.eta:
            parts.append(f"kalan {_duration_text(event.eta)}")
        self._progress_text.configure(text="   ".join(parts), text_color=MUTED_COLOR)

    # --- ortak -----------------------------------------------------------

    def _say(self, message: str, error: bool = False) -> None:
        self._status.configure(text=message, text_color=ERROR_COLOR if error else MUTED_COLOR)


def main() -> None:
    net.setup()
    ctk.set_appearance_mode("system")
    ctk.set_default_color_theme("blue")
    App().mainloop()
