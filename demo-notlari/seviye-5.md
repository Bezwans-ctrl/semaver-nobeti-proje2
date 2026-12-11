# Seviye 5 · Demo notları

Kaynak klasörü: `deneme_verileri/veri_5`. Dosya demosunu seçmek için bu yolu `aktif_seviye.txt` içine yazıp oyunu yeniden başlatın ve D tuşuna basın.

Başlangıçta 111 para ve 10 bardak çay bulunur. Yol (0, 1) konumunda başlar, (17, 6) konumundaki semaverde biter. Toplam yol uzunluğu 36 birimdir.

## Kule yerleri

| Yuva | X | Y |
|---:|---:|---:|
| 1 | 8 | 5 |
| 2 | 13 | 7 |
| 3 | 3 | 2 |
| 4 | 9 | 8 |
| 5 | 10 | 0 |

## Geçerli dalgalar

| İlk tick | Tip | Adet | Doğum aralığı (tick) |
|---:|---|---:|---:|
| 4 | ufo | 5 | 3 |
| 36 | robot | 3 | 10 |
| 70 | yesil | 8 | 3 |

## Dosya demosunun sonucu

Son durum **KAZANDI**. Son tick **131**, kalan para **14**, kalan çay **1**.

Girdi okunurken atlanan kayıtlar:
- Hamle: 1 (fazla parametre), 3 (bilinmeyen komut), 5 (gecersiz sayi), 7 (sira hatasi).
- Dalga: 2 (bilinmeyen tip), 4 (eksik alan).
