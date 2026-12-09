# Fruwy — Anasayfa + Mağaza v5 (satışa odaklı, renkli, kaydırmayla değişen ürünler)

fruwy.com için yeniden tasarlanan anasayfa ve mağaza sayfası. v5'te site satın almaya odaklandı. Her bölümde bir ürün tanıtılıyor. Kaydırdıkça 3D paket bir alt satıra inip dönüyor ve sıradaki ürüne dönüşüyor. Sepet, hızlı bakış ve paket setleri eklendi.

## Nasıl açılır?
`index.html` (anasayfa) veya `urunler.html` (mağaza) dosyasına çift tıklayın. Kurulum gerekmez. İnternet yoksa da çalışır; o durumda Google Fonts yerine sistem yazı tipi kullanılır. Yayına almak için klasörün tamamını hostinge yükleyin.

## Ne değişti (v5)
- **Hero'da ürünler yan yana:**
  - 5 paket yan yana duruyor: mango, çilek, mandalina (önde ve büyük), muz, ejder meyvesi.
  - Bir pakete gelince adı ve fiyatı çıkıyor; tıklayınca o ürünün bölümüne iniyor.
- **Kaydırınca öndeki ürün aşağı iner:** Ortadaki mandalina paketi kaydırmayla bir alt satıra iniyor. Her yeni bölüme geçerken bir tam tur dönüyor ve yan döndüğü anda sıradaki ürüne dönüşüyor: Mandalina → Çilek → Mango → Muz → Ejder Meyvesi → Sebze Mix. Etrafındaki 3D meyve parçaları da değişiyor.
- **Her ürünün kendi canlı rengi:**
  - Arka plan her üründe paketin karşıt rengine akıyor: turkuaz mandalinada turuncu, kırmızı çilekte nane yeşili, sarı mangoda mavi, mor muzda limon sarısı…
  - Bu sayede paket zeminden ayrışıyor. Paketin arkasında beyaz bir hale ve kesik çizgili bir çember var.
  - Zeminde hareketli dalga, yıldız ve halka desenleri var.
- **Satın alma her yerde:**
  - Her ürün bölümünde fiyat, adet seçici ve "Sepete ekle" düğmesi var.
  - Eklenen paket sepete uçuyor ve sepet ikonu zıplıyor. Altta "sepete eklendi" bildirimi çıkıyor.
- **Sepet:**
  - Sağdan açılıyor. Adet artırma/azaltma, kaldırma ve ara toplam var.
  - "Ücretsiz kargoya ₺… kaldı" çubuğu gösteriliyor. Sınır şimdilik 500 ₺.
  - Sepet tarayıcıda saklanıyor; sayfa yenilenince kaybolmuyor.
- **Hızlı bakış (3D):** Her üründe "Hızlı bak · 360° çevir" bağlantısı var. Açılan pencerede paket sürüklenerek çevrilebiliyor; açıklama, içerik, fiyat ve sepete ekleme de orada.
- **Ürünler kısmı:** Anasayfada 16 ürünlük renkli kart ızgarası var; Tümü / Meyve / Sebze sekmeleriyle süzülüyor. Kartlarda "Çok satan" ve "Yeni" etiketleri, tek tıkla sepete ekleme ve hızlı bakış var.
- **Avantajlı paketler:**
  - 3 set: Tanışma Seti (5 paket), Tropik Kutu (4 paket), Aile Kutusu (10 paket).
  - Her sette indirim yüzdesi ve üstü çizili eski fiyat görünüyor.
- **Mağaza sayfası (`urunler.html`):**
  - Tüm ürünler, filtre sekmeleri ve sıralama: önerilen, fiyat artan/azalan, A–Z.
  - Paket setleri de bu sayfada.
  - `urunler.html?urun=mango` gibi bir bağlantı, o ürünün hızlı bakışını doğrudan açıyor.
