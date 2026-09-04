"""Format tablosunun kullanıcıya gösterilecek hâle getirilmesi.

notes.md: Dropdown'da videoya göre gerçekten mevcut olan formatlar listelenir
(sabit liste değil). "Daha fazla" ile yt-dlp'nin sunduğu tüm formatlar açılır.

Ayrım bilinçli olarak burada yapılır; UI aptal kalır, seçim mantığı bilmez.

Gerçek bir YouTube tablosunda (4K/60fps bir video için 53 satır) şunlar var:
storyboard satırları, aynı çözünürlüğün HLS ve HTTPS kopyaları, `-drc` ses
varyantları ve her çözünürlük için üç ayrı codec. Kısa liste bunları eleyip
çözünürlük başına tek satır bırakır.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from daklink.core.resolver import VideoInfo

# Codec tercihi: uyumluluk önce gelir. h264 her cihazda ve her video
# düzenleyicide açılır; av01 daha küçük dosya verir ama eski cihazlarda
# oynamaz. Yüksek çözünürlüklerde h264 zaten sunulmadığı için liste
# kendiliğinden vp9/av01'e düşer.
_VCODEC_PREFERENCE = ("avc1", "h264", "vp9", "vp09", "av01")

# İndirilebilir olmayan satırlar (önizleme karesi ızgaraları).
_STORYBOARD_EXTS = {"mhtml"}

# Aynı içeriğin HLS kopyaları dosya boyutu bildirmiyor ve gereksiz yere listeyi
# ikiye katlıyor; kısa listede doğrudan indirilebilir olanı tercih ediyoruz.
_DIRECT_PROTOCOLS = {"https", "http"}


@dataclass(frozen=True)
class FormatOption:
    """Dropdown'daki tek bir seçenek."""

    selector: str          # yt-dlp'ye verilecek seçici, örn. "299+140"
    label: str             # kullanıcıya görünen metin
    height: int | None     # çözünürlük (sıralama için)
    ext: str | None        # indirme sonrası konteyner
    filesize: int | None   # bayt, bilinmiyorsa None
    needs_merge: bool      # video + ses ayrıysa FFmpeg gerekir


# --- ham satır yardımcıları ------------------------------------------------


def _codec(value: Any) -> str:
    """Codec adı; yoksa veya bilinmiyorsa boş metin. Yalnızca etiket için."""
    if not value or value == "none":
        return ""
    return str(value)


def _is_absent(value: Any) -> bool:
    """yt-dlp'de akışın yokluğu yalnızca `"none"` ile bildirilir.

    Alanın eksik olması (`None`) "yok" değil "bilinmiyor" demektir. X/Twitter
    gibi siteler hazır mp4'leri codec bilgisi olmadan veriyor; ikisini aynı
    saymak o videoları indirilemez gösteriyordu.
    """
    return value == "none"


def _has_video(fmt: dict[str, Any]) -> bool:
    vcodec = fmt.get("vcodec")
    if _is_absent(vcodec):
        return False
    if vcodec:
        return True
    # Codec bilinmiyor: bir çözünürlük bildiriyorsa video vardır.
    return bool(fmt.get("height") or fmt.get("width"))


def _is_named(value: Any) -> bool:
    """Gerçek bir codec adı mı (yokluk bildirimi veya boşluk değil)."""
    return bool(value) and value != "none"


def _has_audio(fmt: dict[str, Any]) -> bool:
    acodec = fmt.get("acodec")
    if _is_absent(acodec):
        return False
    if acodec:
        return True

    # Ses codec'i bilinmiyor. Site video codec'ini adıyla bildiriyorsa codec
    # bilgisi veriyor demektir; sesi bildirmemesi sesin olmadığına işaret
    # eder, ayrı ses akışıyla birleştiririz.
    if _is_named(fmt.get("vcodec")):
        return False

    # Hiçbir codec bildirilmemiş (X/Twitter'ın hazır mp4'leri böyle): dosya
    # olduğu gibi indirilir. Aksi hâlde sesi olan bir dosyaya ikinci bir ses
    # bindirmeye çalışırdık.
    return True


