# Drynex — tam ekran 3D mağaza sitesi (tasarım önizlemesi)

Drynex’e (drynex.com.tr) sunulmak üzere hazırlanmış statik e-ticaret sitesi. Ürün adları, fiyatlar,
paket ve yaşam fotoğrafları Drynex’in mevcut ikas mağazasından alındı. Ödeme adımı henüz bağlı değil.

> Drynex markasını ve görsellerini kullandığı için bu önizleme yalnızca Drynex ile özel olarak
> paylaşılmalı; herkese açık bir adreste tutulmamalıdır (`robots.txt` arama motorlarını kapatır).

## Anasayfa: tam ekran bölümler

Tekerlek, dokunma ya da klavye ile bölüm bölüm ilerler (`js/fp.js`). Arka planlar ve içerik iki ayrı
şeritte kayar; aradaki tek WebGL tuvalinde poşet bölümden bölüme yolculuk eder (`js/home.js`).

| # | Bölüm | İçerik |
|---|---|---|
| 1 | Meyveni seç | Mavi stüdyoda 5 kaide (`img/site/hero-stage.webp`, geniş/kısa ekranlar için kenarlardan genişletilmiş hâli `hero-stage-x.webp`); her kaidenin üstüne tam oturan gerçek 3D poşet. Oklar, kaydırma, ←/→ ya da yan poşete tıklama ile karusel döner: poşetler kaideden kaideye zıplayarak geçer, seçilen meyve altın kaideye gelir. Altta ad + fiyat ve “Ürünü incele”. Üzerine gelince paket fareyle döner, kaidede dönen yörünge ve “3D” ipucu çıkar; ilk açılışta ortadaki paket bir tur döner |
| 2 | Yakından | Seçilen meyvenin renginde sahne (hero’daki seçimle eşleşir); poşet dönerek değişir, sürükleyerek çevrilir, sepete eklenir |
| 3 | Paketi çevir | Aynı poşet sola geçer ve arka yüzünü gösterir; ön / arka / 360° düğmeleri |
| 4 | Freeze dry | Kaide sahnesiyle aynı buzlu mavi stüdyo; yükselen buz kristalleri, birbirine bağlı 3 adım, poşetin çevresinde dolan %97 halkası |
| 5 | Her an yanında | Paketteki “Doğada, Yolda, İşte, Sporda, Sinemada, Okulda” ikonları + Drynex fotoğrafları |
| 6 | Setler | Kaydırılabilir set kartları, meyve dağılımı |
| 7 | Bülten | %10 indirim bülteni, WhatsApp, alt bilgi |

## Diğer sayfalar

Tüm sayfalar anasayfadaki gibi tam ekran bölümlerle ilerler: sayfa `tools/pages.py` içinde üst
seviye bloklarına ayrılır, her blok bir bölüm olur, alt bilgi son bölümdür. Bir bölüm ekrana
sığmıyorsa önce kendi içinde kayar, sonuna gelince sıradaki bölüme geçer (ürün listesi, iletişim
formu vb.). Geçişte bölümler kart gibi küçülüp yer değiştirir; sağda bölüm noktaları vardır.

Menüde her öğenin bir meyvesi var (`img/site/fr-<meyve>.webp`, poşet dokularından kesilir: `tools/fruit_icons.py`);
üzerine gelince yazının yanında belirir ve altın çizgi çizilir.

| Dosya | İçerik |
|---|---|
| `magaza.html` | 3D ürün sergisi + 40 ürün, Antebella ürünler sayfası gibi kenardan kenara renkli karolar (her meyvenin rengi; setlerde meyvelerin geçişi); kategori/etiket filtreleri, arama, sıralama (`magaza.html?c=setler`) |
| `urun/<ürün>.html` | Her ürün için ayrı sayfa: 3D poşet (ön / arka / 360°), ürüne özel sahne, galeri, benzer ürünler |
| `freeze-dry.html` | Dondurarak kurutma: adımlar, avantajlar, karşılaştırma |
| `iletisim.html`, `404.html` | WhatsApp, mevcut mağaza, iletişim formu |

Sepet tarayıcıda tutulur (localStorage, `drynex-cart-v1`); 450 ₺ üzeri ücretsiz kargo çubuğu gösterilir.
`js/data.js` içindeki `shop` alanı boş olduğu sürece ödeme düğmeleri bilgilendirme gösterir.

## Veri ve görsel hattı

```bash
python3 tools/build.py            # ürünler, dokular, görseller, sayfalar (kaynak: tools/.cache/src)
python3 tools/build.py --pages    # yalnızca HTML
node tools/render3d.js            # kartlardaki 3D render şeritleri (img/p/<ürün>/spin.webp, still.webp)
python3 -m http.server 8765 &  node tools/poster.js   # kaide afişi: 3D yüklenene kadar / WebGL yokken
```

Poşet dokuları (`tex/<meyve>.js`) mağaza fotoğraflarından kesilir; arka yüz metni Drynex’in
kendi ifadelerinden yazıldı, besin değeri tablosu uydurulmadı.
