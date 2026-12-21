# NATUVA — 3D tam ekran tanıtım + mağaza (tasarım önizlemesi)

Statik site, derleme gerektirmez. Klasörü olduğu gibi Netlify'a sürükleyip bırakmak yeterli.

## Sayfalar
- `index.html`: tam ekran, bölüm bölüm kayan ana sayfa (7 bölüm). Fare tekerleği, dokunmatik kaydırma, klavye, sağdaki noktalar ve `#hash` ile çalışır.
  1. Hero: 4 ürünlük kaydırıcı. Her üründe arka plan rengi değişir ve 3D şişe dönerek yerini yenisine bırakır.
  2. Hikâyemiz: 3D üzüm salkımı, sayaçlar.
  3. Gün boyu: fotoğraf mozaiği.
  4. Favori lezzetini bul: 10 ürün, sürüklenerek çevrilebilen 3D şişe ve kavanozlar, ürüne göre renk.
  5. Önce doğa: değerler.
  6. Hediye kutuları: kaydırıcı.
  7. Yorumlar ve iletişim.
- `magaza.html`: kategori, arama ve sıralama (URL ile senkron), sepete ekleme.
- `urun/<id>.html`: 21 ürün. 10 üründe gerçek zamanlı 3D görüntüleyici (sürükle-çevir, etiketin arkası okunur).
- `hikaye.html`: 6 bölümlük tam ekran hikâye.
- `iletisim.html`, `404.html`.

## Teknik
- 3D: Three.js (`js/three.min.js`) + `js/n3d.js`. Şişe ve kavanozlar gerçek ölçülerde modellendi (cam, sıvı, koruk taneleri, altın kapak). Etiketler Natuva'nın etiket diline göre yeniden çizildi (`tools/labels.py`).
- Tam ekran motoru: `js/fp.js`. İki katman (arka plan + içerik) ve aralarında tek bir WebGL sahnesi. Ürünler bölümler arasında yolculuk eder.
- Sepet: `localStorage`. Ödeme ve form gönderimi demo.
- `prefers-reduced-motion` desteklenir. WebGL yoksa fotoğraflara düşer.

## Yeniden üretme
```
python3 tools/textures.py   # etiket dokuları -> tex/
python3 tools/build.py      # ürün verisi + görseller -> js/data.js, img/
python3 tools/pages.py      # HTML sayfaları
node tools/render.js        # 3D ürün görselleri -> img/p/*-3d.webp
```
`tools/.cache` (kaynak fotoğraflar) depoya dahil değildir.

Fiyat ve stok bilgileri natuva.com.tr'den alınmıştır. Bu bir tasarım önizlemesidir.
