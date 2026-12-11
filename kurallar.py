"""Uzaylılar Çay Bahçesinde — dosya okuma ve oyunun ortak kuralları."""

import argparse
import csv
import json
import math
import re
from collections import defaultdict
from pathlib import Path


TICK_SINIRI = 2000


def _json_oku(yol):
    with open(yol, encoding="utf-8-sig") as dosya:
        return json.load(dosya)


def seviye_oku(yol):
    return _json_oku(yol)


def ayarlari_oku(yol):
    return _json_oku(yol)


def dalgalari_oku(yol, ayarlar):
    gecerli, hatalar = [], []
    for no, kayit in enumerate(_json_oku(yol), 1):
        if not isinstance(kayit, dict) or not {"tick", "tip", "adet", "aralik"} <= kayit.keys():
            neden = "eksik alan"
        elif not isinstance(kayit["tip"], str) or kayit["tip"] not in ayarlar["dusmanlar"]:
            neden = "bilinmeyen tip"
        elif any(type(kayit[k]) is not int for k in ("tick", "adet", "aralik")):
            neden = "gecersiz sayi"
        elif kayit["tick"] < 0 or kayit["adet"] < 1 or kayit["aralik"] < 1:
            neden = "gecersiz sayi"
        else:
            gecerli.append(kayit)
            continue
        hatalar.append([no, neden])
    return gecerli, hatalar


def _hamle_coz(alanlar, seviye, ayarlar, onceki):
    if len(alanlar) >= 2 and alanlar[1] != "KUR":
        return None, "bilinmeyen komut"
    if len(alanlar) < 4:
        return None, "eksik parametre"
    if len(alanlar) > 4:
        return None, "fazla parametre"
    zaman, _, yuva, tip = alanlar
    if not all(re.fullmatch(r"[+-]?\d+", alan) for alan in (zaman, yuva)):
        return None, "gecersiz sayi"
    try:
        zaman, yuva = int(zaman), int(yuva)
    except ValueError:
        return None, "gecersiz sayi"
    if zaman < 0 or yuva < 0:
        return None, "gecersiz sayi"
    if tip not in ayarlar["kuleler"]:
        return None, "bilinmeyen kule"
    if not 1 <= yuva <= len(seviye["yuvalar"]):
        return None, "gecersiz yuva"
    if zaman < onceki:
        return None, "sira hatasi"
    return {"tick": zaman, "yuva": yuva, "tip": tip}, None


def hamleleri_oku(yol, seviye, ayarlar):
    hamleler, hatalar = [], []
    onceki = -1
    with open(yol, encoding="utf-8-sig") as dosya:
        for no, satir in enumerate(dosya, 1):
            alanlar = satir.split()
            if not alanlar:
                continue
            hamle, neden = _hamle_coz(alanlar, seviye, ayarlar, onceki)
            if neden:
                hatalar.append([no, neden])
            else:
                hamleler.append(hamle)
                onceki = hamle["tick"]
    return hamleler, hatalar


def konum_hesapla(yol, ilerleme):
    kalan = max(0.0, ilerleme)
    for bas, son in zip(yol, yol[1:]):
        uzunluk = math.dist(bas, son)
        if uzunluk and kalan <= uzunluk:
            oran = kalan / uzunluk
            return (bas[0] + (son[0] - bas[0]) * oran, bas[1] + (son[1] - bas[1]) * oran)
        kalan -= uzunluk
    return tuple(yol[-1])


def yeni_oyun(seviye, ayarlar, dalgalar):
    dogumlar = defaultdict(list)
    for dalga in dalgalar:
        son = min(TICK_SINIRI, dalga["tick"] + dalga["adet"] * dalga["aralik"])
        for t in range(dalga["tick"], son, dalga["aralik"]):
            dogumlar[t].append(dalga["tip"])
    yol = seviye["yol"]
    return {
        "seviye": seviye, "ayarlar": ayarlar, "dalgalar": dalgalar,
        "yol_uzunlugu": sum(math.dist(a, b) for a, b in zip(yol, yol[1:])),
        "dogumlar": dogumlar, "kalan_dogum": sum(d["adet"] for d in dalgalar),
        "para": seviye["para"], "cay": seviye["cay"], "tick": -1, "durum": "OYNUYOR",
        "kuleler": {}, "uzaylilar": [], "sonraki_id": 1, "basarisiz_hamleler": 0,
        "oldurulen": dict.fromkeys(("yesil", "ufo", "robot", *ayarlar["dusmanlar"]), 0),
    }


