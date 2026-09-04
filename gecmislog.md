# Geçmiş Log

Rekt buraya çalışırken notlarını düşer.

**Buraya düşen loglar silinmez.** `gecmis.md` temizlendikçe kapanan maddeler burada birikir.
Yani "temizlik" bilgi kaybı anlamına gelmez — `gecmis.md` sadece açık işleri tutar,
kapanan her şeyin kalıcı kaydı buradadır.

Yarım kalan işler buraya değil `gecmis.md`'ye yazılır.

## Format

```
## [TARİH] İş başlığı — TAMAMLANDI
- Ne yapıldı: tek satır özet
- Dokunulan dosyalar: ...
```

---

## Log

## [2026-09-04] İskelet kararlarının const.md'ye işlenmesi — TAMAMLANDI
- Ne yapıldı: Mimari (core Tkinter bilmez, worker thread + queue, tek `resource_path()`),
  teknik (yt-dlp Python API, paketli FFmpeg), dağıtım (kaynaktan geliştirme +
  erken duman testi, gerçek paketleme sona) ve kapsam (tek video, varsayılan
  İndirilenler klasörü) kararları verilip `const.md`'ye yazıldı.
- Dokunulan dosyalar: const.md

## [2026-09-04] Proje iskeleti — TAMAMLANDI
- Ne yapıldı: `python -m daklink` çalışır hâle geldi; durum ekranı gösteren CTk penceresi
  açılıyor. `paths.py` (resource_path / user_data_dir / default_download_dir),
  `settings.py` (JSON yükle-kaydet) ve `ffmpeg.py` (paketli ikili + PATH fallback) gerçek
  çalışır durumda. `resolver.py`, `formats.py`, `downloader.py` imza + veri sınıfı
  seviyesinde iskelet (NotImplementedError).
- Dokunulan dosyalar: requirements.txt, daklink/__init__.py, daklink/__main__.py,
  daklink/core/{__init__,paths,settings,ffmpeg,resolver,formats,downloader}.py,
  daklink/ui/{__init__,app}.py

## [2026-09-04] resolver.resolve() — TAMAMLANDI
- Ne yapıldı: yt-dlp Python API ile link çözme yazıldı; canlı YouTube linkinde
  doğrulandı (başlık, kanal, süre, thumbnail, 24 format). Playlist linki tek videoya
  indirgeniyor, hatalar ResolveError'a sarılıyor.
- Yol boyunca çıkan iki sorun çözüldü: (1) Avast Web Shield'in HTTPS'i kesmesi yüzünden
  CERTIFICATE_VERIFY_FAILED alınıyordu — `core/net.py` + truststore ile OS sertifika
  deposuna geçildi; (2) yt-dlp `quiet` verilmesine rağmen stderr'e ERROR basıyordu —
  `core/_ydl.py` içinde SilentLogger ve hata metni sadeleştirme eklendi.
- Dokunulan dosyalar: daklink/core/{resolver,net,_ydl}.py, daklink/ui/app.py,
  requirements.txt, const.md

## [2026-09-04] formats.py — TAMAMLANDI
- Ne yapıldı: Ham format tablosunu kısa listeye indirgeme yazıldı. Canlı doğrulama:
  4K/60fps bir videoda 53 ham format -> 8 satır, kısa videoda 24 -> 2 satır.
  Elenenler: storyboard satırları, HLS kopyaları, -drc ses varyantları, çözünürlük
  başına fazla codec. Ses eşleştirmesi konteyner ailesine göre yapılıyor, tutmazsa mkv.
- Sentetik veriyle 8 uç durum test edildi (birleşik formatlı siteler, yalnız HLS,
  ayrı ses akışı olmayan site, aile uyuşmazlığı, sadece ses, boş tablo, 1 MB altı
  dosya, aynı çözünürlükte 30/60fps). İki hata bulunup düzeltildi: 1 MB altı dosyalar
  "0 MB" görünüyordu, ve aynı çözünürlükte 30fps 60fps'in üstünde sıralanıyordu.
