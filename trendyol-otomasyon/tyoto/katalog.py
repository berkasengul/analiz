"""urunler.csv → Trendyol ürün oluşturma JSON'u.

CSV'de her satır bir VARYANT'tır (bir model × bir beden). Aynı model_kodu'na sahip
satırlar Trendyol'da tek ürün sayfasında beden seçenekleri olarak görünür.

Kategori özellikleri "oz:" ile başlayan sütunlara insan diliyle yazılır
(oz:Cinsiyet = "Kadın / Kız", oz:Yaş Grubu = "Çocuk") ve kategori özellik
listesinden otomatik olarak Trendyol ID'lerine çevrilir.
"""
from __future__ import annotations

import csv
import json
import unicodedata
from dataclasses import dataclass
from pathlib import Path

from .ayarlar import KOK, Kimlik

ONBELLEK = KOK / "veri" / "onbellek"

ZORUNLU_SUTUNLAR = ["model_kodu", "barkod", "baslik", "beden", "renk", "maliyet",
                    "satis_fiyati", "stok", "gorseller"]


@dataclass
class Varyant:
    model_kodu: str
    barkod: str
    baslik: str
    beden: str
    renk: str
    maliyet: float
    satis_fiyati: float
    stok: int
    gorseller: list[str]
    aciklama: str
    desi: float
    ozellikler: dict[str, str]
    stok_kodu: str


def _sade(metin: str) -> str:
    """Büyük/küçük harf, Türkçe karakter ve boşluk farklarını yok sayarak karşılaştırma anahtarı."""
    metin = metin.replace("İ", "i").replace("I", "ı").lower()
    metin = unicodedata.normalize("NFKD", metin)
    metin = "".join(c for c in metin if not unicodedata.combining(c)).replace("ı", "i")
    return " ".join(metin.replace(" / ", "/").split())


def _sayi(metin: str) -> float:
    return float(str(metin).replace(".", "").replace(",", ".")) if "," in str(metin) else float(metin)


def csv_oku(yol: Path | str) -> list[Varyant]:
    with open(yol, encoding="utf-8-sig", newline="") as f:
        ayirici = ";" if ";" in f.readline() else ","  # Türkçe Excel ';' ile kaydeder
        f.seek(0)
        okuyucu = csv.DictReader(f, delimiter=ayirici)
        eksik = [s for s in ZORUNLU_SUTUNLAR if s not in (okuyucu.fieldnames or [])]
        if eksik:
            raise ValueError(f"CSV'de eksik sütun: {', '.join(eksik)}")
        varyantlar = []
        for no, satir in enumerate(okuyucu, start=2):
            try:
                # "oz:Cinsiyet", "oz:Yaş Grubu" … sütunları kategori özellikleridir; boş hücre = gönderme
                ozellikler = {s_ad[3:].strip(): (d or "").strip() for s_ad, d in satir.items()
                              if s_ad and s_ad.lower().startswith("oz:") and (d or "").strip()}
                varyantlar.append(Varyant(
                    model_kodu=satir["model_kodu"].strip(), barkod=satir["barkod"].strip(),
                    baslik=satir["baslik"].strip(), beden=satir["beden"].strip(),
                    renk=satir["renk"].strip(), maliyet=_sayi(satir["maliyet"]),
                    satis_fiyati=_sayi(satir["satis_fiyati"]), stok=int(satir["stok"]),
                    gorseller=[g.strip() for g in satir["gorseller"].split("|") if g.strip()],
                    aciklama=(satir.get("aciklama") or "").strip(),
                    desi=_sayi(satir.get("desi") or "1"), ozellikler=ozellikler,
                    stok_kodu=(satir.get("stok_kodu") or "").strip()
                    or f"{satir['model_kodu'].strip()}-{satir['beden'].strip()}",
                ))
            except (KeyError, ValueError) as e:
                raise ValueError(f"CSV satır {no}: {e}") from e
    return varyantlar


