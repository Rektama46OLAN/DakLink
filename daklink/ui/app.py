"""Uygulama penceresi.

Şu an iskelet: gerçek ekranlar (link girişi, video kartı, ilerleme) henüz yok.
Pencere yerine ortamın durumunu gösteriyor ki ui -> core bağlantısının ayakta
olduğu görülebilsin.
"""

from __future__ import annotations

import customtkinter as ctk

from daklink import __version__
from daklink.core import diagnostics, net

WINDOW_TITLE = "DakLink"
WINDOW_SIZE = "660x460"

PROBLEM_COLOR = "#d97757"
MUTED_COLOR = "gray60"


class App(ctk.CTk):
    def __init__(self) -> None:
        super().__init__()

        self.title(WINDOW_TITLE)
        self.geometry(WINDOW_SIZE)
        self.minsize(560, 400)

        self._build()

    def _build(self) -> None:
        header = ctk.CTkLabel(
            self, text="DakLink", font=ctk.CTkFont(size=28, weight="bold")
        )
        header.pack(pady=(26, 2))

        subtitle = ctk.CTkLabel(
            self,
            text=f"v{__version__} — iskelet",
            font=ctk.CTkFont(size=13),
            text_color=MUTED_COLOR,
        )
        subtitle.pack(pady=(0, 18))

        card = ctk.CTkScrollableFrame(self)
        card.pack(fill="both", expand=True, padx=24, pady=(0, 14))
        card.grid_columnconfigure(1, weight=1)

        for index, row in enumerate(diagnostics.status_rows()):
            ctk.CTkLabel(
                card,
                text=row.label,
                anchor="w",
                font=ctk.CTkFont(size=12, weight="bold"),
            ).grid(row=index, column=0, sticky="nw", padx=(10, 12), pady=6)

            ctk.CTkLabel(
                card,
                text=row.value,
                anchor="w",
                justify="left",
                font=ctk.CTkFont(size=12),
                text_color=PROBLEM_COLOR if row.problem else MUTED_COLOR,
                wraplength=400,
            ).grid(row=index, column=1, sticky="w", padx=(0, 10), pady=6)

        footer = ctk.CTkLabel(
            self,
            text="Link ekranı, video kartı ve indirme henüz yazılmadı.",
            font=ctk.CTkFont(size=11),
            text_color="gray50",
        )
        footer.pack(pady=(0, 14))


def main() -> None:
    net.setup()
    ctk.set_appearance_mode("system")
    ctk.set_default_color_theme("blue")
    App().mainloop()
