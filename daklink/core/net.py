"""Ağ katmanı hazırlığı.

const.md: Sertifika doğrulaması işletim sisteminin sertifika deposu üzerinden
yapılır (`truststore`).

Gerekçe: Antivirüs (Avast/Kaspersky vb.) ve kurumsal proxy'ler HTTPS trafiğini
kendi kök sertifikalarıyla keser. O kök Windows'un deposuna kurulur ama
Python'un paket içi listesinde yoktur; sonuç `CERTIFICATE_VERIFY_FAILED` olur
ve kullanıcı hiçbir video indiremez. İşletim sisteminin deposunu kullanınca
bu kurulumlar sorunsuz çalışır.
"""

from __future__ import annotations

_done = False


def setup() -> None:
    """Sertifika doğrulamasını OS deposuna bağlar. Bir kez çalışır.

    `truststore` yoksa veya kurulamazsa sessizce Python'un varsayılan
    davranışına düşer — uygulama yine açılır.
    """
    global _done
    if _done:
        return
    _done = True

    try:
        import truststore

        truststore.inject_into_ssl()
    except Exception:
        pass
