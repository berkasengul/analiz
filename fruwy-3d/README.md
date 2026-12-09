# Fruwy — 3D Anasayfa (v1)

fruwy.com için hazırlanan yeni nesil, 3D animasyonlu ve fare/scroll etkileşimli anasayfa.

## Nasıl açılır?
- `index.html` dosyasına çift tıklamanız yeterli. Kurulum ve sunucu gerekmez, internet olmadan da çalışır (yalnızca Google Fonts için internet gerekir; yoksa sistem fontu kullanılır).
- Yayına almak için klasörün tamamını hostinge yükleyin (Netlify, cPanel, WordPress tema klasörü vb.).

## Bölümler
1. **Hero:** Gerçek ürün görselinden üretilmiş 3D şişkin doypack paket. Fareyi oynatınca paket döner, sürükleyince elle çevrilir. Etrafında uçuşan freeze-dry meyve parçaları fareden kaçar.
2. **Ürün vitrini (scroll):** Aşağı kaydırdıkça paket 360° döner ve sırayla Mandalina → Çilek → İncir → Mango → Muz → Şeftali olur. Arka plan rengi, meyve parçaları ve metinler de ürünle birlikte değişir. Paketin arka yüzü de tasarlandı.
3. **Freeze Dry süreci:** Meyve parçaları kürede toplanır, buz partikülleri yağar, parçalar donar (−40°C), sonra vakumda buhar yükselir ve parçalar çözülerek "çıtır" hale gelir.
4. **Rakamlar:** %97 besin değeri, %98 su, 0 katkı, %100 bitkisel (sayaç animasyonu).
5. **Tüm ürünler:** 10 ürün, filtre (Meyve/Sebze), fareyle 3D eğilen kartlar.
6. **Kullanım alanları:** Scroll ile yatay kayan kartlar.
7. **Özellik bandı:** Scroll hızına göre hızlanan kayan yazılar.
8. **Hakkımızda, SSS, İletişim (CTA), Footer.**

Mobil uyumludur: dokunmatik cihazlarda paket kendi kendine yavaşça döner, menü hamburger olur.

## Teknik
- Three.js r158 (UMD), GSAP 3.12 + ScrollTrigger: hepsi `js/vendor` içinde, CDN'e bağımlı değil.
- `js/textures.js`: 3D'de kullanılan paket görselleri gömülü (data URI). Bu sayede dosya çift tıklanarak açıldığında da WebGL çalışır.
- `js/main.js`: tüm 3D sahne, scroll ve etkileşim kodu (Türkçe yorumlu).
- `css/style.css`: tasarım ve responsive kurallar.
- `onizleme/`: masaüstü ve mobil ekran görüntüleri.

## Yeni ürün eklemek
`js/main.js` içindeki `PRODUCTS` (3D vitrin) ve `GRID` (ürün kartları) dizilerine ekleyin. 3D paket için şeffaf arka planlı PNG paket görseli gerekir; `textures.js` içine data URI olarak eklenir.

## Sonraki adımlar
- Ürün detay, Hakkımızda, SSS, İletişim, Blog alt sayfaları
- İngilizce (EN) sürüm
- WordPress/WooCommerce'e entegrasyon
