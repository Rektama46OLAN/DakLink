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

# Yeniden denemeye DEĞMEYEN hatalar. Liste bilerek bu yönde: geçici hataları
# tek tek saymak denendi ve iki kez eksik kaldı (TikTok aynı geçici durum için
# hem "Unable to extract universal data for rehydration" hem "Unexpected
# response from webpage request" diyebiliyor). Eksik kalmanın bedeli de
# asimetrik: geçici bir hatayı kaçırırsak kullanıcı olmayan bir hata görüyor,
# kalıcı bir hatayı boşuna denersek yalnızca birkaç saniye fazla bekliyor.
# O yüzden varsayılan "yeniden dene", istisna bu liste.
_PERMANENT = (
    # link/site
    "unsupported url",
    "is not a valid url",
    "desteklenmiyor",  # UnsupportedError için bizim mesajımız
    # içerik yok veya erişilemez
    "video is unavailable",
    "no longer available",
    "has been removed",
    "was deleted",
    "private video",
    "this post is unavailable",
    # yetki gerekiyor
    "log in",
    "login",
    "logged-in",
    "logged in",
    "sign in",
    "account credentials",
    "requires authentication",
    "members-only",
    "premium",
    # bölge / yaş kısıtı
    "not available in your country",
    "geo restricted",
    "geo-restricted",
    "age-restricted",
    "confirm your age",
)


# Geçici hatalarda kaç kez denenecek ve aralar ne kadar olacak. Hatalı
# denemeler hızlı dönüyor (~1 sn), o yüzden bu maliyet kullanıcıya yansımıyor.
ATTEMPTS = 3
RETRY_DELAY = 0.8


def is_retryable(message: str) -> bool:
    """Hata mesajı yeniden denemeye değer mi?

    Varsayılan evet; yalnızca kalıcı olduğu bilinen hatalar elenir.
    """
    lowered = message.lower()
    return not any(pattern in lowered for pattern in _PERMANENT)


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
