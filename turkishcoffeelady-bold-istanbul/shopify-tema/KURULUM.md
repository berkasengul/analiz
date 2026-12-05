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
2. *Content → Files → Upload files* ile 4 videoyu yükleyin:
   - `acilis-v8-1920.mp4`: açılış filmi (bilgisayar)
   - `acilis-m9.mp4`: açılış filmi (telefon)
   - `bir-fincan-cesaret.mp4`: belgesel "Bir Fincan Cesaret"
   - `loop.mp4`: film bölümünün arka plan döngüsü
3. Shopify'ın videoları işlemesini bekleyin (birkaç dakika sürebilir).

## 3. Tema ayarları
Yeni temada **… → Customize → Theme settings (dişli simgesi)**:
- **Videos**: her başlığın altındaki "Video" kutusundan ilgili videoyu seçin.
- **Products → Bold Istanbul · single can**: tek kutu ürünü mağazada listelenince seçin.
  Seçilene kadar sitede "Çok yakında" yazar. Seçildiği anda fiyatıyla birlikte "Sepete ekle" olur.
- **Search engines**: ana sayfanın Google açıklaması.
- **Save**.

Diğer bütün ürünlerin fiyatları mağazadan canlı okunur. Shopify'da bir fiyat değişince sitede de değişir.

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

## Nasıl çalışıyor
- Ana sayfa sitenin tamamıdır. Sayfalar `#/magaza`, `#/urun`, `#/p/...` gibi site içi adreslerle açılır.
- Shopify'ın kendi adresleri (`/products/...`, `/collections/...`, `/pages/contact`) sitedeki karşılığına yönlenir.
- Sepet, ödemeyi Shopify'ın kendi sepet bağlantısıyla (`/cart/varyant:adet`) başlatır.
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
