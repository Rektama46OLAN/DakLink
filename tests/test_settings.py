"""Ayar dosyası testleri.

Ayarlar kullanıcının makinesinde tek bir JSON dosyası. Bozuk veya eksik bir
dosya yüzünden uygulamanın açılmaması kabul edilemez, o yüzden buradaki
testlerin çoğu "kötü dosya" senaryosu.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from daklink.core import settings


@pytest.fixture(autouse=True)
def ayar_klasoru(tmp_path, monkeypatch):
    """Testler gerçek %APPDATA%'ya dokunmasın."""
    monkeypatch.setattr(settings, "user_data_dir", lambda: tmp_path)
    return tmp_path


def test_dosya_yoksa_varsayilanlara_duser():
    assert settings.load().download_dir == settings.Settings.defaults().download_dir


def test_kaydedip_geri_okur(tmp_path):
    hedef = tmp_path / "videolar"
    settings.save(settings.Settings(download_dir=hedef))
    assert settings.load().download_dir == hedef


def test_bozuk_json_uygulamayi_durdurmaz(ayar_klasoru):
    (ayar_klasoru / settings.SETTINGS_FILE).write_text("{bozuk", encoding="utf-8")
    assert settings.load().download_dir == settings.Settings.defaults().download_dir


def test_eksik_alan_varsayilanla_tamamlanir(ayar_klasoru):
    (ayar_klasoru / settings.SETTINGS_FILE).write_text("{}", encoding="utf-8")
    assert settings.load().download_dir == settings.Settings.defaults().download_dir


def test_turkce_karakterli_yol_bozulmaz(tmp_path):
    """Dosya UTF-8 yazılmazsa "İndirilenler" gibi yollar bozuluyor."""
    hedef = tmp_path / "İndirilenler ç ğ ş"
    settings.save(settings.Settings(download_dir=hedef))
    assert settings.load().download_dir == hedef


def test_kaydedilen_dosya_okunabilir_json(ayar_klasoru):
    import json

    settings.save(settings.Settings(download_dir=Path("C:/videolar")))
    veri = json.loads((ayar_klasoru / settings.SETTINGS_FILE).read_text(encoding="utf-8"))
    assert "download_dir" in veri


# --- pencere geometrisi ---------------------------------------------------


def test_geometri_kaydedilip_okunur(tmp_path):
    settings.save(settings.Settings(tmp_path, window_geometry="800x640+150+120"))
    assert settings.load().window_geometry == "800x640+150+120"


def test_geometri_hic_yazilmadiysa_none():
    assert settings.load().window_geometry is None


def test_klasor_degisimi_geometriyi_silmez(tmp_path):
    """Eskiden Settings baştan kuruluyordu ve geometri kayboluyordu."""
    from dataclasses import replace

    settings.save(settings.Settings(tmp_path, window_geometry="800x640+10+10"))
    mevcut = settings.load()
    settings.save(replace(mevcut, download_dir=tmp_path / "yeni"))

    sonra = settings.load()
    assert sonra.download_dir == tmp_path / "yeni"
    assert sonra.window_geometry == "800x640+10+10"


def test_geometri_metin_degilse_yok_sayilir(ayar_klasoru):
    import json

    (ayar_klasoru / settings.SETTINGS_FILE).write_text(
        json.dumps({"window_geometry": 123}), encoding="utf-8"
    )
    assert settings.load().window_geometry is None
