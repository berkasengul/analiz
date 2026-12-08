from datetime import datetime
from pathlib import Path

import pytest

from tyoto.ayarlar import KOK, Ayarlar, Kimlik
from tyoto.fiyat import Buybox, fiyat_oner, kar_hesapla, min_fiyat, yuvarla
from tyoto.katalog import OzellikEslestirici, csv_oku, payload_uret
from tyoto.rakip import jsonld_fiyat
from tyoto.rapor import kar_raporu


@pytest.fixture
def ay():
    return Ayarlar(
        urun_kdv=0.10, stopaj=0.01, kategori_id=563, komisyon=0.215, hizmet_bedeli=10.0,
        reklam_orani=0.0, kargo_barem=((150, 32.0), (300, 58.0), (0, 75.0)), iade_ucreti=45.0,
        paketleme=4.0, iade_orani=0.12, min_marj=0.10, hedef_marj=0.25, adim=1.0, max_artis=0.05,
        pazar_konumu=-0.03, yuvarlama="99", liste_carpani=1.0,
    )


# ── kâr hesabı ────────────────────────────────────────────────
def test_kar_dokumu_elle_hesapla_ayni(ay):
    d = kar_hesapla(349.99, 135, ay)
    net = 349.99 / 1.1
    beklenen = net - 349.99 * 0.215 - 75 - 10 - 4 - net * 0.01 - 0.12 / 0.88 * (75 + 45) - 135
    assert d.kar == pytest.approx(beklenen)
    assert d.kargo == 75  # 300 TL üstü barem


@pytest.mark.parametrize("maliyet", [40, 90, 135, 250])
@pytest.mark.parametrize("marj", [0.0, 0.10, 0.25])
def test_min_fiyat_marji_tutar_ve_en_dusuktur(ay, maliyet, marj):
    p = min_fiyat(maliyet, marj, ay)
    assert kar_hesapla(p, maliyet, ay).marj >= marj - 1e-9
    # Biraz aşağısı (aynı barem içinde, ya da barem sınırına dayanıyorsa) marjı tutmamalı
    alt = p - 0.05
    if kar_hesapla(alt, maliyet, ay).kargo == kar_hesapla(p, maliyet, ay).kargo:
        assert kar_hesapla(alt, maliyet, ay).marj < marj


def test_marj_imkansizsa_hata(ay):
    with pytest.raises(ValueError):
        min_fiyat(100, 0.80, ay)


@pytest.mark.parametrize("girdi,kural,beklenen", [
    (243.12, "99", 243.99), (243.995, "99", 244.99), (243.00, "99", 243.99),
    (243.12, "90", 243.90), (243.95, "90", 244.90), (243.121, "yok", 243.13),
])
def test_yuvarlama_hep_yukari(girdi, kural, beklenen):
    assert yuvarla(girdi, kural) == beklenen


# ── fiyat önerisi ─────────────────────────────────────────────
def test_buybox_kaybedince_rakibin_altina_iner(ay):
    o = fiyat_oner("B1", 95, 449.99, ay, Buybox(sira=2, fiyat=420.0, cok_saticili=True))
    assert o.yeni_fiyat == 419.99
    assert "Buybox" in o.sebep


def test_buybox_tabanin_altindaysa_zarara_girmez(ay):
    o = fiyat_oner("B1", 95, 449.99, ay, Buybox(sira=2, fiyat=200.0, cok_saticili=True))
    assert o.yeni_fiyat == o.taban
    assert o.dokum.marj >= ay.min_marj


def test_buybox_bizdeyse_korur(ay):
    o = fiyat_oner("B1", 95, 449.99, ay, Buybox(sira=1, fiyat=449.99, cok_saticili=True))
    assert not o.degisti


def test_zam_kademeli(ay):
    o = fiyat_oner("B1", 95, 360.00, ay, rakip_fiyatlari=[600, 650, 700])
    assert o.yeni_fiyat <= 360 * 1.05 + 0.99
    assert "kademeli" in o.sebep


def test_zarardaki_urun_direkt_tabana_cikar(ay):
    o = fiyat_oner("B1", 135, 349.99, ay)
    assert o.yeni_fiyat >= o.taban
    assert o.dokum.marj >= ay.min_marj


def test_barem_tuzagi(ay):
    # 90 TL maliyetli ürün için 300 TL sınırının hemen üstü, 299.99'dan daha az kâr bırakır
    assert kar_hesapla(299.99, 90, ay).kar > kar_hesapla(309.99, 90, ay).kar
    # Piyasa 319 → istenen ~309 "ölü bölgede": marjı tutmak için 328.99'a çıkmak yerine 299.99
    o = fiyat_oner("B1", 90, 309.99, ay, rakip_fiyatlari=[319.0])
    assert o.yeni_fiyat == 299.99
    assert "barem" in o.sebep and o.dokum.marj >= ay.min_marj
    # Rahat marjlı pahalı fiyatta barem altına inilmez
    o = fiyat_oner("B1", 90, 420.0, ay, rakip_fiyatlari=[430.0, 440.0])
    assert o.yeni_fiyat > 400


