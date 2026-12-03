# Yayına alma kontrol listesi — Bold Istanbul sitesi

Site şu an **demo modunda**: arama motorlarına kapalı ve altbilgide "bağımsız konsept demo" notu var. Müşteri onay verdikten sonra aşağıdakileri sırayla yapın.

## 1. Şirket bilgileri (zorunlu — yasal metinler bunlardan beslenir)
Dosya: `site/ext/tcl-ext.js` → en üstteki `LEGAL` bloğu (`const LEGAL = {`).

| Alan | Şu anki değer | Yapılacak |
|---|---|---|
| `entity` | boş | Şirketin **ticaret unvanı** (ör. "… Gıda Tic. Ltd. Şti."). Boşken "Turkish Coffee Lady" yazılır. |
| `address` | Altıntepe Mah. İstasyon Yolu Sok. No: 3/1, 34840 İstanbul | Müşteriyle teyit edin (mağazanın gizlilik politikasından alındı). |
| `email` | hello@turkishcoffeelady.com | Teyit edin. Mağaza politikalarında ayrıca turkishcoffeelady@gmail.com geçiyor; tek adres seçilmeli. |
| `phone` | +1 (202) 670-4360 | Teyit edin. |
| `updated` | 2 Aralık 2026 | Yayın tarihine çekin. |

## 2. Hukuki kontrol
- KVKK Aydınlatma Metni, Gizlilik, Çerez, Kullanım Koşulları ve Teslimat/İade sayfaları sitenin gerçek davranışına göre yazıldı (çerez yok, analiz/reklam takibi yok, form veri göndermiyor, fontlar ve videolar siteden yükleniyor). **Yayından önce bir hukukçuya okutun.**
- Şirket VERBİS kaydı gerekiyorsa tamamlanmalı.
- Türkiye'deki tüketicilere satış yapılacaksa **Mesafeli Satış Sözleşmesi** ve **Ön Bilgilendirme Formu** Shopify ödeme adımına eklenmeli (bu sitenin değil, Shopify mağazasının ayarı).
- Mağazanın kendi politika sayfaları (turkishcoffeelady.com/policies/…) yarım şablon: "[INSERT AGE]", "[DATE]" gibi yer tutucular ve "Our Site sells Personal Information" cümlesi var. Bizim Teslimat/İade sayfamız bu sayfalara bağlantı verdiği için Shopify'da düzeltilmeleri gerekir.

## 3. Demo modundan çıkış
- `site/index.html`: `<meta name="robots" content="noindex, nofollow" />` satırını silin. Açıklamadaki "Concept demo, not affiliated with the brand owner." cümlesini çıkarın.
- `site/_headers`: `X-Robots-Tag: noindex, nofollow` satırını silin.
- `site/robots.txt`: `Disallow: /` yerine `Allow: /` yazın.
- Altbilgideki "An independent concept demo… not affiliated with the brand owner" / "bağımsız konsept demo" cümlesi `site/assets/index-65-v6.js` içinde. Arayıp silin veya marka cümlesiyle değiştirin.
- `og:image` mutlak adres olmalı: `https://<alan-adı>/film/open/acilis-v8-poster.webp`.

## 4. Satış
- Tek kutu Bold Istanbul Shopify'da listelenince `const CAN1 = { vid: null, price: null };` satırına varyant numarasını ve fiyatı yazın. "Çok yakında" yazısı kendiliğinden "Sepete ekle"ye döner.
- Gerçek bir test siparişi verin: sepet → Shopify ödeme → onay e-postası.

## 5. Teknik
- Alan adı bağlanınca HTTPS'in açık olduğunu kontrol edin (Netlify otomatik verir).
- Yayından sonra telefonda (iOS Safari, Android Chrome) açılış videosunu, 3D ürünleri ve sepeti bir kez deneyin.
