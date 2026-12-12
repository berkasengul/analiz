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
paket kesimlerini, 3D dokularını ve ürüne özel sahne arka planlarını üretir, tüm sayfaları
yeniden yazar. Gerekenler: Python 3.9+, Pillow, numpy, scipy, scikit-image ve curl
(`pip install pillow numpy scipy scikit-image`).

Kartlarda ve kategori kutularında fareyle dönen 3D paket kareleri ayrıca render edilir
(Node.js + Playwright/Chromium gerekir; yeni ürün eklenince bir kez çalıştırın):

```bash
node tools/render3d.js                 # tüm 3D ürünler
node tools/render3d.js urun-id,urun-id # yalnızca seçilenler
```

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
css/site.css          tasarım (gece moru + altın, Fraunces / Plus Jakarta Sans)
js/app.js             sepet, arama, filtreler, ürün sayfası, anasayfa vitrini
js/viewer3d.js        3D paket görüntüleyici (Three.js)
js/data.js            ürün kataloğu (üretilir)
img/p/<ürün>/         galeri görselleri, paket kesimleri (üretilir)
                        bg.webp / bg-s.webp / bgb.webp: ürünün kendi fotoğrafından sahne
                        spin.webp / still.webp: 3D render kareleri
tex/<ürün>.js         3D dokular: ön yüz + besin değerli arka yüz (üretilir)
img/site/             logolar, kategori görselleri, tesis fotoğrafları
tools/build.py        veri ve görsel hattı
tools/pages.py        sayfa şablonları
tools/backdrop.py     ürün fotoğrafından paketi silip sahne arka planı çıkarır
tools/render3d.js     3D kare şeritleri (tools/render.html üzerinden)
tools/catalog.json    son çekilen katalog (--pages bunu kullanır)
```

## Notlar

- 3D, WebGL olmayan tarayıcılarda otomatik olarak paket fotoğrafına döner.
- Hareket azaltma tercihi açık olan kullanıcılarda animasyonlar durur.
- Besin değerleri paket görsellerinden gösterilir; güncel değerler için ambalaj esastır.

## v3 eklemeleri

- **Anasayfa podyumu**: `img/site/hero-podium.webp` sahnesinin üzerine 7 paket gerçek zamanlı 3D olarak oturur
  (`SadefViewer.podium`, konumlar `tools/pages.py` → `PODIUM`, görsel pikseli cinsinden). Öndeki meyveler
  `hero-fruit.webp` katmanıdır; 3D yüklenene kadar `hero-packs.webp` afişi görünür (`node tools/poster.js` üretir,
  önce `python3 -m http.server 8765` çalışmalı).
- **Poşet modeli**: ön/arka yaprak + yan dikişler + alt körük + kırışık normal haritası. Dokular opaktır
  (`build.py` → `solid_face`; eski dokular için bir kez `python3 tools/fixtex.py`).
- **Üzerine gelince çevirme**: kart ve kategori kutularında tek paylaşımlı WebGL tuvali (`SadefViewer.hoverer`),
  fare kenara gittikçe paket arka yüzünü gösterir.
- **Ürün sayfası sergisi**: cam panel, oklar, küçük resim rayı, kategori düğmeleri; geçişte paket tam tur döner,
  adres `history.pushState` ile güncellenir, alt bölüm hedef sayfadan çekilir. Veri: `js/pst-data.js` (pages.py üretir).

## v4 eklemeleri

- Anasayfa sahnesi her ekran oranına sığar: sahne yüksekliği, paketlerin üstü header altında kalmayacak şekilde sınırlanır; geniş/kısa ekranlarda sahne sağa yaslanır, sol kenarı krem zemine erir.
- Podyumdaki paketler daha canlı: yansıma ve vernik azaltıldı, baskı rengi güçlendirildi (`vivid()`), sahneye hafif doygunluk filtresi eklendi. Afiş `tools/poster.js` ile yeniden üretildi.
- Üzerine gelince dönüş ağır çekimde: kritik sönümlü yay ve hız tavanı (`spring()` — js/viewer3d.js).
- Ürün sergisi tek bileşen: `showcase()` (tools/pages.py). Ürün sayfası ve Mağaza aynı düzeni, okları, geçişleri ve kategori düğmelerini kullanır. Mağazada liste görünümü sergi altında durur; filtre/arama sergiyi de süzer.
- Bilgi alanı kutusuz yeniden tasarlandı: başlık, kısa açıklama (cümle sınırında kısaltılır), etiketler, fiyat ve indirim, adet + Sepete ekle, alt bağlantılar. Yazı boyutları ekran yüksekliğine göre ölçeklenir.

## v5 eklemeleri

- Site tek tip açık temada: renk değişkenleri anasayfa sahnesinin krem / lavanta tonlarına çekildi (css/site.css başı), koyu zeminli bölümler için CSS sonundaki "AÇIK TEMA" katmanı.
- Marka panelleri: kırmızı bulanık sahne yerine açık stüdyo zemini; Fruwy sıcak şeftali, Melmond lavanta-mavi; logolar marka renginde.
- Kartlar, kategori kutuları ve ürün sergisi ürünün pastel rengini (`--c`) kullanır; sergide renk ürün değişince yumuşakça akar (`@property --c`).
- Ürün detayı: "Paketin içinde" sütunu (`inside()` — tools/pages.py). `img/fruit/<meyve>.mp4` varsa görünür olunca oynayan video, yoksa ürünün meyve fotoğrafı ağır çekim yakınlaşmayla gösterilir. Meyve adları: catalog.json `fruit` alanı (ör. `mango`, `cilek`, `bogurtlen`).
