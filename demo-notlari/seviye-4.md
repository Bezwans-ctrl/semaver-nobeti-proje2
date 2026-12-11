# Seviye 4 · Demo notları

Kaynak klasörü: `deneme_verileri/veri_4`. Dosya demosunu seçmek için bu yolu `aktif_seviye.txt` içine yazıp oyunu yeniden başlatın ve D tuşuna basın.

Başlangıçta 107 para ve 8 bardak çay bulunur. Yol (0, 6) konumunda başlar, (15, 1) konumundaki semaverde biter. Toplam yol uzunluğu 26 birimdir.

## Kule yerleri

| Yuva | X | Y |
|---:|---:|---:|
| 1 | 14 | 2 |
| 2 | 3 | 7 |
| 3 | 10 | 5 |
| 4 | 4 | 4 |
| 5 | 2 | 5 |
| 6 | 5 | 0 |

## Geçerli dalgalar

| İlk tick | Tip | Adet | Doğum aralığı (tick) |
|---:|---|---:|---:|
| 12 | yesil | 8 | 3 |
| 37 | robot | 3 | 10 |
| 64 | ufo | 6 | 2 |
| 102 | ufo | 6 | 2 |

## Dosya demosunun sonucu

Son durum **KAZANDI**. Son tick **112**, kalan para **6**, kalan çay **8**.

Girdi okunurken atlanan kayıtlar:
- Hamle: 4 (bilinmeyen komut), 6 (sira hatasi), 7 (eksik parametre), 8 (gecersiz yuva).
- Dalga: 2 (eksik alan).
