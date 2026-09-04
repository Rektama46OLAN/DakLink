"""Kurulum betiği.

Gerçek derleme ve dosya kopyalama yapılmıyor; sınanan şey kurulumun hangi
durumda derlediği. Bu, yaşanmış bir hatanın kaydı: kurulum "paket yoksa
derle" davranışındayken kod değiştirilip `install.py` çalıştırıldığında
sessizce eski sürüm kuruluyordu.
"""

from __future__ import annotations

import sys

import pytest

if sys.platform != "win32":
    pytest.skip("kurulum betiği yalnızca Windows için", allow_module_level=True)

import build
import install


@pytest.fixture
def sahte_kurulum(tmp_path, monkeypatch):
    """Derlemeyi ve dosya işlerini taklit eder, çağrıları kaydeder."""
    derlemeler: list[int] = []

    paket = tmp_path / "dist"
    paket.mkdir()
    (paket / "DakLink.exe").write_bytes(b"exe")

    monkeypatch.setattr(build, "main", lambda: (derlemeler.append(1), 0)[1])
    monkeypatch.setattr(install, "_build_output", lambda: paket)
    monkeypatch.setattr(install, "install_dir", lambda: tmp_path / "kurulu")
    monkeypatch.setattr(install, "shortcut_path", lambda: tmp_path / "DakLink.lnk")
    monkeypatch.setattr(install, "_create_shortcut", lambda target: None)
    return derlemeler


def test_varsayilan_olarak_her_zaman_derler(sahte_kurulum):
    """Paket zaten dursa bile yeniden derlenmeli."""
    assert install.install() == 0
    assert sahte_kurulum == [1]


def test_skip_build_verilirse_derlemez(sahte_kurulum):
    assert install.install(skip_build=True) == 0
    assert sahte_kurulum == []


def test_paket_yoksa_skip_build_yine_de_derler(sahte_kurulum, tmp_path, monkeypatch):
    """Elde paket yokken derlemeyi atlamak boş kurulum üretirdi."""
    monkeypatch.setattr(install, "_build_output", lambda: tmp_path / "olmayan")
    install.install(skip_build=True)
    assert sahte_kurulum == [1]


def test_derleme_cikti_uretmediyse_anlasilir_hata(sahte_kurulum, tmp_path, monkeypatch, capsys):
    """Eskiden ham FileNotFoundError ile çöküyordu."""
    monkeypatch.setattr(install, "_build_output", lambda: tmp_path / "olmayan")

    assert install.install() == 1
    assert "paket bulunamadı" in capsys.readouterr().err


def test_kurulum_dosyalari_kopyalar(sahte_kurulum, tmp_path):
    install.install()
    assert (tmp_path / "kurulu" / "DakLink.exe").read_bytes() == b"exe"
