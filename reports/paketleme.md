# Paketleme (2026-09-04)

Dağıtılabilir sürümün üretilmesi. Öncesindeki hazırlık için
`duman-testi-paketleme.md`.

**Sonuç: çalışıyor.** Paketlenmiş uygulama link çözüyor, format listeliyor,
indiriyor ve paketin içindeki FFmpeg ile birleştiriyor.

## Nasıl derlenir

```
python build.py
```

Tarif `DakLink.spec` dosyasında. Çıktı:
`%LOCALAPPDATA%\DakLink\build\dist\DakLink\DakLink.exe`

## Uçtan uca doğrulama

Paketlenmiş exe klavye ve fareyle sürülerek test edildi (kaynaktan değil,
gerçekten exe'den):

| Adım | Sonuç |
|---|---|
| Uygulama açılıyor | Evet, konsol penceresi yok |
| Başlık çubuğu ikonu | Var |
| Link çözme | `Me at the zoo` çözüldü, thumbnail geldi |
| Format listesi | 2 format |
| İndirme | `İndirme tamamlandı.` |
| Dosya | `C:\Users\Arda\Downloads\Me at the zoo.mp4`, 744.412 bayt |
| İçerik (ffprobe) | h264 320x240 + aac 44100 Hz — birleştirme çalıştı |

`--diagnose` çıktısı (exe'den):

```
Çalışma biçimi   : paketlenmiş
yt-dlp extractor : 1752 adet
FFmpeg           : 9.0.1-essentials_build-www.gyan.dev — ...\_internal\ffmpeg\ffmpeg.exe
Kaynak kökü      : ...\_internal
```

## Boyut

```
toplam       290 MB
  ffmpeg     196 MB
  geri kalan  95 MB
DakLink.exe   15 MB (ikon gömülü)
```

## Bulgular

**1. Build çıktısı OneDrive'a yazılmamalı.** Proje `C:\Users\Arda\OneDrive\...`
altında. İlk build `dist/` klasörünü proje içine yazdı, OneDrive 290 MB'ı
senkronize etmeye başladı ve dosyaları kilitledi; bir sonraki build
`PermissionError: [WinError 5] Erişim engellendi` ile düştü. Bu yüzden
`build.py` çıktıyı `%LOCALAPPDATA%` altına yazıyor. Yan fayda: her build
OneDrive kotasından 290 MB yemiyor.

**2. Spec dosyası `--add-data` yol tuzağını çözüyor.** Duman testinde komut
satırından verilen göreli yol `--specpath`'e göre çözülüp build'i düşürmüştü.
Spec içindeki göreli yollar spec dosyasının klasörüne göre çözüldüğü için
sorun ortadan kalktı.

**3. `--diagnose` konsolsuz derlemede dosyaya yazıyor.** `console=False`
olduğu için stdout yok (`print` bile patlar, `sys.stdout is None`). Çıktı
`%APPDATA%\DakLink\daklink-tani.txt` dosyasına yazılıp açılıyor. Exe'nin
yanına yazılmıyor: Program Files'a kurulursa orası yazılabilir değil.
Dosya `utf-8-sig` yazılıyor — BOM'suz UTF-8'i Not Defteri her zaman
tanımıyor ve Türkçe karakterler bozuk görünüyordu.

**4. UPX kapalı.** Sıkıştırma antivirüs yanlış pozitiflerini artırıyor.

## Yapılmayanlar

**FFmpeg'in shared derlemesi.** ~86 MB kazanç bekleniyordu ama gyan.dev shared
paketi yalnızca `.7z` olarak veriyor (`ffmpeg-release-full-shared.7z`),
makinede 7-Zip kurulu değil ve o paket "full" sürüm — bizim ihtiyacımızdan
fazla codec içerdiği için beklenen kazanç da belirsiz. İstenirse `py7zr` ile
açılıp denenebilir.

**Kod imzalama.** İmzasız exe'de SmartScreen "bilinmeyen yayımcı" uyarısı
çıkar. Kod imzalama sertifikası ücretli; kişisel kullanımda gerek yok,
dağıtıma çıkılırsa konuşulmalı.
