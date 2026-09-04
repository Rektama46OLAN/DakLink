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

## [2026-09-04] FFmpeg birleştirme yolu test edilmedi
- Durum: `downloader.py` yazıldı ve tek akışlı indirme, FFmpeg-yok koruması ve hata
  yolları canlı test edildi. Ama asıl senaryo — video + ses ayrı inip FFmpeg ile
  birleşmesi — denenemedi çünkü makinede ffmpeg yok (`shutil.which` boş, `ffmpeg/`
  klasörü de boş).
- Sonraki adım: `ffmpeg/ffmpeg.exe` konumuna portable bir FFmpeg koyup iki akışlı bir
  indirme çalıştırmak. Doğrulanacaklar: `Merging` olayı geliyor mu, birleşmiş dosyanın
  yolu doğru mu (`_resulting_path`), iki akış boyunca ilerleme çubuğu geri zıplıyor mu.
- Bağlam: daklink/core/downloader.py, daklink/core/ffmpeg.py, const.md ("FFmpeg
  uygulamayla birlikte paketlenir")
