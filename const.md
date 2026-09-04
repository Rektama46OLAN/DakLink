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
  gerekmez.

- **Site desteği yt-dlp'nin desteklediği tüm siteler kadardır.** Ayrıca bir
  site listesi tutulmaz.

- **Sertifika doğrulaması işletim sisteminin sertifika deposu üzerinden yapılır**
  (`truststore`), Python'un paket içi listesiyle değil.
  Gerekçe: antivirüs (Avast/Kaspersky vb.) ve kurumsal proxy'ler HTTPS trafiğini
  kendi kök sertifikalarıyla keser; o kök işletim sisteminin deposundadır ama
  Python'un listesinde değildir. Aksi hâlde kullanıcı hiçbir video indiremez —
  geliştirme makinesinde bizzat bu duvara çarpıldı (Avast Web Shield).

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

### Kapsam

- **Tek video indirilir.** Playlist ve kanal indirme kapsam dışıdır.

- **Varsayılan indirme konumu işletim sisteminin "İndirilenler" klasörüdür**,
  ayarlardan değiştirilebilir. Ayarlar `%APPDATA%/DakLink/settings.json`
  dosyasında tutulur.
