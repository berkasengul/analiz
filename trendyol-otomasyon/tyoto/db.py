"""SQLite: fiyat geçmişi, rakip fiyat kayıtları, buybox anlık görüntüleri."""
from __future__ import annotations

import sqlite3
from pathlib import Path

from .ayarlar import KOK

VARSAYILAN = KOK / "veri" / "tyoto.db"

SEMA = """
CREATE TABLE IF NOT EXISTS rakip_fiyat (
    zaman      TEXT DEFAULT (datetime('now','localtime')),
    model_kodu TEXT NOT NULL,
    url        TEXT NOT NULL,
    ad         TEXT,
    fiyat      REAL NOT NULL,
    kaynak     TEXT              -- 'sayfa' | 'manuel'
);
CREATE TABLE IF NOT EXISTS buybox (
    zaman      TEXT DEFAULT (datetime('now','localtime')),
    barkod     TEXT NOT NULL,
    sira       INTEGER,
    fiyat      REAL,
    cok_saticili INTEGER
);
CREATE TABLE IF NOT EXISTS fiyat_degisimi (
    zaman      TEXT DEFAULT (datetime('now','localtime')),
    barkod     TEXT NOT NULL,
    eski       REAL,
    yeni       REAL,
    sebep      TEXT,
    uygulandi  INTEGER
);
CREATE INDEX IF NOT EXISTS ix_rakip_model ON rakip_fiyat(model_kodu, zaman);
"""


def baglan(yol: Path | str = VARSAYILAN) -> sqlite3.Connection:
    Path(yol).parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(yol)
    db.executescript(SEMA)
    return db


def son_rakip_fiyatlari(db: sqlite3.Connection, model_kodu: str, gun: int = 7) -> list[float]:
    """Her rakip URL'nin son `gun` içindeki EN SON fiyatı."""
    satirlar = db.execute(
        """SELECT fiyat FROM rakip_fiyat r
           WHERE model_kodu = ? AND zaman >= datetime('now','localtime', ?)
             AND zaman = (SELECT MAX(zaman) FROM rakip_fiyat WHERE url = r.url AND model_kodu = r.model_kodu)""",
        (model_kodu, f"-{gun} days"),
    ).fetchall()
    return [s[0] for s in satirlar]
