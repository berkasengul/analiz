# Bold Istanbul: Shopify teması kurulumu

İki paket var:

| Dosya | Ne işe yarar | Boyut |
|---|---|---|
| `bold-istanbul-shopify-tema.zip` | Temanın kendisi. Shopify'a "tema" olarak yüklenir. | ~14 MB (sınır 50 MB) |
| `bold-istanbul-videolar.zip` | 4 video. Shopify tema dosyalarında video kabul etmediği için ayrı yüklenir. | ~100 MB |

Tasarım, 3D ürünler, açılış animasyonu ve bütün sayfalar mevcut siteyle birebir aynıdır. Videolar
dışındaki her şey (görseller, yazı tipleri, kodlar) temanın içindedir.

## 0. Başlamadan önce
- Gerekli erişim: Shopify personel hesabı. İzinler: **Online Store → Themes**, **Products**, **Content → Files**.
- Mevcut temanın yedeğini alın: *Online Store → Themes →* mevcut temada **… → Download theme file**.

## 1. Temayı yükleyin (yayınlamadan)
1. *Online Store → Themes → Add theme → Upload zip file*.
2. `bold-istanbul-shopify-tema.zip` dosyasını seçin. Tema "Theme library" bölümüne eklenir.
3. **Publish'e basmayın.** Müşterinin mevcut sitesi değişmeden açık kalır.

## 2. Videoları yükleyin
1. `bold-istanbul-videolar.zip` dosyasını bilgisayarda açın.
2. *Content → Files → Upload files* ile 3 videoyu yükleyin:
   - `acilis-v8-1920.mp4`: açılış filmi (bilgisayar)
   - `acilis-m9.mp4`: açılış filmi (telefon)
   - `loop.mp4`: film bölümünün arka plan döngüsü
3. Shopify'ın videoları işlemesini bekleyin (birkaç dakika sürebilir).
4. Belgesel "Bir Fincan Cesaret" 36 dakika; Shopify en fazla 10 dakikalık video kabul ediyor. Bu yüzden
   belgesel YouTube'dan oynar: tema ayarlarında **Documentary → "Or a YouTube link"** kutusunda bağlantısı
   hazır gelir. Bölüm kartlarına tıklanınca YouTube videosu o dakikadan başlar. Ana sayfadaki kısa film
   ("How did Turkish coffee change the World 500 years ago?") da YouTube'dan gelir: sayfada sessiz oynar,
   tıklanınca tam ekran açılır ve sesi gelir. Bağlantısı **Home page short film** kutusundadır; kutu
   boşaltılırsa o bölüm gizlenir. İkisi de youtube-nocookie.com üzerinden oynar.

## 3. Tema ayarları
Yeni temada **… → Customize → Theme settings (dişli simgesi)**:
- **Videos**: her başlığın altındaki "Video" kutusundan ilgili videoyu seçin.
- **Products → Bold Istanbul · single can**: tek kutu ürünü mağazada listelenince seçin.
  Seçilene kadar sitede "Çok yakında" yazar. Seçildiği anda fiyatıyla birlikte "Sepete ekle" olur.
- **Search engines**: ana sayfanın Google açıklaması.
- **Save**.

Diğer bütün ürünlerin fiyatları ve stokları mağazadan canlı okunur. Shopify'da bir fiyat değişince sitede de
değişir; bir ürün silinince ya da stoğu bitince sitede satılmaz (ödeme sayfasında hata çıkmaz).

## 4. Önizlemede test edin
Tema kütüphanesinde **… → Preview**. Telefonda ve bilgisayarda kontrol edin:
- [ ] Açılış filmi sayfa kaydırıldıkça akıcı ilerliyor mu?
- [ ] Belgesel oynuyor mu?
- [ ] 3D ürünler ve kaideler görünüyor mu?
- [ ] Bir ürün sepete eklenip **Güvenli ödeme** ile Shopify ödeme sayfasına geçiliyor mu?
- [ ] `/products/...` gibi eski ürün adresleri sitedeki doğru ürün sayfasına gidiyor mu?
- [ ] Altbilgideki sözleşme sayfaları açılıyor mu?

Açılış filmi kaydırmada takılırsa Shopify videoyu yeniden kodlamış olabilir. O zaman videoyu başka
bir yerde barındırıp **Videos → "Or a direct .mp4 link"** kutusuna doğrudan bağlantısını yazmak yeterli.

## 5. Yayına alın
**Publish**. Alan adına ve DNS'e dokunmaya gerek yok; site zaten turkishcoffeelady.com üzerinde açılır.
Geri dönmek gerekirse eski temada **Publish** demek yeterli; tek tıkla eski haline döner.

