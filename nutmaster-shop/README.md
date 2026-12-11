# Nutmaster: tam ekran 3D mağaza sitesi (tasarım önizlemesi)

Bu statik e-ticaret sitesi Nutmaster'a (DKC Grup Gıda, Fatsa / Ordu) sunulmak için hazırlandı.
Ürünlerin hepsi gerçek 3D kavanoz olarak çiziliyor. Kaynaklar şunlar:

- **Ürün fotoğrafları:** nutmaster.com.tr ve Migros ürün sayfaları.
- **Fiyatlar ve besin değerleri:** Migros satış sayfaları.
- **Oranlar:** ürün etiketleri (%15 fındık, %100 yerfıstığı vb.).
- **Firma bilgisi:** Nutmaster'ın kendi sitesi ve arka etiket.

Fiyatı doğrulanamayan ürünlerde fiyat yazılmaz. Bunlarda "Fiyat için arayın" ve telefon düğmesi görünür.
Ödeme adımı henüz bağlı değil.

> Önizleme Nutmaster markasını ve görsellerini kullanıyor. Bu yüzden yalnızca firmayla özel olarak
> paylaşılmalı, herkese açık bir adreste tutulmamalı. `robots.txt` arama motorlarını kapatır.

## Anasayfa: tam ekran bölümler

Sayfa tekerlek, dokunma ya da klavyeyle bölüm bölüm ilerler (`js/fp.js`). Tek bir WebGL tuvalindeki
3D kavanoz bölümden bölüme taşınır (`js/home.js`).

| # | Bölüm | İçerik |
|---|---|---|
| 1 | Lezzetini seç | Krem duvar, karamel kemer ve beş kaide; ortadaki kaide kırmızı. Sahne `tools/stage.js` ile 3D render edilir ve podyumla aynı kamerayı kullanır, bu yüzden kavanozlar kaidelere birebir oturur. Karusel oklarla, kaydırmayla, ←/→ tuşlarıyla ya da yandaki kavanoza tıklayarak döner. Altta ad, fiyat ve "Ürünü incele" düğmesi var. Kavanozun üzerine gelince fareyle döner. |
| 2 | Yakından | Yedi kavanoz var; her biri kendi etiket renginde sahnede durur. Altında etiketteki üç bilgi (oran, gramaj, besin değeri), fiyat ve sepete ekleme ya da arama düğmesi bulunur. |
| 3 | Kavanozu çevir | Arka etiket görünür: besin değerleri, üretici ve barkod. Ön, arka ve 360° düğmeleri var. |
| 4 | Fatsa'dan | 2012, üç girişimci ve üç yıllık AR-GE. Seçim, üretim ve sofra adımlarını anlatır. |
| 5 | Her öğünde | Kahvaltıda (700 g), sporda (25,4 g protein), okulda (52 g Sticks) ve tariflerde (%70 fındık) panelleri. |
| 6 | Tüm kavanozlar | 12 ürünün kaydırılabilir şeridi. |
| 7 | Bülten | Bülten formu, telefon ve alt bilgi. |

## Diğer sayfalar

| Dosya | İçerik |
|---|---|
| `magaza.html` | 3D ürün sergisi ve 12 ürün. Her kavanoz kendi renginde karo olarak görünür. Fındık, yerfıstığı, tahin ve atıştırmalık filtreleri, arama ve sıralama var. |
| `urun/<ürün>.html` | Her ürünün kendi sayfası: 3D kavanoz (ön, arka, 360°), etiketten öne çıkanlar ve Migros besin değeri tablosu. |
| `hakkimizda.html` | DKC Grup'un hikâyesi ve ürün grupları. |
| `iletisim.html` | Telefon, adres, Instagram ve iletişim formu. |

Sepet tarayıcıda tutulur (localStorage, `nutmaster-cart-v1`). Fiyatı olmayan ürün sepete eklenmez;
onun yerine telefon numarası gösterilir.

## Kavanoz 3D modeli

`tools/jar.py` ve `js/viewer3d.js` (`makeJar`) birlikte çalışır:

- **Gövde:** Fotoğraf neredeyse dik çekildiği için her satırdaki genişlik o yükseklikteki çapa eşittir. Kavanozun profili bu silüetten okunur ve torna yüzeyine dönüştürülür.
- **Ön yüz:** Ürün fotoğrafının kendisi.
- **Arka yüz:** Ön fotoğrafın aynası. Etiket bandına besin değeri tablosu (yalnızca doğrulanmış değerler), üretici, net miktar ve barkod çizilir. Kakaolu 700 g'da gerçek arka etiket fotoğrafı kullanılır.
- **Yanlar:** Ön ve arka dokular kavanozun yanlarında shader içinde yumuşakça karışır, dikiş görünmez.

## Üretim

```bash
python3 tools/build.py            # dokular, görseller, veri, sayfalar (kaynak: tools/.cache/src)
python3 tools/build.py --pages    # yalnızca HTML
node tools/stage.js               # kaide sahnesi (tools/.cache/src/hero-stage*.png) + kaide koordinatları
node tools/render3d.js            # kartlardaki 3D kare şeritleri (img/p/<ürün>/spin.webp, still.webp)
python3 -m http.server 8765 &  node tools/poster.js   # kaide afişi: 3D yüklenene kadar / WebGL yokken
```
