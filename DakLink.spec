# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller tarifi.

    python -m PyInstaller DakLink.spec --noconfirm

Çıktı: dist/DakLink/DakLink.exe (klasörüyle birlikte dağıtılır).

Onefile KULLANILMIYOR: FFmpeg 196 MB ve onefile her açılışta arşivi geçici
klasöre açıyor — uygulama saniyelerce açılmaz ve diske 200 MB yazardı.

Bu dosyadaki göreli yollar spec dosyasının bulunduğu klasöre göre çözülür.
Duman testinde komut satırından --add-data ile verilen göreli yol
--specpath'e göre çözülüp build'i düşürmüştü; spec dosyası bu tuzağı da
ortadan kaldırıyor.
"""

from PyInstaller.utils.hooks import collect_data_files

datas = [
    # yt-dlp'nin birleştirme için çağırdığı ikililer
    ("ffmpeg", "ffmpeg"),
    # pencere ve exe ikonu
    ("assets", "assets"),
]
# CustomTkinter tema .json'ları ve fontları yanında taşınıyor; PyInstaller
# bunları kendiliğinden bulmuyor.
datas += collect_data_files("customtkinter")


a = Analysis(
    ["daklink/__main__.py"],
    pathex=["."],
    binaries=[],
    datas=datas,
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    # urllib3'ün tarayıcı (Pyodide) desteği masaüstünde kullanılmıyor ve
    # toplanmaya çalışılırken uyarı üretiyor.
    excludes=["urllib3.contrib.emscripten"],
    noarchive=False,
    optimize=0,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="DakLink",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,  # UPX antivirüs yanlış pozitiflerini artırıyor
    # console=False: GUI uygulamasında siyah konsol penceresi açılmasın.
    # Bunun bedeli --diagnose çıktısının konsola düşmemesi; __main__.py
    # paketlenmiş hâlde dosyaya yazıp açıyor.
    console=False,
    disable_windowed_traceback=False,
    icon="assets/icon.ico",
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    name="DakLink",
)
