# Fruwy — Anasayfa v4 (tek parça 3D sahne)

fruwy.com'un sayfa sırası korunarak yeniden tasarlanan anasayfa. v4'te sayfa "kutu kutu" yapıdan çıkarıldı. Ayrı paneller, beyaz kartlar ve etiketler yok; arka plan ile içerik tek bir sahne gibi çalışıyor.

## Nasıl açılır?
`index.html` dosyasına çift tıklayın. Kurulum gerekmez. İnternet yoksa da çalışır; o durumda Google Fonts yerine sistem yazı tipi kullanılır. Yayına almak için klasörün tamamını hostinge yükleyin.

## Tasarım fikri
- **Tek arka plan:** Sayfanın tamamı tek bir renk alanı. Seçili ürünün rengini alıyor; ürün değişince bütün sayfa yumuşakça o renge geçiyor (mandalinada turkuaz, çilekte pembe, muzda lila…). Footer da aynı zeminde.
- **Sayfada dolaşan tek 3D paket:** Paket sayfanın arkasındaki sabit 3D sahnede duruyor. Kaydırdıkça bölümler arasında süzülerek yer değiştiriyor: hero'da ortada büyük, "Neden Fruwy"da solda, üretimde sağda, ürünlerde vitrinde. Galeride ekrandan çıkıyor, iletişimde geri geliyor. Etrafında, derinlikte uçuşan o ürünün freeze-dry parçaları var.
- **Editoryal tipografi:** Bricolage Grotesque başlıklar ve Instrument Serif italik vurgular. Bilgiler kart yerine ince çizgilerle ayrılıyor. Butonlar sade, koyu kapsül.

## Sayfa düzeni
1. **Hero:**
   - Ortada büyük 3D paket, arkasında dev ürün adı ("mandarin", "strawberry"…).
   - Solda başlık ve butonlar, sağda ürün sırası (01 / 16) ve ← → okları.
   - 6,5 saniyede bir sıradaki ürüne geçiyor; fare paketin üzerindeyken geçiş duruyor.
   - Paket sürüklenerek çevrilebiliyor; tıklayınca ürünler bölümüne iniyor.
2. **Neden Fruwy:** "Meyvenin kendisi. Sadece suyu yok." ve %97, %98, 0, 16 rakamları.
3. **Freeze Dry üretim süreci:** 8 adım, numaralı ve çizgilerle ayrılmış.
4. **Ürünlerimizi keşfedin:**
   - Tümü / Meyve / Sebze sekmeleri ve 16 ürünlük paket şeridi.
   - Seçili ürünün adı, açıklaması, gramajı, içeriği ve ürün sayfası bağlantısı.
   - Paket sürüklenerek 360° çevrilebiliyor. "Arkasını gör" ile arka yüzü görünüyor; ürün değişince paket dönerek yenisine geçiyor.
5. **Galeri:** Sayfayı aşağı kaydırdıkça fotoğraflar yatay akıyor; mobilde parmakla kaydırılıyor. Bir fotoğrafa tıklayınca o ürün vitrinde açılıyor.
6. **İletişim:** "Doğallığı keşfetmeye hazır mısınız?" ve e-posta butonu.
7. **Kayan bant ve footer:** Aynı zeminde, büyük "fruwy" yazısıyla.

## Ürünler (16)
Mandalina 15 g · Çilek 15 g · Şeftali 20 g · İncir 30 g · Mango 20 g · Muz 30 g · Ahududu · Böğürtlen · Elma · Kayısı · Portakal · Ananas · Ejder Meyvesi · Cennet Hurması · Muz & Çilek · Sebze Mix (son 10'u 20 g).
Açıklamalar fruwy.com ürün sayfalarından alındı. Gramajlar paket görsellerinden okundu.

## Dosyalar
- `js/products.js`: ürün verileri (isim, açıklama, gramaj, renk). Yeni ürün buradan eklenir.
- `js/pouch3d.js`: 3D paket, stüdyo ışığı ve meyve parçaları.
- `js/main.js`: tek 3D sahne, paketin bölümler arasındaki hareketi, renk teması ve etkileşimler.
- `css/style.css`: tasarım. Paketin her bölümde nerede ve ne büyüklükte duracağı `.slot--*` kurallarıyla ayarlanır.
- `js/tex/`, `js/tex-sm/`: 3D paket dokuları. İlgili ürün seçilince yükleniyor.
- `assets/img/`: küçük resimler, galeri, logolar.
- `onizleme/`: ekran görüntüleri.

## Notlar
- Sitedeki e-posta `fruwy@info.com` olarak yazıyor; doğrusu büyük ihtimalle `info@fruwy.com`. Teyit edilmeli.
- Sosyal medya bağlantıları şimdilik yer tutucu.
- Bazı paketler sitedeki fotoğraflardan dekupe edildi. Firmadan şeffaf arka planlı orijinal paket dosyaları alınırsa daha net olur.
- Paketlerin gerçek ölçüleri (cm) bilinmiyor; gelirse vitrine eklenebilir.
- Üretim infografiği (`assets/img/freeze-dry-production.webp`) yeni tasarımda anasayfada kullanılmıyor. Hakkımızda sayfasında kullanılabilir.
