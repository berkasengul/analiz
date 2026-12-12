# Freshbak Crispy: tam ekran 3D mağaza sitesi (tasarım önizlemesi)

Bu statik e-ticaret sitesi Freshbak'a (Freshbak Organik Doğal Gıda San. ve Tic. A.Ş., Torbalı / İzmir)
sunulmak için hazırlandı. 19 ürünün hepsi gerçek 3D poşet olarak çiziliyor. Kaynaklar şunlar:

- **Ürün görselleri, fiyatlar ve stok durumu:** freshbak.com ürün sayfaları (fiyatlar KDV dahil).
- **Besin değerleri:** her ürünün arka etiketindeki 100 g tablosu. İncir tozunun arka etiketi yok;
  onun değerleri freshbak.com'daki ürün açıklamasından alındı.
- **Firma bilgisi:** arka etiket ve freshbak.com (adres, telefon, e-posta, sosyal hesaplar).

Stokta olmayan ürünlerde fiyatın üstü çizilir ve "Tükendi" yazar. Sepete ekle düğmesinin yerinde
"Haber ver" düğmesi ve telefon numarası görünür. Ödeme adımı henüz bağlı değil.

> Önizleme Freshbak markasını ve görsellerini kullanıyor. Bu yüzden yalnızca firmayla özel olarak
> paylaşılmalı, herkese açık bir adreste tutulmamalı. `robots.txt` arama motorlarını kapatır.

## Anasayfa: tam ekran bölümler

Sayfa tekerlek, dokunma ya da klavyeyle bölüm bölüm ilerler (`js/fp.js`). Tek bir WebGL tuvalindeki
3D poşet bölümden bölüme taşınır (`js/home.js`).

| # | Bölüm | İçerik |
|---|---|---|
| 1 | Meyveni seç | Yeşil yapraklı duvar, altın çerçeveli krem daire ve beş kütük kaide (fotoğraf: `tools/.cache/src/hero-photo.png`). Beş poşet kütüklerin üstüne oturur. Karusel oklarla, kaydırmayla, ←/→ tuşlarıyla ya da yandaki poşete tıklayarak döner. Poşetin üzerine gelince fareyle döner. |
| 2 | Yakından | 11 ürün; her biri kendi renginde sahnede durur. Altında gramaj, paket kalorisi, fiyat ve sepete ekleme ya da "Tükendi" bilgisi var. |
| 3 | Paketi çevir | Arka etiket görünür: besin değerleri, içindekiler ve üretici. Ön, arka ve 360° düğmeleri var. |
| 4 | Freeze dry | Dondurulur, suyu alınır, çıtır kalır. Rozetteki sayı seçili ürünü izler: meyvelerde paket kalorisi, tozlarda 100 g'daki lif. |
| 5 | Her an yanında | Kahvaltı, içecek, yemek ve tarif panelleri. |
| 6 | Tüm ürünler | 19 ürünün kaydırılabilir şeridi. |
| 7 | Bülten | Bülten formu, iletişim ve alt bilgi. |

Üst menü şeffaftır: solda logo, ortada büyük beyaz bağlantılar, sağda sarı sosyal medya ikonları.
Açık renkli bölümlerde ve kaydırınca arkasına koyu yeşil bir geçiş gelir.

## Diğer sayfalar

| Dosya | İçerik |
|---|---|
| `magaza.html` | 3D ürün sergisi ve 19 ürün. Her poşet kendi renginde karo olarak görünür. Meyve, toz, sebze, çok satan ve yeni filtreleri, arama ve sıralama var. |
| `urun/<ürün>.html` | Her ürünün kendi sayfası: 3D poşet (ön, arka, 360°), arka etiketten besin değeri tablosu ve "Nasıl tüketilir?" bölümü. |
| `hakkimizda.html` | Hikayemiz: etiketteki "Farkımız lezzetimizde" metni ve freeze dry. |
| `iletisim.html` | Telefon, e-posta, Torbalı adresi, sosyal hesaplar ve iletişim formu. |

Sepet tarayıcıda tutulur (localStorage, `freshbak-cart-v1`).

## Poşet 3D modeli

`js/viewer3d.js` (`makePouch`) ön ve arka yüzü ürün görsellerinden alır. `tools/build.py` görselleri
saydamlığa göre kırpar, arka yüzü görüntüleyicinin okuduğu yöne aynalar ve alt körüğün rengini paketin
alt kenarından hesaplar.

## Üretim

```bash
python3 tools/build.py            # dokular, görseller, veri, sayfalar (kaynak: tools/.cache/src)
python3 tools/build.py --pages    # yalnızca HTML
node tools/render3d.js            # kartlardaki 3D kare şeritleri (img/p/<ürün>/spin.webp, still.webp)
python3 -m http.server 8765 &  node tools/poster.js   # kaide afişi: 3D yüklenene kadar / WebGL yokken
```
