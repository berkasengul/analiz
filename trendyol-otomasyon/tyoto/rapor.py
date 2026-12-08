"""Sipariş bazlı kâr raporu: hangi model gerçekten para kazandırıyor?"""
from __future__ import annotations

import csv
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

from .ayarlar import Ayarlar
from .fiyat import kar_hesapla

HARIC_DURUMLAR = {"Cancelled", "UnSupplied", "Returned", "UnPacked"}


@dataclass
class ModelOzeti:
    model_kodu: str
    adet: int = 0
    ciro: float = 0.0
    kar: float = 0.0
    maliyeti_bilinmeyen: int = 0

    @property
    def birim_kar(self) -> float:
        return self.kar / self.adet if self.adet else 0.0


def kar_raporu(siparisler, maliyetler: dict[str, tuple[str, float]], ay: Ayarlar) -> list[ModelOzeti]:
    """maliyetler: barkod → (model_kodu, birim maliyet KDV hariç).

    İade beklentisi zaten birim kâra 'iade payı' olarak dahil olduğu için iade/iptal
    edilen paketler hesaba katılmaz.
    """
    ozet: dict[str, ModelOzeti] = {}
    for paket in siparisler:
        if paket.get("status") in HARIC_DURUMLAR:
            continue
        for satir in paket.get("lines", []):
            barkod = satir.get("barcode", "")
            adet = int(satir.get("quantity", 1))
            birim = float(satir.get("price", 0))  # KDV dahil birim satış fiyatı
            model, maliyet = maliyetler.get(barkod, (satir.get("merchantSku") or barkod, None))
            o = ozet.setdefault(model, ModelOzeti(model))
            o.adet += adet
            o.ciro += birim * adet
            if maliyet is None:
                o.maliyeti_bilinmeyen += adet
            else:
                o.kar += kar_hesapla(birim, maliyet, ay).kar * adet
    return sorted(ozet.values(), key=lambda o: o.kar, reverse=True)


def yazdir(ozetler: list[ModelOzeti]) -> str:
    satirlar = [f"{'Model':<18}{'Adet':>6}{'Ciro':>12}{'Net Kâr':>12}{'Birim Kâr':>11}"]
    for o in ozetler:
        uyari = f"  ⚠ {o.maliyeti_bilinmeyen} adedin maliyeti yok" if o.maliyeti_bilinmeyen else ""
        satirlar.append(f"{o.model_kodu:<18}{o.adet:>6}{o.ciro:>12.2f}{o.kar:>12.2f}{o.birim_kar:>11.2f}{uyari}")
    toplam_ciro = sum(o.ciro for o in ozetler)
    toplam_kar = sum(o.kar for o in ozetler)
    satirlar.append(f"{'TOPLAM':<18}{sum(o.adet for o in ozetler):>6}{toplam_ciro:>12.2f}{toplam_kar:>12.2f}")
    return "\n".join(satirlar)


def csv_yaz(ozetler: list[ModelOzeti], yol: Path) -> None:
    with open(yol, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["model_kodu", "adet", "ciro", "net_kar", "birim_kar"])
        for o in ozetler:
            w.writerow([o.model_kodu, o.adet, f"{o.ciro:.2f}", f"{o.kar:.2f}", f"{o.birim_kar:.2f}"])
