# Notlar

Arda buraya fikirlerini atar. Rekt ile fikirleşilir, olgunlaşınca Rekt en sonda bu dosyaya ekler.

## Akış

1. Arda fikri paylaşır.
2. Rekt ile tartışılır / netleştirilir.
3. Onay verilince Rekt fikri aşağıya işler.

---

## Fikirler

### 1. Video İndirme Uygulaması (masaüstü)

**Amaç:** Bir video linkini çözüp indiren masaüstü uygulaması.

**Teknoloji:**
- `yt-dlp` — link çözme, metadata ve indirme
- `FFmpeg` — ayrı video + ses akışlarını birleştirme (uygulamayla birlikte portable olarak paketlenecek)
- `CustomTkinter` — GUI

**Akış:**
1. **Link ekranı:** tek input + "git" butonu. Kullanıcı video linkini yapıştırır.
2. Link girilince `yt-dlp` ile metadata çekilir → **video kartı** gösterilir: thumbnail, başlık, süre, "İndir" butonu + format dropdown.
3. Dropdown'da videoya göre **gerçekten mevcut olan** formatlar listelenir (sabit liste değil). Altında **"Daha fazla"** ile `yt-dlp`'nin sunduğu tüm formatlar açılır.
4. Seçilen format indirilir. Video ve ses ayrıysa FFmpeg ile birleştirilir.

**Kararlar:**
- **FFmpeg:** uygulamayla birlikte paketlenir, kullanıcının ayrıca kurmasına gerek yok.
- **İndirme konumu:** varsayılan "İndirilenler" klasörü; ayarlardan değiştirilebilir.
- **İlerleme:** progress bar + indirme hızı + kalan süre. İndirme ayrı thread'de çalışır, GUI donmaz (`yt-dlp` progress hook).
- **Kapsam:** şimdilik tek video (playlist/kanal yok).
- **Site desteği:** `yt-dlp`'nin desteklediği tüm siteler.
