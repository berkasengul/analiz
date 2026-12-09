# Sadef Gıda — 3D mağaza sitesi

Fruwy ve Melmond ürünleri için hazırlanmış, yayına hazır statik e-ticaret sitesi.
Ürünler, fiyatlar, görseller ve açıklamalar shop.sadefgida.com (Shopify) üzerinden
alınır. Paketler, gerçek ön ve arka yüz görselleriyle 3D olarak gösterilir.

## Sayfalar

| Dosya | İçerik |
|---|---|
| `index.html` | 3D paket sahnesi, kategoriler, çok satanlar, ön/arka çevrilen paket, markalar, freeze dry, tesis, paketler |
| `magaza.html` | 70 ürün; marka, kategori ve etiket filtreleri, arama, sıralama (bağlantıyla paylaşılabilir: `magaza.html?marka=fruwy&c=freeze-dried-kovalar`) |
| `urun/<ürün>.html` | Her ürün için ayrı sayfa: 3D paket (ön yüz / arka yüz / 360°), fotoğraf galerisi, besin değerleri, benzer ürünler, schema.org Product verisi |
| `hakkimizda.html`, `freeze-dry.html`, `iletisim.html`, `404.html` | Kurumsal içerik; metinler Sadef Gıda'nın kendi sayfalarından alındı |

## Sepet ve ödeme

Sepet tarayıcıda tutulur (localStorage). "Güvenli ödemeye geç" düğmesi müşteriyi
Shopify'ın sepet bağlantısıyla doğrudan ödeme adımına götürür:

    https://shop.sadefgida.com/cart/<varyant_id>:<adet>,<varyant_id>:<adet>

Ödeme, kargo, indirim kodu ve sipariş kaydı mevcut Shopify mağazasında olduğu gibi
çalışır; ayrı bir ödeme altyapısı gerekmez. "Hemen satın al" aynı yolla tek ürünü
gönderir. Bülten ve iletişim formları da Shopify mağazasının kendi uçlarına gönderilir.

## Veriyi güncelleme

Fiyat, stok veya ürün değiştiğinde:

```bash
python3 tools/build.py
```

Bu komut ürünleri ve koleksiyonları Shopify'dan yeniden çeker, yeni görselleri indirir,
paket kesimlerini ve 3D dokularını üretir, tüm sayfaları yeniden yazar. Gerekenler:
Python 3.9+, Pillow, numpy, scipy ve curl (`pip install pillow numpy scipy`).

Sadece HTML'i yeniden yazmak için (internet gerekmez):

```bash
python3 tools/build.py --pages
```

Yayın adresi belli olunca kanonik bağlantılar ve `sitemap.xml` için:

```bash
SITE_URL=https://www.ornek.com python3 tools/build.py --pages
```

## Yayına alma

Klasör tamamen statiktir; herhangi bir statik barındırmaya olduğu gibi yüklenebilir
(Netlify, Vercel, GitHub Pages, Cloudflare Pages ya da kendi sunucunuz). Derleme adımı
yoktur. Yerelde denemek için:

```bash
python3 -m http.server 8000
```

## Yapı

```
css/site.css          tasarım (Sadef moru + altın, Fraunces / Plus Jakarta Sans)
js/app.js             sepet, arama, filtreler, ürün sayfası
js/viewer3d.js        3D paket görüntüleyici (Three.js)
js/data.js            ürün kataloğu (üretilir)
img/p/<ürün>/         galeri görselleri ve paket kesimleri (üretilir)
tex/<ürün>.js         3D dokular: ön yüz + besin değerli arka yüz (üretilir)
img/site/             logolar, kategori görselleri, tesis fotoğrafları
tools/build.py        veri ve görsel hattı
tools/pages.py        sayfa şablonları
tools/catalog.json    son çekilen katalog (--pages bunu kullanır)
```

## Notlar

- 3D, WebGL olmayan tarayıcılarda otomatik olarak paket fotoğrafına döner.
- Hareket azaltma tercihi açık olan kullanıcılarda animasyonlar durur.
- Besin değerleri paket görsellerinden gösterilir; güncel değerler için ambalaj esastır.
