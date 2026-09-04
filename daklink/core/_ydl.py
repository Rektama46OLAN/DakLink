"""yt-dlp ortak yardımcıları.

yt-dlp varsayılan olarak hata ve uyarıları doğrudan stderr'e basar; `quiet`
bunu susturmaz. GUI uygulamasında konsol yoktur, bu yüzden çıktıyı yutan bir
logger veriyoruz — hatalar exception olarak zaten yukarı taşınıyor.
"""

from __future__ import annotations


class SilentLogger:
    """yt-dlp'nin çıktısını yutar."""

    def debug(self, msg: str) -> None: ...
    def info(self, msg: str) -> None: ...
    def warning(self, msg: str) -> None: ...
    def error(self, msg: str) -> None: ...


# yt-dlp hata metinlerindeki, kullanıcıya hiçbir şey ifade etmeyen kuyruklar.
_NOISE = (
    "; please report this issue",
    ". Use --cookies",
    " Use --cookies",
    ". See  https://",
    ". See https://",
    "; Confirm you are on the latest version",
)

_MAX_LEN = 160

# Bir sonraki denemede geçebilecek hatalar. Siteler zaman zaman sayfayı
# eksik gönderiyor (TikTok'ta ~3 denemede 1 oluyor: sayfa, içindeki veri
# bloğu olmadan geliyor) ya da ağ takılıyor. Buna karşılık "video
# bulunamadı", "giriş gerekiyor", "desteklenmeyen site" kalıcıdır; onları
# tekrar denemek kullanıcıyı boşuna bekletir.
_RETRYABLE = (
    "unable to extract",
    "unable to download webpage",
    "unable to download api page",
    "temporarily unavailable",
    "timed out",
    "timeout",
    "connection",
    "http error 5",  # 5xx: sunucu tarafı
    # TLS el sıkışması araya giren antivirüs/proxy yüzünden tek seferlik
    # bozulabiliyor; ikinci denemede geçiyor.
    "ssl",
    "record layer failure",
)


# Geçici hatalarda kaç kez denenecek ve aralar ne kadar olacak. Hatalı
# denemeler hızlı dönüyor (~1 sn), o yüzden bu maliyet kullanıcıya yansımıyor.
ATTEMPTS = 3
RETRY_DELAY = 0.8


def is_retryable(message: str) -> bool:
    """Hata mesajı yeniden denemeye değer mi?"""
    lowered = message.lower()
    return any(pattern in lowered for pattern in _RETRYABLE)


def clean_error(message: str) -> str:
    """yt-dlp hata metnini kullanıcıya gösterilebilir hâle getirir."""
    message = message.replace("\x1b[0;31m", "").replace("\x1b[0m", "")
    message = message.split("\n")[0].strip()

    if message.startswith("ERROR:"):
        message = message[len("ERROR:") :].strip()

    for marker in _NOISE:
        index = message.find(marker)
        if index != -1:
            message = message[:index]

    message = message.strip().rstrip(".,;")
    if len(message) > _MAX_LEN:
        message = message[:_MAX_LEN].rsplit(" ", 1)[0] + "..."

    return message or "Link çözülemedi."