- Dokunulan dosyalar: daklink/core/formats.py, const.md

## [2026-09-04] downloader.py — TAMAMLANDI (birleştirme yolu hariç, bkz. gecmis.md)
- Ne yapıldı: İndirme worker thread'de çalışıyor, yt-dlp hook'ları Progress/Merging/
  Finished/Failed olaylarına çevrilip kuyruğa yazılıyor. Canlı test: gerçek dosya indi
  (309 KB, yol doğru), FFmpeg-yok koruması devreye girdi, geçersiz link Failed döndü.
- İki incelik çözüldü: (1) video ve ses ayrı indiği için progress hook iki kez 0'dan
  100'e çıkıyor — biten akışların boyutu biriktirilip tek bir ilerleme gösteriliyor;
  (2) hook saniyede onlarca kez tetiklendiği için olaylar 0.1 sn'de bir gönderiliyor,
  ama akış bitince kısıtlama atlanıp çubuğun gerçek bitiş değerine ulaşması sağlanıyor.
- Dokunulan dosyalar: daklink/core/downloader.py

## [2026-09-04] FFmpeg birleştirme yolu — TAMAMLANDI
- Ne yapıldı: gyan.dev'den FFmpeg 9.0.1 essentials indirilip `ffmpeg/` altına
  ffmpeg.exe + ffprobe.exe olarak kondu (ffplay alınmadı, oynatıcı bize gerekmiyor).
  İki akışlı gerçek indirme çalıştırıldı: 133+140 -> "Me at the zoo.mp4".
- Doğrulananlar: Merging olayı geliyor, ilerleme hiç geriye zıplamıyor ve 1.0'a
  ulaşıyor, Finished'ın bildirdiği yol doğru, klasörde tek dosya kalıyor (ara
  dosyalar temizleniyor). ffprobe ile içerik doğrulandı: h264 320x240 + aac 44100 Hz.
- Dokunulan dosyalar: ffmpeg/ (git dışı), const.md, README.md

## [2026-09-04] Erken duman testi paketlemesi — TAMAMLANDI
- Ne yapıldı: PyInstaller 6.22.2 ile bir kerelik build alındı, paketlenmiş exe
  çalıştırılıp doğrulandı: sys._MEIPASS doğru çözülüyor, FFmpeg paketin içinden
  çalışıyor (sürüm döndü), yt-dlp'nin 1752 extractor'ı bütün geliyor, CustomTkinter
  tema/font varlıkları paketlenmiş, pencere açılıp ayakta kalıyor. Çıktı silindi
  (338 MB), geliştirme kaynaktan sürüyor.
- Beş bulgu `reports/duman-testi-paketleme.md`'ye yazıldı. Önemlileri: --add-data'nın
  göreli yolu --specpath'e göre çözülüyor (mutlak yol şart), ve onefile kullanılmamalı
  çünkü 196 MB'lık FFmpeg her açılışta geçici klasöre açılırdı.
- Yol boyunca eklenenler: ffmpeg.version() (yolun doğru olması ikilinin çalıştığını
  göstermiyor, ancak çağırarak anlaşılıyor; Windows'ta CREATE_NO_WINDOW ile konsol
  penceresi açılmıyor), core/diagnostics.py (Tk'siz durum listesi) ve
  `python -m daklink --diagnose` (konsolsuz paketlenmiş uygulamayı test etmenin yolu).
- Dokunulan dosyalar: daklink/core/{ffmpeg,diagnostics}.py, daklink/__main__.py,
  daklink/ui/app.py, reports/duman-testi-paketleme.md

## [2026-09-04] Arayüz — TAMAMLANDI
- Ne yapıldı: notes.md'deki akış kuruldu — link çubuğu, video kartı (thumbnail, başlık,
  kanal, süre), format dropdown'ı, "Daha fazla" onay kutusu, kayıt yeri satırı +
  "Değiştir", ilerleme çubuğu (yüzde, boyut, hız, kalan süre) ve dosya çakışması kutusu.
