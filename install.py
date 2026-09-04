"""Uygulamayı bilgisayara kurar ve Başlat Menüsü'ne ekler.

    python install.py               derler ve kurar
    python install.py --skip-build  mevcut paketi kurar, derlemez
    python install.py --uninstall   kaldırır

Kurulumdan sonra Windows aramasına "daklink" yazıp uygulamaya ulaşılır.
Arama kutusu Başlat Menüsü kısayollarını indekslediği için tek gereken oraya
bir `.lnk` koymak.

Kurulum yeri `%LOCALAPPDATA%\\Programs\\DakLink`: Windows'ta kullanıcıya özel
kurulumların standart yeri (VS Code da oraya kuruluyor) ve yönetici yetkisi
istemiyor. Build çıktısına kısayol verilmiyor, çünkü orası her derlemede
silinip yeniden yazılıyor — kısayol kırılırdı.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

APP_NAME = "DakLink"
PROJECT_DIR = Path(__file__).resolve().parent


def install_dir() -> Path:
    base = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
    return base / "Programs" / APP_NAME


def start_menu_dir() -> Path:
    base = Path(os.environ.get("APPDATA", Path.home() / "AppData" / "Roaming"))
    return base / "Microsoft" / "Windows" / "Start Menu" / "Programs"


def shortcut_path() -> Path:
    return start_menu_dir() / f"{APP_NAME}.lnk"


def _build_output() -> Path:
    """build.py'nin yazdığı klasör."""
    from build import output_root

    return output_root() / "dist" / APP_NAME


def _create_shortcut(target: Path) -> None:
    """Başlat Menüsü kısayolunu oluşturur.

    PowerShell'in WScript.Shell COM nesnesi kullanılıyor; .lnk yazmak için
    ek bir Python paketi (pywin32) gerekmesin diye.
    """
    link = shortcut_path()
    link.parent.mkdir(parents=True, exist_ok=True)

    script = (
        "$s = (New-Object -ComObject WScript.Shell).CreateShortcut('{link}');"
        "$s.TargetPath = '{target}';"
        "$s.WorkingDirectory = '{workdir}';"
        "$s.IconLocation = '{target}';"
        "$s.Description = 'Video linkini çözüp indiren masaüstü uygulaması';"
        "$s.Save()"
    ).format(link=link, target=target, workdir=target.parent)

    subprocess.run(
        ["powershell", "-NoProfile", "-NonInteractive", "-Command", script],
        check=True,
        capture_output=True,
    )


def install(skip_build: bool = False) -> int:
    source = _build_output()

    # Her kurulumda yeniden derleniyor. Önceden "paket yoksa derle" idi ve
    # bu sessizce eski sürümü kuruyordu: kod değiştirilip install.py
    # çalıştırıldığında değişiklikler gelmiyordu.
    if skip_build and source.is_dir():
        print("derleme atlandı, mevcut paket kuruluyor.\n")
    else:
        import build

        if build.main() != 0:
            return 1
        print()

    # Derleme "başardım" deyip çıktı üretmemiş olabilir; ham bir
    # FileNotFoundError yerine ne olduğunu söyleyelim.
    if not source.is_dir():
        print(f"paket bulunamadı: {source}", file=sys.stderr)
        return 1

    target_dir = install_dir()
    exe = target_dir / f"{APP_NAME}.exe"

    # Çalışan uygulama dosyaları kilitler; anlaşılır bir hata verelim.
    try:
        if target_dir.exists():
            shutil.rmtree(target_dir)
        shutil.copytree(source, target_dir)
    except PermissionError:
        print(
            f"kurulum yapılamadı: {target_dir} kilitli.\n"
            f"{APP_NAME} açıksa kapatıp tekrar dene.",
            file=sys.stderr,
        )
        return 1

    _create_shortcut(exe)

    print(f"kuruldu   : {exe}")
    print(f"kısayol   : {shortcut_path()}")
    print(f'\nWindows aramasına "{APP_NAME.lower()}" yazarak açabilirsin.')
    return 0


def uninstall() -> int:
    silinen = []

    link = shortcut_path()
    if link.exists():
        link.unlink()
        silinen.append(str(link))

    target_dir = install_dir()
    if target_dir.exists():
        try:
            shutil.rmtree(target_dir)
        except PermissionError:
            print(
                f"kaldırılamadı: {target_dir} kilitli. {APP_NAME} açıksa kapat.",
                file=sys.stderr,
            )
            return 1
        silinen.append(str(target_dir))

    if not silinen:
        print("kurulu değil.")
    else:
        for yol in silinen:
            print(f"silindi: {yol}")

    # Ayarlar ve tanı dosyası bilerek bırakılıyor: kullanıcının indirme
    # klasörü tercihi yeniden kurulumda kaybolmasın.
    print("\nayarlar korundu: %APPDATA%\\DakLink")
    return 0


def main() -> int:
    if sys.platform != "win32":
        print("bu betik yalnızca Windows için.", file=sys.stderr)
        return 1

    args = sys.argv[1:]
    if "--uninstall" in args:
        return uninstall()
    return install(skip_build="--skip-build" in args)


if __name__ == "__main__":
    raise SystemExit(main())
