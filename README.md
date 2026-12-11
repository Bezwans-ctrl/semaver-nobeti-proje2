Uzaylılar Çay Bahçesinde

Kocaeli Sağlık ve Teknoloji Üniversitesi - Programlama Lab I - Proje 2

Nijad Mammadov (240501056) - Asgaragha Zarbaliyev (240501048)

Uzaylılar yol boyunca ilerleyip semavere ulaşmaya çalışıyor. Oyuncu yol kenarındaki yuvalara kule kurarak semaveri koruyor. Oyun kuralları kurallar.py içinde, UPBGE tarafı oyun_bge.py içinde.

Dosyalar
kurallar.py: Dosya okuma ve oyun kuralları. bge/bpy kullanmaz, tek başına çalışır.
oyun_bge.py: UPBGE oyunu. Kural motorunu çağırır, durumu 3B nesnelere yansıtır.
oyun.blend: Zemin, kamera, ışık ve şablon nesneleri.
test_calistir.py: Hocanın test çalıştırıcısı (değiştirilmedi).
paket_ornek/, deneme_verileri/: Örnek testler ve 5 deneme seviyesi.
varliklar/: Ses ve yazı tipi dosyaları.
aktif_seviye.txt: Oyunun yükleyeceği seviye klasörü.
Çalıştırma
ZIP'in tamamını bir klasöre çıkarın, dosya yapısını bozmayın.
UPBGE 0.50 Windows x64 paketini indirip çıkarın.
UPBGE klasöründeki blender.exe'yi açın, File > Open ile oyun.blend dosyasını seçin.
Fareyi 3B görünümün üzerine getirip P tuşuna basın.

oyun.blend dosyasını UPBGE klasöründeki blenderplayer.exe üzerine sürükleyerek ayrı pencerede de açabilirsiniz.

Kontroller
Tuş	İşlev
1 / 2 / 3	Simit Fırlatıcı / Çaydanlık / Lokum Tuzağı seç
Boş yuvaya sol tık	Kule kur (oyun başlamadan verilen emirler tick 0'da uygulanır)
Dolu yuvaya sol tık, sonra U	Kuleyi bir kez yükselt (ücret: ilk maliyetin yarısı, yukarı yuvarlanır; hasar %50 artar)
Boşluk	Elle oynamayı başlat / duraklat / devam et
D	Başlamadan önce dosyadaki hamlelerin demosunu oynat
R	Seviyeyi sıfırla
M	Sesi aç / kapat
Esc	Çık

Uzaylıların üstündeki çubuk kalan canı gösterir. Elle kazanılan oyunların en iyi sonucu rekorlar.json dosyasına seviye adıyla kaydedilir (önce kalan çay, sonra para, sonra süre).

Seviye değiştirme

Oyundan çıkın, aktif_seviye.txt içindeki satırı değiştirin (örneğin deneme_verileri/veri_2), kaydedin ve oyunu yeniden başlatın. Seviye dosyası sadece oyun açılırken okunur.

Yeni bir seviye klasöründe seviye.json, ayarlar.json, dalgalar.json ve hamleler.txt bulunmalı. Yol, yuvalar, semaver ve kamera seviye verisinden kurulur.

Testler

Proje klasöründe komut satırını açıp (adres çubuğuna cmd yazıp Enter) şunları çalıştırın. Python 3 gerekir.

py test_calistir.py paket_ornek
py kurallar.py deneme_verileri/veri_1

Python python adıyla çalışıyorsa py yerine onu yazın. İlk komut 6 örnek testi çalıştırır. İkinci komut sonuc.json ve log.csv dosyalarını yazar.

Deneme seviyelerinde dosyadaki hamlelerle çıkan sonuçlar:

Seviye	Durum	Son tick	Para	Çay
veri_1	KAZANDI	 96       	62	     4
veri_2	KAZANDI	125	        116	     11
veri_3	KAZANDI	175	        44       9
veri_4	KAZANDI	112	        6	     8
veri_5	KAZANDI	131	        14	     1
Kod yapısı

kurallar.py içinde tick_ilerlet bir tick'in 6 adımını sırayla uygular (hamleler, doğma, hareket, ateş, ölenler, semaver). hedef_sec menzildeki en ilerideki uzaylıyı seçer, eşitlikte küçük id kazanır. oyunu_oynat hamleleri tick'lere dağıtıp oyunu sonuna kadar oynatır.

oyun_bge.py içinde Bahce sınıfı var: giris fare ve klavyeyi okur, kare zamanı biriktirip her 0,1 saniyede adim ile kural motorunu çalıştırır, esle durumu 3B nesnelere yansıtır, arayuz para, çay, can çubuklarını ve sonuç ekranını çizer.