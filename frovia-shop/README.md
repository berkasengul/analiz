# Frovia: tam ekran 3D mağaza sitesi (tasarım önizlemesi)

Bu statik e-ticaret sitesi Frovia'ya (Şehitkamil / Gaziantep) sunulmak için hazırlandı. 6 ürünün
hepsi gerçek 3D poşet olarak çiziliyor. Kaynaklar şunlar:

- **Ürün görselleri, fiyatlar, eski fiyatlar ve ürün kodları:** frovia.com.tr ürün sayfaları (fiyatlar KDV dahil).
- **Besin değerleri:** frovia.com.tr'de yalnızca sade dondurmanın tablosu yayınlanmış; diğer ürünlerde
  tablo gösterilmez, uydurma değer yok.
- **Firma bilgisi:** frovia.com.tr (fabrika adresi, e-posta, WhatsApp, Instagram, çalışma saatleri).

İki noktada görsel üretildi; firmaya söylenmeli:

- **Sade dondurma poşeti:** sitede net fotoğrafı yok, yalnızca afişlerde küçük görünüyor. Ön yüz
  fıstıklı dondurma poşetinden yeniden renklendirilip yazıları değiştirilerek oluşturuldu (`tools/fvsade.py`).
- **Arka yüzler:** Frovia'nın arka etiket fotoğrafı yok. Arka etiket sitedeki doğrulanmış bilgilerle
  çizildi (`tools/fvback.py`): ürün adı, üretim, özellikler, kullanım, adres; barkod yok.

> Önizleme Frovia markasını ve görsellerini kullanıyor. Yalnızca firmayla özel olarak paylaşılmalı,
> herkese açık bir adreste tutulmamalı. `robots.txt` arama motorlarını kapatır.

## Anasayfa: tam ekran bölümler

| # | Bölüm | İçerik |
|---|---|---|
| 1 | Lezzetini seç | Turkuaz duvar, şeftali yay ve beş renkli silindir kaide (müşterinin gönderdiği görsel: `tools/.cache/src/hero-photo.png`). Kaide rengi ürünle eşleşir: pembe çilek, sarı elma, mor fıstıklı dondurma (orta), turuncu portakal, turkuaz kivi. Karusel oklarla, kaydırmayla, ←/→ ile ya da poşete tıklayarak döner. |
| 2 | Yakından | 6 ürün kendi renginde: gramaj, kaç gram taze meyveden üretildiği, fiyat, sepete ekle. |
| 3 | Paketi çevir | Arka etiket; ön, arka ve 360° düğmeleri. |
| 4 | Freeze dry | Şok dondurma (−40°C), vakum, çıtır kalır. Rozet seçili ürünün taze meyve gramını gösterir. |
| 5 | Her an yanında | Kahvaltı, içecek, kahve, tatlı panelleri; poşetteki "Doğada / Yolda / İşte / Sporda / Sinemada / Okulda" ikonları. |
| 6 | Tüm ürünler | 6 ürünün kaydırılabilir şeridi. |
| 7 | Bülten | Bülten formu, e-posta ve alt bilgi. |

## Diğer sayfalar

| Dosya | İçerik |
|---|---|
| `magaza.html` | 3D sergi ve renkli ürün karoları; Meyveler / Dondurmalar filtresi, arama, sıralama. |
| `urun/<ürün>.html` | 3D poşet (ön, arka, 360°), açıklama, ürün kodu, kullanım; sade dondurmada besin tablosu. |
| `hakkimizda.html` | Misyon, vizyon, üretim süreci ve değerler (frovia.com.tr metinlerinden). |
| `iletisim.html` | E-posta, WhatsApp, fabrika adresi ve harita, iletişim formu. |

Sepet tarayıcıda tutulur (localStorage, `frovia-cart-v1`). Ödeme adımı bağlı değil.

## Frovia'nın mevcut sitesinde görülen hatalar

- Portakal ürününün başlığı "Kivi 20 g" yazıyor (URL'si de `...kivi-20-g-45`).
- Telefon "+84 765 822 580" olarak yazılmış (+84 Vietnam kodu); bu yüzden demoda telefon yerine e-posta ve WhatsApp öne çıkarıldı.
- Mesafeli satış sözleşmesinde satıcı "XXXXXX Limited Şirketi" olarak kalmış.

## Üretim

```bash
python3 tools/build.py            # dokular, görseller, veri, sayfalar (kaynak: tools/.cache/src)
python3 tools/build.py --pages    # yalnızca HTML
node tools/render3d.js            # kartlardaki 3D kare şeritleri
python3 -m http.server 8765 &  node tools/poster.js   # kaide afişi: 3D yüklenene kadar / WebGL yokken
```
