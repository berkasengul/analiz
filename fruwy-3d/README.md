# Fruwy — Anasayfa v3 (renkli paneller + 3D podyum + 3D ürün vitrini)

fruwy.com'un mevcut sayfa düzeni korunarak yeniden tasarlanan anasayfa. v3'te hero tek ekrana sığacak şekilde yeniden kuruldu. Sayfanın tamamı da daha canlı ve renkli bir görünüme kavuştu: renkli yuvarlak paneller, ürüne özel temalar, 3D "şeker" butonlar, cam efektli menü ve dalgalı footer.

## Nasıl açılır?
`index.html` dosyasına çift tıklayın. Kurulum gerekmez, internetsiz de çalışır (Google Fonts yoksa sistem yazı tipi kullanılır). Yayına almak için klasörün tamamını hostinge yükleyin.

## Sayfa düzeni (orijinal sitedeki sırayla)
1. **Hero (tek ekran, taşma yok):** "Fruwy ile Sağlıklı Atıştırmalıklar" başlığı. Altında **3D podyum karuseli** var: öndeki paket podyumda duruyor, diğerleri yanlarda sıralanıyor. Kamera paketleri her ekran boyutuna sığdırıyor.
   - Her 4 saniyede bir sıradaki ürün öne geliyor. Fare sahnenin üzerindeyken dönüş duruyor.
   - Sürükleyerek veya ← → butonlarıyla çevrilebiliyor. Yandaki pakete tıklayınca o paket öne geliyor; öndeki pakete tıklayınca ürün vitrinde açılıyor.
   - Öndeki ürün **hero'nun arka planını, podyumun rengini, arkadaki büyük yazıyı ve uçuşan meyve parçalarını** kendi rengine göre değiştiriyor.
2. **Freeze Dry Üretim Süreci:** Fruwy'nin kendi infografiği ve 8 adımın metni.
3. **Ürünlerimizi Keşfedin (3D vitrin):**
   - Tüm Ürünler / Meyve / Sebze sekmeleri ve 16 ürünün küçük resimleri
   - Gerçek ürün görselinden 3D paket: stüdyo ışığı, parlak yansıma, zip ve yan dikiş detayları
   - Paket sürüklenerek 360° çevrilebiliyor; "Arkasını Gör" ile paketin arka yüzü görünüyor
   - Ürün değişince paket döner, **ürüne özel arka plan** yumuşakça geçer, etrafındaki birkaç freeze-dry meyve parçası da değişir
   - Net ağırlık rozeti (paket üzerinde yazan gramaj), içerik, ambalaj, özellikler, ürün sayfası bağlantısı
4. **Galeri:** fruwy.com'daki 9 ürün fotoğrafı ve "Devamını Gör" butonu.
5. **Doğallığı keşfetmeye hazır mısınız?:** turuncu-pembe gradyan panel, havada süzülen paketler, iletişim butonları, renkli kayan özellik bandı.
6. **Footer:** dalgalı mor footer, sosyal medya ikonları, popüler ürün bağlantıları (tıklayınca vitrinde açılır), büyük "fruwy" yazısı.

## Tasarım dili (v3)
- Her bölüm kendi renginde, köşeleri yuvarlatılmış bir panel (lila-pembe üretim, nane-krem galeri, turuncu-pembe iletişim).
- Arka planda yavaşça hareket eden renkli ışık lekeleri, ürün temalarında nokta deseni ve dalga çizgileri.
- 3D "şeker" butonlar (alt gölge, üzerine gelince parlama, basınca çökme), sticker etiketler, el yazısı vurgular.
- Cam efektli menü: aşağı kaydırınca gizleniyor, yukarı kaydırınca geri geliyor. Bulunulan bölüm menüde işaretleniyor.
- Galeri kartları fareyle hafifçe 3D eğiliyor.

## Ürünler (16)
Mandalina 15 g · Çilek 15 g · Şeftali 20 g · İncir 30 g · Mango 20 g · Muz 30 g · Ahududu · Böğürtlen · Elma · Kayısı · Portakal · Ananas · Ejder Meyvesi · Cennet Hurması · Muz & Çilek · Sebze Mix (son 10'u 20 g).
Açıklamalar fruwy.com ürün sayfalarından alındı. Gramajlar paket görsellerinden okundu.

## Dosyalar
- `js/products.js`: ürün verileri (isim, açıklama, gramaj, ürüne özel arka plan renkleri). Yeni ürün buradan eklenir.
- `js/pouch3d.js`: 3D paket, stüdyo ışığı ve meyve parçaları.
- `js/main.js`: sayfa, hero podyum karuseli ve vitrin etkileşimleri.
- `js/tex/`, `js/tex-sm/`: 3D paket dokuları (büyük/küçük). İlgili ürün seçilince yükleniyor.
- `assets/img/`: küçük resimler, galeri, üretim infografiği, logolar.
- `onizleme/`: ekran görüntüleri.

## Notlar
- Ahududu, böğürtlen, elma, sebze mix, kayısı, portakal, ananas, ejder meyvesi, cennet hurması ve muz-çilek paketleri sitedeki fotoğraflardan dekupe edildi. Firmadan şeffaf arka planlı (PNG) orijinal paket dosyaları alınırsa daha da net olur.
- Paketlerin gerçek ölçüleri (cm) bilinmiyor; gelirse vitrine eklenebilir.
- İletişim e-postası sitede `fruwy@info.com` yazıyor; doğrusu büyük ihtimalle `info@fruwy.com`. Teyit edilip düzeltilmeli.
- Sosyal medya bağlantıları şimdilik yer tutucu; firmanın hesap adresleri gelince eklenecek.
