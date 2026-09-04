"""Video kartı: önizleme, bilgiler, format seçimi ve indirme düğmesi.

notes.md: Link girilince metadata çekilir ve video kartı gösterilir —
thumbnail, başlık, süre, "İndir" düğmesi ve format dropdown'ı. Dropdown'da
videoya göre gerçekten mevcut olan formatlar listelenir; "Daha fazla" ile
yt-dlp'nin sunduğu tüm formatlar açılır.

Kart hangi formatın neden listelendiğini bilmez, `core.formats` ne verdiyse
onu gösterir.
"""

from __future__ import annotations

import io
from pathlib import Path
from typing import Callable

import customtkinter as ctk

from daklink.core.formats import FormatOption
from daklink.core.resolver import VideoInfo

THUMBNAIL_SIZE = (176, 99)
MUTED_COLOR = "gray60"
FOLDER_TEXT_LIMIT = 62


def _shorten(text: str, limit: int = FOLDER_TEXT_LIMIT) -> str:
    """Uzun yolu ortadan kısaltır.

    Kırpılan bir yol yanıltıcı oluyor: kullanıcı sonunu göremediği için hangi
    klasör olduğunu anlamıyor. Baş ve son birlikte durursa anlaşılıyor.
    """
    if len(text) <= limit:
        return text
    keep = (limit - 3) // 2
    return f"{text[:keep]}...{text[-keep:]}"


class VideoCard(ctk.CTkFrame):
    """Çözülmüş bir videonun kartı."""

    def __init__(
        self,
        parent: ctk.CTkBaseClass,
        on_download: Callable[[FormatOption], None],
        on_change_folder: Callable[[], None],
    ) -> None:
        super().__init__(parent)

        self._on_download = on_download
        self._on_change_folder = on_change_folder

        self._short: list[FormatOption] = []
        self._all: list[FormatOption] = []
        self._by_label: dict[str, FormatOption] = {}
        self._thumbnail: ctk.CTkImage | None = None

        self.grid_columnconfigure(1, weight=1)
        self._build()

    # --- kurulum ---------------------------------------------------------

    def _build(self) -> None:
        self._preview = ctk.CTkLabel(
            self, text="", width=THUMBNAIL_SIZE[0], height=THUMBNAIL_SIZE[1],
            fg_color="gray20", corner_radius=6,
        )
        self._preview.grid(row=0, column=0, rowspan=3, padx=(14, 14), pady=14, sticky="n")

        self._title = ctk.CTkLabel(
            self, text="", font=ctk.CTkFont(size=15, weight="bold"),
            anchor="w", justify="left", wraplength=380,
        )
        self._title.grid(row=0, column=1, sticky="w", pady=(14, 0), padx=(0, 14))

        self._meta = ctk.CTkLabel(
            self, text="", font=ctk.CTkFont(size=12),
            text_color=MUTED_COLOR, anchor="w",
        )
        self._meta.grid(row=1, column=1, sticky="w", padx=(0, 14))

        picker = ctk.CTkFrame(self, fg_color="transparent")
        picker.grid(row=2, column=1, sticky="ew", pady=(10, 0), padx=(0, 14))
        picker.grid_columnconfigure(0, weight=1)

        self._formats = ctk.CTkOptionMenu(picker, values=["—"], command=self._on_pick)
        self._formats.grid(row=0, column=0, sticky="ew")

        self._download_button = ctk.CTkButton(
            picker, text="İndir", width=110, command=self._download_clicked
        )
        self._download_button.grid(row=0, column=1, padx=(10, 0))

        self._more = ctk.CTkCheckBox(
            picker, text="Daha fazla format", command=self._refresh_formats,
            font=ctk.CTkFont(size=12), checkbox_width=18, checkbox_height=18,
        )
        self._more.grid(row=1, column=0, sticky="w", pady=(10, 0))

        folder = ctk.CTkFrame(self, fg_color="transparent")
        folder.grid(row=3, column=0, columnspan=2, sticky="ew", padx=14, pady=(12, 14))
        folder.grid_columnconfigure(0, weight=1)

        self._folder_label = ctk.CTkLabel(
            folder, text="", font=ctk.CTkFont(size=11),
            text_color=MUTED_COLOR, anchor="w",
        )
        self._folder_label.grid(row=0, column=0, sticky="ew")

        ctk.CTkButton(
            folder, text="Değiştir", width=90, height=26,
            font=ctk.CTkFont(size=11), fg_color="gray40", hover_color="gray30",
            command=self._on_change_folder,
        ).grid(row=0, column=1, padx=(10, 0))

    # --- dışarıdan ------------------------------------------------------

    def show(
        self, info: VideoInfo, short: list[FormatOption], everything: list[FormatOption]
    ) -> None:
        """Kartı yeni bir videoyla doldurur."""
        self._short, self._all = short, everything

        self._title.configure(text=info.title)
        self._meta.configure(text=" · ".join(p for p in (info.uploader, info.duration_text) if p))
        self._preview.configure(image=None, text="")
        self._thumbnail = None
        self._more.deselect()
        self._refresh_formats()

    def set_thumbnail(self, data: bytes) -> None:
        """İndirilen önizleme görselini yerleştirir.

        Görsel çözülemezse kart görselsiz kalır; indirmeyi engelleyecek bir
        durum değil.
        """
        try:
            from PIL import Image

            image = Image.open(io.BytesIO(data))
            image.load()
        except Exception:
            return

        self._thumbnail = ctk.CTkImage(light_image=image, dark_image=image, size=THUMBNAIL_SIZE)
        self._preview.configure(image=self._thumbnail, text="")

    def set_folder(self, path: Path) -> None:
        self._folder_label.configure(text=f"Kayıt yeri: {_shorten(str(path))}")

    def set_busy(self, busy: bool) -> None:
        """İndirme sürerken seçim değiştirilemesin."""
        state = "disabled" if busy else "normal"
        self._download_button.configure(state=state, text="İniyor..." if busy else "İndir")
        self._formats.configure(state=state)
        self._more.configure(state=state)

    # --- iç işleyiş ------------------------------------------------------

    def _refresh_formats(self) -> None:
        options = self._all if self._more.get() else self._short

        if not options:
            self._by_label = {}
            self._formats.configure(values=["uygun format bulunamadı"])
            self._formats.set("uygun format bulunamadı")
            self._download_button.configure(state="disabled")
            return

        # Etiketler dropdown'da anahtar görevi görüyor; çakışırsa seçim yanlış
        # formata gider.
        self._by_label = {}
        labels: list[str] = []
        for option in options:
            label = option.label
            suffix = 2
            while label in self._by_label:
                label = f"{option.label} ({suffix})"
                suffix += 1
            self._by_label[label] = option
            labels.append(label)

        self._formats.configure(values=labels, state="normal")
        self._formats.set(labels[0])
        self._download_button.configure(state="normal")

    def _on_pick(self, _label: str) -> None:
        """Dropdown seçimi; ayrıca bir iş yok, seçim indirmede okunuyor."""

    def _download_clicked(self) -> None:
        option = self._by_label.get(self._formats.get())
        if option is not None:
            self._on_download(option)
