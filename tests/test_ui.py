"""Arayüzün GUI gerektirmeyen parçaları.

Pencere kurmayı test etmiyoruz; burada yalnızca saf hesaplar var.
"""

from __future__ import annotations

import pytest

from daklink.ui.app import usable_geometry
from daklink.ui.video_card import _shorten

EKRAN = (1920, 1080)


# --- pencere geometrisi ---------------------------------------------------


def test_ekrandaki_konum_korunur():
    assert usable_geometry("720x560+100+80", *EKRAN) == "720x560+100+80"


def test_sola_tasan_pencere_kabul_edilir():
    """Kullanıcı pencereyi bilerek kenara sarkıtmış olabilir."""
    assert usable_geometry("720x560-100+80", *EKRAN) == "720x560-100+80"


@pytest.mark.parametrize(
    "geometri",
    [
        pytest.param("720x560+5000+80", id="sagda_ekran_disi"),
        pytest.param("720x560+100-200", id="yukarida_ekran_disi"),
        pytest.param("720x560+100+3000", id="asagida_ekran_disi"),
    ],
)
def test_ekran_disindaki_konum_atilir_boyut_korunur(geometri):
    """Monitör değişince eski konum pencereyi görünmez yapıyordu."""
    assert usable_geometry(geometri, *EKRAN) == "720x560"


def test_kucuk_ekrana_sigmayan_konum_atilir():
    assert usable_geometry("720x560+1500+900", 1366, 768) == "720x560"


@pytest.mark.parametrize(
    "deger",
    [
        pytest.param(None, id="yok"),
        pytest.param("", id="bos"),
        pytest.param("saçma", id="bozuk"),
        pytest.param("720x560", id="konumsuz"),
        pytest.param("720+100+80", id="eksik_boyut"),
    ],
)
def test_kullanilamayan_geometri_none_doner(deger):
    assert usable_geometry(deger, *EKRAN) is None


# --- yol kısaltma ---------------------------------------------------------


def test_kisa_yol_oldugu_gibi_kalir():
    yol = r"C:\Users\Arda\Downloads"
    assert _shorten(yol) == yol


def test_uzun_yol_ortadan_kisaltilir():
    """Sondan kırpmak yanıltıcıydı: kullanıcı hangi klasör olduğunu göremiyordu."""
    yol = "C:\\" + "a" * 100 + "\\hedef"
    kisa = _shorten(yol)

    assert len(kisa) <= 62
    assert kisa.startswith("C:\\")
    assert kisa.endswith("hedef")
    assert "..." in kisa
