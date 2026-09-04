"""Giriş noktası.

    python -m daklink              pencereyi açar
    python -m daklink --diagnose   ortam durumunu yazıp çıkar

--diagnose, bir şey çalışmadığında "sende ne var" sorusunu cevaplamak için.
Paketlenmiş sürümde konsol olmadığından çıktı exe'nin yanına dosya olarak
yazılır ve açılır; kaynaktan çalışırken doğrudan konsola basılır.
"""

import sys

DIAGNOSE_FILE = "daklink-tani.txt"


def _diagnose() -> None:
    from daklink.core import diagnostics, paths

    text = diagnostics.as_text()

    # --windowed paketlenmiş uygulamada stdout yoktur; print() patlar.
    if sys.stdout is not None:
        print(text)

    if not paths.is_frozen():
        return

    # Exe'nin yanına yazmıyoruz: Program Files'a kurulursa orası yazılabilir
    # değil. Ayarların yanı her zaman yazılabilir.
    target = paths.user_data_dir() / DIAGNOSE_FILE
    # utf-8-sig: Not Defteri BOM'suz UTF-8'i her zaman tanımıyor, Türkçe
    # karakterler bozuk görünüyor.
    target.write_text(text, encoding="utf-8-sig")

    try:
        import os

        os.startfile(target)  # kullanıcı görebilsin
    except Exception:
        pass


def main() -> None:
    if "--diagnose" in sys.argv[1:]:
        _diagnose()
        return

    from daklink.ui.app import main as run_app

    run_app()


if __name__ == "__main__":
    main()
