"""UPBGE 0.50 oyun denetleyicisi. Kamera üzerindeki Always sensörü guncelle'yi çağırır."""
import json
import math
from pathlib import Path

import aud
import bge
import blf
import gpu
from gpu_extras.batch import batch_for_shader
from mathutils import Matrix, Vector

import kurallar


KOK = Path(bge.logic.expandPath("//"))
TIPLER = ("simit", "caydanlik", "lokum")
ADLAR = ("Simit Fırlatıcı", "Çaydanlık", "Lokum Tuzağı")
MESAJ = {"KURULDU": "Kule kuruldu", "YUVA_DOLU": "Yuva dolu", "PARA_YETERSIZ": "Para yetersiz",
         "YUKSELTILDI": "Kule yükseltildi", "SON_SEVIYE": "Kule en yüksek seviyede",
         "BOS_YUVA": "Burada henüz kule yok"}
ACIK = (.97, .94, .81, 1)
YESIL = (.62, .86, .62, 1)
ALTIN = (1, .76, .34, 1)
SOLUK = (.70, .80, .73, 1)
PANEL = (.049, .121, .109, .97)
KOYU = (.028, .078, .074, .97)


class Bahce:
    def __init__(self, sahne):
        self.sahne = sahne
        self.kamera = sahne.active_camera
        self.ana_yazi = blf.load(str(KOK / "varliklar" / "Metin.ttf"))
        self.baslik = blf.load(str(KOK / "varliklar" / "Baslik.ttf"))
        self.shader = gpu.shader.from_builtin("UNIFORM_COLOR")
        self.sesler = {}
        self.cihaz = None
        try:
            self.cihaz = aud.Device()
            for ad in ("kur", "atis", "ulas", "zafer", "son"):
                self.sesler[ad] = aud.Sound(str(KOK / "varliklar" / (ad + ".wav")))
        except (RuntimeError, OSError):
            pass
        self.sessiz = False
        kayit = (KOK / "aktif_seviye.txt").read_text(encoding="utf-8-sig").strip()
        self.klasor = (KOK / kayit).resolve()
        self.nesneler = []
        self.baslat()
        sahne.post_draw.append(self.arayuz)
        bge.logic.mouse.visible = True

    def ses(self, ad):
        if not self.sessiz and self.cihaz and ad in self.sesler:
            self.cihaz.play(self.sesler[ad])

    def ekle(self, sablon, konum, olcek=(1, 1, 1)):
        nesne = self.sahne.addObject(sablon)
        nesne.worldPosition = konum
        nesne.localScale = olcek
        self.nesneler.append(nesne)
        return nesne

    def baslat(self):
        for nesne in self.nesneler:
            if not nesne.invalid:
                nesne.endObject()
        self.nesneler = []
        seviye, ayar, dalga, hamle, hata = kurallar.veri_yukle(self.klasor)
        self.durum = kurallar.yeni_oyun(seviye, ayar, dalga)
        self.dosya_hamleleri = hamle
        self.hatalar = hata
        self.seviye = seviye
        self.bekleyen = []
        self.aktif = False
        self.demo = False
        self.secili_tip = 0
        self.secili_yuva = 0
        self.mesaj = ""
        self.kalan_zaman = 0.0
        self.onceki = bge.logic.getFrameTime()
        self.kule_modelleri, self.uzayli_modelleri = {}, {}
        self.pirildir = []
        self.rekorlar = self.rekor_oku()
        self.harita_kur()
        self.isaret = self.ekle("Secim", (0, 0, 0))
        self.isaret.visible = False

    def harita_kur(self):
        yol = self.seviye["yol"]
        yuvalar = self.seviye["yuvalar"]
        xs, ys = zip(*(yol + yuvalar))
        cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
        gen, boy = max(xs) - min(xs) + 3.2, max(ys) - min(ys) + 3.5
        self.kamera.ortho_scale = max(12, gen / .91, boy * 1.68 / .72)
        self.kamera.worldPosition = (cx, cy - 30 * math.tan(math.radians(28)), 30)
        zemin = self.sahne.objects["Zemin"]
        zemin.worldPosition = (cx, cy, 0)
        zemin.localScale = (gen + 1.4, boy + .5, 1)
        for a, b in zip(yol, yol[1:]):
            dx, dy = b[0] - a[0], b[1] - a[1]
            uzunluk = math.hypot(dx, dy)
            if not uzunluk:
                continue
            aci = math.atan2(dy, dx)
            parca = self.ekle("Yol", ((a[0]+b[0])/2, (a[1]+b[1])/2, 0), (uzunluk, .92, 1))
            parca.applyRotation((0, 0, aci), False)
            for i in range(1, math.ceil(uzunluk)):
                iz = self.ekle("Iz", (a[0] + i*dx/uzunluk, a[1] + i*dy/uzunluk, 0))
                iz.applyRotation((0, 0, aci), False)
        for x, y in yol:
            self.ekle("Viraj", (x, y, 0))
        self.ekle("Giris", (*yol[0], .01))
        self.ekle("Semaver", (*yol[-1], .04))
        for x, y in yuvalar:
            self.ekle("Yuva", (x, y, 0))
        for i in range(max(2, int(gen / 1.25))):
            x = cx - gen/2 + .7 + i*1.25
            self.ekle("CayFidani", (x, cy + boy/2 - .35, 0), (.90,.90,.85 + .08*(i%3)))
        for x in (cx-gen/2+.5, cx+gen/2-.5):
            for y in (cy-boy/2+.45, cy+boy/2-.45):
                self.ekle("Fener", (x,y,0))

    def rekor_oku(self):
        try:
            with (KOK / "rekorlar.json").open(encoding="utf-8") as dosya:
                veri = json.load(dosya)
            return veri if isinstance(veri, dict) else {}
        except (OSError, ValueError):
            return {}

    def rekor_yaz(self):
        if self.demo or self.durum["durum"] != "KAZANDI":
            return
        anahtar = self.klasor.name
        puan = [self.durum["cay"], self.durum["para"], -self.durum["tick"]]
        onceki = self.rekorlar.get(anahtar)
        if isinstance(onceki, list) and puan <= onceki:
            return
        self.rekorlar[anahtar] = puan
        try:
            hedef = KOK / "rekorlar.json"
            gecici = hedef.with_suffix(".tmp")
            gecici.write_text(json.dumps(self.rekorlar, indent=2), encoding="utf-8")
            gecici.replace(hedef)
        except OSError:
            self.mesaj = "Rekor dosyasına yazılamadı"

    def fare_yuvasi(self):
        mx, my = bge.logic.mouse.position
        gen, boy = bge.render.getWindowWidth(), bge.render.getWindowHeight()
        sonuc = None
        for i, (x,y) in enumerate(self.seviye["yuvalar"], 1):
            sx, sy = self.kamera.getScreenPosition((x,y,.30))
            kenar, _ = self.kamera.getScreenPosition((x+.62,y,.30))
            mesafe = math.hypot((sx-mx)*gen, (sy-my)*boy)
            if mesafe <= max(9, abs(kenar-sx)*gen) and (sonuc is None or mesafe < sonuc[0]):
                sonuc = (mesafe, i)
        return sonuc[1] if sonuc else None

    def komut(self, tip, yukselt=False):
        if self.demo or not self.secili_yuva or self.durum["durum"] != "OYNUYOR":
            return
        h = {"tick": self.durum["tick"] + 1, "yuva": self.secili_yuva, "tip": tip}
        if yukselt:
            h["komut"] = "YUKSELT"
        self.bekleyen.append(h)
        self.mesaj = f"Yuva {self.secili_yuva} için emir hazır"

    def giris(self):
        e = bge.events
        klavye = bge.logic.keyboard.inputs
        if klavye[e.RKEY].activated:
            self.baslat()
            return
        if klavye[e.MKEY].activated:
            self.sessiz = not self.sessiz
        if self.durum["durum"] != "OYNUYOR":
            return
        if klavye[e.DKEY].activated and not self.aktif and self.durum["tick"] < 0:
            self.bekleyen.clear()
            self.demo = True
            self.aktif = True
            self.mesaj = "Dosyadaki hamleler uygulanıyor"
        if klavye[e.SPACEKEY].activated:
            self.aktif = not self.aktif
        for i, tus in enumerate((e.ONEKEY, e.TWOKEY, e.THREEKEY)):
            if klavye[tus].activated:
                self.secili_tip = i
        if bge.logic.mouse.inputs[e.LEFTMOUSE].activated:
            yuva = self.fare_yuvasi()
            if yuva is not None:
                self.secili_yuva = yuva
                self.isaret.worldPosition = (*self.seviye["yuvalar"][yuva-1], 0)
                self.isaret.visible = True
                if yuva not in self.durum["kuleler"]:
                    self.komut(TIPLER[self.secili_tip])
                else:
                    self.mesaj = f"Yuva {yuva} seçildi"
        if klavye[e.UKEY].activated:
            self.komut(TIPLER[self.secili_tip], True)

    def esle(self):
        for no, kule in self.durum["kuleler"].items():
            if no not in self.kule_modelleri:
                yer = self.seviye["yuvalar"][no-1]
                self.kule_modelleri[no] = self.ekle(kule["tip"], (*yer, .02))
            if kule["seviye"] == 2:
                self.kule_modelleri[no].localScale = (1.2,1.2,1.2)
        yasayan = set()
        for u in self.durum["uzaylilar"]:
            kimlik = u["id"]
            yasayan.add(kimlik)
            yer = (*u["konum"], .10)
            if kimlik not in self.uzayli_modelleri:
                self.uzayli_modelleri[kimlik] = self.ekle(u["tip"], yer)
            self.uzayli_modelleri[kimlik].worldPosition = yer
        for kimlik in self.uzayli_modelleri.keys() - yasayan:
            self.uzayli_modelleri.pop(kimlik).endObject()

    def adim(self):
        hamleler = self.dosya_hamleleri if self.demo else self.bekleyen
        olaylar = kurallar.tick_ilerlet(self.durum, hamleler)
        self.bekleyen.clear()
        self.esle()
        for _, olay, detay in olaylar:
            if olay in MESAJ:
                self.mesaj = MESAJ[olay] + "  /  Yuva " + detay.split()[0]
                if olay in ("KURULDU", "YUKSELTILDI"):
                    self.ses("kur")
            elif olay == "ULASTI":
                self.ses("ulas")
            elif olay == "ATES":
                no, hedef = map(int, detay.split())
                bas = self.seviye["yuvalar"][no-1]
                hedef_nesne = self.uzayli_modelleri.get(hedef)
                if hedef_nesne is not None:
                    son = tuple(hedef_nesne.worldPosition)
                    self.pirildir.append((self.ekle("Kivilcim", (*bas,.75)), (*bas,.75), son, self.onceki))
                self.ses("atis")
        if self.durum["durum"] != "OYNUYOR":
            self.aktif = False
            self.ses("zafer" if self.durum["durum"] == "KAZANDI" else "son")
            self.rekor_yaz()

    def kare(self):
        simdi = bge.logic.getFrameTime()
        fark = max(0, simdi-self.onceki)
        self.onceki = simdi
        self.giris()
        if self.aktif:
            self.kalan_zaman += fark
            while self.kalan_zaman + 1e-9 >= .10 and self.aktif:
                self.kalan_zaman -= .10
                self.adim()
        for veri in self.pirildir[:]:
            nesne, bas, son, zaman = veri
            oran = (simdi-zaman)/.095
            if oran >= 1:
                nesne.endObject()
                self.pirildir.remove(veri)
            else:
                nesne.worldPosition = Vector(bas).lerp(Vector(son), max(0, oran))

    def kutu(self, x, y, w, h, renk):
        noktalar = [(x,y,0), (x+w,y,0), (x+w,y+h,0), (x,y+h,0)]
        self.shader.bind()
        self.shader.uniform_float("color", renk)
        batch_for_shader(self.shader, "TRI_FAN", {"pos": noktalar}).draw(self.shader)

    def yazi(self, x, y, metin, boy=18, renk=ACIK, baslik=False):
        f = self.baslik if baslik else self.ana_yazi
        blf.size(f, max(8, round(boy*self.oran)))
        blf.position(f, x, y, 0)
        blf.color(f, *renk)
        blf.draw(f, str(metin))

    def arayuz(self):
        w, h = bge.render.getWindowWidth(), bge.render.getWindowHeight()
        if w <= 0 or h <= 0:
            return
        self.oran = s = min(w/1280, h/720)
        with gpu.matrix.push_pop(), gpu.matrix.push_pop_projection():
            gpu.matrix.load_identity()
            gpu.matrix.load_projection_matrix(Matrix(((2/w,0,0,-1),(0,2/h,0,-1),(0,0,-1,0),(0,0,0,1))))
            gpu.state.blend_set("ALPHA")
            gpu.state.depth_test_set("NONE")
            self.kutu(0, h-83*s, w, 83*s, PANEL)
            self.kutu(0, h-85*s, w, 2*s, ALTIN)
            self.yazi(24*s,h-26*s,"ÇAY BAHÇESİ   /   " + self.klasor.name.upper(),15,YESIL)
            self.yazi(24*s,h-63*s,"SEMAVER NÖBETİ",37,ACIK,True)
            d = self.durum
            dalga = sum(k["tick"] <= d["tick"] for k in d["dalgalar"])
            bilgiler = [("PARA", d["para"]), ("ÇAY", d["cay"]),
                        ("DALGA", f'{dalga} / {len(d["dalgalar"])}'), ("TICK", max(0,d["tick"]))]
            for i,(ad,deger) in enumerate(bilgiler):
                x = w - (405-99*i)*s
                self.yazi(x,h-27*s,ad,14,SOLUK)
                self.yazi(x,h-62*s,deger,31,ALTIN if i==0 else ACIK,True)
            self.kutu(0,0,w,91*s,KOYU)
            for i,tip in enumerate(TIPLER):
                x = (20 + 204*i)*s
                secili = i == self.secili_tip
                self.kutu(x,14*s,194*s,60*s,PANEL if not secili else (.18,.33,.25,1))
                self.kutu(x,14*s,(3 if secili else 1)*s,60*s,ALTIN if secili else SOLUK)
                fiyat = d["ayarlar"]["kuleler"][tip]["maliyet"]
                self.yazi(x+12*s,48*s,f"{i+1}    {ADLAR[i]}",22,ACIK,True)
                self.yazi(x+12*s,24*s,f"{fiyat} para",15,ALTIN)
            self.yazi(653*s,52*s,"1/2/3 seç  ·  Yuvaya tıkla  ·  U yükselt",17)
            self.yazi(653*s,25*s,"Boşluk başlat/duraklat   ·   R sıfırla   ·   M ses",15,SOLUK)
            for u in d["uzaylilar"]:
                x,y = self.kamera.getScreenPosition((*u["konum"],1.12))
                x, y = x*w-14*s, (1-y)*h
                oran = u["can"] / d["ayarlar"]["dusmanlar"][u["tip"]]["can"]
                self.kutu(x,y,28*s,4*s,KOYU)
                self.kutu(x,y,28*s*oran,4*s,YESIL)
            for no,(x,y) in enumerate(self.seviye["yuvalar"],1):
                sx,sy = self.kamera.getScreenPosition((x+.27,y-.36,.40))
                self.yazi(sx*w,(1-sy)*h,str(no),16,ACIK,True)
            if d["durum"] != "OYNUYOR":
                sonuc = {"KAZANDI":"Semaver kurtuldu!", "KAYBETTI":"Çay tükendi", "SURE_DOLDU":"Süre doldu"}[d["durum"]]
                self.kutu(w/2-215*s,h/2-58*s,430*s,116*s,KOYU)
                self.yazi(w/2-193*s,h/2+10*s,sonuc,41,ALTIN,True)
                self.yazi(w/2-192*s,h/2-17*s,f'{sum(d["oldurulen"].values())} uzaylı durduruldu   ·   R ile tekrar oyna',16)
                rekor = self.rekorlar.get(self.klasor.name)
                etiket = f"Seviye rekoru   {rekor[0]} çay  /  {rekor[1]} para" if rekor else "Dosya gösterimi" if self.demo else "Semaver Nöbeti"
                self.yazi(w/2-192*s,h/2-42*s,etiket,15,YESIL)
            else:
                if self.aktif:
                    bildirim = self.mesaj
                elif d["tick"] < 0:
                    bildirim = self.mesaj or "Hazırlık   ·   Kulelerini seç ve Boşluk’a bas   /   D ile dosya demosu"
                else:
                    bildirim = "Oyun duraklatıldı   ·   Boşluk ile devam"
                if bildirim:
                    self.kutu(20*s,100*s,min(630*s,w-40*s),32*s,PANEL)
                    self.yazi(30*s,108*s,bildirim,16)
            gpu.state.blend_set("NONE")


def guncelle(denetleyici):
    kamera = denetleyici.owner
    if "bahce" not in kamera:
        kamera["bahce"] = Bahce(kamera.scene)
    kamera["bahce"].kare()
