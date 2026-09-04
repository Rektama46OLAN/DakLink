# Geçmiş — Yarım Kalan İşler

Bir iş yarıda kalırsa buraya not bırakılır. **Amaç: hiçbir iş yarım kalmasın.**
Her oturum başında bu dosya kontrol edilir; buradaki maddeler bitmeden yeni işe geçilmez.

Bir madde tamamlandığında buradan silinir ve özeti `gecmislog.md`'ye taşınır.

## Format

```
## [TARİH] İş başlığı
- Durum: nerede kalındı
- Sonraki adım: ne yapılacak
- Bağlam: ilgili dosyalar / kararlar
```

---

## Açık işler

## [2026-09-04] Erken duman testi paketlemesi yapılmadı
- Durum: `const.md` "pencere açılıp ffmpeg bir kez çağrıldığı anda bir kerelik duman
  testi paketlemesi yapılır" diyor. FFmpeg artık yerinde ve çağrılıyor, yani koşul
  oluştu ama test henüz yapılmadı.
- Sonraki adım: PyInstaller ile tek seferlik bir build alıp CustomTkinter tema
  dosyalarının, yt-dlp extractor'larının ve `ffmpeg/` klasörünün paketlenebildiğini
  doğrulamak. Çıktı atılır, geliştirme kaynaktan sürer.
- Bağlam: const.md (Geliştirme ve dağıtım), daklink/core/paths.py (`resource_path`
  paketlenmiş hâlde `sys._MEIPASS`'e düşüyor, denenmedi)
