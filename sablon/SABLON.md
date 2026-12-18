# Mağaza sitesi şablonu (Freshbak tasarımı)

Bu klasör Freshbak sitesinin (`../freshbak-shop`) tasarımını ve motorunu barındırır. Markaya özgü bilgilerin
hepsi tek dosyada, `tools/marka.py`'de durur. Yeni bir müşteri için kodun geri kalanına dokunulmaz.

Şablonda gelenler:
- **Anasayfa:** tam ekran slaytlar (`js/fp.js`). Kaide sahnesinde 3D ürün karuseli, Yakından, Paketi çevir,
  Freeze dry, Her an, Tüm ürünler ve Bülten slaytları (`js/home.js`).
- **Diğer sayfalar:** mağaza (3D sergi, renkli karolar, filtre, arama), ürün sayfaları, Hikayemiz,
  İletişim ve 404.
- **Satış:** sepet (localStorage), arama ve mobil menü.
- **3D modeller:** poşet (`k='pouch'`) ve kavanoz/teneke (`k='jar'`, profil fotoğraftaki silüetten çıkarılır).
- **Gizlilik:** demo özel paylaşım içindir; `robots.txt` bütün botları engeller, her sayfada `noindex` var.

Doğrulama: `marka.py`'deki örnek Freshbak verisiyle üretilen sayfalar `freshbak-shop` ile birebir aynıdır.
Tek fark, logonun artık genel bir dosya adıyla (`img/site/logo.webp`) çağrılmasıdır.

## Yeni müşteri: adım adım

```bash
cp -r sablon yeni-firma-shop && cd yeni-firma-shop
```

1. **Görselleri koy:** `tools/.cache/src/` altına şunları yerleştir:
   - `logo.png`: şeffaf logo.
   - Sahne fotoğrafı: 1672×941 önerilir. Beş kaide ya da platform içermeli; müşteriden gelebilir ya da üretilebilir.
   - Ürün görselleri: ön yüz zorunlu; arka yüz ve galeri görselleri isteğe bağlı.
   - Ürün görsellerinde paketin çevresinde meyve gibi başka nesneler varsa paketi önce ayır. Örnek:
     `../evereat-shop/tools/prep.py`. Tenekenin ya da poşetin kutusu kaynak görselde ölçülür; maske
     yalnızca paketi bırakır.
2. **`tools/marka.py`'yi doldur:** isim, iletişim, sosyal hesaplar, ürünler (fiyat, gramaj, besin değeri,
   renkler), koleksiyonlar, menü ve bütün metinler. Hiçbir değer uydurulmaz: her bilgi müşterinin sitesinden
   ya da ambalajından gelir, bilinmeyen alan boş bırakılır.
3. **Sahne koordinatları:** `PODIUM` listesinde her kaide için üst yüzeyin orta x'ini, y'sini ve ürün boyunu
   piksel olarak gir. Bunlar fotoğraf üzerinde ölçülür (ızgara çizip okumak en kolayı).
   - `PODIUM_LBL`: ad ve fiyat etiketlerinin yeri.
   - `PODIUM_HZ`: ufuk çizgisi. Kaideler yukarıdan görünüyorsa kaidelerin 200–250 px üstü.
   - `STAGE_EXT`: geniş ekranda sahnenin dışının nasıl doldurulacağı. Doğal sahne (orman, bahçe) için
     `'mirror'`, düz duvar için `'wall'`, raf/tezgâh vitrinleri için `'rows'` (`STAGE_ROWS`: her satır aralığı için nesnesiz sütunlar; yanlar yatay devam eder, bulanık leke kalmaz), diğerleri için `'edge'`.
4. **Renkler:** `RECOLOR = dict(hue=…, light_hue=…)` sitedeki bütün yeşil tonları markanın tonuna döndürür.
   - Örnek: `hue=350` şarap kırmızısı, `hue=215` lacivert, `hue=28` turuncu.
   - `light_hue=30` açık zeminleri kreme çevirir.
   - Tek tek renk değiştirmek için `OVERRIDES`, küçük ek kurallar için `EXTRA_CSS` kullanılır.
