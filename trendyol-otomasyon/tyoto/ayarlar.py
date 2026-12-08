"""ayarlar.toml ve .env okuma."""
from __future__ import annotations

import os
import tomllib
from dataclasses import dataclass
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class Ayarlar:
    urun_kdv: float
    stopaj: float
    kategori_id: int
    komisyon: float
    hizmet_bedeli: float
    reklam_orani: float
    kargo_barem: tuple[tuple[float, float], ...]  # (ust_limit, ucret); ust_limit 0 = sınırsız
    iade_ucreti: float
    paketleme: float
    iade_orani: float
    min_marj: float
    hedef_marj: float
    adim: float
    max_artis: float
    pazar_konumu: float
    yuvarlama: str
    liste_carpani: float

    @classmethod
    def yukle(cls, yol: Path | str = KOK / "ayarlar.toml") -> "Ayarlar":
        with open(yol, "rb") as f:
            d = tomllib.load(f)
        v, t, k, m, f_ = d["vergi"], d["trendyol"], d["kargo"], d["maliyet"], d["fiyatlama"]
        barem = tuple((float(b["ust_limit"]), float(b["ucret"])) for b in k["barem"])
        if not barem or barem[-1][0] != 0:
            raise ValueError("Kargo baremindeki son satır ust_limit = 0 (sınırsız) olmalı.")
        return cls(
            urun_kdv=v["urun_kdv"], stopaj=v["stopaj"],
            kategori_id=t["kategori_id"], komisyon=t["komisyon"],
            hizmet_bedeli=t["hizmet_bedeli"], reklam_orani=t.get("reklam_orani", 0.0),
            kargo_barem=barem, iade_ucreti=k["iade_ucreti"],
            paketleme=m["paketleme"], iade_orani=m["iade_orani"],
            min_marj=f_["min_marj"], hedef_marj=f_["hedef_marj"], adim=f_["adim"],
            max_artis=f_["max_artis"], pazar_konumu=f_["pazar_konumu"],
            yuvarlama=str(f_["yuvarlama"]), liste_carpani=f_.get("liste_carpani", 1.0),
        )


@dataclass(frozen=True)
class Kimlik:
    satici_id: str
    api_key: str
    api_secret: str
    ortam: str = "prod"
    kargo_firma_id: int | None = None
    sevkiyat_adres_id: int | None = None
    iade_adres_id: int | None = None
    marka_id: int | None = None

    @classmethod
    def yukle(cls, env_yolu: Path | str = KOK / ".env") -> "Kimlik":
        _env_oku(Path(env_yolu))
        eksik = [a for a in ("TY_SATICI_ID", "TY_API_KEY", "TY_API_SECRET") if not os.getenv(a)]
        if eksik:
            raise SystemExit(f".env içinde eksik: {', '.join(eksik)} (bkz. .env.example)")

        def sayi(ad: str) -> int | None:
            deger = os.getenv(ad)
            return int(deger) if deger else None

        return cls(
            satici_id=os.environ["TY_SATICI_ID"], api_key=os.environ["TY_API_KEY"],
            api_secret=os.environ["TY_API_SECRET"], ortam=os.getenv("TY_ORTAM", "prod"),
            kargo_firma_id=sayi("TY_KARGO_FIRMA_ID"), sevkiyat_adres_id=sayi("TY_SEVKIYAT_ADRES_ID"),
            iade_adres_id=sayi("TY_IADE_ADRES_ID"), marka_id=sayi("TY_MARKA_ID"),
        )


def _env_oku(yol: Path) -> None:
    """Basit .env okuyucu (ek bağımlılık gerektirmez). Var olan ortam değişkenlerini ezmez."""
    if not yol.exists():
        return
    for satir in yol.read_text(encoding="utf-8").splitlines():
        satir = satir.strip()
        if not satir or satir.startswith("#") or "=" not in satir:
            continue
        ad, deger = satir.split("=", 1)
        os.environ.setdefault(ad.strip(), deger.strip().strip('"').strip("'"))