def kule_kur(durum, yuva_no, tip):
    maliyet = durum["ayarlar"]["kuleler"][tip]["maliyet"]
    if yuva_no in durum["kuleler"]:
        olay = "YUVA_DOLU"
    elif durum["para"] < maliyet:
        olay = "PARA_YETERSIZ"
    else:
        durum["para"] -= maliyet
        durum["kuleler"][yuva_no] = {"tip": tip, "son_atis": None, "seviye": 1}
        return "KURULDU"
    durum["basarisiz_hamleler"] += 1
    return olay


def kule_yukselt(durum, yuva_no):
    """Elle oynanırken bir defa, ilk maliyetin yarısına (+%50 temel hasar)."""
    kule = durum["kuleler"].get(yuva_no)
    if kule is None:
        return "BOS_YUVA"
    if kule["seviye"] == 2:
        return "SON_SEVIYE"
    fiyat = math.ceil(durum["ayarlar"]["kuleler"][kule["tip"]]["maliyet"] / 2)
    if durum["para"] < fiyat:
        return "PARA_YETERSIZ"
    durum["para"] -= fiyat
    kule["seviye"] = 2
    return "YUKSELTILDI"


def _hedeflenebilir(uzayli):
    return uzayli["can"] > 0 and not uzayli["ulasti"]


def hedef_sec(durum, yuva_no):
    yer = durum["seviye"]["yuvalar"][yuva_no - 1]
    tip = durum["kuleler"][yuva_no]["tip"]
    menzil = durum["ayarlar"]["kuleler"][tip]["menzil"]
    adaylar = (u for u in durum["uzaylilar"]
               if _hedeflenebilir(u) and math.dist(yer, u["konum"]) <= menzil)
    return max(adaylar, key=lambda u: (u["ilerleme"], -u["id"]), default=None)


def hasar_hesapla(kule_ayari, uzayli, ayarlar):
    zirh = ayarlar["dusmanlar"][uzayli["tip"]]["zirh"]
    return max(1, int(kule_ayari["hasar"] - zirh))


def _dogur(durum, olaylar):
    t = durum["tick"]
    for tip in durum["dogumlar"].get(t, []):
        kimlik = durum["sonraki_id"]
        durum["uzaylilar"].append({
            "id": kimlik, "tip": tip, "can": durum["ayarlar"]["dusmanlar"][tip]["can"],
            "ilerleme": 0.0, "konum": tuple(durum["seviye"]["yol"][0]),
            "yavas_kalan": 0, "ulasti": False,
        })
        durum["sonraki_id"] += 1
        durum["kalan_dogum"] -= 1
        olaylar.append((t, "DOGDU", f"{kimlik} {tip}"))


def _hareket(durum):
    for u in durum["uzaylilar"]:
        hiz = durum["ayarlar"]["dusmanlar"][u["tip"]]["hiz"]
        if u["yavas_kalan"] > 0:
            hiz *= 0.5
            u["yavas_kalan"] -= 1
        u["ilerleme"] += hiz
        u["ulasti"] = u["ilerleme"] >= durum["yol_uzunlugu"]
        u["konum"] = konum_hesapla(durum["seviye"]["yol"], u["ilerleme"])


def _ates(durum, olaylar):
    t = durum["tick"]
    for yuva, kule in sorted(durum["kuleler"].items()):
        tip = kule["tip"]
        ayar = durum["ayarlar"]["kuleler"][tip]
        if kule["son_atis"] is not None and t - kule["son_atis"] < ayar["bekleme"]:
            continue
        hedef = hedef_sec(durum, yuva)
        if hedef is None:
            continue
        vurulanlar = [hedef]
        if tip == "caydanlik":
            vurulanlar = [u for u in durum["uzaylilar"] if _hedeflenebilir(u)
                          and math.dist(hedef["konum"], u["konum"]) <= ayar["alan"]]
        if kule["seviye"] == 2:
            ayar = {**ayar, "hasar": math.ceil(ayar["hasar"] * 1.5)}
        for u in vurulanlar:
            u["can"] -= hasar_hesapla(ayar, u, durum["ayarlar"])
        if tip == "lokum":
            hedef["yavas_kalan"] = max(hedef["yavas_kalan"], ayar["yavaslatma"])
        kule["son_atis"] = t
        olaylar.append((t, "ATES", f'{yuva} {hedef["id"]}'))


