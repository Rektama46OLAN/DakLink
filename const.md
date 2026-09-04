# Sabitler (const)

Projedeki değişmez gerçekler burada tutulur. Bir şey buraya yazıldıysa verili kabul edilir;
değiştirmeden önce Arda'ya sorulur.

---

## Gerçekler

### Mimari

- **`core/` katmanı Tkinter/CustomTkinter bilmez.** Bağımlılık tek yönlüdür:
  `ui/` → `core/`. Tersi asla olmaz.
  Gerekçe: indirme ve format mantığı GUI'siz test edilebilir kalır.

- **İndirme işi ayrı bir worker thread'de çalışır.** Worker, Tk widget'larına
  **asla** doğrudan dokunmaz; ilerleme olaylarını bir `queue.Queue`'ya yazar,
  UI bunu `root.after()` ile poll eder.
  Gerekçe: Tkinter thread-safe değildir; worker'dan widget'a dokunmak donma
  yerine rastgele çökme üretir.

- **Tüm dosya yolları (ffmpeg, ikon, tema, vb.) tek bir `resource_path()`
  fonksiyonundan geçer.** Yol string'leri koda dağıtılmaz.
  Gerekçe: paketlemeye geçişin tüm maliyeti bu tek fonksiyonda toplanır
  (`sys._MEIPASS`).

### Teknik

- **yt-dlp Python API ile kullanılır** (`import yt_dlp`), subprocess ile değil.
  Gerekçe: progress hook, metadata ve hata yakalama doğrudan Python nesneleri
  üzerinden yapılır; komut çıktısı parse edilmez.