5. **Üret:**

   ```bash
   python3 tools/build.py
   ```

   ```bash
   node tools/render3d.js
   ```

   ```bash
   python3 -m http.server 8765
   ```

   Sunucu açıkken ikinci bir terminalde:

   ```bash
   node tools/poster.js
   ```

   - `build.py` dokuları, görselleri, veriyi, CSS'i ve sayfaları üretir (görseller hazırsa `--pages` yalnızca HTML, CSS ve veri).
   - `render3d.js` kartlardaki 3D kare şeritlerini çizer.
   - `poster.js` sahne afişini çizer; afiş 3D yüklenene kadar ya da WebGL olmayan tarayıcılarda görünür.
6. **Kontrol et:** masaüstünde (1440×900) ve telefonda (390×844) bütün slaytları gez, sepete ürün ekle ve
   konsolda hata olmadığını gör.

## Dosyalar

| Dosya | Görev |
|---|---|
| `tools/marka.py` | **Değişen tek dosya:** marka, ürünler, metinler, sahne, renk. |
| `tools/build.py` | Görsel ve veri hattı. |
| `tools/pages.py` | HTML üretimi (marka.py'den okur). |
| `tools/theme.py` | `site.base.css` → `css/site.css` (RECOLOR, OVERRIDES, EXTRA_CSS). |
| `tools/site.base.css` | Freshbak tasarımının CSS'i (elle düzenlenir, `css/site.css` üretilir). |
| `tools/jar.py` | Kavanoz ve teneke dokusu ve silüet profili. |
| `tools/stage_ext.py` | Sahnenin geniş ekran için genişletilmesi (edge, mirror, wall, rows). |
| `js/viewer3d.js` | 3D poşet, kova ve kavanoz modelleri. |
| `js/home.js` | Anasayfa slaytları ve tek tuvalde gezen 3D ürün. |
| `js/fp.js` | Tam ekran slayt motoru. |
| `js/app.js` | Sepet, arama, mağaza filtresi, ürün sergisi. |

## Notlar

- `FREE_SHIP = 0` ise sepetteki ücretsiz kargo çubuğu ve ürün sayfasındaki kargo satırı gizlenir.
- Besin tablosunda `kj`, `doymus`, `seker`, `lif`, `tuz` isteğe bağlıdır. Etikette tuz mg yazıyorsa
  `tuz_birim='mg'`. Ürün sayfasındaki özet cümle `PDP['nut_line']` ile değiştirilebilir (varsayılan
  freeze dry meyve cümlesidir).
- Ürün fotoğrafı düz zeminde çekilmişse paket `rembg` ile ayrılabilir (örnek: `../findikcim-shop/tools/prep.py`).
- Fotoğrafa basılmış rozetleri (kapağa taşan yıldız vb.) temizleme ve etiket deliklerini doldurma örneği: `../antebella-shop/tools/prep.py`.
- Ürüne özel sahne: `marka.BG_IMG = 'bg/{id}.jpg'` verilirse build.py ürün arka planını bu dosyadan alır (yoksa renkten üretir). Örnek üretici: `../antebella-shop/tools/bgs.py`.
- Hazır sahnenin önündeki süsleri değiştirmek için örnek: `../findikcim-shop/tools/scene.py`
  (meyveler silinir, yerine müşterinin fotoğrafından kesilen fındıklar konur).

Şablonla kurulan siteler: `../evereat-shop` (Ever Eat), `../findikcim-shop` (Fındıkcım), `../antebella-shop` (Antebella), `../moms-shop` (Mom's Natural Foods), `../mixmey-shop` (Mixmey), `../antrec-shop` (Antalya Reçelcisi), `../datca-shop` (Datça Köy Ürünleri), `../dokuru-shop` (Dokuru)., `../haphug-shop` (HapHug)
