"""Kâr hesabı, taban fiyat çözümü ve otomatik fiyat önerisi.

Satış fiyatı KDV dahildir; tüm masraflar KDV hariç hesaplanır (KDV'ler birbirinden
mahsup edildiği için gerçek kârı KDV hariç tutarlar belirler).
"""
from __future__ import annotations

import math
import statistics
from dataclasses import dataclass, field

from .ayarlar import Ayarlar


@dataclass(frozen=True)
class KarDokumu:
    satis_fiyati: float     # KDV dahil
    net_satis: float        # KDV hariç
    komisyon: float
    kargo: float
    hizmet_bedeli: float
    paketleme: float
    stopaj: float
    reklam: float
    iade_payi: float        # iadelerin satılan her ürüne düşen beklenen maliyeti
    urun_maliyeti: float
    kar: float
    marj: float             # kar / net_satis
    roi: float              # kar / urun_maliyeti

    def tablo(self) -> str:
        satirlar = [
            ("Satış fiyatı (KDV dahil)", self.satis_fiyati),
            ("  KDV hariç satış", self.net_satis),
            ("− Komisyon", self.komisyon),
            ("− Kargo", self.kargo),
            ("− Hizmet bedeli", self.hizmet_bedeli),
            ("− Paketleme", self.paketleme),
            ("− Stopaj", self.stopaj),
            ("− Reklam", self.reklam),
            ("− İade payı", self.iade_payi),
            ("− Ürün maliyeti", self.urun_maliyeti),
            ("= NET KÂR", self.kar),
        ]
        metin = "\n".join(f"{ad:<26}{deger:>10.2f} TL" for ad, deger in satirlar)
        return f"{metin}\n{'Marj':<26}{self.marj:>10.1%}\n{'Maliyete göre getiri':<26}{self.roi:>10.1%}"


def kargo_ucreti(fiyat: float, ay: Ayarlar) -> float:
    for ust_limit, ucret in ay.kargo_barem:
        if ust_limit == 0 or fiyat < ust_limit:
            return ucret
    return ay.kargo_barem[-1][1]


def _iade_payi(kargo: float, ay: Ayarlar) -> float:
    # r oranında iade varsa, elde kalan her satış için r/(1-r) adet iade yaşanır;
    # her iadede gidiş kargosu yanar + dönüş kargosu ödenir (komisyon iade edilir).
    r = ay.iade_orani
    return r / (1 - r) * (kargo + ay.iade_ucreti) if r < 1 else math.inf


def kar_hesapla(fiyat: float, maliyet: float, ay: Ayarlar) -> KarDokumu:
    net = fiyat / (1 + ay.urun_kdv)
    komisyon = fiyat * ay.komisyon
    kargo = kargo_ucreti(fiyat, ay)
    stopaj = net * ay.stopaj
    reklam = net * ay.reklam_orani
    iade = _iade_payi(kargo, ay)
    kar = net - komisyon - kargo - ay.hizmet_bedeli - ay.paketleme - stopaj - reklam - iade - maliyet
    return KarDokumu(
        satis_fiyati=fiyat, net_satis=net, komisyon=komisyon, kargo=kargo,
        hizmet_bedeli=ay.hizmet_bedeli, paketleme=ay.paketleme, stopaj=stopaj, reklam=reklam,
        iade_payi=iade, urun_maliyeti=maliyet, kar=kar,
        marj=kar / net if net else 0.0, roi=kar / maliyet if maliyet else 0.0,
    )


def min_fiyat(maliyet: float, marj: float, ay: Ayarlar) -> float:
    """Kâr / KDV hariç satış ≥ marj olmasını sağlayan EN DÜŞÜK satış fiyatı (KDV dahil).

    Kargo baremine göre parça parça doğrusal olduğu için her barem aralığı ayrı çözülür.
    """
    k = 1 + ay.urun_kdv
    # kar(P) = a·P − sabit ;  koşul: a·P − sabit ≥ marj·P/k
    egim = (1 - ay.stopaj - ay.reklam_orani - marj) / k - ay.komisyon
    if egim <= 0:
        raise ValueError(f"%{marj*100:.0f} marj bu komisyon/vergi oranlarıyla hiçbir fiyatta tutmaz.")
    adaylar = []
    alt = 0.0
    for ust_limit, kargo in ay.kargo_barem:
        sabit = kargo + _iade_payi(kargo, ay) + ay.hizmet_bedeli + ay.paketleme + maliyet
        p = max(sabit / egim, alt)
        if ust_limit == 0 or p < ust_limit:
            adaylar.append(p)
        alt = ust_limit
    return min(adaylar)


def yuvarla(fiyat: float, kural: str) -> float:
    """Psikolojik fiyat: her zaman YUKARI yuvarlar (taban fiyatı delmemek için)."""
    if kural == "yok":
        return round(math.ceil(fiyat * 100) / 100, 2)
    kurus = {"99": 0.99, "90": 0.90}[kural]
    aday = math.floor(fiyat) + kurus
    if aday < fiyat - 1e-9:
        aday += 1
    return round(aday, 2)


def _marji_tutan(fiyat: float, maliyet: float, marj: float, ay: Ayarlar) -> float:
    """Yuvarlar; yuvarlama fiyatı pahalı bir kargo baremine taşıdıysa marj tutana kadar artırır."""
    p = yuvarla(fiyat, ay.yuvarlama)
    for _ in range(1000):
        if kar_hesapla(p, maliyet, ay).marj >= marj - 1e-9:
            return p
        p = yuvarla(p + 1, ay.yuvarlama)
    raise ValueError("Marjı tutan fiyat bulunamadı; ayarları kontrol edin.")


