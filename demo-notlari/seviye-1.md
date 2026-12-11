# Seviye 1 · Demo notları

Kaynak klasörü: `deneme_verileri/veri_1`. Dosya demosunu seçmek için bu yolu `aktif_seviye.txt` içine yazıp oyunu yeniden başlatın ve D tuşuna basın.

Başlangıçta 157 para ve 8 bardak çay bulunur. Yol (0, 6) konumunda başlar, (18, 7) konumundaki semaverde biter. Toplam yol uzunluğu 27 birimdir.

## Kule yerleri

| Yuva | X | Y |
|---:|---:|---:|
| 1 | 16 | 9 |
| 2 | 18 | 5 |
| 3 | 6 | 3 |
| 4 | 5 | 5 |
| 5 | 12 | 8 |

## Geçerli dalgalar

| İlk tick | Tip | Adet | Doğum aralığı (tick) |
|---:|---|---:|---:|
| 12 | robot | 3 | 12 |
| 44 | yesil | 8 | 4 |
| 84 | ufo | 5 | 2 |

## Dosya demosunun sonucu

Son durum **KAZANDI**. Son tick **96**, kalan para **62**, kalan çay **4**.

Girdi okunurken atlanan kayıtlar:
- Hamle: 1 (bilinmeyen kule), 2 (gecersiz yuva), 7 (sira hatasi).
- Dalga: 3 (gecersiz sayi).