class OzellikEslestirici:
    """Kategori özelliklerini adıyla bulup Trendyol attributeId / attributeValueId'ye çevirir."""

    def __init__(self, kategori_json: dict):
        self.kategori_id = kategori_json["id"]
        self.ozellikler = {_sade(o["attribute"]["name"]): o for o in kategori_json["categoryAttributes"]}

    @classmethod
    def yukle(cls, kategori_id: int, api=None) -> "OzellikEslestirici":
        dosya = ONBELLEK / f"kategori_{kategori_id}.json"
        if not dosya.exists():
            if api is None:
                raise FileNotFoundError(f"{dosya} yok; önce: python ty.py ozellikler {kategori_id}")
            dosya.parent.mkdir(parents=True, exist_ok=True)
            dosya.write_text(json.dumps(api.kategori_ozellikleri(kategori_id), ensure_ascii=False, indent=1),
                             encoding="utf-8")
        return cls(json.loads(dosya.read_text(encoding="utf-8")))

    def zorunlular(self) -> list[str]:
        return [o["attribute"]["name"] for o in self.ozellikler.values() if o.get("required")]

    def cevir(self, ad: str, deger: str) -> dict:
        o = self.ozellikler.get(_sade(ad))
        if o is None:
            raise ValueError(f"'{ad}' bu kategoride bir özellik değil")
        degerler = o.get("attributeValues") or []
        for d in degerler:
            if _sade(d["name"]) == _sade(deger):
                return {"attributeId": o["attribute"]["id"], "attributeValueId": d["id"]}
        if o.get("allowCustom"):
            return {"attributeId": o["attribute"]["id"], "customAttributeValue": deger}
        oneriler = [d["name"] for d in degerler if _sade(deger)[:3] in _sade(d["name"])][:8]
        raise ValueError(f"'{ad}' için '{deger}' geçersiz. Benzer seçenekler: {oneriler or '(yok)'}")


def payload_uret(varyantlar: list[Varyant], es: OzellikEslestirici, kimlik: Kimlik,
                 kdv_orani: float) -> tuple[list[dict], list[str]]:
    """Trendyol'a gidecek ürün listesini ve bulunan hataları döner. Hata varsa hiçbir şey gönderilmemeli."""
    hatalar: list[str] = []
    urunler: list[dict] = []
    gorulen_barkod: set[str] = set()
    for v in varyantlar:
        yer = f"[{v.model_kodu} / {v.beden}]"
        if v.barkod in gorulen_barkod:
            hatalar.append(f"{yer} barkod tekrar ediyor: {v.barkod}")
        gorulen_barkod.add(v.barkod)
        if len(v.baslik) > 100:
            hatalar.append(f"{yer} başlık 100 karakteri aşıyor ({len(v.baslik)})")
        if not v.gorseller:
            hatalar.append(f"{yer} en az 1 görsel gerekli")
        if any(not g.startswith("https://") for g in v.gorseller):
            hatalar.append(f"{yer} görsel linkleri https:// ile başlamalı")
        if len(v.gorseller) > 8:
            hatalar.append(f"{yer} en fazla 8 görsel eklenebilir")

        ham = {"Beden": v.beden, "Renk": v.renk, **v.ozellikler}
        ozellikler = []
        for ad, deger in ham.items():
            try:
                ozellikler.append(es.cevir(ad, deger))
            except ValueError as e:
                hatalar.append(f"{yer} {e}")
        verilen = {_sade(a) for a in ham}
        for z in es.zorunlular():
            if _sade(z) not in verilen:
                hatalar.append(f"{yer} zorunlu özellik eksik: {z}")

        urunler.append({
            "barcode": v.barkod,
            "title": v.baslik,
            "productMainId": v.model_kodu,
            "brandId": kimlik.marka_id,
            "categoryId": es.kategori_id,
            "quantity": v.stok,
            "stockCode": v.stok_kodu,
            "dimensionalWeight": v.desi,
            "description": v.aciklama or v.baslik,
            "currencyType": "TRY",
            "listPrice": v.satis_fiyati,
            "salePrice": v.satis_fiyati,
            "vatRate": round(kdv_orani * 100),
            "cargoCompanyId": kimlik.kargo_firma_id,
            "shipmentAddressId": kimlik.sevkiyat_adres_id,
            "returningAddressId": kimlik.iade_adres_id,
            "images": [{"url": g} for g in v.gorseller],
            "attributes": ozellikler,
        })
    for alan, deger in (("TY_MARKA_ID", kimlik.marka_id), ("TY_KARGO_FIRMA_ID", kimlik.kargo_firma_id)):
        if deger is None:
            hatalar.append(f".env içinde {alan} tanımlı değil")
    return urunler, sorted(set(hatalar), key=hatalar.index)
