"""Pencere ikonu.

Ayrı bir modülde duruyor çünkü hem ana pencere hem açılan kutular kullanıyor;
`app.py`'de olsaydı `dialogs.py` ona bağlanmak için dairesel import yapardı.
"""

from __future__ import annotations

import customtkinter as ctk

from daklink.core import paths

ICON_FILE = ("assets", "icon.ico")


def apply(window: ctk.CTk | ctk.CTkToplevel) -> None:
    """Pencereye uygulama ikonunu koyar.

    CustomTkinter pencere kurulduktan bir süre sonra kendi ikonunu koyuyor;
    bir tur sonra tekrar koymazsak bizimki siliniyor. İkon bulunamazsa veya
    platform desteklemiyorsa sessizce geçilir — bunun yüzünden pencere
    açılmamazlık etmemeli.
    """
    path = paths.resource_path(*ICON_FILE)
    if not path.is_file():
        return

    def koy() -> None:
        try:
            window.iconbitmap(str(path))
        except Exception:
            pass

    koy()
    window.after(250, koy)