def _filesize(fmt: dict[str, Any]) -> int | None:
    size = fmt.get("filesize") or fmt.get("filesize_approx")
    return int(size) if size else None


def _is_storyboard(fmt: dict[str, Any]) -> bool:
    return fmt.get("ext") in _STORYBOARD_EXTS or fmt.get("format_note") == "storyboard"


def _is_direct(fmt: dict[str, Any]) -> bool:
    return str(fmt.get("protocol", "")).split("+")[0] in _DIRECT_PROTOCOLS


def _is_drc(fmt: dict[str, Any]) -> bool:
    """Dynamic Range Compression varyantı — normalinin kopyası."""
    return str(fmt.get("format_id", "")).endswith("-drc")


def _codec_rank(fmt: dict[str, Any]) -> int:
    vcodec = _codec(fmt.get("vcodec")).lower()
    for rank, prefix in enumerate(_VCODEC_PREFERENCE):
        if vcodec.startswith(prefix):
            return rank
    return len(_VCODEC_PREFERENCE)


def _family(ext: str | None) -> str:
    """Konteyner ailesi: mp4/m4a aynı, webm/weba aynı."""
    if ext in ("mp4", "m4a"):
        return "mp4"
    if ext in ("webm", "weba"):
        return "webm"
    return str(ext or "")


# --- etiketleme ------------------------------------------------------------


def _size_text(size: int | None) -> str:
    """Bayt sayısını okunur hâle getirir. 1 MB altı "0 MB" görünmesin diye
    kilobayta düşer."""
    if not size:
        return ""

    megabytes = size / 1_048_576
    if megabytes >= 1024:
        return f"{megabytes / 1024:.1f} GB"
    if megabytes >= 1:
        return f"{megabytes:.0f} MB"
    return f"{size / 1024:.0f} KB"


def _resolution_text(fmt: dict[str, Any]) -> str:
    """1080p, 60fps ise 1080p60."""
    height = fmt.get("height")
    if not height:
        return str(fmt.get("resolution") or "?")

    fps = fmt.get("fps")
    suffix = f"{round(fps)}" if fps and fps > 30 else ""
    return f"{height}p{suffix}"


def _join(*parts: str) -> str:
    return " · ".join(part for part in parts if part)


# --- kısa liste ------------------------------------------------------------


def _best_audio(audios: list[dict[str, Any]], prefer: str) -> dict[str, Any] | None:
    """Sesin en iyisi; eşitlikte videonun konteyner ailesindeki tercih edilir.

    Aynı aileden seçmek FFmpeg'in yeniden kodlamadan birleştirmesini sağlar.
    """
    if not audios:
        return None
    return min(
        audios,
        key=lambda f: (
            0 if _family(f.get("ext")) == prefer else 1,
            -(f.get("abr") or f.get("tbr") or 0),
        ),
    )


def _build_option(video: dict[str, Any], audios: list[dict[str, Any]]) -> FormatOption:
    """Bir video akışını (gerekiyorsa sesle eşleştirip) seçeneğe çevirir."""
    video_ext = video.get("ext")

    if _has_audio(video):
        # Ses zaten içinde, birleştirme gerekmiyor.
        size = _filesize(video)
        return FormatOption(
            selector=str(video["format_id"]),
            label=_join(_resolution_text(video), str(video_ext or ""), _size_text(size)),
            height=video.get("height"),
            ext=video_ext,
            filesize=size,
            needs_merge=False,
        )

    audio = _best_audio(audios, prefer=_family(video_ext))

    if audio is None:
        # Sitede ayrı ses akışı yok; videoyu tek başına veriyoruz.
        selector = str(video["format_id"])
        container = video_ext
        size = _filesize(video)
    else:
        selector = f"{video['format_id']}+{audio['format_id']}"
        # Aileler tutmuyorsa mp4 de webm de ikisini birden taşıyamaz; mkv taşır.
        same_family = _family(video_ext) == _family(audio.get("ext"))
        container = _family(video_ext) if same_family else "mkv"
        video_size, audio_size = _filesize(video), _filesize(audio)
        size = video_size + audio_size if video_size and audio_size else None

    return FormatOption(
        selector=selector,
        label=_join(_resolution_text(video), str(container or ""), _size_text(size)),
        height=video.get("height"),
        ext=container,
        filesize=size,
        needs_merge=audio is not None,
    )


