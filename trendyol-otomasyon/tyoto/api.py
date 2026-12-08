"""Trendyol Satıcı (Partner) API istemcisi.

Doküman: https://developers.trendyol.com  — Kimlik bilgileri: Satıcı Paneli →
Hesap Bilgilerim → Entegrasyon Bilgileri (Satıcı ID, API Key, API Secret).
"""
from __future__ import annotations

import time
from datetime import datetime, timedelta
from typing import Any, Iterable, Iterator

import requests

from .ayarlar import Kimlik

ADRESLER = {
    "prod": "https://apigw.trendyol.com/integration",
    "stage": "https://stageapigw.trendyol.com/integration",
}


class TrendyolHata(RuntimeError):
    pass


def _parcala(liste: list, boyut: int) -> Iterator[list]:
    for i in range(0, len(liste), boyut):
        yield liste[i:i + boyut]


class TrendyolAPI:
    def __init__(self, kimlik: Kimlik, oturum: requests.Session | None = None):
        self.k = kimlik
        self.taban = ADRESLER[kimlik.ortam]
        self.s = oturum or requests.Session()
        self.s.auth = (kimlik.api_key, kimlik.api_secret)
        self.s.headers.update({
            # Trendyol, User-Agent'ın "<SatıcıID> - SelfIntegration" olmasını ister.
            "User-Agent": f"{kimlik.satici_id} - SelfIntegration",
            "Content-Type": "application/json",
        })

    # ── temel ────────────────────────────────────────────────
    def _istek(self, yontem: str, yol: str, deneme: int = 5, **kw) -> Any:
        url = f"{self.taban}/{yol.lstrip('/')}"
        for i in range(deneme):
            r = self.s.request(yontem, url, timeout=60, **kw)
            if r.status_code == 429 or r.status_code >= 500:
                time.sleep(min(2 ** i, 30))
                continue
            if r.status_code >= 400:
                raise TrendyolHata(f"{yontem} {yol} → {r.status_code}: {r.text[:500]}")
            return r.json() if r.content else None
        raise TrendyolHata(f"{yontem} {yol} → {deneme} denemede başarısız (son durum {r.status_code})")

    @property
    def _satici(self) -> str:
        return f"sellers/{self.k.satici_id}"

    # ── katalog bilgileri ────────────────────────────────────
    def kategoriler(self) -> dict:
        return self._istek("GET", "product/product-categories")

    def kategori_ozellikleri(self, kategori_id: int) -> dict:
        return self._istek("GET", f"product/product-categories/{kategori_id}/attributes")

    def marka_ara(self, ad: str) -> list[dict]:
        return self._istek("GET", "product/brands/by-name", params={"name": ad})

    def adresler(self) -> dict:
        return self._istek("GET", f"{self._satici}/addresses")

    # ── ürünler ──────────────────────────────────────────────
    def urun_olustur(self, urunler: list[dict]) -> list[str]:
        """Ürünleri 1000'erli paketlerle gönderir, batchRequestId listesini döner."""
        return [
            self._istek("POST", f"product/{self._satici}/v2/products", json={"items": paket},
                        headers={"storeFrontCode": "TR"})["batchRequestId"]
            for paket in _parcala(urunler, 1000)
        ]

    def batch_durumu(self, batch_id: str) -> dict:
        return self._istek("GET", f"product/{self._satici}/products/batch-requests/{batch_id}",
                           headers={"storeFrontCode": "TR"})

    def urunler(self, boyut: int = 100, **filtre) -> Iterator[dict]:
        """Onaylı ürünleri (Product v2) varyant varyant gezer.

        Her kayıt: {barcode, salePrice, listPrice, quantity, onSale, productMainId, title, beden}.
        Not: v1 /products uç noktası Trendyol tarafından kapatıldı (HTTP 426).
        """
        sayfa, token = 0, None
        while True:
            params = {"page": sayfa, "size": boyut, **filtre}
            if token:
                params = {"nextPageToken": token, "size": boyut, **filtre}
            d = self._istek("GET", f"product/{self._satici}/products/approved", params=params,
                            headers={"storeFrontCode": "TR"})
            for icerik in d.get("content", []):
                for v in icerik.get("variants", []):
                    beden = next((a.get("attributeValue") for a in v.get("attributes", [])
                                  if a.get("attributeName") == "Beden"), "")
                    yield {
                        "barcode": v["barcode"], "salePrice": v.get("price", {}).get("salePrice", 0),
                        "listPrice": v.get("price", {}).get("listPrice", 0),
                        "quantity": v.get("stock", {}).get("quantity", 0), "onSale": v.get("onSale"),
                        "productMainId": icerik.get("productMainId", ""), "title": icerik.get("title", ""),
                        "beden": beden, "commission": v.get("commission"),
                    }
            sayfa += 1
            token = d.get("nextPageToken")
            if sayfa >= d.get("totalPages", 0) and not (token and sayfa * boyut >= 10000):
                break

    def fiyat_stok_guncelle(self, kalemler: list[dict]) -> list[str]:
        """kalemler: [{"barcode", "salePrice", "listPrice", "quantity"?}] — 1000'erli gönderilir."""
        return [
            self._istek("POST", f"inventory/{self._satici}/products/price-and-inventory",
                        json={"items": paket})["batchRequestId"]
            for paket in _parcala(kalemler, 1000)
        ]

    def buybox(self, barkodlar: Iterable[str]) -> dict[str, dict]:
        """Barkod → {buyboxOrder, buyboxPrice, hasMultipleSeller}. Aynı ürünü satan rakipleri gösterir."""
        sonuc: dict[str, dict] = {}
        for paket in _parcala(list(barkodlar), 10):
            d = self._istek("POST", f"product/{self._satici}/products/buybox-information",
                            json={"barcodes": paket})
            for b in d.get("buyboxInfo", []):
                sonuc[b["barcode"]] = b
        return sonuc

    # ── siparişler ───────────────────────────────────────────
    def siparisler(self, baslangic: datetime, bitis: datetime, boyut: int = 200) -> Iterator[dict]:
        """API tek sorguda en fazla 2 haftalık aralık kabul eder; aralığı kendimiz böleriz."""
        bas = baslangic
        while bas < bitis:
            son = min(bas + timedelta(days=14), bitis)
            sayfa = 0
            while True:
                d = self._istek("GET", f"order/{self._satici}/orders", params={
                    "startDate": int(bas.timestamp() * 1000), "endDate": int(son.timestamp() * 1000),
                    "page": sayfa, "size": boyut, "orderByField": "PackageLastModifiedDate",
                    "orderByDirection": "DESC",
                })
                yield from d.get("content", [])
                sayfa += 1
                if sayfa >= d.get("totalPages", 0):
                    break
            bas = son
