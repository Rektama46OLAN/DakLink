"""Uygulama penceresi.

Şu an iskelet: gerçek ekranlar (link girişi, video kartı, ilerleme) henüz yok.
Pencere yerine ortamın durumunu gösteriyor ki ui -> core bağlantısının ayakta
olduğu görülebilsin.
"""

from __future__ import annotations

import sys

import customtkinter as ctk

from daklink import __version__
from daklink.core import ffmpeg, net, settings

WINDOW_TITLE = "DakLink"
WINDOW_SIZE = "560x420"


def _package_version(name: str) -> str:
    try:
        from importlib.metadata import version

        return version(name)
    except Exception:
        return "?"


def _status_rows() -> list[tuple[str, str, bool]]:
    """(etiket, değer, sorun_var_mı) üçlüleri."""
    ffmpeg_bin = ffmpeg.ffmpeg_path()
    current = settings.load()

    return [
        ("Python", f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}", False),
        ("CustomTkinter", _package_version("customtkinter"), False),
        ("yt-dlp", _package_version("yt-dlp"), False),
        ("FFmpeg", str(ffmpeg_bin) if ffmpeg_bin else "bulunamadı — henüz paketlenmedi", ffmpeg_bin is None),
        ("İndirme klasörü", str(current.download_dir), False),
        ("Ayarlar", str(settings.settings_path()), False),
    ]


class App(ctk.CTk):
    def __init__(self) -> None:
        super().__init__()

        self.title(WINDOW_TITLE)
        self.geometry(WINDOW_SIZE)
        self.minsize(480, 360)

        self._build()

    def _build(self) -> None:
        header = ctk.CTkLabel(
            self,
            text="DakLink",
            font=ctk.CTkFont(size=28, weight="bold"),
        )
        header.pack(pady=(28, 2))

        subtitle = ctk.CTkLabel(
            self,
            text=f"v{__version__} — iskelet",
            font=ctk.CTkFont(size=13),
            text_color="gray60",
        )
        subtitle.pack(pady=(0, 20))

        card = ctk.CTkFrame(self)
        card.pack(fill="both", expand=True, padx=24, pady=(0, 16))
        card.grid_columnconfigure(1, weight=1)

        for row, (label, value, problem) in enumerate(_status_rows()):
            ctk.CTkLabel(
                card, text=label, anchor="w", font=ctk.CTkFont(size=12, weight="bold")
            ).grid(row=row, column=0, sticky="w", padx=(16, 12), pady=8)

            ctk.CTkLabel(
                card,
                text=value,
                anchor="w",
                font=ctk.CTkFont(size=12),
                text_color="#d97757" if problem else "gray60",
                wraplength=320,
                justify="left",
            ).grid(row=row, column=1, sticky="w", padx=(0, 16), pady=8)

        footer = ctk.CTkLabel(
            self,
            text="Link ekranı, video kartı ve indirme henüz yazılmadı.",
            font=ctk.CTkFont(size=11),
            text_color="gray50",
        )
        footer.pack(pady=(0, 16))


def main() -> None:
    net.setup()
    ctk.set_appearance_mode("system")
    ctk.set_default_color_theme("blue")
    App().mainloop()
