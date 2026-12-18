# Kral Pestil — 3D mağaza sitesi (tasarım önizlemesi)

Kral Pestil'e (Büyükbayraktar Gıda, Gümüşhane) sunulmak üzere hazırlanmış statik e-ticaret sitesi.
Bu bir **tasarım önizlemesidir**: ürün adları, ambalaj ve ürün fotoğrafları, kurumsal bilgiler
Kral Pestil'in Aralık 2025 ürün kataloğundan ve kralpestil.com'dan alındı. **Fiyatlar örnektir**:
katalogda fiyat yok. Ödeme adımı henüz bağlı değil.

> Kral Pestil markasını ve görsellerini kullandığı için bu önizleme yalnızca Kral Pestil ile özel
> olarak paylaşılmalı; herkese açık bir adreste tutulmamalıdır.

## Sayfalar

| Dosya | İçerik |
|---|---|
| `index.html` | Taş podyum üzerinde 8 ürünle 3D vitrin (kutu, kavanoz, şişe, lokum kutusu), Pestil & Köme / Lokum panelleri, kategoriler, çok satanlar, ön/arka çevrilen kutu, pestil yapım adımları, rakamlar, yeniler |
| `magaza.html` | 43 ürün; aile, kategori ve etiket filtreleri, arama, sıralama (bağlantıyla paylaşılabilir: `magaza.html?c=lokum`, `magaza.html?marka=pestil-kome`) |
| `urun/<ürün>.html` | Her ürün için ayrı sayfa: 3D ürün (ön yüz / arka yüz / 360°), kategori sahnesi, galeri, benzer ürünler, schema.org Product verisi |
| `hakkimizda.html` | 1974'ten beri; 126 çalışan, 20.000 m² kapalı alan, günde 15.000 kutu; ISO 9001, ISO 22000, Helal; 13 mağaza |
| `pestil.html` | Pestil ve köme nasıl yapılır: adımlar, faydalar, çeşitler tablosu |
| `iletisim.html`, `404.html` | Fabrika ve mağaza bilgileri, iletişim formu (önizlemede e-posta uygulamasını açar) |

## 3D ürünler

43 ürünün 33'ü 3D'dir; geri kalanlar (yaprak pestil, ballı pestil gibi ambalaj fotoğrafı olmayanlar)
tabak fotoğrafıyla gösterilir.

| Tür | Ürünler | Doku kaynağı |
|---|---|---|
| Karton / şeffaf kutu | rulo, muska, köme, çokopestil | katalogdaki düz ambalaj fotoğrafı; yan yüz kenar renklerinden, arka yüz marka paneli |
| Lokum kutusu | 10 lokum | açılı kutu render'ı perspektif düzeltmeyle ön yüze açılır |
| Cam kavanoz | 6 pekmez/marmelat, 5 ezme/tahin | fotoğraftan gövde profili (döndürme yüzeyi) ve kapak ölçüsü çıkarılır; altın kapak tırtıklı metal |
| Cam şişe | mor reyhan suyu, kuşburnu nektarı | kavanozla aynı yöntem |
| 50 g paket | 4 atıştırmalık | ön yüz fotoğraf, arka yüz marka paneli |

Arka yüzler gerçek ambalaj arkası değil; ürün adı, kısa açıklama ve gramajla üretilmiş marka
panelidir. Firma gerçek arka yüz görsellerini verirse `tools/kralkit.py` ile değiştirilebilir.

## Sepet ve ödeme

Sepet tarayıcıda tutulur (localStorage, anahtar `kral-cart-v1`). `js/data.js` içindeki `shop`
alanı boş olduğu sürece "Güvenli ödemeye geç" ve "Hemen satın al" bir bilgilendirme gösterir.
Yayına alınırken iyzico / PayTR ödeme sayfasına ya da bir Shopify / ikas mağazasına bağlanır.

## Veri ve görsel hattı

```bash
python3 tools/build.py            # görselleri/dokuları üretir (eksikse), veriyi ve sayfaları yazar
python3 tools/build.py --force    # görselleri ve dokuları baştan üretir
python3 tools/build.py --pages    # yalnız HTML sayfaları
node tools/render3d.js            # 3D ürünlerin spin/still görsellerini üretir
python3 tools/kralhero.py         # anasayfa podyum görseli
python3 -m http.server 8765 &     # sonra:
node tools/poster.js              # anasayfa podyumunun yedek afişi (WebGL yoksa gösterilir)
```

- Kaynak görseller `tools/.cache/src/` altındadır (depoya alınmaz): katalog PDF'inden çıkarılan
  görseller `pdfimg/i-SAYFA-NO.jpg`, logo `kral-logo.png`.
- `tools/build.py`: 43 ürünlük katalog (ad, kategori, örnek fiyat, açıklama, görseller), galeri,
  sahne arka planları ve 3D dokular.
- `tools/kralkit.py`: kutu, lokum kutusu, kavanoz ve şişe dokuları; arka yüz paneli.
- `tools/kralhero.py`: podyum görselinin temizlenmesi ve krem tona çekilmesi.
- `tools/imgkit.py`, `tools/backdrop.py`: kesme, renk ve sahne yardımcıları.
- `tools/pages.py`: tüm HTML sayfaları.

## Yayına alma

Klasör olduğu gibi herhangi bir statik barındırmaya (Netlify, Vercel, cPanel) yüklenebilir;
derleme adımı gerekmez. 3D için Three.js r158 `js/` içinde gelir, harici CDN kullanılmaz.