# ── katalog ───────────────────────────────────────────────────
@pytest.fixture
def es():
    return OzellikEslestirici.yukle(563)


def test_ozellik_eslestirme(es):
    beden = es.cevir("beden", "7-8 yaş")
    assert beden["attributeId"] == 338 and "attributeValueId" in beden
    assert es.cevir("Renk", "Pembe") == {"attributeId": 47, "customAttributeValue": "Pembe"}
    assert es.cevir("Yas Grubu", "cocuk")["attributeId"] == 346  # Türkçe karakter toleransı
    with pytest.raises(ValueError, match="geçersiz"):
        es.cevir("Beden", "Çok Büyük")


def test_ornek_csv_gecerli_payload(es, ay):
    varyantlar = csv_oku(KOK / "veri" / "urunler.csv")
    kimlik = Kimlik("123", "k", "s", kargo_firma_id=17, sevkiyat_adres_id=1, iade_adres_id=2, marka_id=99)
    urunler, hatalar = payload_uret(varyantlar, es, kimlik, ay.urun_kdv)
    assert hatalar == []
    assert len({u["productMainId"] for u in urunler}) == 2
    u = urunler[0]
    assert u["vatRate"] == 10 and u["brandId"] == 99 and u["images"][0]["url"].startswith("https://")


def test_eksik_zorunlu_ozellik_yakalanir(es, ay, tmp_path):
    yol = tmp_path / "u.csv"
    yol.write_text("model_kodu;barkod;baslik;beden;renk;maliyet;satis_fiyati;stok;gorseller\n"
                   "M1;111;Pijama;7-8 Yaş;Mavi;90;299,99;5;http://x/1.jpg\n", encoding="utf-8")
    _, hatalar = payload_uret(csv_oku(yol), es, Kimlik("1", "", "", marka_id=1, kargo_firma_id=1), 0.10)
    metin = "\n".join(hatalar)
    assert "https://" in metin and "Cinsiyet" in metin and "Yaş Grubu" in metin


# ── rakip ve rapor ────────────────────────────────────────────
def test_jsonld_fiyat():
    html = """<html><script type="application/ld+json">{"@type":"BreadcrumbList"}</script>
    <script type="application/ld+json">{"@type":"Product","name":"Kız Pijama",
    "offers":{"@type":"Offer","price":"329.99","priceCurrency":"TRY"}}</script></html>"""
    assert jsonld_fiyat(html) == ("Kız Pijama", 329.99)
    assert jsonld_fiyat("<html></html>") == (None, None)


def test_kar_raporu(ay):
    siparisler = [
        {"status": "Delivered", "lines": [{"barcode": "A", "quantity": 2, "price": 399.99}]},
        {"status": "Cancelled", "lines": [{"barcode": "A", "quantity": 5, "price": 399.99}]},
        {"status": "Shipped", "lines": [{"barcode": "X", "quantity": 1, "price": 100, "merchantSku": "BILINMEYEN"}]},
    ]
    ozet = {o.model_kodu: o for o in kar_raporu(siparisler, {"A": ("M1", 95.0)}, ay)}
    assert ozet["M1"].adet == 2
    assert ozet["M1"].kar == pytest.approx(2 * kar_hesapla(399.99, 95, ay).kar)
    assert ozet["BILINMEYEN"].maliyeti_bilinmeyen == 1


# ── API (sahte HTTP oturumu ile) ──────────────────────────────
class SahteYanit:
    def __init__(self, veri, kod=200):
        self.veri, self.status_code, self.content, self.text = veri, kod, b"x", str(veri)

    def json(self):
        return self.veri


class SahteOturum:
    def __init__(self, cevap):
        self.cevap, self.cagrilar, self.headers, self.auth = cevap, [], {}, None

    def request(self, yontem, url, **kw):
        self.cagrilar.append((yontem, url, kw))
        return SahteYanit(self.cevap(yontem, url, kw))


def test_api_buybox_10arli_ve_basliklar():
    from tyoto.api import TrendyolAPI
    s = SahteOturum(lambda y, u, kw: {"buyboxInfo": [{"barcode": b, "buyboxOrder": 1} for b in kw["json"]["barcodes"]]})
    api = TrendyolAPI(Kimlik("555", "key", "sec"), oturum=s)
    sonuc = api.buybox([str(i) for i in range(23)])
    assert len(sonuc) == 23 and len(s.cagrilar) == 3
    assert s.headers["User-Agent"] == "555 - SelfIntegration"
    assert s.auth == ("key", "sec")
    assert s.cagrilar[0][1] == "https://apigw.trendyol.com/integration/product/sellers/555/products/buybox-information"


def test_api_siparisler_14_gunluk_parcalar():
    from tyoto.api import TrendyolAPI
    s = SahteOturum(lambda y, u, kw: {"content": [{"id": kw["params"]["startDate"]}], "totalPages": 1})
    api = TrendyolAPI(Kimlik("1", "k", "s"), oturum=s)
    paketler = list(api.siparisler(datetime(2026, 11, 1), datetime(2026, 12, 1)))
    assert len(paketler) == 3  # 30 gün → 14 + 14 + 2
