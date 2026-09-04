# Duman testi — paketleme (2026-09-04)

`const.md` gereği yapılan bir kerelik paketleme denemesi. Amaç kod üretmek değil,
"CustomTkinter + yt-dlp + FFmpeg üçlüsü paketlenebiliyor mu" sorusunu projenin
sonunda değil başında cevaplamak. Çıktı silindi, geliştirme kaynaktan sürüyor.

**Sonuç: geçti.** Paketlenmiş uygulama açılıyor, FFmpeg'i paketin içinden
çalıştırıyor, yt-dlp bütün geliyor.

## Çalışan komut

PyInstaller 6.22.2, Python 3.14.6, Windows 11.

```
python -m PyInstaller --noconfirm --clean --name DakLink `
  --paths <proje kökü> `
  --add-data "<proje kökü>\ffmpeg;ffmpeg" `
  --collect-data customtkinter `
  <proje kökü>\daklink\__main__.py
```

## Doğrulananlar

Paketlenmiş exe `--diagnose` ile çalıştırıldı:

| Kontrol | Sonuç |
|---|---|
| `is_frozen()` | `paketlenmiş` — doğru algılıyor |
| `resource_path()` | `...\_internal` — `sys._MEIPASS` doğru çözülüyor |
| FFmpeg bulundu mu | Evet, `_internal\ffmpeg\ffmpeg.exe` |
| FFmpeg **çalıştı** mı | Evet, `9.0.1-essentials_build-www.gyan.dev` döndü |
| yt-dlp extractor | 1752 adet — dinamik import'lar paketlenmiş |
| CustomTkinter varlıkları | tema `.json` ve font dosyaları `_internal\customtkinter\assets` altında |
| Pencere açılıyor mu | Evet, 8 saniye ayakta kaldı, stderr boş |

## Boyut

```
toplam       290 MB   (1140 dosya)
  ffmpeg     196 MB
  geri kalan  94 MB
```

## Bulgular

**1. `--add-data`'nın göreli yolu `--specpath`'e göre çözülüyor.**
İlk build şu hatayla düştü: `Unable to find '<specpath>\ffmpeg' when adding binary
and data files`. Kaynak yolu mutlak vermek gerekiyor.

**2. Onefile kullanılmamalı.** FFmpeg 196 MB ve onefile her açılışta arşivi geçici
klasöre açıyor — uygulama saniyeler boyunca açılmaz ve diske 200 MB yazar. Onedir
(varsayılan) doğru tercih.

**3. Sürüm bilgisi paketlenmiş hâlde okunamıyor.** `importlib.metadata` dağıtım
bilgisine (dist-info) bakıyor, o da pakete girmiyor; durum ekranında CustomTkinter
ve yt-dlp sürümleri `?` görünüyor. Zararsız — `diagnostics.py` bunu zaten
`try/except` ile karşılıyor. İstenirse `--copy-metadata customtkinter
--copy-metadata yt-dlp` ile düzelir.

**4. `--collect-data customtkinter` gerekli mi, bilmiyoruz.** Bayrağı baştan
verdim, o yüzden onsuz denenmedi. Varlıkların paketlendiği doğrulandı ama
"bayrak olmasa da gelir miydi" sorusu açık. Gerçek paketlemede önce onsuz
denemeye değer.

**5. Zararsız uyarı:** `Failed to collect submodules for
'urllib3.contrib.emscripten'`. urllib3'ün tarayıcı (Pyodide) desteği; masaüstünde
kullanılmıyor.

## Gerçek paketlemeye kalanlar

- `--windowed` ile build (konsol penceresi açılmasın). Duman testi bilerek konsol
  modunda yapıldı ki traceback görülebilsin.
- İkon.
- FFmpeg'in *shared* derlemesine geçmek: `ffmpeg.exe` + `ffprobe.exe` + ortak
  DLL'ler toplamda ~110 MB, static'te 196 MB. ~86 MB tasarruf.
- SmartScreen / antivirüs yanlış pozitifleri.
