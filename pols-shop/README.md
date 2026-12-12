# Pol's Freeze Fresh — 3D mağaza sitesi (tasarım önizlemesi)

Pol's Gıda'ya sunulmak üzere hazırlanmış statik e-ticaret sitesi. Bu bir **tasarım önizlemesidir**:
ürün adları, açıklamalar, paket fotoğrafları ve kurumsal bilgiler Pol's'ün kendi sitesinden
(pols.com.tr) alındı. **Fiyatlar örnektir**: Pol's'ün sitesi katalog modunda çalıştığı için
fiyat bilgisi yok. Ödeme adımı henüz bağlı değil.

> Pol's markasını ve görsellerini kullandığı için bu önizleme yalnızca Pol's ile özel olarak
> paylaşılmalı; herkese açık bir adreste tutulmamalıdır.

## Sayfalar

| Dosya | İçerik |
|---|---|
| `index.html` | Taş podyum üzerinde 7 paketle 3D vitrin, Freeze Fresh / Magic Ball panelleri, kategoriler, çok satanlar, ön/arka çevrilen paket, freeze dry adımları, Ermenek tesisi, yeniler |
| `magaza.html` | 20 ürün; marka, kategori ve etiket filtreleri, arama, sıralama (bağlantıyla paylaşılabilir: `magaza.html?c=tropikal-seri`, `magaza.html?marka=magic-ball`) |
| `urun/<ürün>.html` | Her ürün için ayrı sayfa: 3D paket (ön yüz / arka yüz / 360°), ürüne özel meyve sahnesi, galeri, benzer ürünler, schema.org Product verisi |
| `hakkimizda.html` | 2017 Ermenek, %85 kadın çalışan, 1.000+ sözleşmeli çiftçi, 7 sertifika |
| `freeze-dry.html` | Dondurarak kurutma: adımlar, önce/sonra, avantajlar, karşılaştırma tablosu |
| `iletisim.html`, `404.html` | Fabrika ve genel merkez iletişim bilgileri, iletişim formu (önizlemede e-posta uygulamasını açar) |

## Sepet ve ödeme

Sepet tarayıcıda tutulur (localStorage, anahtar `pols-cart-v1`). `js/data.js` içindeki `shop`
alanı boş olduğu sürece "Güvenli ödemeye geç" ve "Hemen satın al" bir bilgilendirme gösterir.
Yayına alınırken iyzico / PayTR ödeme sayfasına ya da bir Shopify / ikas mağazasına bağlanır.

## Veri ve görsel hattı

```bash
python3 tools/build.py            # WooCommerce Store API'den ürünleri çeker, görselleri işler, sayfaları yazar
python3 tools/build.py --nofetch  # önbellekten (tools/.cache) yeniden üretir
python3 tools/build.py --pages    # yalnız HTML sayfaları
node tools/render3d.js            # 3D paketlerin spin/still görsellerini üretir
python3 -m http.server 8765 &     # sonra:
node tools/poster.js              # anasayfa podyumunun yedek afişi (WebGL yoksa gösterilir)
```

- Kaynak: `https://www.pols.com.tr/wp-json/wc/store/v1/products` (Freeze Fresh kategorisi, 20 ürün).
- `tools/build.py`: ürünleri sınıflandırır (Meyve, Tropikal seri, Mix, Magic Ball, Meyve tozu, Sebze),
  örnek fiyatları ve etiketleri atar, ön/arka paket fotoğraflarından 3D doku üretir.
- `tools/polsbg.py`: her ürünün kendi yaşam tarzı fotoğrafından meyve sahnesi arka planı üretir.
- `tools/imgkit.py`: kesme, renk ve doku yardımcıları.
- `tools/pages.py`: tüm HTML sayfaları.

## Yayına alma

Klasör olduğu gibi herhangi bir statik barındırmaya (Netlify, Vercel, cPanel) yüklenebilir;
derleme adımı gerekmez. 3D için Three.js r158 `js/` içinde gelir, harici CDN kullanılmaz.