- **FFmpeg uygulamayla birlikte paketlenir.** Kullanıcının ayrıca kurması
  gerekmez. Kaynak: gyan.dev'in Windows derlemesi
  (`ffmpeg-release-essentials.zip`, ffmpeg.org'un yönlendirdiği resmi derleme).
  Projede `ffmpeg/ffmpeg.exe` ve `ffmpeg/ffprobe.exe` bulunur — yt-dlp ikisini de
  kullanır. `ffplay.exe` alınmaz, bir oynatıcıdır ve gerekmez.
  Klasör `.gitignore`'da olduğu için depoda tutulmaz; kurulumu README'de.

- **Site desteği yt-dlp'nin desteklediği tüm siteler kadardır.** Ayrıca bir
  site listesi tutulmaz.

- **Sertifika doğrulaması işletim sisteminin sertifika deposu üzerinden yapılır**
  (`truststore`), Python'un paket içi listesiyle değil.
  Gerekçe: antivirüs (Avast/Kaspersky vb.) ve kurumsal proxy'ler HTTPS trafiğini
  kendi kök sertifikalarıyla keser; o kök işletim sisteminin deposundadır ama
  Python'un listesinde değildir. Aksi hâlde kullanıcı hiçbir video indiremez —
  geliştirme makinesinde bizzat bu duvara çarpıldı (Avast Web Shield).

### Format seçimi

- **Kısa listede çözünürlük başına tek satır gösterilir** (30fps ve 60fps ayrı
  satırlardır). Ham tablo "Daha fazla" ile açılır.

- **Codec tercihi uyumluluk önceliklidir: avc1 (h264) > vp9 > av01.**
  Gerekçe: h264 her cihazda ve her video düzenleyicide açılır; av01 daha küçük
  dosya verir ama eski cihazlarda oynamaz. Yüksek çözünürlüklerde h264 zaten
  sunulmadığı için liste kendiliğinden vp9/av01'e düşer.

- **Ses akışı videonun konteyner ailesinden seçilir** (mp4 videoya m4a, webm
  videoya opus). Gerekçe: FFmpeg yeniden kodlamadan birleştirir.

- **Aileler tutmuyorsa çıktı konteyneri `mkv` olur, mp4'e zorlanmaz.**
  Gerekçe: TikTok'un en yüksek çözünürlüğü h265 video + mp3 ses olarak
  geliyor; bu ikisi mp4'te bir arada durmuyor. mkv her oynatıcıda açılıyor,
  mp3'ü mp4'e sığdırmak ise bazı oynatıcılarda sesle sorun çıkarabilirdi.
  Arda 2026-09-04'te bu tercihi onayladı.

- **"Daha fazla" listesinde video-only satırlara `+bestaudio` eklenir.**
  Gerekçe: kullanıcı farkında olmadan sessiz dosya indirmesin.

- **Format tablosunda `"none"` ile eksik alan aynı şey değildir.** yt-dlp'de
  `vcodec`/`acodec` alanının `"none"` olması akışın kesin yokluğunu, alanın
  hiç gelmemesi ise codec'in bilinmediğini anlatır.
  - Video: codec bilinmiyorsa ve format bir çözünürlük bildiriyorsa video vardır.
  - Ses: codec bilinmiyorsa, site video codec'ini adıyla bildiriyorsa ses yok
    sayılır (ayrı ses akışıyla birleştirilir); hiçbir codec bildirilmemişse
    dosyanın sesli olduğu kabul edilir ve olduğu gibi indirilir.

  Gerekçe: X/Twitter hazır mp4'lerini codec bilgisi olmadan veriyor. İkisini
  aynı saymak o videoları "indirilebilir format yok" diye gösteriyordu; hepsini
  sesli saymak ise sesli bir dosyaya ikinci ses bindirme riski taşıyordu.

- **Kısa listede çözünürlük bildirmeyen formatlar gösterilmez** (elde başka
  format yoksa gösterilir). Gerekçe: liste "çözünürlük başına tek satır"
  olduğu için bunlar "? · mp4" diye görünüyor ve seçilemiyor. TikTok'un
  filigranlı `download` formatı böyle geliyor; "Daha fazla" listesinde
  notuyla birlikte duruyor.

### Arayüz

- **Var olan bir dosyanın üzerine asla yazılmaz.** Hedef klasörde aynı isimde
  dosya varsa kullanıcıya "bu dosya zaten var" denir; ya yeni bir ad verir ya
  işlemi iptal eder. Üzerine yazma seçeneği sunulmaz.
  Gerekçe: yt-dlp'nin varsayılan davranışı indirmeyi sessizce atlamak. Kullanıcı
  360p indirdikten sonra 1080p seçse dosya adı aynı olduğu için eski dosya
  kalıyor ve yeni kalitede indirdiğini sanıyordu.

- **İptal düğmesi yoktur.** Başlayan indirme biter.

- **"Daha fazla" işaretlenince aynı dropdown ham format tablosuyla dolar.**
  Ayrı pencere veya panel açılmaz.

- **İndirme klasörü video kartının altındaki "Değiştir" düğmesiyle seçilir.**
  Ayrı bir ayarlar ekranı yoktur; seçim `settings.json`'a yazılır.

- **Yarım kalmış indirme dosyaları (`.part`) silinmez.** Aynı indirme tekrar
  başlatılınca yt-dlp kaldığı yerden devam eder; kullanıcıya da devam
  edildiği söylenir.
  Gerekçe: ölçüldü — 20 MB'ta kesilen indirme ikinci denemede sıfırdan
  değil 20.287.345 bayttan sürdü ve bitince `.part` kendiliğinden
  temizlendi. Bu dosyaları "çöp" sayıp silmek, yarım kalan büyük bir
  indirmeyi baştan başlatırdı.

- **Pencere boyutu ve konumu hatırlanır.** Kayıtlı konum ekran dışında
  kalıyorsa yalnızca boyut geri yüklenir.
  Gerekçe: monitör değişince eski konum pencereyi görünmez yapabiliyor.

### Hata toleransı

- **Hatalar varsayılan olarak 3 kez denenir; yalnızca kalıcı olduğu bilinenler
  ilk seferde bırakılır** (video yok, giriş gerekiyor, desteklenmeyen site,
  bölge/yaş kısıtı). Liste bilerek bu yönde tutulur.
  Gerekçe: geçici hataları tek tek saymak denendi ve iki kez eksik kaldı —
  TikTok aynı geçici durum için hem "Unable to extract universal data for
  rehydration" hem "Unexpected response from webpage request" diyebiliyor.
  Bedel de asimetrik: geçici bir hatayı kaçırırsak kullanıcı olmayan bir hata
  görür, kalıcı bir hatayı boşuna denersek yalnızca birkaç saniye bekler.
  Yeniden denemenin işe yaradığı ölçüldü: TikTok'ta tek denemeyle 8/8
  başarısız olan link, 3 denemeyle 8/8 başarılı oldu.

- **İndirme yalnızca hiç veri inmemişken yeniden denenir.** Yarım kalmış bir
  indirmeyi baştan almak kullanıcının indirdiğini çöpe atardı.

### Testler

- **Testler ağa çıkmaz.** Gerçek sitelerden bir kez alınmış format tabloları
  `tests/data/` altında sabit veri olarak durur.
  Gerekçe: hata ayıklarken en çok vakit alan şey sitelerin o anki davranışıydı;
  testlerin buna bağlı olması onları hem yavaş hem güvenilmez yapardı.

- **Tablolar kaydedilirken imzalı/uzun URL alanları çıkarılır.** Depoya süresi
  dolmuş token girmesin ve dosyalar küçük kalsın diye.

### Geliştirme ve dağıtım

- **Geliştirme kaynaktan yapılır: `python -m daklink`.** Gerçek paketleme
  (PyInstaller) en son adımdır.
  Gerekçe: build döngüsü ~30-90 sn iken kaynaktan çalıştırma anlıktır; ayrıca
  `--windowed` paketlenmiş bir uygulamada yakalanmamış exception hiçbir çıktı
  üretmez, kaynaktan çalışırken tam traceback alınır.

- **Erken bir kerelik "duman testi" paketlemesi yapılır.** Pencere açılıp
  ffmpeg bir kez çağrıldığı anda, CustomTkinter + yt-dlp + ffmpeg üçlüsünün
  paketlenebildiği doğrulanır; çıktı atılır, geliştirme kaynaktan sürer.
  Gerekçe: paketleme sürprizini projenin sonunda değil başında görmek.

- **Build çıktısı proje klasörüne yazılmaz, `%LOCALAPPDATA%` altına yazılır**
  (`python build.py`). Gerekçe: proje OneDrive altında duruyor; 290 MB'lık
  çıktı senkronize edilmeye başlayınca OneDrive dosyaları kilitliyor ve bir
  sonraki build `PermissionError: [WinError 5]` ile düşüyor. Ayrıca her build
  OneDrive kotasından 290 MB yiyordu.

- **Paketleme tarifi `DakLink.spec` dosyasındadır**, komut satırı bayrakları
  dağıtılmaz. Gerekçe: komut satırından verilen göreli `--add-data` yolu
  `--specpath`'e göre çözülüp build'i düşürmüştü; spec içindeki yollar spec
  dosyasının klasörüne göre çözülüyor.

- **UPX sıkıştırması kullanılmaz.** Antivirüs yanlış pozitiflerini artırıyor.

- **Uygulama `%LOCALAPPDATA%\Programs\DakLink` altına kurulur**
  (`python install.py`), Başlat Menüsü kısayolu oraya bakar.
  Gerekçe: Windows'ta kullanıcıya özel kurulumların standart yeri, yönetici
  yetkisi istemiyor. Kısayol build çıktısına bakamaz çünkü orası her
  derlemede siliniyor — kısayol kırılırdı.

- **Kaldırma ayarları silmez.** `%APPDATA%\DakLink` yerinde bırakılır ki
  indirme klasörü tercihi yeniden kurulumda kaybolmasın.

### Kapsam

- **Tek video indirilir.** Playlist ve kanal indirme kapsam dışıdır.

- **Varsayılan indirme konumu işletim sisteminin "İndirilenler" klasörüdür**,
  ayarlardan değiştirilebilir. Ayarlar `%APPDATA%/DakLink/settings.json`
  dosyasında tutulur.
