# Fruwy — v6: sade kurumsal anasayfa + 3D ürünler sayfası

fruwy.com için yeniden tasarlanan site: anasayfa (`index.html`) ve ürünler sayfası (`urunler.html`).
v6'da anasayfadaki kaydırmaya bağlı animasyonlar kaldırıldı. Sayfa kurumsal bir düzene geçti; 3D ve ürün geçişleri ürünler sayfasında toplandı.

## Nasıl açılır?
`index.html` veya `urunler.html` dosyasına çift tıklayın. Kurulum gerekmez. İnternet yoksa da çalışır; o durumda Google Fonts yerine sistem yazı tipi kullanılır. Yayına almak için klasörün tamamını hostinge yükleyin.

## Anasayfa (sade, kurumsal)
- **3D yalnızca hero'da var:**
  - 5 paket yan yana duruyor: mango, çilek, mandalina, muz, ejder meyvesi. Hafifçe süzülüyorlar ve fareyle birlikte hafifçe dönüyorlar.
  - Ortadaki paket sürüklenerek çevrilebiliyor.
  - Bir pakete tıklayınca ürünler sayfasında o ürün açılıyor.
  - Sayfa kaydırması 3D'yi hareket ettirmiyor.
- Diğer bölümlerde tek efekt, ekrana girerken hafifçe belirmek.
- **Bölümler:**
  1. Hero.
  2. Avantaj şeridi.
  3. **Ürünlerimiz:** Meyve, sebze ve paket set kısayolları; öne çıkan 8 ürün.
  4. **Hakkımızda:** Fotoğraflar, metin ve rakamlar (%97, %98, 0, 16).
  5. **Üretim süreci:** 8 adım kartı.
  6. **Avantajlı paketler.**
  7. **Galeri:** Fotoğrafa tıklayınca o ürün açılıyor.
  8. İletişim (toptan, ihracat, iş birliği), kayan bant ve footer.

## Ürünler sayfası (3D vitrin)
- **Vitrin:**
  - Seçili ürün büyük 3D paket olarak duruyor. Etrafında o ürünün meyve parçaları uçuşuyor, arkasında dev İngilizce adı yazıyor.
  - Sol tarafta ürünün açıklaması, özellikleri, fiyatı, adet seçimi ve "Sepete ekle" var.
- **Ürün değişince:**
  - Paket bir tur dönüyor ve yan döndüğü anda yeni ürüne dönüşüyor.
  - Sayfanın zemin rengi o ürünün rengine geçiyor.
  - Meyve parçaları değişiyor, yazılar kayarak yenileniyor.
- **Ürün seçme yolları:**
  - Alttaki 16 ürünlük şerit (Tümü / Meyve / Sebze).
  - ← → okları ve klavye okları.
  - Mobilde paketi yana kaydırmak.
- **Arkasını gör:** Paketin arka yüzü gösteriliyor (içindekiler ve rozetler). Paket fareyle sürüklenerek de çevrilebiliyor.
- **Bağlantılar:** `urunler.html?urun=mango` gibi bir bağlantı o ürünü doğrudan açıyor; seçili ürün adres çubuğuna yazılıyor.
- **Tüm ürünler:**
  - Filtre (Tümü / Meyve / Sebze) ve sıralama (önerilen, fiyat, A–Z) var.
  - Karta tıklayınca sayfa yukarı çıkıyor ve ürün vitrinde dönerek açılıyor.
- Altta avantajlı paketler var.

## Sepet
- Her sayfada sağ üstte sepet var. Sepete eklenen paket sepete uçuyor ve altta bildirim çıkıyor.
- Sepet çekmecesinde adet değiştirme, kaldırma, ara toplam ve ücretsiz kargo çubuğu var.
- Sepet tarayıcıda saklanıyor (`localStorage`, `fruwy-cart`).

## Dosyalar
- `index.html`: anasayfa.
- `urunler.html`: ürünler sayfası.
- `js/home.js`: anasayfa (hero 3D, öne çıkan ürünler, galeri).
- `js/urunler.js`: ürünler sayfası (vitrin, ürün şeridi, renk geçişi, filtre ve sıralama).
- `js/stage.js`: ortak 3D sahne bileşeni (paketler, hale, meyve parçaları, sürükleme, dönerek ürün değiştirme).
- `js/shop.js`: sepet, ürün kartları, paket setleri, menü, renk paletleri.
- `js/products.js`: ürün verileri (isim, açıklama, gramaj, fiyat, renkler, slogan) ve paket setleri.
- `js/pouch3d.js`: 3D paket modeli, stüdyo ışığı, meyve parçaları.
- `css/style.css`: tasarım.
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