def _barem_alti(fiyat: float, ay: Ayarlar) -> float | None:
    """Fiyatın hemen altındaki kargo baremi sınırının bir kuruş altındaki yuvarlanmış fiyat."""
    sinirlar = [ust for ust, _ in ay.kargo_barem if 0 < ust <= fiyat]
    if not sinirlar:
        return None
    sinir = max(sinirlar)
    kurus = {"99": 0.01, "90": 0.10}.get(ay.yuvarlama, 0.01)
    return round(sinir - kurus, 2)


@dataclass(frozen=True)
class Buybox:
    sira: int               # 1 = buybox bizde
    fiyat: float            # buybox'taki (en iyi) fiyat
    cok_saticili: bool


@dataclass
class Oneri:
    barkod: str
    eski_fiyat: float
    yeni_fiyat: float
    liste_fiyati: float
    taban: float
    sebep: str
    dokum: KarDokumu = field(repr=False)

    @property
    def degisti(self) -> bool:
        return abs(self.yeni_fiyat - self.eski_fiyat) >= 0.01


def fiyat_oner(
    barkod: str,
    maliyet: float,
    mevcut_fiyat: float,
    ay: Ayarlar,
    buybox: Buybox | None = None,
    rakip_fiyatlari: list[float] | None = None,
) -> Oneri:
    """Tek bir varyant için yeni satış fiyatı önerir.

    Öncelik: 1) Aynı ürünü başka satıcı satıyorsa buybox savaşı (tabanın altına inmeden)
             2) Tek satıcıysak benzer ürünlerin fiyat bandına göre konumlan
             3) Veri yoksa hedef marj fiyatı
    Zamlar kademeli (max_artis), indirimler tabana kadar serbesttir.
    """
    taban = _marji_tutan(min_fiyat(maliyet, ay.min_marj, ay), maliyet, ay.min_marj, ay)
    hedef = _marji_tutan(min_fiyat(maliyet, ay.hedef_marj, ay), maliyet, ay.hedef_marj, ay)

    if buybox and buybox.cok_saticili and buybox.sira != 1:
        istenen = buybox.fiyat - ay.adim
        if istenen >= taban:
            sebep = f"Buybox {buybox.sira}. sıradayız → rakip {buybox.fiyat:.2f} TL'nin {ay.adim:.2f} TL altı"
        else:
            istenen = taban
            sebep = f"Rakip buybox fiyatı {buybox.fiyat:.2f} TL tabanın altında; zarar etmemek için tabanda kal"
    elif buybox and buybox.cok_saticili and buybox.sira == 1:
        istenen = mevcut_fiyat
        sebep = "Buybox bizde, fiyatı koru"
    elif rakip_fiyatlari:
        medyan = statistics.median(rakip_fiyatlari)
        istenen = max(medyan * (1 + ay.pazar_konumu), taban)
        sebep = f"{len(rakip_fiyatlari)} benzer ürün medyanı {medyan:.2f} TL → {ay.pazar_konumu:+.0%} konum"
    else:
        istenen = hedef
        sebep = f"Rakip verisi yok → hedef marj %{ay.hedef_marj*100:.0f}"

    tavan = mevcut_fiyat * (1 + ay.max_artis) if mevcut_fiyat > 0 else math.inf
    if istenen > tavan and mevcut_fiyat >= taban:
        istenen = tavan
        sebep += f" (kademeli zam: en fazla %{ay.max_artis*100:.0f})"

    yeni = _marji_tutan(max(istenen, taban), maliyet, ay.min_marj, ay)

    # Barem tuzağı: fiyat bir kargo baremi sınırının biraz üstündeyse, sınırın hemen altı
    # hem müşteriye daha ucuz hem de bize daha kârlı olabilir (örn. 309.99 yerine 299.99).
    # Ya da marjı tutturmak için fiyat, piyasanın istediği fiyatın üstüne itildiyse sınırın
    # altına inmek rekabetçi kalmanın tek kârlı yoludur.
    alti = _barem_alti(yeni, ay)
    if alti is not None and alti >= taban:
        daha_karli = kar_hesapla(alti, maliyet, ay).kar >= kar_hesapla(yeni, maliyet, ay).kar
        piyasanin_ustune_itildi = yeni > yuvarla(istenen, ay.yuvarlama) + 0.01
        if daha_karli or piyasanin_ustune_itildi:
            sebep += f" | kargo baremi: {alti:.2f} TL {'daha kârlı' if daha_karli else 'rekabetçi ve marjı tutuyor'}"
            yeni = alti
    if abs(yeni - mevcut_fiyat) < 0.5 and mevcut_fiyat >= taban:
        yeni = mevcut_fiyat  # kuruşluk oynamalarla API'yi yorma
    liste = round(max(yeni * ay.liste_carpani, yeni), 2)
    return Oneri(barkod, mevcut_fiyat, yeni, liste, taban, sebep, kar_hesapla(yeni, maliyet, ay))


def pazar_ozeti(fiyatlar: list[float]) -> dict[str, float]:
    if not fiyatlar:
        return {}
    s = sorted(fiyatlar)
    ceyrek = statistics.quantiles(s, n=4) if len(s) >= 2 else [s[0]] * 3
    return {"adet": len(s), "min": s[0], "q1": ceyrek[0], "medyan": statistics.median(s),
            "q3": ceyrek[2], "max": s[-1]}