def tick_ilerlet(durum, hamleler):
    """Bir tick işler. hamleler zaman numarası taşıyan komut sözlükleridir."""
    if durum["durum"] != "OYNUYOR":
        return []
    durum["tick"] += 1
    t = durum["tick"]
    olaylar = []
    for h in hamleler:
        if h["tick"] == t:
            yuva = h["yuva"]
            if h.get("komut") == "YUKSELT":
                olaylar.append((t, kule_yukselt(durum, yuva), str(yuva)))
            else:
                olaylar.append((t, kule_kur(durum, yuva, h["tip"]), f'{yuva} {h["tip"]}'))
    _dogur(durum, olaylar)
    _hareket(durum)
    _ates(durum, olaylar)

    yasayanlar = []
    for u in durum["uzaylilar"]:
        if u["can"] <= 0:
            tip = u["tip"]
            durum["oldurulen"][tip] += 1
            durum["para"] += durum["ayarlar"]["dusmanlar"][tip]["odul"]
            olaylar.append((t, "OLDU", str(u["id"])))
        else:
            yasayanlar.append(u)
    durum["uzaylilar"] = []
    for u in yasayanlar:
        if u["ulasti"]:
            durum["cay"] = max(0, durum["cay"] - 1)
            olaylar.append((t, "ULASTI", str(u["id"])))
        else:
            durum["uzaylilar"].append(u)

    if durum["cay"] <= 0:
        durum["durum"] = "KAYBETTI"
    elif durum["kalan_dogum"] == 0 and not durum["uzaylilar"]:
        durum["durum"] = "KAZANDI"
    elif t == TICK_SINIRI - 1:
        durum["durum"] = "SURE_DOLDU"
    return olaylar


def oyun_sonucu(durum, hatalar):
    return {
        "durum": durum["durum"], "tick": durum["tick"],
        "para": round(durum["para"], 2), "cay": durum["cay"], "oldurulen": dict(durum["oldurulen"]),
        "kurulan_kuleler": {str(no): k["tip"] for no, k in sorted(durum["kuleler"].items())},
        "basarisiz_hamleler": durum["basarisiz_hamleler"],
        "hatali_hamleler": hatalar.get("hamle", []), "hatali_dalgalar": hatalar.get("dalga", []),
    }


def oyunu_oynat(seviye, ayarlar, dalgalar, hamleler, hatalar):
    durum = yeni_oyun(seviye, ayarlar, dalgalar)
    zamanli = defaultdict(list)
    for hamle in hamleler:
        zamanli[hamle["tick"]].append(hamle)
    log = []
    while durum["durum"] == "OYNUYOR":
        log.extend(tick_ilerlet(durum, zamanli[durum["tick"] + 1]))
    return oyun_sonucu(durum, hatalar), log


def sonuc_yaz(sonuc, yol):
    with open(yol, "w", encoding="utf-8") as dosya:
        json.dump(sonuc, dosya, indent=2, ensure_ascii=False)
        dosya.write("\n")


def log_yaz(log, yol):
    with open(yol, "w", encoding="utf-8", newline="") as dosya:
        yazici = csv.writer(dosya)
        yazici.writerow(("tick", "olay", "detay"))
        yazici.writerows(log)


def veri_yukle(klasor):
    klasor = Path(klasor)
    seviye = seviye_oku(klasor / "seviye.json")
    ayarlar = ayarlari_oku(klasor / "ayarlar.json")
    dalgalar, dh = dalgalari_oku(klasor / "dalgalar.json", ayarlar)
    hamleler, hh = hamleleri_oku(klasor / "hamleler.txt", seviye, ayarlar)
    return seviye, ayarlar, dalgalar, hamleler, {"hamle": hh, "dalga": dh}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("veri_klasoru", type=Path)
    arg = parser.parse_args()
    sonuc, log = oyunu_oynat(*veri_yukle(arg.veri_klasoru))
    sonuc_yaz(sonuc, "sonuc.json")
    log_yaz(log, "log.csv")
    print(json.dumps(sonuc, ensure_ascii=False, indent=2))
