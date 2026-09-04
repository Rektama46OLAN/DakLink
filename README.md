# DakLink

Video linkini çözüp indiren masaüstü uygulaması.

## Teknoloji

- **yt-dlp** — link çözme, metadata ve indirme
- **FFmpeg** — ayrı video + ses akışlarını birleştirme (uygulamayla birlikte paketlenir)
- **CustomTkinter** — GUI

## Kurulum

```
pip install -r requirements.txt
```

FFmpeg depoda tutulmuyor (iki binary ~200 MB, `.gitignore`'da). Elle koymak gerekiyor:

1. [gyan.dev](https://www.gyan.dev/ffmpeg/builds/) adresinden `ffmpeg-release-essentials.zip` indir.
2. Arşivdeki `bin/` klasöründen `ffmpeg.exe` ve `ffprobe.exe` dosyalarını al.
3. Proje kökünde `ffmpeg/` klasörü açıp ikisini içine koy.

```
DakLink/
└── ffmpeg/
    ├── ffmpeg.exe
    └── ffprobe.exe
```

`ffplay.exe` gerekmiyor. FFmpeg olmadan uygulama açılır ama 360p üstü videolar
indirilemez — YouTube o çözünürlüklerde video ve sesi ayrı verir, birleştirme şart.

## Çalıştırma

```
python -m daklink
```

## Durum

Geliştirme sürüyor. Uygulama mantığı (`daklink/core/`) tamam ve canlı test edildi:
link çözme, format listeleme, indirme ve birleştirme çalışıyor. Arayüz
(`daklink/ui/`) henüz iskelet — şimdilik yalnızca ortam durumunu gösteriyor.

Fikir ve kapsam için `notes.md`, alınan kararlar için `const.md`.
