"""Rakip fiyat araştırması.

İki kaynak:
  1) Buybox (resmi API): AYNI ürünü (aynı barkodu) satan başka satıcı var mı, fiyatı ne?
  2) Benzer ürünler: veri/rakipler.csv'ye yazdığınız rakip ürün linklerinin fiyatları.
     Sayfadaki schema.org (JSON-LD) fiyat bilgisi okunur. Trendyol sayfa yapısını veya bot
     korumasını değiştirirse okuma başarısız olabilir; o zaman 'manuel_fiyat' sütunu kullanılır.
     Sitenin kullanım koşullarına uyun: az sayıda link, yavaş tempo (günde 1-2 tarama yeter).
"""
from __future__ import annotations

import csv
import json
import random
import re
import sqlite3
import time
from dataclasses import dataclass
from pathlib import Path

import requests

TARAYICI_UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
               "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")
JSONLD = re.compile(r'<script[^>]+type="application/ld\+json"[^>]*>(.*?)</script>', re.S | re.I)


@dataclass
class RakipKaydi:
    model_kodu: str
    url: str
    manuel_fiyat: float | None


def rakipleri_oku(yol: Path | str) -> list[RakipKaydi]:
    with open(yol, encoding="utf-8-sig", newline="") as f:
        ayirici = ";" if ";" in f.readline() else ","
        f.seek(0)
        kayitlar = []
        for s in csv.DictReader(f, delimiter=ayirici):
            if not (s.get("model_kodu") or "").strip():
                continue
            mf = (s.get("manuel_fiyat") or "").strip().replace(",", ".")
            kayitlar.append(RakipKaydi(s["model_kodu"].strip(), (s.get("url") or "").strip(),
                                       float(mf) if mf else None))
    return kayitlar


def jsonld_fiyat(html: str) -> tuple[str | None, float | None]:
    """HTML içindeki schema.org Product verisinden (ad, fiyat) çıkarır."""
    for blok in JSONLD.findall(html):
        try:
            veri = json.loads(blok.strip())
        except json.JSONDecodeError:
            continue
        for nesne in veri if isinstance(veri, list) else [veri]:
            if not isinstance(nesne, dict) or "offers" not in nesne:
                continue
            teklifler = nesne["offers"]
            teklifler = teklifler if isinstance(teklifler, list) else [teklifler]
            fiyatlar = []
            for t in teklifler:
                for anahtar in ("price", "lowPrice"):
                    if t.get(anahtar) not in (None, ""):
                        fiyatlar.append(float(str(t[anahtar]).replace(",", ".")))
                        break
            if fiyatlar:
                return nesne.get("name"), min(fiyatlar)
    return None, None


def tara(kayitlar: list[RakipKaydi], db: sqlite3.Connection, bekleme: tuple[float, float] = (4, 9)) -> list[str]:
    """Her rakip linkinin fiyatını alır ve veritabanına yazar. Okunamayanların listesini döner."""
    s = requests.Session()
    s.headers.update({"User-Agent": TARAYICI_UA, "Accept-Language": "tr-TR,tr;q=0.9"})
    sorunlu = []
    for i, k in enumerate(kayitlar):
        ad, fiyat, kaynak = None, None, "sayfa"
        if k.url:
            if i:
                time.sleep(random.uniform(*bekleme))
            try:
                r = s.get(k.url, timeout=30)
                if r.ok:
                    ad, fiyat = jsonld_fiyat(r.text)
            except requests.RequestException:
                pass
        if fiyat is None and k.manuel_fiyat is not None:
            fiyat, kaynak = k.manuel_fiyat, "manuel"
        if fiyat is None:
            sorunlu.append(k.url or k.model_kodu)
            continue
        db.execute("INSERT INTO rakip_fiyat (model_kodu, url, ad, fiyat, kaynak) VALUES (?,?,?,?,?)",
                   (k.model_kodu, k.url or f"manuel:{i}", ad, fiyat, kaynak))
    db.commit()
    return sorunlu
