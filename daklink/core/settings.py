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

    defaults = Settings.defaults()
    download_dir = raw.get("download_dir")
    return Settings(
        download_dir=Path(download_dir) if download_dir else defaults.download_dir,
    )


def save(settings: Settings) -> None:
    """Ayarları diske yazar."""
    data = {key: str(value) for key, value in asdict(settings).items()}
    settings_path().write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
    )
