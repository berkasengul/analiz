# Ever Eat: tam ekran 3D mağaza sitesi (tasarım önizlemesi)

Bu site Freshbak tasarımıyla, `../sablon` şablonundan kuruldu. Markaya özgü bilgiler `tools/marka.py`'de.

- **Ürünler:** 8 Daily poşet ve 10 Premium teneke (3'ü karışım). Hepsi gerçek 3D model olarak çiziliyor:
  poşetler poşet modeliyle, tenekeler fotoğraftaki silüetten çıkarılan silindir modelle.
- **Açılış sahnesi:** müşterinin gönderdiği orman görseli. Asılı beş ceviz platformun üstünde elma poşeti,
  yaban mersini, bütün çilek, cennet hurması tenekeleri ve ananas poşeti duruyor. Karusel oklarla,
  kaydırmayla ya da ürüne tıklayarak döner.
- **Slaytlar:** Yakından, Paketi çevir, Freeze dry (100 g bütün çilek: 357 kcal), Her an, Tüm ürünler, Bülten.
- **Diğer sayfalar:** mağaza (Daily / Premium filtresi), 18 ürün sayfası, Hikayemiz, İletişim.

## Kaynaklar (hepsi evereat.com)

- Ürün adları, gramajlar, fiyatlar ve karışım içerikleri.
- 500 ₺ üzeri ücretsiz kargo ve 2 iş gününde kargo.
- SSS beyanları: vegan, glutensiz; şeker, tatlandırıcı, koruyucu ve renklendirici eklenmez.
- Bütün çilek besin tablosu (100 g, paket etiketi).
- İletişim bilgileri.

evereat.com'da ürün açıklamaları boş. Buradaki açıklamalar yalnızca bu beyanlardan kuruldu. Besin
tablosu yalnızca bütün çilek ürünlerinde gösteriliyor.

## Görseller

evereat.com ürün görsellerinde paketin çevresinde meyveler var. `tools/prep.py` her görselde paketin
kutusunu (kaynak görselde ölçüldü) kullanarak paketi meyvelerden ayırır; 3D modele yalnızca paket girer.
Meyveli özgün görsel ürün sayfasının galerisinde durur.

## Üretim

```bash
python3 tools/prep.py
```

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

Kaynak görseller `tools/.cache/src` altında durur (git'e girmez):
- `raw/`: evereat.com ürün görselleri.
- `forest.webp`: sahne.
- `logo.png`: logo.

## Notlar

- Sepet tarayıcıda tutulur (`evereat-cart-v1`); ödeme adımı bağlı değil.
- Demo özel paylaşım içindir: `robots.txt` bütün botları engeller, her sayfada `noindex` var.
- Evereat sitesinde görüşmede söylenebilecek iki hata var:
  - Çilek besin tablosunun "1 paket (20 g)" sütunu aslında 15 g'a karşılık geliyor.
  - Daily dut poşetinde "MULLBERRY" yazım hatası var.
