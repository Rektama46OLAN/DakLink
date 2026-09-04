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

## Testler

```
pip install -r requirements-dev.txt
python -m pytest
```

Testler ağa çıkmaz; gerçek sitelerden bir kez alınmış format tabloları
`tests/data/` altında duruyor. Tamamı bir saniyenin altında koşar.

## Paketleme

```
python build.py
```

Tarif `DakLink.spec` dosyasında; çıktı `%LOCALAPPDATA%\DakLink\build\dist\DakLink`
altına yazılır (proje OneDrive altında olduğu için build çıktısı depoya ve
senkronizasyona sokulmuyor). Ayrıntılar `reports/paketleme.md`.

Paketlenmiş uygulamada bir şey çalışmazsa:

```
DakLink.exe --diagnose
```

Ortam bilgisini `%APPDATA%\DakLink\daklink-tani.txt` dosyasına yazıp açar.

## Kurulum (Başlat Menüsü'ne ekleme)

```
python install.py               derler ve kurar
python install.py --skip-build  mevcut paketi kurar, derlemez
python install.py --uninstall   kaldırır
```

Uygulamayı `%LOCALAPPDATA%\Programs\DakLink` altına kopyalar ve Başlat
Menüsü'ne kısayol koyar; sonrasında Windows aramasına "daklink" yazarak
açılır. Build çıktısına kısayol verilmez, orası her derlemede silinip
yeniden yazılıyor.

Kaldırma ayarları silmez (`%APPDATA%\DakLink`), indirme klasörü tercihin
yeniden kurulumda durur.

## Durum

Uygulama çalışıyor: link yapıştırılır, video kartı çıkar, format seçilir, iner.
YouTube, X (Twitter) ve TikTok üzerinde doğrulandı. Video ve ses ayrı geldiğinde
FFmpeg ile birleştirilir.

Dağıtılabilir `.exe` paketi üretiliyor ve uçtan uca doğrulandı.
Kalan: arayüz cilası.

Fikir ve kapsam için `notes.md`, alınan kararlar için `const.md`.