- **Mobil:**
  - Paket metnin üstünde duruyor. Yuvası ekrandan çıkana kadar onunla gidiyor, sonra hızla aşağı inip dönüyor; böylece okunan metnin üstüne binmiyor.
  - Kartlarda tam genişlikte "Sepete ekle" düğmesi var.

## Sayfa düzeni (anasayfa)
1. **Duyuru bandı ve menü:** Menüde Mağaza, Paketler, Hakkımızda, Blog, İletişim ve sepet var. Menü aşağı kaydırınca gizleniyor, yukarı kaydırınca geri geliyor. Sepete ekleme yapılınca hemen görünür oluyor.
2. **Hero:** Yan yana 5 paket ve "Meyvenin en çıtır hali." başlığı. Altında 4 avantaj: %100 doğal, şeker ilavesiz, freeze dry, hızlı kargo.
3. **Ürün hikâyeleri:** 6 ürün, her biri kendi renginde tam ekran bir bölüm. Bölümde dev ürün adı, açıklama, özellikler, fiyat ve sepete ekleme var.
4. **Tüm ürünler:** 16 kart.
5. **Avantajlı paketler.**
6. **Neden Fruwy:** Rakamlar ve 8 adımlı freeze-dry süreci.
7. **İletişim, kayan bant ve footer.**

## Dosyalar
- `js/products.js`:
  - Ürün verileri: isim, açıklama, gramaj, paket rengi.
  - v5'te eklenen alanlar:
    - `price`: fiyat.
    - `pal`: zemin renkleri.
    - `tag`: kısa slogan.
    - `FRUWY_BUNDLES`: paket setleri.
  - Fiyatlar ve setler bu dosyadan değiştirilir.
- `js/shop.js`:
  - Sepet, hızlı bakış, ürün kartları, paket setleri, menü ve mağaza sayfası.
  - Renk temaları (`PALS`) ve ücretsiz kargo sınırı (`FREE_SHIP`) burada.
- `js/main.js`: anasayfanın 3D sahnesi, kaydırmayla inen/dönen paket, akan renk teması.
- `js/pouch3d.js`: 3D paket, stüdyo ışığı ve meyve parçaları.
- `css/style.css`: tasarım.
- `index.html`: anasayfa.
- `urunler.html`: mağaza sayfası.
- `js/tex/`, `js/tex-sm/`: 3D paket dokuları.
- `assets/img/`: küçük resimler, galeri, logolar.
- `onizleme/`: ekran görüntüleri.

## Önemli notlar
- **Fiyatlar örnektir.** fruwy.com'da ürünler ₺0,00 görünüyor; gerçek fiyat yok. Kullanılan fiyatlar şunlar:
  - 15 g paket: 89,90 ₺.
  - 20 g paket: 99,90 ₺.
  - 30 g paket: 129,90 ₺.
  - Set fiyatları ve 500 ₺ ücretsiz kargo sınırı da örnek.
  - Hepsi `js/products.js` ve `js/shop.js` içinden tek yerden değişiyor.
- **Ödeme bağlı değil.** "Siparişi tamamla" şimdilik yalnızca bir bilgi notu gösteriyor. Yayında sepet WooCommerce'e (veya kullanılacak ödeme altyapısına) bağlanmalı. Sepet verisi `localStorage` içindeki `fruwy-cart` anahtarında `{id, qty}` listesi olarak duruyor.
- "Çok satan" ve "Yeni" etiketleri örnek olarak konuldu; gerçek satış verisine göre ayarlanmalı.
- Sitedeki e-posta `fruwy@info.com` olarak yazıyor; doğrusu büyük ihtimalle `info@fruwy.com`. Teyit edilmeli.
- Sosyal medya bağlantıları şimdilik yer tutucu.
- Bazı paketler sitedeki fotoğraflardan dekupe edildi. Firmadan şeffaf arka planlı orijinal paket dosyaları alınırsa daha net olur.
