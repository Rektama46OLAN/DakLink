"""Dosya yolu çözümü.

const.md: Tüm dosya yolları (ffmpeg, ikon, tema, vb.) tek bir `resource_path()`
fonksiyonundan geçer. Paketlemeye (PyInstaller) geçişin tüm maliyeti burada
toplanır — bu dosya dışında `sys._MEIPASS` geçmez.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

APP_NAME = "DakLink"


def is_frozen() -> bool:
    """PyInstaller ile paketlenmiş hâlde mi çalışıyoruz?"""
    return getattr(sys, "frozen", False)


def resource_path(*parts: str) -> Path:
    """Uygulamayla birlikte gelen bir dosyanın yolunu verir.

    Kaynaktan çalışırken proje köküne, paketlenmiş hâlde PyInstaller'ın açtığı
    geçici klasöre göre çözer.
    """
    if is_frozen():
        base = Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent))
    else:
        base = Path(__file__).resolve().parents[2]
    return base.joinpath(*parts)


def user_data_dir() -> Path:
    """Ayarların tutulduğu, kullanıcıya ait yazılabilir klasör.

    Windows'ta `%APPDATA%/DakLink`. Klasör yoksa oluşturulur.
    """
    if sys.platform == "win32":
        base = Path(os.environ.get("APPDATA", Path.home() / "AppData" / "Roaming"))
    elif sys.platform == "darwin":
        base = Path.home() / "Library" / "Application Support"
    else:
        base = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))

    path = base / APP_NAME
    path.mkdir(parents=True, exist_ok=True)
    return path


def default_download_dir() -> Path:
    """İşletim sisteminin "İndirilenler" klasörü.

    Windows'ta klasör taşınmış olabileceği için (OneDrive vb.) önce kayıt
    defterindeki gerçek konuma bakılır, bulunamazsa `~/Downloads`'a düşülür.
    """
    if sys.platform == "win32":
        try:
            import winreg

            key = r"SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\Shell Folders"
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key) as handle:
                # {374DE290-...} = Downloads known folder GUID
                value, _ = winreg.QueryValueEx(handle, "{374DE290-123F-4565-9164-39C4925E467B}")
            candidate = Path(os.path.expandvars(value))
            if candidate.is_dir():
                return candidate
        except OSError:
            pass

    return Path.home() / "Downloads"
