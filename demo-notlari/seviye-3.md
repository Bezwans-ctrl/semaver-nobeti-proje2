# Seviye 3 · Demo notları

Kaynak klasörü: `deneme_verileri/veri_3`. Dosya demosunu seçmek için bu yolu `aktif_seviye.txt` içine yazıp oyunu yeniden başlatın ve D tuşuna basın.

Başlangıçta 114 para ve 9 bardak çay bulunur. Yol (0, 7) konumunda başlar, (15, 6) konumundaki semaverde biter. Toplam yol uzunluğu 26 birimdir.

## Kule yerleri

| Yuva | X | Y |
|---:|---:|---:|
| 1 | 1 | 8 |
| 2 | 3 | 6 |
| 3 | 8 | 1 |
| 4 | 8 | 7 |
| 5 | 4 | 8 |

## Geçerli dalgalar

| İlk tick | Tip | Adet | Doğum aralığı (tick) |
|---:|---|---:|---:|
| 13 | ufo | 6 | 3 |
| 49 | yesil | 7 | 3 |
| 94 | robot | 2 | 9 |
| 130 | yesil | 8 | 4 |
| 167 | ufo | 5 | 2 |

## Dosya demosunun sonucu

Son durum **KAZANDI**. Son tick **175**, kalan para **44**, kalan çay **9**.

Girdi okunurken atlanan kayıtlar:
- Hamle: 1 (bilinmeyen kule), 4 (eksik parametre), 7 (gecersiz sayi), 8 (sira hatasi), 10 (fazla parametre).
- Dalga: 2 (bilinmeyen tip), 6 (eksik alan).
