# Seviye 2 · Demo notları

Kaynak klasörü: `deneme_verileri/veri_2`. Dosya demosunu seçmek için bu yolu `aktif_seviye.txt` içine yazıp oyunu yeniden başlatın ve D tuşuna basın.

Başlangıçta 154 para ve 11 bardak çay bulunur. Yol (0, 3) konumunda başlar, (17, 8) konumundaki semaverde biter. Toplam yol uzunluğu 30 birimdir.

## Kule yerleri

| Yuva | X | Y |
|---:|---:|---:|
| 1 | 7 | 3 |
| 2 | 6 | 2 |
| 3 | 8 | 3 |
| 4 | 4 | 6 |
| 5 | 10 | 4 |

## Geçerli dalgalar

| İlk tick | Tip | Adet | Doğum aralığı (tick) |
|---:|---|---:|---:|
| 10 | robot | 3 | 9 |
| 40 | yesil | 8 | 4 |
| 72 | ufo | 6 | 2 |
| 112 | ufo | 7 | 2 |

## Dosya demosunun sonucu

Son durum **KAZANDI**. Son tick **125**, kalan para **116**, kalan çay **11**.

Girdi okunurken atlanan kayıtlar:
- Hamle: 1 (fazla parametre), 4 (gecersiz yuva), 8 (sira hatasi).
- Dalga: 2 (gecersiz sayi), 5 (eksik alan).
