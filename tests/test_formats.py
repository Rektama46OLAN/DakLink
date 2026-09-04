"""Format listesi testleri.

Bu dosyadaki testlerin çoğu gerçekten yaşanmış hatalardan doğdu; her birinin
başında hangi hatayı beklediği yazıyor. `formats.py` bu projede en çok hata
çıkaran yer oldu, o yüzden en kalabalık test dosyası burası.
"""

from __future__ import annotations

import pytest

from daklink.core import formats
from tests.conftest import make_video


# --- YouTube: video ve ses ayrı ------------------------------------------


def test_youtube_kisa_listeyi_ozetler(youtube_4k):
    """53 satırlık ham tablo çözünürlük başına tek satıra iner."""
    kisa = formats.short_options(youtube_4k)

    assert [o.label for o in kisa] == [
        "2160p60 · webm · 1.3 GB",
        "1440p60 · webm · 461 MB",
        "1080p60 · mp4 · 255 MB",
        "720p60 · mp4 · 153 MB",
        "480p · mp4 · 37 MB",
        "360p · mp4 · 27 MB",
        "240p · mp4 · 19 MB",
        "144p · mp4 · 14 MB",
    ]


def test_youtube_uyumluluk_icin_h264_secer(youtube_4k):
    """1080p60'ta avc1, vp9 ve av01 birlikte var; uyumluluk için avc1 seçilir."""
    kisa = {o.label: o for o in formats.short_options(youtube_4k)}
    assert kisa["1080p60 · mp4 · 255 MB"].selector == "299+140"  # 299 = avc1


def test_youtube_h264_yoksa_vp9e_duser(youtube_4k):
    """YouTube 1440p ve üstünde avc1 sunmuyor; liste kendiliğinden düşer."""
    kisa = {o.label: o for o in formats.short_options(youtube_4k)}
    assert kisa["2160p60 · webm · 1.3 GB"].selector == "315+251"  # 315 = vp9


def test_youtube_sesi_konteyner_ailesinden_secer(youtube_4k):
    """mp4 videoya m4a (140), webm videoya opus (251) eşlenir."""
    kisa = {o.label: o for o in formats.short_options(youtube_4k)}
    assert kisa["1080p60 · mp4 · 255 MB"].selector.endswith("+140")
    assert kisa["2160p60 · webm · 1.3 GB"].selector.endswith("+251")


def test_youtube_drc_seslerini_kullanmaz(youtube_4k):
    """-drc varyantları normalinin kopyası; kısa listeye girmemeli."""
    for option in formats.short_options(youtube_4k):
        assert "-drc" not in option.selector


def test_youtube_hls_kopyalarini_elemeli(youtube_4k):
    """HLS satırları dosya boyutu bildirmiyor; hepsi boyutlu çıkmalı."""
    kisa = formats.short_options(youtube_4k)
    assert all(option.filesize for option in kisa)


def test_youtube_tam_liste_storyboardsuz(youtube_4k):
    """53 satırın 4'ü storyboard; tam listede 49 kalmalı."""
    assert len(formats.all_options(youtube_4k)) == 49


def test_bir_mb_altindaki_dosyalar_kilobayt_gosterir(youtube_kisa):
    """Eskiden "0 MB" yazıyordu."""
    etiketler = [o.label for o in formats.short_options(youtube_kisa)]
    assert etiketler == ["240p · mp4 · 725 KB", "144p · mp4 · 493 KB"]


# --- X / Twitter: codec alanları hiç gelmiyor -----------------------------


def test_x_formatlari_elenmemeli(x_twitter):
    """Yaşanmış hata: `vcodec: None` "video yok" sayılıp liste boşalıyordu."""
    kisa = formats.short_options(x_twitter)
    assert [o.label for o in kisa] == [
        "736p · mp4 · 2 MB",
        "490p · mp4 · 802 KB",
        "326p · mp4 · 534 KB",
    ]


def test_x_hazir_mp4leri_birlestirmez(x_twitter):
    """Codec hiç bildirilmemişse dosya sesli kabul edilir, ses bindirilmez."""
    for option in formats.short_options(x_twitter):
        assert option.needs_merge is False
        assert "+" not in option.selector


# --- TikTok: karışık tablo ------------------------------------------------


def test_tiktok_cozunurluksuz_filigranli_formati_elemeli(tiktok):
    """Yaşanmış hata: filigranlı `download` formatı "? · mp4" diye görünüyordu."""
    kisa = formats.short_options(tiktok)
    assert [o.label for o in kisa] == ["1280p · mkv", "1024p · mp4 · 7 MB"]


