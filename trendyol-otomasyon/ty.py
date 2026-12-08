#!/usr/bin/env python3
"""Trendyol çocuk pijama otomasyonu — komut satırı.

Örnekler:
  python ty.py kar --maliyet 140 --fiyat 399.99
  python ty.py urun-kontrol veri/urunler.csv
  python ty.py urun-yukle veri/urunler.csv
  python ty.py rakip-tara
  python ty.py fiyat-guncelle            # sadece öneri gösterir
  python ty.py fiyat-guncelle --uygula   # Trendyol'a gönderir
  python ty.py rapor --gun 30
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from datetime import datetime, timedelta

from tyoto import db as vt
from tyoto.ayarlar import KOK, Ayarlar, Kimlik
from tyoto.fiyat import Buybox, fiyat_oner, kar_hesapla, min_fiyat, pazar_ozeti, yuvarla

VERI = KOK / "veri"


def _api():
    from tyoto.api import TrendyolAPI
    return TrendyolAPI(Kimlik.yukle())


# ── kâr / fiyat hesabı (internet gerekmez) ────────────────────
def kmt_kar(a, ay: Ayarlar):
    print(f"Maliyet: {a.maliyet:.2f} TL (KDV hariç)\n")
    for ad, marj in (("Taban (min marj)", ay.min_marj), ("Hedef marj", ay.hedef_marj)):
        p = yuvarla(min_fiyat(a.maliyet, marj, ay), ay.yuvarlama)
        print(f"{ad:<18} %{marj*100:>4.0f} → en az {p:>8.2f} TL")
    if a.fiyat:
        print("\n" + kar_hesapla(a.fiyat, a.maliyet, ay).tablo())


# ── katalog ───────────────────────────────────────────────────
def kmt_kategori_ara(a, ay):
    api = _api()

    def gez(n, yol):
        yol = yol + [n["name"]]
        if a.kelime.lower() in n["name"].lower():
            print(f"{n['id']:>6}  {' > '.join(yol)}{'' if n.get('subCategories') else '  ✔ (ürün eklenebilir)'}")
        for c in n.get("subCategories") or []:
            gez(c, yol)

    for k in api.kategoriler()["categories"]:
        gez(k, [])


def kmt_ozellikler(a, ay):
    from tyoto.katalog import ONBELLEK, OzellikEslestirici
    kid = a.kategori or ay.kategori_id
    dosya = ONBELLEK / f"kategori_{kid}.json"
    if a.yenile and dosya.exists():
        dosya.unlink()
    es = OzellikEslestirici.yukle(kid, api=None if dosya.exists() else _api())
    for o in es.ozellikler.values():
        ad = o["attribute"]["name"]
        if a.ad and a.ad.lower() not in ad.lower():
            continue
        if not a.ad and not o.get("required"):
            continue
        etiket = ["ZORUNLU" if o.get("required") else "", "VARYANT" if o.get("varianter") else "",
                  "serbest metin" if o.get("allowCustom") else ""]
        degerler = [d["name"] for d in o.get("attributeValues") or []]
        print(f"\n■ {ad}  {' '.join(e for e in etiket if e)}")
        if degerler:
            print("  " + " | ".join(degerler[: None if a.ad else 25]) + (" …" if not a.ad and len(degerler) > 25 else ""))
    if not a.ad:
        print("\nTüm değerleri görmek için: python ty.py ozellikler --ad Beden")


def kmt_marka_ara(a, ay):
    for m in _api().marka_ara(a.ad):
        print(f"{m['id']:>9}  {m['name']}")


def kmt_adresler(a, ay):
    print(json.dumps(_api().adresler(), ensure_ascii=False, indent=2))


def _payload(a, ay, kimlik):
    from tyoto.katalog import OzellikEslestirici, csv_oku, payload_uret
    varyantlar = csv_oku(a.csv)
    es = OzellikEslestirici.yukle(ay.kategori_id)
    urunler, hatalar = payload_uret(varyantlar, es, kimlik, ay.urun_kdv)
    # Zararına satış kontrolü
    for v in varyantlar:
        taban = yuvarla(min_fiyat(v.maliyet, ay.min_marj, ay), ay.yuvarlama)
        if v.satis_fiyati < taban:
            hatalar.append(f"[{v.model_kodu} / {v.beden}] {v.satis_fiyati:.2f} TL taban fiyatın altında "
                           f"(min {taban:.2f} TL, marj %{kar_hesapla(v.satis_fiyati, v.maliyet, ay).marj*100:.1f})")
    modeller = {v.model_kodu for v in varyantlar}
    print(f"{len(modeller)} model, {len(varyantlar)} varyant okundu.")
    return urunler, hatalar


def kmt_urun_kontrol(a, ay):
    try:
        kimlik = Kimlik.yukle()
    except SystemExit:
        kimlik = Kimlik("0", "", "")
        print("(.env yok — sadece CSV ve özellik kontrolü yapılıyor)")
    urunler, hatalar = _payload(a, ay, kimlik)
    onizleme = VERI / "gonderilecek_urunler.json"
    onizleme.write_text(json.dumps({"items": urunler}, ensure_ascii=False, indent=1), encoding="utf-8")
    if hatalar:
        print(f"\n✖ {len(hatalar)} sorun bulundu:")
        print("\n".join("  - " + h for h in hatalar))
        sys.exit(1)
    print(f"✔ Sorun yok. Gönderilecek JSON: {onizleme}")


def kmt_urun_yukle(a, ay):
    api = _api()
    urunler, hatalar = _payload(a, ay, api.k)
    if hatalar:
        print("\n".join("  - " + h for h in hatalar))
        sys.exit("✖ Hatalar düzelmeden gönderilmedi. (python ty.py urun-kontrol ile tekrar kontrol edin)")
    for bid in api.urun_olustur(urunler):
        print(f"Gönderildi. Takip: python ty.py batch-durum {bid}")


def kmt_batch_durum(a, ay):
    d = _api().batch_durumu(a.batch_id)
    print(f"Durum: {d.get('status')}  ({d.get('itemCount')} kalem, {d.get('failedItemCount', 0)} hatalı)")
    for k in d.get("items", []):
        if k.get("status") != "SUCCESS":
            barkod = (k.get("requestItem") or {}).get("barcode") or (k.get("requestItem") or {}).get("product", {}).get("barcode")
            print(f"  ✖ {barkod}: {'; '.join(k.get('failureReasons') or [])}")


# ── rakip ve fiyat ────────────────────────────────────────────
def kmt_rakip_tara(a, ay):
    from tyoto.rakip import rakipleri_oku, tara
    db = vt.baglan()
    kayitlar = rakipleri_oku(a.csv)
    print(f"{len(kayitlar)} rakip link taranıyor (yavaş tempo)…")
    sorunlu = tara(kayitlar, db)
    for model in sorted({k.model_kodu for k in kayitlar}):
        o = pazar_ozeti(vt.son_rakip_fiyatlari(db, model))
        if o:
            print(f"{model:<16} {o['adet']} rakip | min {o['min']:.2f} · medyan {o['medyan']:.2f} · max {o['max']:.2f} TL")
    if sorunlu:
        print(f"\n⚠ Fiyatı okunamayan {len(sorunlu)} link (rakipler.csv'de manuel_fiyat doldurabilirsiniz):")
        print("\n".join("  " + s for s in sorunlu))


def kmt_fiyat_guncelle(a, ay):
    from tyoto.katalog import csv_oku
    varyantlar = {v.barkod: v for v in csv_oku(a.csv)}
    db = vt.baglan()

    if a.cevrimdisi:
        mevcut = {b: (v.satis_fiyati, v.model_kodu) for b, v in varyantlar.items()}
        buybox = {}
    else:
        api = _api()
        mevcut = {u["barcode"]: (float(u["salePrice"]), u.get("productMainId", ""))
                  for u in api.urunler() if u["barcode"] in varyantlar}
        buybox = api.buybox(mevcut.keys())
        for b, d in buybox.items():
            db.execute("INSERT INTO buybox (barkod, sira, fiyat, cok_saticili) VALUES (?,?,?,?)",
                       (b, d.get("buyboxOrder"), d.get("buyboxPrice"), int(bool(d.get("hasMultipleSeller")))))

    oneriler = []
    for barkod, (fiyat, _) in mevcut.items():
        v = varyantlar[barkod]
        bb = buybox.get(barkod)
        bb_nesne = Buybox(int(bb.get("buyboxOrder") or 0), float(bb.get("buyboxPrice") or 0),
                          bool(bb.get("hasMultipleSeller"))) if bb else None
        oneriler.append(fiyat_oner(barkod, v.maliyet, fiyat, ay, bb_nesne,
                                   vt.son_rakip_fiyatlari(db, v.model_kodu)))

    print(f"{'Barkod':<16}{'Beden':<10}{'Eski':>9}{'Yeni':>9}{'Taban':>9}{'Kâr':>8}{'Marj':>7}  Sebep")
    for o in sorted(oneriler, key=lambda o: varyantlar[o.barkod].model_kodu):
        isaret = "→" if o.degisti else " "
        print(f"{o.barkod:<16}{varyantlar[o.barkod].beden:<10}{o.eski_fiyat:>9.2f}{isaret}{o.yeni_fiyat:>8.2f}"
              f"{o.taban:>9.2f}{o.dokum.kar:>8.2f}{o.dokum.marj:>7.1%}  {o.sebep}")

    cikti = VERI / "fiyat_onerileri.csv"
    with open(cikti, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["barkod", "model", "beden", "eski", "yeni", "taban", "kar", "marj", "sebep"])
        for o in oneriler:
            v = varyantlar[o.barkod]
            w.writerow([o.barkod, v.model_kodu, v.beden, o.eski_fiyat, o.yeni_fiyat, o.taban,
                        round(o.dokum.kar, 2), round(o.dokum.marj, 4), o.sebep])

    degisen = [o for o in oneriler if o.degisti]
    print(f"\n{len(degisen)} / {len(oneriler)} varyantta değişiklik önerildi. Liste: {cikti}")
    if a.uygula and degisen and not a.cevrimdisi:
        # Sadece fiyat gönderilir; stok alanı gönderilmediği için stoklar etkilenmez.
        for bid in api.fiyat_stok_guncelle([{"barcode": o.barkod, "salePrice": o.yeni_fiyat,
                                             "listPrice": o.liste_fiyati} for o in degisen]):
            print(f"Fiyatlar gönderildi. Takip: python ty.py batch-durum {bid}")
    elif degisen:
        print("Uygulamak için: python ty.py fiyat-guncelle --uygula")
    for o in degisen:
        db.execute("INSERT INTO fiyat_degisimi (barkod, eski, yeni, sebep, uygulandi) VALUES (?,?,?,?,?)",
                   (o.barkod, o.eski_fiyat, o.yeni_fiyat, o.sebep, int(bool(a.uygula and not a.cevrimdisi))))
    db.commit()


def kmt_magaza_indir(a, ay):
    """Mağazadaki ürünleri, maliyet sütunu boş bir CSV olarak indirir."""
    kalemler = list(_api().urunler())
    yol = VERI / "magaza_urunleri.csv"
    with open(yol, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["model_kodu", "barkod", "baslik", "beden", "satis_fiyati", "stok", "satista", "maliyet"])
        for u in kalemler:
            w.writerow([u["productMainId"], u["barcode"], u["title"], u["beden"],
                        str(u["salePrice"]).replace(".", ","), u["quantity"], "evet" if u["onSale"] else "hayır", ""])
    satista = [u for u in kalemler if u["onSale"] and u["quantity"] > 0]
    modeller = {u["productMainId"] for u in kalemler}
    print(f"{len(modeller)} model, {len(kalemler)} varyant indirildi → {yol}")
    print(f"Şu an satışta ve stoğu olan: {len(satista)} varyant "
          f"({len({u['productMainId'] for u in satista})} model)")


def kmt_rapor(a, ay):
    from tyoto.katalog import csv_oku
    from tyoto.rapor import csv_yaz, kar_raporu, yazdir
    maliyetler = {v.barkod: (v.model_kodu, v.maliyet) for v in csv_oku(a.csv)}
    bitis = datetime.now()
    siparisler = _api().siparisler(bitis - timedelta(days=a.gun), bitis)
    ozet = kar_raporu(siparisler, maliyetler, ay)
    print(f"Son {a.gun} gün — tahmini net kâr (iade payı dahil)\n")
    print(yazdir(ozet))
    yol = VERI / f"kar_raporu_{bitis:%Y%m%d}.csv"
    csv_yaz(ozet, yol)
    print(f"\nCSV: {yol}")


def main():
    p = argparse.ArgumentParser(description="Trendyol çocuk pijama otomasyonu")
    alt = p.add_subparsers(dest="komut", required=True)
    urun_csv = str(VERI / "urunler.csv")

    k = alt.add_parser("kar", help="Maliyete göre taban/hedef fiyat ve kâr dökümü")
    k.add_argument("--maliyet", type=float, required=True, help="Birim maliyet, KDV hariç")
    k.add_argument("--fiyat", type=float, help="Denemek istediğiniz satış fiyatı (KDV dahil)")
    k.set_defaults(f=kmt_kar)

    k = alt.add_parser("kategori-ara", help="Trendyol kategori ağacında ara")
    k.add_argument("kelime")
    k.set_defaults(f=kmt_kategori_ara)

    k = alt.add_parser("ozellikler", help="Kategorinin zorunlu özellikleri ve izinli değerleri")
    k.add_argument("kategori", nargs="?", type=int)
    k.add_argument("--ad", help="Sadece bu özelliği tüm değerleriyle göster (örn. Beden)")
    k.add_argument("--yenile", action="store_true", help="Önbelleği Trendyol'dan tazele")
    k.set_defaults(f=kmt_ozellikler)

    k = alt.add_parser("marka-ara", help="Marka ID bul")
    k.add_argument("ad")
    k.set_defaults(f=kmt_marka_ara)

    alt.add_parser("adresler", help="Sevkiyat/iade adres ID'leri").set_defaults(f=kmt_adresler)

    for ad, f, yardim in (("urun-kontrol", kmt_urun_kontrol, "CSV'yi göndermeden doğrula"),
                          ("urun-yukle", kmt_urun_yukle, "CSV'deki ürünleri Trendyol'a yükle")):
        k = alt.add_parser(ad, help=yardim)
        k.add_argument("csv", nargs="?", default=urun_csv)
        k.set_defaults(f=f)

    k = alt.add_parser("batch-durum", help="Yükleme/güncelleme sonucunu sorgula")
    k.add_argument("batch_id")
    k.set_defaults(f=kmt_batch_durum)

    k = alt.add_parser("rakip-tara", help="Rakip ürün fiyatlarını topla")
    k.add_argument("csv", nargs="?", default=str(VERI / "rakipler.csv"))
    k.set_defaults(f=kmt_rakip_tara)

    k = alt.add_parser("fiyat-guncelle", help="Kâr + rakip + buybox'a göre fiyat öner / uygula")
    k.add_argument("--csv", default=urun_csv)
    k.add_argument("--uygula", action="store_true", help="Önerileri Trendyol'a gönder")
    k.add_argument("--cevrimdisi", action="store_true", help="API'ye bağlanma, CSV fiyatlarıyla dene")
    k.set_defaults(f=kmt_fiyat_guncelle)

    alt.add_parser("magaza-indir", help="Mağazadaki ürünleri CSV'ye indir").set_defaults(f=kmt_magaza_indir)

    k = alt.add_parser("rapor", help="Siparişlerden model bazlı kâr raporu")
    k.add_argument("--gun", type=int, default=30)
    k.add_argument("--csv", default=urun_csv)
    k.set_defaults(f=kmt_rapor)

    a = p.parse_args()
    a.f(a, Ayarlar.yukle())


if __name__ == "__main__":
    main()