def short_options(info: VideoInfo) -> list[FormatOption]:
    """Kısa liste: çözünürlük başına tek satır, yüksekten düşüğe.

    Amaç kullanıcıyı 50 satırlık ham tabloyla boğmamak.
    """
    usable = [
        fmt
        for fmt in info.raw_formats
        if fmt.get("format_id") and not _is_storyboard(fmt) and not _is_drc(fmt)
    ]

    # Site yalnızca HLS sunuyorsa (canlı yayın arşivi vb.) elimizde kalanla
    # devam ederiz.
    pool = [fmt for fmt in usable if _is_direct(fmt)] or usable

    videos = [fmt for fmt in pool if _has_video(fmt)]
    audios = [fmt for fmt in pool if _has_audio(fmt) and not _has_video(fmt)]
    if not videos:
        return []

    # Çözünürlük bildirmeyen satırlar kısa listeye girmez: liste "çözünürlük
    # başına tek satır" olduğu için bunlar "? · mp4" gibi görünüyor ve seçim
    # yapılamıyor. TikTok'un filigranlı `download` formatı böyle geliyor.
    # Elde başka bir şey yoksa yine de gösterilirler.
    with_height = [fmt for fmt in videos if fmt.get("height")]
    videos = with_height or videos

    # Çözünürlük başına tek aday: önce codec tercihi, sonra yüksek bit hızı.
    # 1080p30 ile 1080p60 ayrı satırlardır.
    best: dict[tuple[Any, bool], dict[str, Any]] = {}
    for fmt in videos:
        fps = fmt.get("fps") or 0
        key = (fmt.get("height"), fps > 30)
        rank = (_codec_rank(fmt), -(fmt.get("tbr") or 0))
        current = best.get(key)
        if current is None or rank < (_codec_rank(current), -(current.get("tbr") or 0)):
            best[key] = fmt

    # Yüksek çözünürlük önce; aynı çözünürlükte 60fps 30fps'in üstünde.
    ordered = sorted(best.items(), key=lambda item: (item[0][0] or 0, item[0][1]), reverse=True)
    return [_build_option(video, audios) for _, video in ordered]


# --- tam liste -------------------------------------------------------------


def all_options(info: VideoInfo) -> list[FormatOption]:
    """"Daha fazla": yt-dlp'nin sunduğu tüm formatlar.

    Yalnızca storyboard satırları elenir. Sessiz dosya inmesin diye video-only
    satırlara `+bestaudio` eklenir.
    """
    options: list[FormatOption] = []

    for fmt in info.raw_formats:
        if not fmt.get("format_id") or _is_storyboard(fmt):
            continue

        format_id = str(fmt["format_id"])
        has_video, has_audio = _has_video(fmt), _has_audio(fmt)
        size = _filesize(fmt)

        if has_video:
            detail = _join(_resolution_text(fmt), _codec(fmt.get("vcodec")).split(".")[0])
        else:
            detail = _join("sadece ses", _codec(fmt.get("acodec")).split(".")[0])

        # yt-dlp'nin notu ("watermarked" gibi) kullanıcının bilmesi gereken
        # bir şey olabiliyor; tam listede gösteriyoruz.
        note = str(fmt.get("format_note") or "")

        options.append(
            FormatOption(
                selector=format_id if has_audio else f"{format_id}+bestaudio",
                label=_join(format_id, detail, str(fmt.get("ext") or ""), _size_text(size), note),
                height=fmt.get("height"),
                ext=fmt.get("ext"),
                filesize=size,
                needs_merge=has_video and not has_audio,
            )
        )

    options.sort(key=lambda option: (option.height or 0, option.filesize or 0), reverse=True)
    return options
