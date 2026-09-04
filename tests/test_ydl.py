"""yt-dlp yardımcıları: hata sınıflandırma ve mesaj sadeleştirme."""

from __future__ import annotations

import pytest

from daklink.core._ydl import clean_error, is_retryable


# --- yeniden deneme kararı ------------------------------------------------
#
# Liste "kalıcı olanlar" yönünde tutuluyor: geçici hataları tek tek saymak
# denendi ve iki kez eksik kaldı. Aşağıdaki geçici örnekler o iki hatanın
# kaydı — TikTok aynı durum için iki farklı cümle kurabiliyor.


@pytest.mark.parametrize(
    "mesaj",
    [
        "[TikTok] 1: Unable to extract universal data for rehydration",
        "[TikTok] 1: Unexpected response from webpage request",
        "[youtube] abc: Unable to download API page",
        "HTTP Error 503: Service Unavailable",
        "[SSL: RECORD_LAYER_FAILURE] record layer failure",
        "Bağlantı hatası: timed out",
    ],
)
def test_gecici_hatalar_yeniden_denenir(mesaj):
    assert is_retryable(mesaj) is True


@pytest.mark.parametrize(
    "mesaj",
    [
        "[youtube] abc: This video is unavailable",
        "ERROR: Unsupported URL: https://example.com/x",
        "[generic] 'asdasd' is not a valid URL",
        "Bu site desteklenmiyor.",
        "[vimeo] 1: The web client only works when logged-in",
        "Private video. Sign in if you have been granted access",
        "This video is age-restricted",
        "This video is not available in your country",
    ],
)
def test_kalici_hatalar_yeniden_denenmez(mesaj):
    assert is_retryable(mesaj) is False


# --- mesaj sadeleştirme ---------------------------------------------------


def test_error_onekini_atar():
    assert clean_error("ERROR: bir şey oldu") == "bir şey oldu"


def test_komut_satiri_onerisini_kirpar():
    """yt-dlp kullanıcının erişemediği flag'leri öneriyor."""
    ham = (
        "ERROR: [vimeo] 76979871: The web client only works when logged-in. "
        "Use --cookies, --cookies-from-browser, --username and --password"
    )
    assert clean_error(ham) == "[vimeo] 76979871: The web client only works when logged-in"


def test_hata_bildirme_cagrisini_kirpar():
    ham = "ERROR: [youtube] abc: Bir şey ters gitti; please report this issue on https://..."
    assert clean_error(ham) == "[youtube] abc: Bir şey ters gitti"


def test_cok_uzun_mesaji_kisaltir():
    assert len(clean_error("x" * 400)) <= 165


def test_bos_mesaj_icin_yedek_metin():
    assert clean_error("ERROR: ") == "Link çözülemedi."


def test_yalnizca_ilk_satiri_alir():
    assert clean_error("ilk satır\nikinci satır") == "ilk satır"
