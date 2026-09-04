"""Kullanıcıya soru soran küçük pencereler."""

from __future__ import annotations

import customtkinter as ctk

from daklink.ui import icon

MUTED_COLOR = "gray60"
WARNING_COLOR = "#d97757"


class _NameDialog(ctk.CTkToplevel):
    """Dosya çakışmasında yeni ad soran kutu.

    const.md: var olan dosyanın üzerine yazılmaz. Bu yüzden kutuda yalnızca
    iki çıkış var — yeni bir ad vermek ya da vazgeçmek.
    """

    def __init__(self, parent: ctk.CTk, existing_name: str, suggestion: str) -> None:
        super().__init__(parent)

        self.result: str | None = None

        self.title("Dosya zaten var")
        self.geometry("460x230")
        self.resizable(False, False)
        self.transient(parent)

        icon.apply(self)

        ctk.CTkLabel(
            self,
            text="Hedef klasörde zaten böyle bir dosya var",
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color=WARNING_COLOR,
        ).pack(pady=(22, 6), padx=20)

        ctk.CTkLabel(
            self,
            text=existing_name,
            font=ctk.CTkFont(size=12),
            text_color=MUTED_COLOR,
            wraplength=410,
        ).pack(pady=(0, 14), padx=20)

        ctk.CTkLabel(
            self, text="Yeni dosya adı:", font=ctk.CTkFont(size=12), anchor="w"
        ).pack(fill="x", padx=24)

        self._entry = ctk.CTkEntry(self, height=34)
        self._entry.insert(0, suggestion)
        self._entry.pack(fill="x", padx=24, pady=(4, 16))
        self._entry.bind("<Return>", lambda _event: self._accept())
        self._entry.bind("<Escape>", lambda _event: self._cancel())

        buttons = ctk.CTkFrame(self, fg_color="transparent")
        buttons.pack(fill="x", padx=24, pady=(0, 18))

        ctk.CTkButton(
            buttons, text="Vazgeç", width=110, fg_color="gray40",
            hover_color="gray30", command=self._cancel,
        ).pack(side="right", padx=(8, 0))

        ctk.CTkButton(
            buttons, text="Bu adla indir", width=140, command=self._accept
        ).pack(side="right")

        self.protocol("WM_DELETE_WINDOW", self._cancel)

        # Modal: kutu kapanana kadar ana pencere tıklanamaz.
        self.after(100, self._entry.focus_set)
        self.grab_set()

    def _accept(self) -> None:
        name = self._entry.get().strip()
        if not name:
            return
        self.result = name
        self.destroy()

    def _cancel(self) -> None:
        self.result = None
        self.destroy()


def ask_new_name(parent: ctk.CTk, existing_name: str, suggestion: str) -> str | None:
    """Yeni dosya adını sorar. Vazgeçilirse None döner."""
    dialog = _NameDialog(parent, existing_name, suggestion)
    parent.wait_window(dialog)
    return dialog.result
