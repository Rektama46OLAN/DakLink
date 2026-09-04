"""Giriş noktası.

    python -m daklink              pencereyi açar
    python -m daklink --diagnose   ortam durumunu yazıp çıkar

--diagnose paketlenmiş sürümü test etmek için var: pencere açılmadan, konsola
düşen bir çıktıyla FFmpeg'in çalışıp çalışmadığı ve yt-dlp'nin bütün gelip
gelmediği görülebiliyor.
"""

import sys


def main() -> None:
    if "--diagnose" in sys.argv[1:]:
        from daklink.core import diagnostics

        print(diagnostics.as_text())
        return

    from daklink.ui.app import main as run_app

    run_app()


if __name__ == "__main__":
    main()
