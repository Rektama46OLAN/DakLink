"""Dağıtılabilir paketi üretir.

    python build.py

Çıktı proje klasörüne DEĞİL, OneDrive dışındaki yerel bir klasöre yazılır.
Sebebi yaşanmış: proje OneDrive altında duruyor ve 290 MB'lık build çıktısı
senkronize edilmeye başlıyor. OneDrive dosyaları yüklerken kilitliyor,
PyInstaller da bir sonraki build'de onları silemeyip `PermissionError:
[WinError 5] Erişim engellendi` ile düşüyor. Üstelik her build OneDrive
kotasından 290 MB yiyor.
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent
SPEC = PROJECT_DIR / "DakLink.spec"
APP_NAME = "DakLink"


def output_root() -> Path:
    """Build çıktılarının kökü — kullanıcının yerel (senkronize edilmeyen) alanı."""
    if sys.platform == "win32":
        base = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
    else:
        base = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache"))
    return base / APP_NAME / "build"


def main() -> int:
    root = output_root()
    dist, work = root / "dist", root / "work"
    dist.mkdir(parents=True, exist_ok=True)

    command = [
        sys.executable, "-m", "PyInstaller", str(SPEC),
        "--noconfirm",
        "--distpath", str(dist),
        "--workpath", str(work),
    ]

    print(f"paket  -> {dist / APP_NAME}")
    print(f"ara     -> {work}\n")

    result = subprocess.run(command, cwd=PROJECT_DIR)
    if result.returncode != 0:
        print("\nbuild başarısız.", file=sys.stderr)
        return result.returncode

    exe = dist / APP_NAME / f"{APP_NAME}.exe"
    total = sum(f.stat().st_size for f in (dist / APP_NAME).rglob("*") if f.is_file())
    print(f"\nhazır: {exe}")
    print(f"boyut: {total / 1_048_576:.0f} MB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
