"""İndirme testleri.

Ağa çıkmadan test edilebilen kısım: hedef dosya adının hesaplanması ve
"dosya zaten var" koruması. İndirmenin kendisi ağ gerektirdiği için burada
yer almıyor.
"""

from __future__ import annotations

import queue
from pathlib import Path

import pytest

from daklink.core import downloader
from daklink.core.formats import FormatOption


def option(ext: str = "mp4", needs_merge: bool = False) -> FormatOption:
    return FormatOption(
        selector="v", label="test", height=720, ext=ext,
        filesize=1_000_000, needs_merge=needs_merge,
    )


# --- hedef dosya adı ------------------------------------------------------


def test_baslik_ve_uzantidan_ad_uretir(tmp_path):
    hedef = downloader.target_path("Bir video", option(), tmp_path)
    assert hedef == tmp_path / "Bir video.mp4"


def test_windowsta_kullanilamayan_karakterleri_temizler(tmp_path):
    """Silmiyor, benzerleriyle değiştiriyor; ad okunur kalıyor."""
    hedef = downloader.target_path('Video: adı? <bak>', option(), tmp_path)
    assert not set(hedef.name) & set('\\/:*?"<>|')
    assert "Video" in hedef.name and "adı" in hedef.name


def test_verilen_ad_basligin_yerine_gecer(tmp_path):
    hedef = downloader.target_path("Başlık", option(), tmp_path, "kendi adım")
    assert hedef.name == "kendi adım.mp4"


def test_kullanici_uzantiyi_da_yazarsa_iki_kez_eklenmez(tmp_path):
    hedef = downloader.target_path("Başlık", option(), tmp_path, "kendi adım.mp4")
    assert hedef.name == "kendi adım.mp4"


def test_bos_ad_verilirse_yedek_ada_duser(tmp_path):
    hedef = downloader.target_path("Başlık", option(), tmp_path, "   ")
    assert hedef.name == "video.mp4"


def test_uzanti_bilinmiyorsa_mp4_varsayilir(tmp_path):
    bilinmeyen = FormatOption("v", "test", 720, None, None, False)
    assert downloader.target_path("Video", bilinmeyen, tmp_path).suffix == ".mp4"


def test_birlestirme_konteyneri_uzanti_olur(tmp_path):
    hedef = downloader.target_path("Video", option(ext="mkv", needs_merge=True), tmp_path)
    assert hedef.suffix == ".mkv"


# --- var olan dosya koruması ----------------------------------------------


def _tek_olay(hedef, secenek) -> downloader.Event:
    olaylar: "queue.Queue[downloader.Event]" = queue.Queue()
    downloader.start("https://example.invalid/video", secenek, hedef, olaylar)
    return olaylar.get(timeout=10)


def test_var_olan_dosyanin_uzerine_yazmaz(tmp_path):
    """const.md: üzerine yazma yok. yt-dlp'nin varsayılanı sessizce atlamak
    olduğu için kullanıcı eski dosyayı yeni indirdiğini sanıyordu."""
    hedef = tmp_path / "Video.mp4"
    hedef.write_bytes(b"eski icerik")

    olay = _tek_olay(hedef, option())

    assert isinstance(olay, downloader.Failed)
    assert "zaten var" in olay.message
    assert hedef.read_bytes() == b"eski icerik"


def test_birlestirme_gerekiyorsa_ffmpeg_yoksa_anlasilir_hata(tmp_path, monkeypatch):
    """İndirme başlamadan, sebebi söylenerek durmalı."""
    monkeypatch.setattr(downloader.ffmpeg, "is_available", lambda: False)

    olay = _tek_olay(tmp_path / "Video.mkv", option(ext="mkv", needs_merge=True))

    assert isinstance(olay, downloader.Failed)
    assert "FFmpeg" in olay.message


# --- ilerleme oranı -------------------------------------------------------


@pytest.mark.parametrize(
    "indirilen, toplam, beklenen",
    [
        (0, 100, 0.0),
        (50, 100, 0.5),
        (100, 100, 1.0),
        (120, 100, 1.0),   # tahmin sapabilir, çubuk taşmamalı
        (50, None, None),  # toplam bilinmiyor
        (50, 0, None),
    ],
)
def test_ilerleme_orani(indirilen, toplam, beklenen):
    assert downloader.Progress(indirilen, toplam, None, None).ratio == beklenen


# --- yarım kalmış indirme ---------------------------------------------------


def test_yarim_indirme_yokken_false(tmp_path):
    assert downloader.has_partial(tmp_path / "Video.mp4") is False


def test_yarim_indirme_varsa_true(tmp_path):
    """yt-dlp yarım akışı `<ad>.f<format>.<uzanti>.part` olarak bırakıyor."""
    (tmp_path / "Video.f137.mp4.part").write_bytes(b"yarim")
    assert downloader.has_partial(tmp_path / "Video.mp4") is True


def test_baska_videonun_yarim_dosyasi_sayilmaz(tmp_path):
    (tmp_path / "Baska video.f137.mp4.part").write_bytes(b"yarim")
    assert downloader.has_partial(tmp_path / "Video.mp4") is False


def test_olmayan_klasor_cokmez():
    assert downloader.has_partial(Path("Z:/olmayan/klasor/Video.mp4")) is False


def test_ozel_karakterli_ad_glob_olarak_yorumlanmaz(tmp_path):
    """Ad `[` içeriyorsa glob deseni sanılıp eşleşme kaçıyordu."""
    (tmp_path / "Video [4K].f137.mp4.part").write_bytes(b"yarim")
    assert downloader.has_partial(tmp_path / "Video [4K].mp4") is True
