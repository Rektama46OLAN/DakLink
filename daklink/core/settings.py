"""Kullanıcı ayarları.

const.md: Ayarlar `%APPDATA%/DakLink/settings.json` dosyasında tutulur.
Varsayılan indirme konumu işletim sisteminin "İndirilenler" klasörüdür.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path

from daklink.core.paths import default_download_dir, user_data_dir

SETTINGS_FILE = "settings.json"


@dataclass
class Settings:
    """Kalıcı kullanıcı ayarları."""

    download_dir: Path
    # "720x560+100+80" biçiminde Tk geometrisi. Hiç açılmamışsa None.
    window_geometry: str | None = None

    @classmethod
    def defaults(cls) -> "Settings":
        return cls(download_dir=default_download_dir())


def settings_path() -> Path:
    return user_data_dir() / SETTINGS_FILE


def load() -> Settings:
    """Ayarları diskten okur. Dosya yoksa veya bozuksa varsayılanlara döner."""
    path = settings_path()
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return Settings.defaults()

    if not isinstance(raw, dict):
        return Settings.defaults()

    defaults = Settings.defaults()
    download_dir = raw.get("download_dir")
    geometry = raw.get("window_geometry")
    return Settings(
        download_dir=Path(download_dir) if download_dir else defaults.download_dir,
        window_geometry=geometry if isinstance(geometry, str) else None,
    )


def save(settings: Settings) -> None:
    """Ayarları diske yazar."""
    data = {
        key: (None if value is None else str(value))
        for key, value in asdict(settings).items()
    }
    settings_path().write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
    )