- Alınan kararlar (const.md'ye işlendi): var olan dosyanın üzerine asla yazılmaz —
  kullanıcı ya yeni ad verir ya vazgeçer; iptal düğmesi yok; "Daha fazla" aynı dropdown'ı
  doldurur; klasör seçimi kartın altındaki düğmeyle yapılır, ayrı ayarlar ekranı yok.
- core tarafında: downloader.target_path() eklendi ve start() artık hedef dosya yolunu
  alıyor (kontrol edilen yol ile yazılan yol aynı olsun diye). tasks.py (genel worker
  yardımcısı) ve thumbnail.py eklendi; link çözme ve görsel indirme de thread'e taşındı,
  pencere donmuyor.
- Test: uygulama programatik olarak sürülüp uçtan uca doğrulandı — link çözüldü, kart
  doldu (8 format), "Daha fazla" 8 <-> 49 arası geçiş yaptı, thumbnail yüklendi, indirme
  bitti ve dosya yerinde. Çakışmanın üç senaryosu ayrıca test edildi: vazgeçme, dolu bir
  ad verip tekrar sorulması, yeni adla inmesi.
- Ekran görüntüsünde kayıt yeri yolunun kırpıldığı görüldü, ortadan kısaltma eklendi.
- Dokunulan dosyalar: daklink/ui/{app,video_card,dialogs}.py,
  daklink/core/{downloader,tasks,thumbnail}.py, const.md

## [2026-09-04] X (Twitter) videoları indirilemiyordu — TAMAMLANDI
- Ne yapıldı: Arda test ederken X linklerinde kartın dolduğunu ama "indirilebilir format
  bulunamadı" dendiğini bildirdi. Sebep: X hazır mp4'lerini `vcodec: None, acodec: None`
  ile veriyor; formats.py `None` ile `"none"`u aynı sayıp bu formatları eliyordu. yt-dlp'de
  `"none"` kesin yokluk, eksik alan ise "bilinmiyor" demek.
- Çözüm: video için "codec bilinmiyor + çözünürlük var" = video sayılıyor. Ses için daha
  dar bir kural: site video codec'ini adıyla bildiriyorsa eksik ses codec'i "ses yok"
  kabul edilip birleştirmeye gidiliyor; hiçbir codec bildirilmemişse dosya sesli sayılıp
  olduğu gibi iniyor. Böylece sesli bir dosyaya ikinci ses bindirme riski de kapandı.
- Doğrulama: X videosu arayüzden indirildi, ffprobe ile kontrol edildi (h264 720x736 +
  aac 44100 Hz). YouTube'da regresyon yok (53->8 ve 24->2 aynı). Dört codec bildirim
  senaryosu sentetik veriyle ayrıca test edildi.
- Dokunulan dosyalar: daklink/core/formats.py, const.md

## [2026-09-04] TikTok'ta aralıklı çözme hatası — TAMAMLANDI
- Ne yapıldı: Arda bazı TikTok videolarının "Unable to extract universal data for
  rehydration" hatası verdiğini bildirdi. Ölçüldü: hata kalıcı değil, aralıklı —
  ilk ölçümde 8 denemede 3 hata, ikinci ölçümde 8/8 hata (sıkı limitleme). Hatalı
  denemeler hızlı (~1 sn), başarılılar yavaş (~2 sn) dönüyor.
- Çözüm: geçici görünen hatalarda 3 kez deneme (artan aralıkla), kalıcı hatalarda ilk
  seferde vazgeçme. Sınıflandırma `_ydl.is_retryable()`'da. Sonuç: 0/8 -> 8/8.
- İndirme de sayfayı yeniden çektiği için aynı koruma oraya da kondu; ama yalnızca
  henüz hiç veri inmemişken, yarım indirme çöpe gitmesin diye.
- Yol boyunca çıkan iki sorun daha: (1) indirme bir kez SSL "record layer failure" ile
  düştü — o da geçiciymiş, retryable listesine eklendi; (2) TikTok'un filigranlı
  `download` formatı çözünürlük bildirmediği için kısa listede "? · mp4" görünüyordu,
  artık kısa listeden eleniyor ve "Daha fazla"da notuyla duruyor.
- Doğrulama: TikTok arayüzden indirildi (hevc 720x1280 + mp3, mkv), klasörde artık
  dosyası kalmadı. X ve YouTube'da regresyon yok.
- Dokunulan dosyalar: daklink/core/{_ydl,resolver,downloader,formats}.py, const.md

## [2026-09-04] Otomatik test seti — TAMAMLANDI
- Ne yapıldı: pytest ile 63 test yazıldı, tamamı ağa çıkmadan 0.2 sn'de koşuyor.
  Gerçek format tabloları (YouTube 4K/kısa, X, TikTok) `tests/data/` altına sabit veri
  olarak alındı; imzalı URL alanları çıkarıldı ki depoya token girmesin.
- Kapsam: formats (22), downloader/target_path ve dosya çakışması (18), _ydl hata
  sınıflandırma ve mesaj sadeleştirme (17), settings bozuk/eksik dosya (6).
  Bugüne kadar yaşanan altı hatanın hepsi teste bağlandı.
- Test setinin işe yaradığı mutasyonla doğrulandı: X hatası (`None` = yokluk) koda geri
  konunca yalnızca ilgili test düştü, diğer 62'si geçti.
- Yol boyunca çıkan hata: fixture alırken TikTok yeni bir mesaj verdi ("Unexpected
  response from webpage request") ve yeniden deneme listesinde olmadığı için denenmedi.
  Sınıflandırma tersine çevrildi — artık varsayılan "yeniden dene", istisna kalıcı
  hatalar. `logged-in` kalıbının kaçtığı da bu sırada yakalandı.
- Dokunulan dosyalar: tests/*, pytest.ini, requirements-dev.txt,
  daklink/core/_ydl.py, const.md, README.md

## [2026-09-04] Paketleme — TAMAMLANDI
- Ne yapıldı: Arda'nın verdiği ikon .ico'ya çevrildi (siyah çerçeve kırpıldı, köşeler
  şeffaflaştırıldı, 16'dan 256'ya yedi boyut), pencereye ve kutulara bağlandı.
  DakLink.spec tarifi ve `python build.py` yazıldı, --windowed exe üretildi.
- Uçtan uca doğrulandı: paketlenmiş exe klavye ve fareyle sürülüp gerçek bir indirme
  yapıldı — Me at the zoo.mp4, 744.412 bayt, ffprobe ile h264 + aac doğrulandı. Yani
  paketin içindeki FFmpeg birleştirmeyi de yaptı.
- Üç sorun çıktı ve çözüldü: (1) build çıktısı proje içine yazılınca OneDrive 290 MB'ı
  senkronize edip dosyaları kilitledi, ikinci build PermissionError ile düştü — build.py
  artık %LOCALAPPDATA% altına yazıyor; (2) konsolsuz derlemede --diagnose çıktısı hiçbir
  yere düşmüyordu, artık %APPDATA%'ya utf-8-sig ile yazılıp açılıyor (BOM'suz UTF-8'i
  Not Defteri tanımayıp Türkçe karakterleri bozuyordu); (3) app.py ile dialogs.py
  arasında dairesel import doğdu, ikon ayrı bir ui/icon.py modülüne alındı.
- Yapılmayan: FFmpeg shared derlemesi. gyan.dev yalnızca .7z veriyor, makinede 7-Zip yok
  ve paket "full" sürüm; beklenen ~86 MB kazanç belirsizleşti. reports/paketleme.md'de.
- Dokunulan dosyalar: assets/, DakLink.spec, build.py, daklink/ui/{icon,app,dialogs}.py,
  daklink/__main__.py, const.md, README.md, reports/paketleme.md

## [2026-09-04] Başlat Menüsü'ne kurulum — TAMAMLANDI
- Ne yapıldı: `install.py` yazıldı. Uygulamayı `%LOCALAPPDATA%/Programs/DakLink` altına
  kopyalıyor (Windows'ta kullanıcıya özel kurulumların standart yeri, yönetici yetkisi
  istemiyor) ve Başlat Menüsü'ne .lnk koyuyor. Kısayol build çıktısına bakmıyor; orası
  her derlemede silindiği için kısayol kırılırdı.
- .lnk PowerShell'in WScript.Shell COM nesnesiyle yazılıyor, pywin32 bağımlılığı
  eklenmedi. Paket yoksa install.py önce build.py'yi çağırıyor.
- Doğrulama: Arda Başlat Menüsü'nden uygulamaya ulaştığını bildirdi. --uninstall de
  denendi: kurulum klasörü ve kısayol silindi (diğer 47 kısayola dokunulmadı), ayarlar
  korundu; geri kurulum sonrası kısayol hedefi doğru ve uygulama açılıyor.
- Not: Windows arama indeksini (Search.CollatorDSO) sorgulayarak doğrulamaya çalışmak
  işe yaramadı — Windows 11'de Başlat Menüsü uygulama sonuçları o indeksten değil,
  kendi uygulama önbelleğinden geliyor. Yanlış araçtı.
- Dokunulan dosyalar: install.py, README.md, const.md

## [2026-09-04] Arayüz cilası — TAMAMLANDI
- Ne yapıldı: (1) indirme bitince "Klasörü aç" düğmesi (core/reveal.py, dosyayı
  klasörde seçili açıyor); (2) link çözme yeniden denerken durum satırı "Site yanıt
  vermedi, tekrar deneniyor (2/3)" diyor — resolver'a on_retry geri çağrısı eklendi,
  worker thread Tk'ye dokunmuyor, haberi kuyruğa yazıyor; (3) pencere boyutu ve konumu
  settings.json'a yazılıp geri yükleniyor, ekran dışındaysa yalnızca boyut;
  (4) yarım kalmış indirme varsa kullanıcıya devam edildiği söyleniyor.
- Listedeki 4. madde ("geride kalan .part dosyalarını temizle") ölçüm sonrası iptal
  edildi: .part çöp değil, devam dosyası. 20 MB'ta kesilen indirme ikinci denemede
  20.287.345 bayttan sürdü ve bitince kendiliğinden silindi. Silmek yerine görünür
  yapıldı.
- Yol boyunca çıkan hata: pencere kapanırken sıradaki after çağrıları ölü pencereye
  vurup Tcl hatası basıyordu (--windowed derlemede stderr olmadığı için görünmüyordu).
  Poll zamanlayıcısı kapanışta iptal ediliyor.
- Testler 63'ten 85'e çıktı (has_partial, geometri doğrulama, ayar alanının korunması,
  yol kısaltma).
- Dokunulan dosyalar: daklink/core/{reveal,resolver,downloader,settings}.py,
  daklink/ui/app.py, tests/*, const.md

## [2026-09-04] install.py eski paketi kuruyordu — TAMAMLANDI
- Ne yapıldı: Cila kurulu sürümde görünmeyince fark edildi — kurulan exe'nin zaman
  damgası ilk build'e aitti. Sebep: install.py "paket yoksa derle" davranışındaydı,
  paket durduğu için eski sürümü kopyalıyordu. Kod değiştirip kurunca değişiklik
  gelmiyordu, üstelik sessizce.
- Çözüm: kurulum artık her seferinde derliyor; derlemeyi atlamak isteyen
  `--skip-build` verir (paket yoksa o da derler).
- Test yazarken ikinci bir açık çıktı: derleme çıktı üretmezse install() ham
  FileNotFoundError ile çöküyordu, artık "paket bulunamadı" deyip 1 dönüyor.
- Doğrulama: yeniden kuruldu, exe zaman damgası güncel, uygulama kapanışta
  window_geometry yazdı — yani cila kurulu sürümde.
- Testler 85'ten 90'a çıktı (tests/test_install.py).
- Dokunulan dosyalar: install.py, tests/test_install.py, README.md
