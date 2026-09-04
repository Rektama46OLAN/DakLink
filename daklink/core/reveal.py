"""İndirilen dosyayı işletim sisteminin dosya yöneticisinde gösterir.

const.md: bu katman Tkinter bilmez. Burada yapılan iş işletim sistemiyle
konuşmak, arayüzle değil.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

# Windows'ta --windowed paketlenmiş uygulamadan subprocess çağrısı ekranda
# siyah bir konsol penceresi açar; bu bayrak onu engeller.
_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def reveal(path: Path) -> bool:
    """Dosyayı klasöründe seçili hâlde açar. Başarılıysa True.

    Dosya silinmiş olabilir (kullanıcı indirdikten sonra taşımış olabilir);
    o durumda klasörü açmakla yetiniyoruz.
    """
    target = path if path.exists() else path.parent
    if not target.exists():
        return False

    try:
        if sys.platform == "win32":
            if target.is_file():
                # /select dosyayı klasörde seçili gösterir.
                subprocess.run(
                    ["explorer", "/select,", str(target)], creationflags=_NO_WINDOW
                )
            else:
                subprocess.run(["explorer", str(target)], creationflags=_NO_WINDOW)
        elif sys.platform == "darwin":
            subprocess.run(["open", "-R" if target.is_file() else "", str(target)])
        else:
            subprocess.run(["xdg-open", str(target if target.is_dir() else target.parent)])
    except OSError:
        return False

    return True