def test_tiktok_filigranli_format_tam_listede_notuyla_durur(tiktok):
    """Kullanıcı isterse seçebilmeli ama filigranlı olduğunu bilerek."""
    etiketler = [o.label for o in formats.all_options(tiktok)]
    assert any("watermarked" in etiket for etiket in etiketler)


def test_tiktok_ayni_cozunurlukte_birlesigi_tercih_eder(tiktok):
    """1024p'de h264 birleşik ve h265 video-only var; h264 seçilir."""
    kisa = {o.label: o for o in formats.short_options(tiktok)}
    secim = kisa["1024p · mp4 · 7 MB"]
    assert secim.needs_merge is False
    assert secim.selector.startswith("h264")


def test_tiktok_uyumsuz_aileler_mkvye_duser(tiktok):
    """h265 video + mp3 ses mp4'te bir arada durmaz."""
    kisa = {o.label: o for o in formats.short_options(tiktok)}
    en_yuksek = kisa["1280p · mkv"]
    assert en_yuksek.ext == "mkv"
    assert en_yuksek.needs_merge is True


# --- elle kurulmuş uç durumlar --------------------------------------------


def test_birlesik_formatli_site():
    """Çoğu site videoyu sesiyle birlikte veriyor; birleştirme gerekmez."""
    video = make_video([
        dict(format_id="hd", ext="mp4", height=1080, vcodec="avc1.64",
             acodec="mp4a.40.2", protocol="https", filesize=50_000_000, tbr=3000),
    ])
    (option,) = formats.short_options(video)
    assert (option.selector, option.needs_merge) == ("hd", False)


def test_yalnizca_hls_sunan_site():
    """Doğrudan indirilebilir format yoksa HLS'e düşülür, liste boşalmaz."""
    video = make_video([
        dict(format_id="h1", ext="mp4", height=720, vcodec="avc1.4d", acodec="none",
             protocol="m3u8_native", tbr=1500),
        dict(format_id="a1", ext="mp4", vcodec="none", acodec="mp4a.40.2",
             protocol="m3u8_native", tbr=128),
    ])
    (option,) = formats.short_options(video)
    assert option.selector == "h1+a1"


def test_ayri_ses_akisi_olmayan_site():
    """Eşlenecek ses yoksa video tek başına verilir."""
    video = make_video([
        dict(format_id="v", ext="mp4", height=720, vcodec="avc1.4d", acodec="none",
             protocol="https", filesize=9_000_000, tbr=1500),
    ])
    (option,) = formats.short_options(video)
    assert (option.selector, option.needs_merge) == ("v", False)


def test_vcodec_biliniyorsa_eksik_acodec_ses_yok_demektir():
    """Site codec bildiriyorsa, sesi bildirmemesi sesin olmadığına işarettir."""
    video = make_video([
        dict(format_id="v", ext="mp4", height=1080, vcodec="avc1.64", acodec=None,
             protocol="https", tbr=2000),
        dict(format_id="a", ext="m4a", vcodec="none", acodec="mp4a.40.2",
             protocol="https", abr=128),
    ])
    (option,) = formats.short_options(video)
    assert (option.selector, option.needs_merge) == ("v+a", True)


def test_cozunurluk_basina_60fps_30fpsin_ustunde():
    """Yaşanmış hata: aynı çözünürlükte 30fps önce geliyordu."""
    video = make_video([
        dict(format_id="v30", ext="mp4", height=1080, fps=30, vcodec="avc1.64",
             acodec="none", protocol="https", filesize=80_000_000, tbr=2000),
        dict(format_id="v60", ext="mp4", height=1080, fps=60, vcodec="avc1.64",
             acodec="none", protocol="https", filesize=140_000_000, tbr=3500),
        dict(format_id="a", ext="m4a", vcodec="none", acodec="mp4a.40.2",
             protocol="https", filesize=9_000_000, abr=128),
    ])
    assert [o.label.split(" · ")[0] for o in formats.short_options(video)] == [
        "1080p60", "1080p"
    ]


def test_baska_format_yoksa_cozunurluksuz_olan_gosterilir():
    """Eleme kuralı listeyi tamamen boşaltmamalı."""
    video = make_video([
        dict(format_id="only", ext="mp4", vcodec="h264", acodec="aac",
             protocol="https", filesize=1_000_000),
    ])
    (option,) = formats.short_options(video)
    assert option.selector == "only"


@pytest.mark.parametrize(
    "formatlar",
    [
        pytest.param([], id="bos_tablo"),
        pytest.param(
            [dict(format_id="a", ext="m4a", vcodec="none", acodec="mp4a.40.2",
                  protocol="https", filesize=5_000_000, abr=128)],
            id="sadece_ses",
        ),
    ],
)
def test_indirilebilir_video_yoksa_liste_bos(formatlar):
    assert formats.short_options(make_video(formatlar)) == []