## 6. Siteye yeni ürün eklemek
Mağazadaki her ürün sitede çıkmaz (kafe menüsü, baklava, latte vb. sitede görünmemeli). Bir ürünün sitede
görünmesi için Shopify'da ürünü açın ve **Tags** kutusuna `site` yazın. Kaydedince ürün:
- uygun bölümde (Buzlu kahve, Türk kahvesi, Kitap, Çarşı, Hasan Kale) ve **Tüm ürünler** sayfasında listelenir,
- kendi ürün sayfasını alır (fotoğraf, başlık, açıklama, fiyat, varyantlar, sepete ekle),
- stok bitince "Tükendi" olur; Shopify'dan silinirse siteden de kalkar.

Bölüm, ürünün türüne, koleksiyonuna ve etiketlerine bakılarak seçilir (örn. "coffee" → Türk kahvesi).
Kesin olsun isterseniz aşağıdaki `tcl_group` alanını doldurun.

### 3D göstermek (kutu, paket, tablo)
Önce bir kez alanları tanımlayın: *Settings → Custom data → Products → Add definition*.
Hepsinin "Namespace and key" değeri `custom.` ile başlar:

| Ad | Namespace and key | Tür | Ne yazılır |
|---|---|---|---|
| 3D şekil | `custom.tcl_shape` | Single line text | `kutu`, `paket` veya `tablo` |
| 3D etiket | `custom.tcl_label` | File (yalnızca görsel) | Etiket / ön yüz görseli |
| 3D arka yüz | `custom.tcl_label_back` | File (yalnızca görsel) | Paketin arka yüzü (isteğe bağlı) |
| Bölüm | `custom.tcl_group` | Single line text | `buzlu`, `kahve`, `kitap`, `carsi` veya `sanat` (isteğe bağlı) |
| Alt başlık | `custom.tcl_subtitle` | Single line text | Örn. "Naneli · 250 ml" (isteğe bağlı) |
| Renk | `custom.tcl_color` | Color | Ürün sayfasının arka plan rengi (isteğe bağlı) |

Şekil ve etiket doldurulan ürün `site` etiketi olmasa da sitede çıkar.

Görseller:
- **Kutu:** kutunun etrafına sarılan etiketin düz, tek parça hali. Oran yaklaşık **1,14 : 1** (örn. 2280 × 2000 px).
  Ön yüz tasarımı görselin tam ortasında olmalı; sol ve sağ kenarlar kutunun arkasında birleşir.
- **Paket:** önden ve arkadan dümdüz çekilmiş fotoğraf, paketin kenarlarına tam oturacak şekilde kırpılmış
  (görselin tamamı paketin yüzüne kaplanır, kenarda boşluk kalmasın).
- **Tablo:** eserin kendisi, çerçevesiz. En-boy oranı görselden alınır.

Şekli olmayan ürünler sitede, ürünün Shopify'daki ana fotoğrafıyla (2D) gösterilir.

## Nasıl çalışıyor
- Ana sayfa sitenin tamamıdır. Sayfalar `#/magaza`, `#/urun`, `#/p/...` gibi site içi adreslerle açılır.
- Shopify'ın kendi adresleri (`/products/...`, `/collections/...`, `/pages/contact`) sitedeki karşılığına yönlenir.
  Sitede olmayan ürünlerin (kafe menüsü vb.) `/products/...` sayfası sade düzende açılır.
- Sepet, ödemeyi Shopify'ın kendi sepet bağlantısıyla (`/cart/varyant:adet`) başlatır.
- Tema, Turkish Coffee Lady ürünlerini tanımayan bir mağazaya (örn. ayrı bir test mağazası) yüklenirse hiçbir ürünü
  gizlemez; bütün ürünler ve sayfalar görünür, ödeme turkishcoffeelady.com'a gider. Mağazadan silinen ürünü siteden
  kaldırma kontrolü yalnızca gerçek mağazada çalışır. Bir bölümün bütün ürünleri silinirse bölümde "şu an ürün yok" yazar.
- Sözleşmeler, sepet sayfası, arama ve müşteri hesabı sitenin yazı tipi ve renkleriyle sade bir düzende açılır.
- Eski temaya kurulmuş uygulamalar (yorum, açılır pencere vb.) bu temada kendiliğinden görünmez.
  Gerekirse *Customize → App embeds* bölümünden açılabilir.

## Teknik not (geliştirici için)
Tema, `site/` klasöründeki siteden üretilir:
```
npm install
npm run build    # out/ klasörüne temayı üretir
npm run check    # Shopify Theme Check
npm run mock     # localhost:8830'da Shopify benzetimi
```
Shopify tema dosyaları tek klasörlüdür (`assets/`). Bu yüzden derleyici her dosyayı `klasor__alt__dosya.uzanti`
adıyla düzleştirir ve JS/CSS içindeki bütün yolları buna göre yeniden yazar. Videolar `window.__TV` üzerinden
tema ayarlarından gelir.
